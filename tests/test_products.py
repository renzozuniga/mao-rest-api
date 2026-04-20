"""Tests for /api/v1/products — CRUD, filtering, pagination, soft-delete."""


def auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


# ── Public reads ──────────────────────────────────────────────────────────────

def test_list_products_is_public(client, sample_product):
    resp = client.get("/api/v1/products")
    assert resp.status_code == 200
    assert len(resp.json()) >= 1


def test_list_products_filter_by_category(client, sample_product, sample_category):
    resp = client.get(f"/api/v1/products?category_id={sample_category.id}")
    assert resp.status_code == 200
    assert all(p["category_id"] == sample_category.id for p in resp.json())


def test_list_products_filter_unknown_category_returns_empty(client, sample_product):
    resp = client.get("/api/v1/products?category_id=99999")
    assert resp.status_code == 200
    assert resp.json() == []


def test_list_products_pagination(client, sample_product):
    resp = client.get("/api/v1/products?skip=0&limit=1")
    assert resp.status_code == 200
    assert len(resp.json()) <= 1


def test_get_product_is_public(client, sample_product):
    resp = client.get(f"/api/v1/products/{sample_product.id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["name"] == "Laptop"
    assert "category" in data


def test_get_product_not_found(client):
    resp = client.get("/api/v1/products/99999")
    assert resp.status_code == 404


# ── Admin creates ─────────────────────────────────────────────────────────────

def test_admin_can_create_product(client, admin_token, sample_category):
    resp = client.post(
        "/api/v1/products",
        json={
            "name": "Wireless Mouse",
            "description": "Ergonomic design",
            "price": 49.99,
            "stock": 20,
            "category_id": sample_category.id,
        },
        headers=auth(admin_token),
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Wireless Mouse"
    assert data["category"]["name"] == "Electronics"


def test_create_product_invalid_category_returns_404(client, admin_token):
    resp = client.post(
        "/api/v1/products",
        json={"name": "Test", "price": 10.0, "stock": 1, "category_id": 99999},
        headers=auth(admin_token),
    )
    assert resp.status_code == 404


def test_create_product_negative_price_returns_422(client, admin_token, sample_category):
    resp = client.post(
        "/api/v1/products",
        json={"name": "Test", "price": -5.0, "stock": 1, "category_id": sample_category.id},
        headers=auth(admin_token),
    )
    assert resp.status_code == 422


def test_customer_cannot_create_product(client, customer_token, sample_category):
    resp = client.post(
        "/api/v1/products",
        json={"name": "Test", "price": 10.0, "stock": 1, "category_id": sample_category.id},
        headers=auth(customer_token),
    )
    assert resp.status_code == 403


# ── Admin updates ─────────────────────────────────────────────────────────────

def test_admin_can_update_product(client, admin_token, sample_product):
    resp = client.patch(
        f"/api/v1/products/{sample_product.id}",
        json={"price": 1199.99, "stock": 5},
        headers=auth(admin_token),
    )
    assert resp.status_code == 200
    assert resp.json()["stock"] == 5


def test_update_product_not_found(client, admin_token):
    resp = client.patch(
        "/api/v1/products/99999",
        json={"price": 100.0},
        headers=auth(admin_token),
    )
    assert resp.status_code == 404


def test_update_product_invalid_category_returns_404(client, admin_token, sample_product):
    resp = client.patch(
        f"/api/v1/products/{sample_product.id}",
        json={"category_id": 99999},
        headers=auth(admin_token),
    )
    assert resp.status_code == 404


# ── Soft delete ───────────────────────────────────────────────────────────────

def test_admin_soft_deletes_product(client, admin_token, sample_product):
    resp = client.delete(
        f"/api/v1/products/{sample_product.id}",
        headers=auth(admin_token),
    )
    assert resp.status_code == 204
    # Should no longer appear in public endpoints
    assert client.get(f"/api/v1/products/{sample_product.id}").status_code == 404
    assert client.get("/api/v1/products").json() == []


def test_delete_product_not_found(client, admin_token):
    resp = client.delete("/api/v1/products/99999", headers=auth(admin_token))
    assert resp.status_code == 404
