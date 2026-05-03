"""Integration tests - end-to-end via HTTP layer."""


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_dan_get_produk(client):
    # Create
    payload = {"name": "Susu UHT", "price": 18000, "stock": 50}
    create_resp = client.post("/products/", json=payload)
    assert create_resp.status_code == 201
    body = create_resp.json()
    assert body["name"] == "Susu UHT"
    pid = body["id"]

    # Get
    get_resp = client.get(f"/products/{pid}")
    assert get_resp.status_code == 200
    assert get_resp.json()["stock"] == 50


def test_validasi_input_produk_invalid(client):
    # Harga negatif harus ditolak Pydantic
    bad = {"name": "Test", "price": -100, "stock": 10}
    resp = client.post("/products/", json=bad)
    assert resp.status_code == 422


def test_full_flow_transaksi_stok_terupdate(client):
    # 1. Buat produk
    p = client.post("/products/", json={"name": "Roti Tawar", "price": 12000, "stock": 20}).json()
    pid = p["id"]

    # 2. Buat transaksi 5 unit
    tx_resp = client.post(
        "/transactions/",
        json={"items": [{"product_id": pid, "quantity": 5}], "is_member": False},
    )
    assert tx_resp.status_code == 201
    tx = tx_resp.json()
    assert tx["subtotal"] == 60000.0
    assert tx["total"] == 60000.0 + 6600.0  # +tax 11%

    # 3. Cek stok udah berkurang dari 20 -> 15
    final = client.get(f"/products/{pid}").json()
    assert final["stock"] == 15


def test_transaksi_tolak_kalau_stok_tidak_cukup(client):
    p = client.post("/products/", json={"name": "Permen", "price": 500, "stock": 3}).json()
    resp = client.post(
        "/transactions/",
        json={"items": [{"product_id": p["id"], "quantity": 10}]},
    )
    assert resp.status_code == 400
    assert "tidak cukup" in resp.json()["detail"].lower()


def test_get_produk_404(client):
    resp = client.get("/products/9999")
    assert resp.status_code == 404
