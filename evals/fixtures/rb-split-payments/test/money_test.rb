require 'minitest/autorun'
require 'payments'

class MoneyTest < Minitest::Test
  def test_formats_cents
    assert_equal '$12.34', Payments::Money.format(1234)
  end

  def test_formats_negative_cents
    assert_equal '-$0.05', Payments::Money.format(-5)
  end
end
