# Toko API — Sistem Manajemen Toko Sederhana

[![CI](https://github.com/itspaulg/toko-api-software-testing/actions/workflows/ci.yml/badge.svg)](https://github.com/itspaulg/toko-api-software-testing/actions/workflows/ci.yml)
[![codecov](https://codecov.io/gh/itspaulg/toko-api-software-testing/branch/main/graph/badge.svg)](https://codecov.io/gh/itspaulg/toko-api-software-testing)
[![Python](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org/)

> **Final Project Software Testing** — REST API toko dengan unit test, integration test, dan CI/CD via GitHub Actions.

---

## Deskripsi Aplikasi

Aplikasi REST API untuk manajemen toko sederhana dengan tiga fitur utama:

1. **Manajemen Produk** — CRUD produk dengan validasi (harga > 0, stok ≥ 0)
2. **Manajemen Stok** — penambahan/pengurangan stok dengan proteksi stok negatif
3. **Transaksi Penjualan** — pembuatan transaksi dengan kalkulasi otomatis subtotal, diskon (member 5%, bulk 10%), pajak PPN 11%, dan total. Transaksi otomatis mengurangi stok produk.

### Tech Stack
- **Python 3.11+**
- **FastAPI** — web framework
- **SQLAlchemy + SQLite** — ORM & penyimpanan data
- **Pydantic** — validasi input
- **pytest + pytest-cov** — testing & coverage
- **GitHub Actions** — CI/CD

---

## Cara Menjalankan Aplikasi

### 1. Clone & install
```bash
git clone https://github.com/itspaulg/toko-api-software-testing.git
cd REPO
python -m venv venv
source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Jalankan server
```bash
uvicorn app.main:app --reload
```

Server akan jalan di `http://127.0.0.1:8000`. Buka `http://127.0.0.1:8000/docs` untuk Swagger UI interaktif.

### 3. Contoh request
```bash
# Buat produk
curl -X POST http://127.0.0.1:8000/products/ \
  -H "Content-Type: application/json" \
  -d '{"name": "Indomie Goreng", "price": 3500, "stock": 100}'

# Buat transaksi
curl -X POST http://127.0.0.1:8000/transactions/ \
  -H "Content-Type: application/json" \
  -d '{"items": [{"product_id": 1, "quantity": 5}], "is_member": true}'
```

---

## Cara Menjalankan Test

### Semua test + coverage
```bash
pytest --cov=app --cov-report=term-missing
```

### Hanya unit test
```bash
pytest tests/unit/
```

### Hanya integration test
```bash
pytest tests/integration/
```

### Generate HTML coverage report
```bash
pytest --cov=app --cov-report=html
# Buka htmlcov/index.html di browser
```

---

## Strategi Pengujian

Pengujian dirancang dengan pendekatan **layered testing pyramid**:

### 1. Unit Test (`tests/unit/`)
Menguji unit logika bisnis terkecil secara terisolasi.

| File | Yang Diuji | Jumlah Test |
|---|---|---|
| `test_pricing.py` | Pure functions kalkulasi harga (subtotal, diskon, pajak, total, low-stock) | 19 |
| `test_product_service.py` | Service produk + validasi stok | 7 |
| `test_transaction_service.py` | Service transaksi (sukses, member, bulk, error cases) | 5 |

**Total: 31 unit test** (target: ≥15 ✅)

### 2. Integration Test (`tests/integration/`)
Menguji alur end-to-end melalui HTTP layer + database.

| Test | Skenario |
|---|---|
| `test_health_endpoint` | Endpoint health check |
| `test_create_dan_get_produk` | Alur create & retrieve produk via API |
| `test_validasi_input_produk_invalid` | Pydantic menolak input invalid (422) |
| `test_full_flow_transaksi_stok_terupdate` | Flow lengkap: create produk → transaksi → cek stok |
| `test_transaksi_tolak_kalau_stok_tidak_cukup` | API menolak transaksi melebihi stok (400) |
| `test_get_produk_404` | Handling resource not found |

**Total: 6 integration test** (target: ≥5 ✅)

### 3. Test Isolation
- Setiap test menggunakan **in-memory SQLite** yang di-recreate per fixture (lihat `tests/conftest.py`)
- Test bersifat independen — tidak ada shared state
- TestClient FastAPI otomatis override DB dependency

### 4. Test Coverage
Target minimum **60%**, dijalankan otomatis di CI dengan `--cov-fail-under=60`.

---

## CI/CD Pipeline

Workflow di `.github/workflows/ci.yml` jalan otomatis pada **push** dan **pull request** ke branch `main`:

1. Checkout repository
2. Setup Python (matrix: 3.11, 3.12)
3. Install dependencies
4. Run pytest + generate coverage report
5. Upload coverage ke Codecov

Build akan **gagal** jika:
- Ada test yang fail
- Coverage di bawah 60%

---

## Struktur Proyek

```
toko-app/
├── app/
│   ├── main.py                    # FastAPI entry point
│   ├── database.py                # SQLAlchemy config
│   ├── models.py                  # ORM models
│   ├── schemas.py                 # Pydantic schemas (validasi)
│   ├── routes/                    # HTTP layer
│   │   ├── products.py
│   │   └── transactions.py
│   ├── services/                  # Business logic
│   │   ├── product_service.py
│   │   └── transaction_service.py
│   └── utils/
│       └── pricing.py             # Pure functions (subtotal, diskon, pajak)
├── tests/
│   ├── conftest.py                # Shared fixtures (in-memory DB, test client)
│   ├── unit/
│   │   ├── test_pricing.py
│   │   ├── test_product_service.py
│   │   └── test_transaction_service.py
│   └── integration/
│       └── test_api.py
├── .github/workflows/ci.yml       # GitHub Actions
├── requirements.txt
├── pytest.ini
└── README.md
```

### Arsitektur Berlapis (Layered Architecture)
```
HTTP Request
    ↓
Routes (app/routes/)        ← thin layer, hanya validasi & error mapping
    ↓
Services (app/services/)    ← business logic, transaksi DB
    ↓
Utils (app/utils/)          ← pure functions, 100% testable tanpa DB
    ↓
Models (app/models.py)      ← ORM
```

Pemisahan ini membuat **business logic mudah diuji** tanpa perlu setup HTTP atau DB lengkap.

---

## Author

**Paulus George** — Universitas Pelita Harapan Medan
Mata Kuliah: Software Testing
