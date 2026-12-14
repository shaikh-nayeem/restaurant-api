from tests.conftest import signup_and_login


def place_order(client, headers, *lines):
    items = [{"menu_item_id": item_id, "quantity": quantity} for item_id, quantity in lines]
    return client.post("/orders", json={"items": items}, headers=headers)


def test_server_calculates_total(client, admin_headers, customer_headers, menu_item):
    drink = client.post("/menu", json={"name": "Teh", "price": "3.00", "category": "drink"}, headers=admin_headers)
    response = place_order(client, customer_headers, (menu_item["id"], 2), (drink.json()["id"], 1))
    assert response.status_code == 201
    assert response.json()["total"] == "20.00"
    assert response.json()["status"] == "pending"


def test_price_is_copied_at_order_time(client, admin_headers, customer_headers, menu_item):
    order = place_order(client, customer_headers, (menu_item["id"], 1)).json()
    client.patch(f"/menu/{menu_item['id']}", json={"price": "10.00"}, headers=admin_headers)
    saved = client.get(f"/orders/{order['id']}", headers=customer_headers).json()
    assert saved["items"][0]["unit_price"] == "8.50"


def test_unavailable_item_rejected(client, admin_headers, customer_headers, menu_item):
    client.patch(f"/menu/{menu_item['id']}", json={"is_available": False}, headers=admin_headers)
    assert place_order(client, customer_headers, (menu_item["id"], 1)).status_code == 400


def test_missing_item_rejected(client, customer_headers):
    assert place_order(client, customer_headers, (999, 1)).status_code == 400


def test_duplicate_item_rejected(client, customer_headers, menu_item):
    response = place_order(client, customer_headers, (menu_item["id"], 1), (menu_item["id"], 2))
    assert response.status_code == 400


def test_order_needs_login(client, menu_item):
    assert place_order(client, {}, (menu_item["id"], 1)).status_code == 401


def test_customer_sees_only_own_orders(client, customer_headers, menu_item):
    other_headers = signup_and_login(client, "other@test.com")
    order = place_order(client, customer_headers, (menu_item["id"], 1)).json()
    assert client.get("/orders/me", headers=other_headers).json() == []
    assert client.get(f"/orders/{order['id']}", headers=other_headers).status_code == 404


def test_status_flow(client, admin_headers, customer_headers, menu_item):
    order = place_order(client, customer_headers, (menu_item["id"], 1)).json()
    url = f"/orders/{order['id']}/status"
    assert client.patch(url, json={"status": "preparing"}, headers=admin_headers).status_code == 200
    assert client.patch(url, json={"status": "delivered"}, headers=admin_headers).status_code == 200
    assert client.patch(url, json={"status": "pending"}, headers=admin_headers).status_code == 400


def test_customer_cannot_change_status(client, customer_headers, menu_item):
    order = place_order(client, customer_headers, (menu_item["id"], 1)).json()
    response = client.patch(f"/orders/{order['id']}/status", json={"status": "delivered"}, headers=customer_headers)
    assert response.status_code == 403


def test_cannot_delete_ordered_menu_item(client, admin_headers, customer_headers, menu_item):
    place_order(client, customer_headers, (menu_item["id"], 1))
    assert client.delete(f"/menu/{menu_item['id']}", headers=admin_headers).status_code == 409
