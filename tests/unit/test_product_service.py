"""Unit tests untuk product_service - pakai in-memory DB dari fixture."""
import pytest

from app import schemas
from app.services import product_service


def test_create_product_sukses(db_session):
    data = schemas.ProductCreate(name="Indomie Goreng", price=3500, stock=100)
    product = product_service.create_product(db_session, data)
    assert product.id is not None
    assert product.name == "Indomie Goreng"
    assert product.stock == 100


def test_get_product_tidak_ada_raise_error(db_session):
    with pytest.raises(product_service.ProductNotFoundError):
        product_service.get_product(db_session, 999)


def test_update_stock_tambah(db_session):
    p = product_service.create_product(
        db_session, schemas.ProductCreate(name="Aqua 600ml", price=4000, stock=50)
    )
    updated = product_service.update_stock(db_session, p.id, 20)
    assert updated.stock == 70


def test_update_stock_kurang(db_session):
    p = product_service.create_product(
        db_session, schemas.ProductCreate(name="Teh Botol", price=5000, stock=30)
    )
    updated = product_service.update_stock(db_session, p.id, -10)
    assert updated.stock == 20


def test_update_stock_jadi_negatif_raise_error(db_session):
    p = product_service.create_product(
        db_session, schemas.ProductCreate(name="Kopi Sachet", price=2000, stock=5)
    )
    with pytest.raises(ValueError, match="Stok tidak cukup"):
        product_service.update_stock(db_session, p.id, -10)


def test_list_products_kosong(db_session):
    assert product_service.list_products(db_session) == []


def test_list_products_ada_isi(db_session):
    product_service.create_product(
        db_session, schemas.ProductCreate(name="A", price=1000, stock=10)
    )
    product_service.create_product(
        db_session, schemas.ProductCreate(name="B", price=2000, stock=20)
    )
    products = product_service.list_products(db_session)
    assert len(products) == 2
