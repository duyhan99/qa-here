# Severity and priority

**Severity** is how much damage the bug does. The tester proposes it from evidence.
**Priority** is how soon to fix it. The team decides it in triage, using release dates and business impact.

They are independent. "Demo tomorrow" raises priority, not severity.

| Severity | Use when | Example |
|---|---|---|
| Critical | Data loss, security breach, or a core function is down for many users, with no workaround | Any customer can open another customer's order |
| High | A main function is broken or a security rule fails, for some users or with a hard workaround | Checkout fails for one payment method |
| Medium | A function works wrongly, but there is a reasonable workaround | A filter resets after going back |
| Low | Cosmetic, or little effect on use | A label is misaligned |

| | High priority | Low priority |
|---|---|---|
| **High severity** | Login fails for all users | Crash on a device almost nobody uses |
| **Low severity** | Company name misspelled on the home page | Uneven spacing in the settings page |

When unsure between two levels: if money, personal data or security may be involved, choose the higher level until someone has checked. Otherwise choose the lower one. Either way, write down what evidence would change it.
Replace these definitions with your team's own if it has them.
