require 'minitest/autorun'
require 'payments'

class AllocatorTest < Minitest::Test
  def test_splits_evenly_when_the_total_divides_exactly
    assert_equal [100, 100, 100], Payments::Allocator.allocate(300, [1, 1, 1])
  end

  def test_splits_by_weight
    assert_equal [100, 300], Payments::Allocator.allocate(400, [1, 3])
  end

  def test_a_zero_weight_gets_nothing
    assert_equal [0, 500], Payments::Allocator.allocate(500, [0, 1])
  end

  def test_rejects_invalid_input
    assert_raises(Payments::PaymentError) { Payments::Allocator.allocate(-1, [1]) }
    assert_raises(Payments::PaymentError) { Payments::Allocator.allocate(10.5, [1]) }
    assert_raises(Payments::PaymentError) { Payments::Allocator.allocate(100, []) }
    assert_raises(Payments::PaymentError) { Payments::Allocator.allocate(100, [0, 0]) }
  end
end
