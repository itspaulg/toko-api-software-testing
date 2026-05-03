"""Unit tests untuk transaction_service."""
import pytest

from app import schemas
from app.services import product_service, transaction_service


def _seed_product(db, name="Mie", price=5000, stock=100):
    return product_service.create_product(
        db, schemas.ProductCreate(name=name, price=price, stock=stock)
    )


def test_transaksi_sukses_kurangi_stok(db_session):
    p = _seed_product(db_session, stock=100)
    tx_data = schemas.TransactionCreate(
        items=[schemas.TransactionItemIn(product_id=p.id, quantity=3)]
    )
    tx = transaction_service.create_transaction(db_session, tx_data)

    # Subtotal 5000*3=15000, no discount, tax 11%=1650, total=16650
    assert tx.subtotal == 15000.0
    assert tx.discount == 0.0
    assert tx.tax == 1650.0
    assert tx.total == 16650.0

    # Stok berkurang
    refreshed = product_service.get_product(db_session, p.id)
    assert refreshed.stock == 97


def test_transaksi_member_kena_diskon(db_session):
    p = _seed_product(db_session, price=10000, stock=50)
    tx_data = schemas.TransactionCreate(
        items=[schemas.TransactionItemIn(product_id=p.id, quantity=2)],
        is_member=True,
    )
    tx = transaction_service.create_transaction(db_session, tx_data)
    # subtotal 20000, discount 5%=1000, tax 11%*(20000-1000)=2090, total=21090
    assert tx.discount == 1000.0
    assert tx.total == 21090.0


def test_transaksi_stok_tidak_cukup_raise_error(db_session):
    p = _seed_product(db_session, stock=2)
    tx_data = schemas.TransactionCreate(
        items=[schemas.TransactionItemIn(product_id=p.id, quantity=5)]
    )
    with pytest.raises(transaction_service.InsufficientStockError):
        transaction_service.create_transaction(db_session, tx_data)


def test_transaksi_produk_tidak_ada_raise_error(db_session):
    tx_data = schemas.TransactionCreate(
        items=[schemas.TransactionItemIn(product_id=999, quantity=1)]
    )
    with pytest.raises(product_service.ProductNotFoundError):
        transaction_service.create_transaction(db_session, tx_data)


def test_transaksi_bulk_dapat_diskon(db_session):
    p = _seed_product(db_session, price=1000, stock=100)
    tx_data = schemas.TransactionCreate(
        items=[schemas.TransactionItemIn(product_id=p.id, quantity=10)]
    )
    tx = transaction_service.create_transaction(db_session, tx_data)
    # subtotal 10000, bulk discount 10%=1000
    assert tx.discount == 1000.0
