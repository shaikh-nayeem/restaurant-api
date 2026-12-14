def test_anyone_can_list_menu(client, menu_item):
    response = client.get("/menu")
    assert response.status_code == 200
    assert [item["name"] for item in response.json()] == ["Nasi Lemak"]


def test_search_menu_by_name(client, admin_headers, menu_item):
    client.post("/menu", json={"name": "Teh Tarik", "price": "3.00", "category": "drink"}, headers=admin_headers)
    response = client.get("/menu", params={"search": "TEH"})
    assert [item["name"] for item in response.json()] == ["Teh Tarik"]


def test_get_missing_item(client):
    assert client.get("/menu/999").status_code == 404


def test_customer_cannot_create_item(client, customer_headers):
    data = {"name": "Cendol", "price": "5.00", "category": "dessert"}
    assert client.post("/menu", json=data, headers=customer_headers).status_code == 403


def test_admin_creates_item(client, admin_headers):
    data = {"name": "Cendol", "price": "5.00", "category": "dessert"}
    response = client.post("/menu", json=data, headers=admin_headers)
    assert response.status_code == 201
    assert response.json()["price"] == "5.00"


def test_negative_price_rejected(client, admin_headers):
    data = {"name": "Cendol", "price": "-5", "category": "dessert"}
    assert client.post("/menu", json=data, headers=admin_headers).status_code == 422


def test_patch_changes_only_sent_field(client, admin_headers, menu_item):
    response = client.patch(f"/menu/{menu_item['id']}", json={"price": "9.00"}, headers=admin_headers)
    assert response.json() == {**menu_item, "price": "9.00"}


def test_delete_item(client, admin_headers, menu_item):
    assert client.delete(f"/menu/{menu_item['id']}", headers=admin_headers).status_code == 204
    assert client.get(f"/menu/{menu_item['id']}").status_code == 404
