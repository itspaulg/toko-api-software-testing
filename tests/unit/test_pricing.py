"""Unit tests untuk app.utils.pricing - pure functions, no DB."""
import pytest
from app.utils import pricing


# ===== calculate_subtotal =====
class TestSubtotal:
    def test_subtotal_kosong(self):
        assert pricing.calculate_subtotal([]) == 0.0

    def test_subtotal_satu_item(self):
        # 1 item harga 10000 qty 2 = 20000
        assert pricing.calculate_subtotal([(10000.0, 2)]) == 20000.0

    def test_subtotal_banyak_item(self):
        # (5000*3) + (2500*4) = 15000 + 10000 = 25000
        assert pricing.calculate_subtotal([(5000.0, 3), (2500.0, 4)]) == 25000.0

    def test_subtotal_harga_negatif_error(self):
        with pytest.raises(ValueError, match="Harga tidak boleh negatif"):
            pricing.calculate_subtotal([(-100.0, 1)])

    def test_subtotal_quantity_nol_error(self):
        with pytest.raises(ValueError, match="Quantity harus > 0"):
            pricing.calculate_subtotal([(1000.0, 0)])


# ===== calculate_discount =====
class TestDiscount:
    def test_no_discount_non_member_qty_kecil(self):
        assert pricing.calculate_discount(100000, is_member=False, max_qty=2) == 0.0

    def test_member_only_discount(self):
        # 5% dari 100000 = 5000
        assert pricing.calculate_discount(100000, is_member=True, max_qty=2) == 5000.0

    def test_bulk_only_discount(self):
        # qty >= 10, diskon 10% dari 100000 = 10000
        assert pricing.calculate_discount(100000, is_member=False, max_qty=10) == 10000.0

    def test_member_dan_bulk_stack(self):
        # 5% + 10% = 15% dari 100000 = 15000
        assert pricing.calculate_discount(100000, is_member=True, max_qty=15) == 15000.0

    def test_subtotal_negatif_error(self):
        with pytest.raises(ValueError):
            pricing.calculate_discount(-1, is_member=False, max_qty=1)


# ===== calculate_tax =====
class TestTax:
    def test_tax_basic(self):
        # PPN 11% dari 100000 = 11000
        assert pricing.calculate_tax(100000) == 11000.0

    def test_tax_zero(self):
        assert pricing.calculate_tax(0) == 0.0

    def test_tax_negative_amount_error(self):
        with pytest.raises(ValueError):
            pricing.calculate_tax(-100)


# ===== calculate_total =====
class TestTotal:
    def test_total_basic(self):
        # subtotal 100000 - diskon 5000 + pajak 10450 = 105450
        assert pricing.calculate_total(100000, 5000, 10450) == 105450.0

    def test_total_no_discount_no_tax(self):
        assert pricing.calculate_total(50000, 0, 0) == 50000.0

    def test_total_negatif_error(self):
        # subtotal kecil tapi diskon lebih besar dari subtotal+tax
        with pytest.raises(ValueError):
            pricing.calculate_total(100, 200, 0)


# ===== is_low_stock =====
class TestLowStock:
    def test_stok_di_bawah_threshold(self):
        assert pricing.is_low_stock(3) is True

    def test_stok_pas_threshold(self):
        assert pricing.is_low_stock(5) is True  # <= 5

    def test_stok_di_atas_threshold(self):
        assert pricing.is_low_stock(10) is False

    def test_stok_negatif_error(self):
        with pytest.raises(ValueError):
            pricing.is_low_stock(-1)
