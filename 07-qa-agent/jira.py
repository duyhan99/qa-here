"""Read one Jira Cloud ticket as Markdown. Only sends GET requests, so it cannot change Jira."""
import os
import re

import requests


class JiraError(Exception):
    """Reading the ticket failed. The message is safe to show to the user."""


class Jira:
    def __init__(self, site, email, token, gateway="https://api.atlassian.com"):
        self.site, self.gateway = site.rstrip("/"), gateway
        self.session = requests.Session()
        self.session.auth = (email, token)

    @classmethod
    def from_env(cls):
        names = ("JIRA_SITE", "JIRA_EMAIL", "JIRA_API_TOKEN")
        site, email, token = (os.environ.get(name, "").strip() for name in names)
        missing = [name for name, value in zip(names, (site, email, token)) if not value]
        if missing:
            raise JiraError(f"Set {', '.join(missing)} in .env first, see Read a Jira ticket in README.md.")
        # The token is sent to this address, so do not accept just any
        if not re.fullmatch(r"https://[a-z0-9-]+\.atlassian\.net/?", site, re.I):
            raise JiraError("JIRA_SITE must look like https://your-site.atlassian.net")
        return cls(site, email, token)

    def _get(self, url, **options):
        try:
            return self.session.get(url, timeout=30, allow_redirects=False, **options)
        except requests.RequestException as error:
            raise JiraError(f"Could not reach Jira: {type(error).__name__}") from error

    def issue(self, key, every_field=False):
        path = f"/rest/api/3/issue/{key}"
        params = {"fields": "*all" if every_field else "summary,description,issuetype,attachment,subtasks",
                  "expand": "names"}
        reply = self._get(self.site + path, params=params)
        if reply.status_code in (401, 403, 404):
            # A token with scopes is only accepted at the gateway address
            info = self._get(f"{self.site}/_edge/tenant_info")
            cloud_id = self._json(info).get("cloudId") if info.status_code == 200 else None
            if cloud_id:
                reply = self._get(f"{self.gateway}/ex/jira/{cloud_id}{path}", params=params)
        if reply.status_code == 200:
            return self._json(reply)
        raise JiraError({
            401: "Jira did not accept the email and token. Check both, and whether the token has expired.",
            403: "The token may not read this ticket. A token with scopes needs read:jira-work.",
            404: f"{key} was not found, or your account may not see it. Check the key and JIRA_SITE.",
            429: "Jira is limiting requests. Try again in a few minutes.",
        }.get(reply.status_code, f"Jira answered with status {reply.status_code}."))

    @staticmethod
    def _json(reply):
        try:
            return reply.json()
        except ValueError as error:
            raise JiraError("Jira sent an answer that is not JSON. Check JIRA_SITE.") from error


# ---------- Atlassian Document Format to Markdown ----------

LEFT_OUT = {"media", "mediaInline", "extension", "inlineExtension", "bodiedExtension", "syncBlock"}


def inline(nodes):
    parts = []
    for node in nodes or []:
        kind, attrs = node.get("type"), node.get("attrs") or {}
        if kind == "text":
            text = node.get("text", "")
            for mark in node.get("marks") or []:
                if mark["type"] == "strike" and text.strip():
                    text = f"~~{text}~~"  # often a rule that no longer applies
                elif mark["type"] == "link" and mark["attrs"].get("href") != text:
                    text = f"{text} ({mark['attrs'].get('href')})"
            parts.append(text)
        elif kind == "hardBreak":
            parts.append("\n")
        elif kind in ("mention", "emoji", "status"):
            parts.append(attrs.get("text") or attrs.get("shortName") or "")
        elif kind in ("inlineCard", "blockCard", "embedCard"):
            parts.append(attrs.get("url") or "[link not included]")
        elif kind == "date":
            parts.append(date(attrs.get("timestamp")))
        elif node.get("content") and kind not in LEFT_OUT:
            parts.append(inline(node["content"]))
        else:
            parts.append(f"[{name(kind)} not included]")
    return "".join(parts)


def name(kind):
    return "image or file" if str(kind).startswith("media") else kind


def date(timestamp):
    from datetime import datetime, timezone
    try:
        return datetime.fromtimestamp(int(timestamp) / 1000, timezone.utc).strftime("%Y-%m-%d")
    except (TypeError, ValueError):
        return "[date not included]"


def list_item(marker, node):
    text = blocks(node.get("content"), "\n")
    return f"{marker} " + text.replace("\n", "\n" + " " * (len(marker) + 1))


def table(node):
    lines = []
    for row in node.get("content") or []:
        cells = [blocks(cell.get("content"), " / ").replace("\n", " / ").replace("|", "\\|")
                 for cell in row.get("content") or []]
        lines.append(f"| {' | '.join(cells)} |")
        if len(lines) == 1:
            lines.append("|---" * len(cells) + "|")
    return "\n".join(lines)


def block(node):
    kind, attrs, content = node.get("type"), node.get("attrs") or {}, node.get("content") or []
    if kind == "heading":
        # Below the headings this file uses itself
        return "#" * min(attrs.get("level", 1) + 2, 6) + " " + inline(content)
    if kind == "bulletList":
        return "\n".join(list_item("-", item) for item in content)
    if kind == "orderedList":
        return "\n".join(list_item(f"{n}.", item) for n, item in enumerate(content, attrs.get("order") or 1))
    if kind in ("taskList", "decisionList"):
        return "\n".join(
            "  " + block(item).replace("\n", "\n  ") if item.get("type") == kind else
            f"- [{'x' if (item.get('attrs') or {}).get('state') == 'DONE' else ' '}] " + inline(item.get("content"))
            for item in content)
    if kind == "table":
        return table(node)
    if kind == "codeBlock":
        return f"```\n{inline(content)}\n```"
    if kind == "blockquote":
        return "> " + blocks(content).replace("\n", "\n> ")
    if kind == "rule":
        return "---"
    if kind in ("expand", "nestedExpand"):
        return "\n\n".join(filter(None, (attrs.get("title"), blocks(content))))
    if kind in ("mediaSingle", "mediaGroup"):
        return " ".join("[image or file not included]" for item in content if item.get("type") == "media")
    if kind not in LEFT_OUT and content and content[0].get("type") in BLOCKS:
        return blocks(content)  # doc, panel, layouts, and containers added later
    return inline(content) if kind == "paragraph" else inline([node])


BLOCKS = {"paragraph", "heading", "bulletList", "orderedList", "taskList", "decisionList", "table",
          "codeBlock", "blockquote", "rule", "expand", "nestedExpand", "mediaSingle", "mediaGroup",
          "panel", "layoutSection", "layoutColumn"}


def blocks(nodes, separator="\n\n"):
    return separator.join(filter(None, (block(node) for node in nodes or [])))


def value_text(value):
    """Any field value as text: rich text, plain text, a choice, or a list of these."""
    if isinstance(value, dict):
        if value.get("type") == "doc":
            return blocks(value.get("content"))
        return str(value.get("value") or value.get("name") or value.get("displayName") or "")
    if isinstance(value, list):
        return "\n".join(filter(None, (value_text(item) for item in value)))
    return "" if value is None else str(value)


def ticket_markdown(issue, extra_fields=()):
    """Return (markdown, notes for the user about what is missing)."""
    fields, names, notes = issue["fields"], issue.get("names") or {}, []
    kind = (fields.get("issuetype") or {}).get("name", "Ticket")
    parts = [f"# {issue['key']}: {fields.get('summary') or ''}", f"Type: {kind}"]
    description = value_text(fields.get("description"))
    if description.strip():
        parts += ["## Description", description]
    else:
        notes.append("The description is empty.")
    for wanted in extra_fields:
        # Team-managed projects can have several fields with the same name
        same = [i for i, n in names.items() if n.strip().lower() == wanted.strip().lower()]
        text = "\n\n".join(filter(str.strip, (value_text(fields.get(i)) for i in same)))
        if not same:
            filled = sorted({n for i, n in names.items()
                             if i.startswith("customfield_") and value_text(fields.get(i)).strip()})
            raise JiraError(f"This ticket has no field named {wanted!r}. "
                            f"Custom fields with a value: {', '.join(filled) or 'none'}")
        if text:
            parts += [f"## {names[same[0]].strip()}", text]
        else:
            notes.append(f"{wanted} is empty.")
    text = "\n\n".join(parts) + "\n"
    if "not included]" in text:
        notes.append("Some content could not be copied. Search the file for \"not included\".")
    if fields.get("attachment"):
        notes.append("Attachments not read: " + ", ".join(a["filename"] for a in fields["attachment"]))
    if fields.get("subtasks"):
        notes.append("Subtasks not read: " + ", ".join(s["key"] for s in fields["subtasks"]))
    return text, notes
