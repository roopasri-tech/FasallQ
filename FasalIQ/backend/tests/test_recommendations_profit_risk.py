"""Tests for AI crop recommendations, profit calculator, and risk analysis."""


def test_generate_recommendations_and_history(client, farmer_headers):
    res = client.post(
        "/api/recommendations",
        headers=farmer_headers,
        json={
            "location": "Nashik, Maharashtra",
            "land_area_acres": 4.0,
            "soil_type": "Black",
            "soil_ph": 6.8,
            "water_availability": "Low",
            "budget_inr": 65000,
            "season": "Rabi",
            "crop_preferences": "Pulse",
        },
    )
    assert res.status_code == 201, res.text
    body = res.json()
    assert len(body["recommendations"]) == 5
    scores = [r["suitability_score"] for r in body["recommendations"]]
    assert scores == sorted(scores, reverse=True)
    assert all(r["explanation"] for r in body["recommendations"])

    # Verify saved in history
    hist = client.get("/api/recommendations/history", headers=farmer_headers)
    assert hist.status_code == 200
    assert any(h["id"] == body["id"] for h in hist.json())


def test_profit_calculation_and_comparison(client, farmer_headers):
    res = client.post(
        "/api/profit/calculate",
        headers=farmer_headers,
        json={
            "crop_name": "Wheat",
            "land_area_acres": 3.0,
            "seed_cost_inr": 6000,
            "fertilizer_cost_inr": 9000,
            "pesticide_cost_inr": 3000,
            "labor_cost_inr": 12000,
            "irrigation_cost_inr": 5000,
            "machinery_cost_inr": 7000,
            "other_cost_inr": 2000,
            "expected_yield_quintals": 54,
            "expected_price_per_quintal_inr": 2450,
            "save": True,
        },
    )
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["total_cost_inr"] == 44000.0
    assert data["expected_revenue_inr"] == 132300.0
    assert data["expected_profit_inr"] == 88300.0
    assert round(data["profit_per_acre_inr"], 2) == round(88300.0 / 3.0, 2)

    comp = client.get("/api/profit/compare", params={"land_area_acres": 2.0})
    assert comp.status_code == 200
    assert len(comp.json()["items"]) >= 15


def test_risk_analysis_overview(client):
    res = client.get("/api/risk/analysis")
    assert res.status_code == 200
    body = res.json()
    assert len(body["items"]) >= 15
    levels = {i["risk_level"] for i in body["items"]}
    assert "Low" in levels
    assert "High" in levels
    assert "NOT guaranteed" in body["disclaimer"]
