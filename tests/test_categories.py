"""Tests for /api/v1/categories — CRUD with RBAC enforcement."""


def auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


# ── Public reads ──────────────────────────────────────────────────────────────

def test_list_categories_is_public(client, sample_category):
    resp = client.get("/api/v1/categories")
    assert resp.status_code == 200
    assert any(c["name"] == "Electronics" for c in resp.json())


def test_get_category_is_public(client, sample_category):
    resp = client.get(f"/api/v1/categories/{sample_category.id}")
    assert resp.status_code == 200
    assert resp.json()["name"] == "Electronics"


def test_get_category_not_found(client):
    resp = client.get("/api/v1/categories/99999")
    assert resp.status_code == 404


# ── Admin creates ─────────────────────────────────────────────────────────────

def test_admin_can_create_category(client, admin_token):
    resp = client.post(
        "/api/v1/categories",
        json={"name": "Books", "description": "All kinds of books"},
        headers=auth(admin_token),
    )
    assert resp.status_code == 201
    assert resp.json()["name"] == "Books"


def test_create_category_duplicate_name_returns_409(client, admin_token, sample_category):
    resp = client.post(
        "/api/v1/categories",
        json={"name": "Electronics"},
        headers=auth(admin_token),
    )
    assert resp.status_code == 409


def test_customer_cannot_create_category(client, customer_token):
    resp = client.post(
        "/api/v1/categories",
        json={"name": "Forbidden"},
        headers=auth(customer_token),
    )
    assert resp.status_code == 403


def test_unauthenticated_cannot_create_category(client):
    resp = client.post("/api/v1/categories", json={"name": "Forbidden"})
    assert resp.status_code == 403


# ── Admin updates ─────────────────────────────────────────────────────────────

def test_admin_can_update_category(client, admin_token, sample_category):
    resp = client.patch(
        f"/api/v1/categories/{sample_category.id}",
        json={"description": "Updated description"},
        headers=auth(admin_token),
    )
    assert resp.status_code == 200
    assert resp.json()["description"] == "Updated description"


def test_update_category_not_found(client, admin_token):
    resp = client.patch(
        "/api/v1/categories/99999",
        json={"name": "Ghost"},
        headers=auth(admin_token),
    )
    assert resp.status_code == 404


# ── Admin deletes ─────────────────────────────────────────────────────────────

def test_admin_can_delete_category(client, admin_token, db):
    from app.models.category import Category

    cat = Category(name="ToDelete")
    db.add(cat)
    db.commit()
    db.refresh(cat)

    resp = client.delete(f"/api/v1/categories/{cat.id}", headers=auth(admin_token))
    assert resp.status_code == 204

    assert client.get(f"/api/v1/categories/{cat.id}").status_code == 404


def test_delete_category_not_found(client, admin_token):
    resp = client.delete("/api/v1/categories/99999", headers=auth(admin_token))
    assert resp.status_code == 404


def test_customer_cannot_delete_category(client, customer_token, sample_category):
    resp = client.delete(
        f"/api/v1/categories/{sample_category.id}",
        headers=auth(customer_token),
    )
    assert resp.status_code == 403
