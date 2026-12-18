"""Tests for health, registration, login, profile, and farm CRUD."""


def test_health_check(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["database"] == "connected"
    assert body["data_source_label"] == "SAMPLE_DEMO_DATA"


def test_register_login_and_profile_flow(client):
    email = "newfarmer@fasaliq.com"
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Sita Devi",
            "email": email,
            "password": "StrongPassword@123",
            "phone": "9988776655",
            "state": "Madhya Pradesh",
            "district": "Indore",
        },
    )
    assert reg.status_code == 201, reg.text
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Duplicate email rejected
    dup = client.post(
        "/api/auth/register",
        json={"full_name": "Sita Again", "email": email, "password": "StrongPassword@123"},
    )
    assert dup.status_code == 409

    # Login works
    login = client.post(
        "/api/auth/login",
        json={"email": email, "password": "StrongPassword@123"},
    )
    assert login.status_code == 200

    # Profile fetch & update
    prof = client.get("/api/farmers/profile", headers=headers)
    assert prof.status_code == 200
    assert prof.json()["state"] == "Madhya Pradesh"

    upd = client.put(
        "/api/farmers/profile",
        headers=headers,
        json={"village": "Sanwer", "experience_years": 7, "farming_type": "Organic"},
    )
    assert upd.status_code == 200
    assert upd.json()["village"] == "Sanwer"
    assert upd.json()["farming_type"] == "Organic"

    # Farm CRUD
    farm_res = client.post(
        "/api/farmers/farms",
        headers=headers,
        json={
            "farm_name": "East Plot",
            "location": "Sanwer, Indore",
            "state": "Madhya Pradesh",
            "land_area_acres": 4.5,
            "soil_type": "Black",
            "soil_ph": 6.9,
            "water_availability": "Medium",
            "irrigation_source": "Drip",
            "default_budget_inr": 75000,
        },
    )
    assert farm_res.status_code == 201, farm_res.text
    farm_id = farm_res.json()["id"]

    list_res = client.get("/api/farmers/farms", headers=headers)
    assert list_res.status_code == 200
    assert any(f["id"] == farm_id for f in list_res.json())

    del_res = client.delete(f"/api/farmers/farms/{farm_id}", headers=headers)
    assert del_res.status_code == 204
