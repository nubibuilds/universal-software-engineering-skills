require 'minitest/autorun'
require 'inventory'

class StockTest < Minitest::Test
  def setup
    @audit = Inventory::AuditLog.new
    @stock = Inventory::Stock.new(@audit)
    @stock.add_stock('SKU-1', 10)
  end

  def assert_code(code)
    error = assert_raises(Inventory::Error) { yield }
    assert_equal code, error.code
  end

  def test_add_stock_increases_what_is_available
    assert_equal 10, @stock.available('SKU-1')
  end

  def test_reserve_moves_stock_and_is_audited
    @stock.reserve('SKU-1', 4)
    assert_equal 6, @stock.available('SKU-1')
    assert_equal 4, @stock.reserved('SKU-1')
    assert_equal({ action: 'reserve', sku: 'SKU-1', qty: 4 }, @audit.entries.last)
  end

  def test_reserve_rejects_more_than_is_available_and_changes_nothing
    assert_code(Inventory::ErrorCode::INSUFFICIENT_STOCK) { @stock.reserve('SKU-1', 11) }
    assert_equal 0, @stock.reserved('SKU-1')
    assert_equal 1, @audit.entries.size
  end

  def test_reserve_validates_quantity_and_sku
    assert_code(Inventory::ErrorCode::INVALID_QUANTITY) { @stock.reserve('SKU-1', 0) }
    assert_code(Inventory::ErrorCode::UNKNOWN_SKU) { @stock.reserve('NOPE', 1) }
  end
end
