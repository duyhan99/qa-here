"""A small shop to practise on. It runs on your computer only and is not secure code to copy.

Start it by hand with: python -m demo_app.server
"""
import html
import json
import re
import secrets
import threading
import time
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

MAX_FAILURES = 5
LOCK_SECONDS = 15 * 60
BUGS = ("no-lock", "order-leak")

WRONG_LOGIN = "Email hoặc mật khẩu không đúng"
LOCKED = "Tài khoản tạm khóa, vui lòng thử lại sau 15 phút"
NO_EMAIL = "Vui lòng nhập email"
NO_PASSWORD = "Vui lòng nhập mật khẩu"
OUT_OF_STOCK = "Sản phẩm đã hết hàng"

PAGE = """<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><title>{title}</title>
<style>body{{font:16px sans-serif;max-width:22rem;margin:3rem auto;padding:0 1rem}}
label,input{{display:block;width:100%;box-sizing:border-box;margin:.4rem 0}}
input,button{{padding:.5rem;font:inherit}}[role=alert]{{color:#b00020}}</style></head>
<body><h1>{title}</h1>{body}</body></html>"""


class Shop:
    """All data and rules. The clock can be moved, so no test has to wait 15 minutes."""

    def __init__(self, bug=None):
        self.bug = bug
        self.mutex = threading.Lock()
        self.reset()

    def reset(self):
        self.users = {}
        self.failures = {}
        self.locked_until = {}
        self.sessions = {}
        self.orders = {}
        self.stock = {101: 100, 102: 0}
        self.frozen_at = None
        self.clock_offset = 0

    def now(self):
        return (self.frozen_at or time.time()) + self.clock_offset

    def freeze_clock(self):
        self.frozen_at = time.time()

    def advance_clock(self, seconds):
        self.clock_offset += seconds

    def add_user(self, email, password):
        self.users[email] = password

    def login(self, email, password):
        """Return (session token, error messages)."""
        errors = [NO_EMAIL] * (not email) + [NO_PASSWORD] * (not password)
        if errors:
            return None, errors
        if email in self.locked_until:
            if self.now() < self.locked_until[email]:
                return None, [LOCKED]
            del self.locked_until[email]
            self.failures[email] = 0
        if email not in self.users or self.users[email] != password:
            self.failures[email] = self.failures.get(email, 0) + 1
            if self.failures[email] >= MAX_FAILURES and email in self.users and self.bug != "no-lock":
                self.locked_until[email] = self.now() + LOCK_SECONDS
                return None, [LOCKED]
            return None, [WRONG_LOGIN]
        self.failures[email] = 0
        token = secrets.token_hex(16)
        self.sessions[token] = email
        return token, []

    def create_order(self, email, data):
        """Return (status code, response body)."""
        product, quantity = data.get("product_id"), data.get("quantity")
        if type(product) is not int or product not in self.stock:
            return 400, {"message": "product_id is not valid"}
        if type(quantity) is not int or not 1 <= quantity <= 10:
            return 400, {"message": "quantity must be from 1 to 10"}
        if self.stock[product] < quantity:
            return 409, {"message": OUT_OF_STOCK}
        self.stock[product] -= quantity
        order_id = len(self.orders) + 1
        self.orders[order_id] = {
            "order_id": order_id, "owner": email, "product_id": product,
            "quantity": quantity, "status": "pending",
        }
        return 201, self.orders[order_id]

    def read_order(self, email, order_id):
        order = self.orders.get(order_id)
        if order is None:
            return 404, {"message": "order not found"}
        if order["owner"] != email and self.bug != "order-leak":
            return 403, {"message": "not your order"}
        return 200, order


class Handler(BaseHTTPRequestHandler):
    shop = None  # set by DemoServer

    def log_message(self, *args):
        pass  # keep the test output clean

    def reply(self, status, body, content_type="text/html", headers=()):
        data = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        for name, value in headers:
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(data)

    def reply_json(self, status, body):
        self.reply(status, json.dumps(body, ensure_ascii=False), "application/json")

    def redirect(self, path, cookie=None):
        headers = [("Location", path)] + ([("Set-Cookie", cookie)] if cookie else [])
        self.reply(303, "", headers=headers)

    def login_page(self, email="", errors=()):
        alerts = "".join(f'<p role="alert">{html.escape(e)}</p>' for e in errors)
        self.reply(200, PAGE.format(title="Đăng nhập", body=f"""{alerts}
<form method="post" action="/login" novalidate>
<label for="email">Email</label>
<input id="email" name="email" type="email" value="{html.escape(email)}">
<label for="password">Mật khẩu</label>
<input id="password" name="password" type="password">
<button>Đăng nhập</button></form>"""))

    def web_session(self):
        cookie = SimpleCookie(self.headers.get("Cookie", "")).get("session")
        return cookie.value if cookie else None

    def api_user(self):
        token = self.headers.get("Authorization", "").removeprefix("Bearer ")
        return self.shop.sessions.get(token)

    def do_GET(self):
        with self.shop.mutex:
            order = re.fullmatch(r"/api/orders/(\d+)", self.path)
            if self.path == "/":
                self.redirect("/login")
            elif self.path == "/login":
                self.login_page()
            elif self.path == "/dashboard":
                if self.web_session() not in self.shop.sessions:
                    return self.redirect("/login")
                self.reply(200, PAGE.format(title="Tổng quan", body=(
                    '<form method="post" action="/logout"><button>Đăng xuất</button></form>')))
            elif order:
                user = self.api_user()
                if not user:
                    return self.reply_json(401, {"message": "token required"})
                self.reply_json(*self.shop.read_order(user, int(order[1])))
            else:
                self.reply(404, "Not found")

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0))).decode()
        with self.shop.mutex:
            if self.path == "/login":
                form = {k: v[0] for k, v in parse_qs(body).items()}
                email = form.get("email", "")
                token, errors = self.shop.login(email, form.get("password", ""))
                if errors:
                    return self.login_page(email, errors)
                return self.redirect("/dashboard", f"session={token}; HttpOnly; Path=/")
            if self.path == "/logout":
                self.shop.sessions.pop(self.web_session(), None)
                return self.redirect("/login", "session=; Max-Age=0; Path=/")
            try:
                data = json.loads(body)
            except json.JSONDecodeError:
                data = None
            if not isinstance(data, dict):
                return self.reply_json(400, {"message": "body must be a JSON object"})
            if self.path == "/api/login":
                email, password = data.get("email", ""), data.get("password", "")
                if not isinstance(email, str) or not isinstance(password, str):
                    return self.reply_json(400, {"message": "email and password must be text"})
                token, errors = self.shop.login(email, password)
                if errors:
                    return self.reply_json(401, {"messages": errors})
                return self.reply_json(200, {"token": token})
            if self.path == "/api/orders":
                user = self.api_user()
                if not user:
                    return self.reply_json(401, {"message": "token required"})
                return self.reply_json(*self.shop.create_order(user, data))
            self.reply_json(404, {"message": "not found"})


class DemoServer:
    """Run the shop in the background: with DemoServer() as server: ..."""

    def __init__(self, bug=None, port=0):
        self.shop = Shop(bug)
        handler = type("ShopHandler", (Handler,), {"shop": self.shop})
        self.http = ThreadingHTTPServer(("127.0.0.1", port), handler)
        self.url = f"http://127.0.0.1:{self.http.server_port}"

    def __enter__(self):
        threading.Thread(target=self.http.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *exc):
        self.http.shutdown()
        self.http.server_close()


if __name__ == "__main__":
    server = DemoServer(port=8000)
    server.shop.add_user("user01@example.com", "Test@123456")
    print(f"Open {server.url} and log in with user01@example.com / Test@123456. Ctrl+C stops it.")
    try:
        server.http.serve_forever()
    except KeyboardInterrupt:
        pass
