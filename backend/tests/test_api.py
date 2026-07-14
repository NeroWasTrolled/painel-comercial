def test_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_login_and_meta_options(client, auth_headers):
    meta = client.get("/api/meta/options", headers=auth_headers)
    assert meta.status_code == 200
    body = meta.json()
    assert "Ana" in body["sellers"]
    assert "WhatsApp" in body["channels"]


def test_create_sale_via_api(client, auth_headers):
    res = client.post(
        "/api/sales",
        headers=auth_headers,
        json={
            "sold_at": "2026-07-14",
            "client_name": "API Cliente",
            "amount": 99.9,
            "seller": "Ana",
            "channel": "WhatsApp",
        },
    )
    assert res.status_code == 201, res.text
    assert res.json()["client_name"] == "API Cliente"
