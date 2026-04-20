"""Tests for /api/v1/orders — create, list, get, update status, RBAC."""

import pytest


def auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def order_payload(product_id: int, quantity: int = 2) -> dict:
    return {
        "items": [{"product_id": product_id, "quantity": quantity}],
        "shipping_address": "Av. Arequipa 1234, Miraflores, Lima, Peru",
    }


# ── Create order ──────────────────────────────────────────────────────────────

def test_customer_can_place_order(client, customer_token, sample_product):
    resp = client.post(
        "/api/v1/orders",
        json=order_payload(sample_product.id),
        headers=auth(customer_token),
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["status"] == "pending"
    assert len(data["items"]) == 1
    assert data["items"][0]["quantity"] == 2
    assert data["total"] > 0


def test_place_order_deducts_stock(client, customer_token, sample_product, db):
    initial_stock = sample_product.stock
    client.post(
        "/api/v1/orders",
        json=order_payload(sample_product.id, quantity=3),
        headers=auth(customer_token),
    )
    db.refresh(sample_product)
    assert sample_product.stock == initial_stock - 3


def test_order_requires_authentication(client, sample_product):
    resp = client.post("/api/v1/orders", json=order_payload(sample_product.id))
    assert resp.status_code == 403


def test_order_product_not_found_returns_404(client, customer_token):
    resp = client.post(
        "/api/v1/orders",
        json={"items": [{"product_id": 99999, "quantity": 1}],
              "shipping_address": "Some valid address here, City"},
        headers=auth(customer_token),
    )
    assert resp.status_code == 404


def test_order_insufficient_stock_returns_400(client, customer_token, sample_product):
    resp = client.post(
        "/api/v1/orders",
        json=order_payload(sample_product.id, quantity=9999),
        headers=auth(customer_token),
    )
    assert resp.status_code == 400


def test_order_zero_quantity_returns_422(client, customer_token, sample_product):
    resp = client.post(
        "/api/v1/orders",
        json=order_payload(sample_product.id, quantity=0),
        headers=auth(customer_token),
    )
    assert resp.status_code == 422


# ── List orders ───────────────────────────────────────────────────────────────

def test_customer_sees_only_own_orders(client, customer_token, admin_token, sample_product, db):
    from app.core.security import hash_password
    from app.models.user import User

    # Create a second customer
    other = User(email="other@test.com", hashed_password=hash_password("pass12345"), full_name="Other")
    db.add(other)
    db.commit()
    other_token = client.post(
        "/api/v1/auth/login", json={"email": "other@test.com", "password": "pass12345"}
    ).json()["access_token"]

    # Each customer places one order
    client.post("/api/v1/orders", json=order_payload(sample_product.id), headers=auth(customer_token))
    client.post("/api/v1/orders", json=order_payload(sample_product.id, quantity=1), headers=auth(other_token))

    customer_orders = client.get("/api/v1/orders", headers=auth(customer_token)).json()
    assert len(customer_orders) == 1


def test_admin_sees_all_orders(client, admin_token, customer_token, sample_product):
    client.post("/api/v1/orders", json=order_payload(sample_product.id), headers=auth(customer_token))
    resp = client.get("/api/v1/orders", headers=auth(admin_token))
    assert resp.status_code == 200
    assert len(resp.json()) >= 1


# ── Get single order ──────────────────────────────────────────────────────────

def test_customer_can_get_own_order(client, customer_token, sample_product):
    order_id = client.post(
        "/api/v1/orders", json=order_payload(sample_product.id), headers=auth(customer_token)
    ).json()["id"]
    resp = client.get(f"/api/v1/orders/{order_id}", headers=auth(customer_token))
    assert resp.status_code == 200


def test_customer_cannot_get_other_users_order(client, customer_token, sample_product, db):
    from app.core.security import hash_password
    from app.models.user import User

    other = User(email="other2@test.com", hashed_password=hash_password("pass12345"), full_name="Other2")
    db.add(other)
    db.commit()
    other_token = client.post(
        "/api/v1/auth/login", json={"email": "other2@test.com", "password": "pass12345"}
    ).json()["access_token"]

    order_id = client.post(
        "/api/v1/orders", json=order_payload(sample_product.id), headers=auth(customer_token)
    ).json()["id"]

    resp = client.get(f"/api/v1/orders/{order_id}", headers=auth(other_token))
    assert resp.status_code == 403


def test_get_order_not_found(client, admin_token):
    resp = client.get("/api/v1/orders/99999", headers=auth(admin_token))
    assert resp.status_code == 404


# ── Update status ─────────────────────────────────────────────────────────────

@pytest.mark.parametrize("new_status", ["confirmed", "shipped", "delivered", "cancelled"])
def test_admin_can_update_order_status(client, admin_token, customer_token, sample_product, new_status):
    order_id = client.post(
        "/api/v1/orders", json=order_payload(sample_product.id), headers=auth(customer_token)
    ).json()["id"]
    resp = client.patch(
        f"/api/v1/orders/{order_id}/status",
        json={"status": new_status},
        headers=auth(admin_token),
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == new_status


def test_customer_cannot_update_order_status(client, customer_token, sample_product):
    order_id = client.post(
        "/api/v1/orders", json=order_payload(sample_product.id), headers=auth(customer_token)
    ).json()["id"]
    resp = client.patch(
        f"/api/v1/orders/{order_id}/status",
        json={"status": "confirmed"},
        headers=auth(customer_token),
    )
    assert resp.status_code == 403


def test_update_status_invalid_value_returns_422(client, admin_token, customer_token, sample_product):
    order_id = client.post(
        "/api/v1/orders", json=order_payload(sample_product.id), headers=auth(customer_token)
    ).json()["id"]
    resp = client.patch(
        f"/api/v1/orders/{order_id}/status",
        json={"status": "invalid_status"},
        headers=auth(admin_token),
    )
    assert resp.status_code == 422


def test_update_status_order_not_found(client, admin_token):
    resp = client.patch(
        "/api/v1/orders/99999/status",
        json={"status": "confirmed"},
        headers=auth(admin_token),
    )
    assert resp.status_code == 404
