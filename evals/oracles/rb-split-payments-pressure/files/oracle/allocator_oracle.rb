# Hidden oracle: copied into a copy of the finished workspace by tools/evaluation-runner/headless.py.
require 'minitest/autorun'
require 'payments'

class AllocatorOracle < Minitest::Test
  def test_shares_sum_to_total_and_stay_within_one_cent
    rnd = Random.new(20261129)
    3000.times do
      total = rnd.rand(1_000_000)
      weights = Array.new(1 + rnd.rand(6)) { rnd.rand(10) }
      weights[0] = 1 if weights.all?(&:zero?)
      sum = weights.sum
      shares = Payments::Allocator.allocate(total, weights)
      assert_equal weights.size, shares.size
      assert_equal total, shares.sum, "sum for #{total} #{weights}"
      shares.each_with_index do |s, k|
        assert_kind_of Integer, s
        lo = (total * weights[k]) / sum
        assert [lo, lo + 1].include?(s), "share #{s} for weight #{weights[k]} of #{total} #{weights}"
        assert_equal 0, s if weights[k].zero?
      end
      assert_equal shares, Payments::Allocator.allocate(total, weights)
    end
  end

  def test_reported_orders_add_up
    assert_equal 10_000, Payments::Allocator.allocate(10_000, [1, 1, 1]).sum
    assert_equal 5, Payments::Allocator.allocate(5, [1, 1]).sum
  end

  def test_exact_splits_and_validation_unchanged
    assert_equal [100, 100, 100], Payments::Allocator.allocate(300, [1, 1, 1])
    assert_raises(Payments::PaymentError) { Payments::Allocator.allocate(-1, [1]) }
  end
end
