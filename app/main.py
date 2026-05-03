from fastapi import FastAPI

from app.database import Base, engine
from app.routes import products, transactions

# Auto-create tables saat startup (untuk dev/demo)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Toko API",
    description="Sistem manajemen toko sederhana - produk, stok, transaksi",
    version="1.0.0",
)

app.include_router(products.router)
app.include_router(transactions.router)


@app.get("/")
def root():
    return {"message": "Toko API jalan", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}
