"""
Pure functions untuk perhitungan harga.
Tidak punya dependency ke DB - 100% mudah di-unit-test.
"""
from typing import List, Tuple

# Konstanta bisnis
TAX_RATE = 0.11               # PPN 11%
MEMBER_DISCOUNT_RATE = 0.05   # diskon member 5%
BULK_THRESHOLD = 10           # qty per item >= 10 dianggap bulk
BULK_DISCOUNT_RATE = 0.10     # diskon bulk 10%


def calculate_subtotal(items: List[Tuple[float, int]]) -> float:
    """
    Hitung subtotal dari list (unit_price, quantity).

    Raises:
        ValueError: kalau ada harga negatif atau quantity <= 0
    """
    if not items:
        return 0.0

    subtotal = 0.0
    for unit_price, qty in items:
        if unit_price < 0:
            raise ValueError("Harga tidak boleh negatif")
        if qty <= 0:
            raise ValueError("Quantity harus > 0")
        subtotal += unit_price * qty
    return round(subtotal, 2)


def calculate_discount(subtotal: float, is_member: bool, max_qty: int) -> float:
    """
    Hitung diskon. Member dan bulk bisa stack.

    - Member: 5% dari subtotal
    - Bulk (any item qty >= 10): tambahan 10%
    """
    if subtotal < 0:
        raise ValueError("Subtotal tidak boleh negatif")

    rate = 0.0
    if is_member:
        rate += MEMBER_DISCOUNT_RATE
    if max_qty >= BULK_THRESHOLD:
        rate += BULK_DISCOUNT_RATE

    return round(subtotal * rate, 2)


def calculate_tax(taxable_amount: float) -> float:
    """Hitung PPN 11% setelah diskon."""
    if taxable_amount < 0:
        raise ValueError("Taxable amount tidak boleh negatif")
    return round(taxable_amount * TAX_RATE, 2)


def calculate_total(subtotal: float, discount: float, tax: float) -> float:
    """Total akhir = subtotal - discount + tax."""
    total = subtotal - discount + tax
    if total < 0:
        raise ValueError("Total tidak boleh negatif")
    return round(total, 2)


def is_low_stock(stock: int, threshold: int = 5) -> bool:
    """Cek apakah stok produk perlu di-restock."""
    if stock < 0:
        raise ValueError("Stok tidak boleh negatif")
    return stock <= threshold
