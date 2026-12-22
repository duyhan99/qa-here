import requests


class ShopClient:
    """Thin wrapper around the shop API. It returns responses and never asserts."""

    def __init__(self, base_url, token=None):
        self.base_url = base_url
        self.session = requests.Session()
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"

    def _call(self, method, path, **kwargs):
        # Without a timeout, a hung server would hang the whole test run
        return self.session.request(method, self.base_url + path, timeout=10, **kwargs)

    def login(self, email, password):
        return self._call("POST", "/api/login", json={"email": email, "password": password})

    def create_order(self, **body):
        return self._call("POST", "/api/orders", json=body)

    def read_order(self, order_id):
        return self._call("GET", f"/api/orders/{order_id}")
