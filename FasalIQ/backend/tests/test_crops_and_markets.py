"""Tests for crops catalog and market intelligence endpoints."""


def test_list_crops_and_filters(client):
    res = client.get("/api/crops")
    assert res.status_code == 200
    crops = res.json()
    assert len(crops) >= 15

    pulses = client.get("/api/crops", params={"category": "Pulse"}).json()
    assert len(pulses) >= 2
    assert all(c["category"] == "Pulse" for c in pulses)


def test_market_summary_trends_and_arrivals(client):
    summary = client.get("/api/markets/summary")
    assert summary.status_code == 200
    items = summary.json()
    assert len(items) >= 15
    crop_id = items[0]["crop_id"]

    prices = client.get("/api/markets/prices", params={"page": 1, "page_size": 10})
    assert prices.status_code == 200
    assert prices.json()["total"] > 100

    trends = client.get(f"/api/markets/trends/{crop_id}")
    assert trends.status_code == 200
    trend_body = trends.json()
    assert len(trend_body["series"]) >= 6
    assert len(trend_body["market_comparison"]) >= 1

    arrivals = client.get(f"/api/markets/arrivals/{crop_id}")
    assert arrivals.status_code == 200
    assert len(arrivals.json()["series"]) >= 6
