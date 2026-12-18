"""Tests for RBAC admin authorization, crop CRUD, and CSV dataset upload."""


def test_farmer_blocked_from_admin_endpoints(client, farmer_headers):
    assert client.get("/api/admin/overview", headers=farmer_headers).status_code == 403
    assert client.get("/api/datasets", headers=farmer_headers).status_code == 403
    assert (
        client.post(
            "/api/crops",
            headers=farmer_headers,
            json={
                "name": "Unauthorized Crop",
                "category": "Cereal",
                "seasons": "Kharif",
                "suitable_soils": "Loamy",
                "water_requirement": "Low",
                "avg_yield_quintal_per_acre": 10,
                "avg_cost_per_acre_inr": 10000,
                "baseline_price_per_quintal_inr": 2000,
            },
        ).status_code
        == 403
    )


def test_admin_overview_and_crop_crud(client, admin_headers):
    ov = client.get("/api/admin/overview", headers=admin_headers)
    assert ov.status_code == 200
    assert ov.json()["metrics"]["total_crops"] >= 15

    created = client.post(
        "/api/crops",
        headers=admin_headers,
        json={
            "name": "Sorghum (Jowar)",
            "category": "Millet",
            "seasons": "Kharif,Rabi",
            "suitable_soils": "Black,Red,Loamy",
            "ideal_ph_min": 5.5,
            "ideal_ph_max": 8.0,
            "water_requirement": "Low",
            "duration_days": 110,
            "avg_yield_quintal_per_acre": 9.5,
            "avg_cost_per_acre_inr": 10500,
            "baseline_price_per_quintal_inr": 3100,
            "sustainability_score": 9.3,
        },
    )
    assert created.status_code == 201, created.text
    cid = created.json()["id"]

    updated = client.put(
        f"/api/crops/{cid}",
        headers=admin_headers,
        json={"baseline_price_per_quintal_inr": 3250},
    )
    assert updated.status_code == 200
    assert updated.json()["baseline_price_per_quintal_inr"] == 3250

    deleted = client.delete(f"/api/crops/{cid}", headers=admin_headers)
    assert deleted.status_code == 204


def test_admin_csv_upload_prices(client, admin_headers):
    csv_content = (
        "crop_name,market_name,district,state,price_date,season,min_price_inr,max_price_inr,modal_price_inr,demand_index\n"
        "Wheat,Test Mandi,Pune,Maharashtra,2026-02-01,Rabi,2300,2600,2450,70\n"
        "BadCrop,Test Mandi,Pune,Maharashtra,2026-02-01,Rabi,1000,1200,1100,50\n"
    ).encode("utf-8")

    res = client.post(
        "/api/datasets/upload",
        headers=admin_headers,
        files={"file": ("test_prices.csv", csv_content, "text/csv")},
        data={"dataset_type": "market_prices", "source_label": "TEST_CSV"},
    )
    assert res.status_code == 201, res.text
    body = res.json()
    assert body["dataset"]["imported_count"] == 1
    assert body["dataset"]["skipped_count"] == 1
    assert body["dataset"]["status"] == "partial"

    # Reject non-CSV upload
    bad = client.post(
        "/api/datasets/upload",
        headers=admin_headers,
        files={"file": ("notes.txt", b"hello", "text/plain")},
        data={"dataset_type": "market_prices"},
    )
    assert bad.status_code == 400
