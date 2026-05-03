from sqlalchemy.orm import Session

from app import models, schemas


class ProductNotFoundError(Exception):
    pass


def create_product(db: Session, data: schemas.ProductCreate) -> models.Product:
    product = models.Product(name=data.name, price=data.price, stock=data.stock)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def get_product(db: Session, product_id: int) -> models.Product:
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        raise ProductNotFoundError(f"Produk dengan id {product_id} tidak ditemukan")
    return product


def list_products(db: Session) -> list[models.Product]:
    return db.query(models.Product).all()


def update_stock(db: Session, product_id: int, delta: int) -> models.Product:
    """
    Tambah/kurangi stok. Delta positif = restock, negatif = sale.
    Raises ValueError kalau stok jadi negatif.
    """
    product = get_product(db, product_id)
    new_stock = product.stock + delta
    if new_stock < 0:
        raise ValueError(
            f"Stok tidak cukup untuk produk '{product.name}'. "
            f"Tersedia: {product.stock}, diminta: {abs(delta)}"
        )
    product.stock = new_stock
    db.commit()
    db.refresh(product)
    return product
