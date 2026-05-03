from sqlalchemy.orm import Session

from app import models, schemas
from app.services import product_service
from app.utils import pricing


class InsufficientStockError(Exception):
    pass


def create_transaction(db: Session, data: schemas.TransactionCreate) -> models.Transaction:
    """
    Buat transaksi baru. Workflow:
    1. Validasi semua produk ada & stok cukup
    2. Hitung subtotal, diskon, pajak, total
    3. Kurangi stok produk
    4. Simpan transaksi + items
    """
    # 1. Ambil semua produk & validasi stok
    enriched_items = []  # list of (product, qty)
    for item in data.items:
        product = product_service.get_product(db, item.product_id)
        if product.stock < item.quantity:
            raise InsufficientStockError(
                f"Stok '{product.name}' tidak cukup. "
                f"Tersedia: {product.stock}, diminta: {item.quantity}"
            )
        enriched_items.append((product, item.quantity))

    # 2. Hitung pricing
    price_qty = [(p.price, q) for p, q in enriched_items]
    max_qty = max(q for _, q in enriched_items)
    subtotal = pricing.calculate_subtotal(price_qty)
    discount = pricing.calculate_discount(subtotal, data.is_member, max_qty)
    taxable = subtotal - discount
    tax = pricing.calculate_tax(taxable)
    total = pricing.calculate_total(subtotal, discount, tax)

    # 3. Buat record transaksi
    transaction = models.Transaction(
        is_member=int(data.is_member),
        subtotal=subtotal,
        discount=discount,
        tax=tax,
        total=total,
    )
    db.add(transaction)
    db.flush()  # supaya transaction.id terisi

    # 4. Buat items + kurangi stok
    for product, qty in enriched_items:
        ti = models.TransactionItem(
            transaction_id=transaction.id,
            product_id=product.id,
            quantity=qty,
            unit_price=product.price,
        )
        db.add(ti)
        product.stock -= qty

    db.commit()
    db.refresh(transaction)
    return transaction


def get_transaction(db: Session, transaction_id: int) -> models.Transaction | None:
    return db.query(models.Transaction).filter(models.Transaction.id == transaction_id).first()


def list_transactions(db: Session) -> list[models.Transaction]:
    return db.query(models.Transaction).order_by(models.Transaction.created_at.desc()).all()
