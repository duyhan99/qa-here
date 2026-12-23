import pytest

from api.shop_client import ShopClient

IN_STOCK = 101
SOLD_OUT = 102


@pytest.mark.smoke
def test_create_then_read_order(client_for):
    customer = client_for("a@example.com")
    created = customer.create_order(product_id=IN_STOCK, quantity=2)
    assert created.status_code == 201
    assert created.json()["status"] == "pending"

    read = customer.read_order(created.json()["order_id"])
    assert read.status_code == 200
    assert read.json() == created.json()


@pytest.mark.parametrize("quantity, status", [(0, 400), (1, 201), (10, 201), (11, 400)])
def test_quantity_limits(client_for, quantity, status):
    response = client_for("a@example.com").create_order(product_id=IN_STOCK, quantity=quantity)
    assert response.status_code == status


def test_login_with_wrong_data_type(demo, base_url):
    assert ShopClient(base_url).login(["a@example.com"], "x").status_code == 400


def test_sold_out_product(client_for):
    response = client_for("a@example.com").create_order(product_id=SOLD_OUT, quantity=1)
    assert response.status_code == 409
    assert response.json()["message"] == "Sản phẩm đã hết hàng"


@pytest.mark.smoke
def test_order_needs_token(demo, base_url):
    response = ShopClient(base_url).create_order(product_id=IN_STOCK, quantity=1)
    assert response.status_code == 401


@pytest.mark.smoke
def test_customer_cannot_read_another_customers_order(client_for):
    order_id = client_for("a@example.com").create_order(product_id=IN_STOCK, quantity=1).json()["order_id"]
    response = client_for("b@example.com").read_order(order_id)
    assert response.status_code == 403
    assert "product_id" not in response.json()
