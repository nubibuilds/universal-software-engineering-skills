require_relative 'errors'

module Payments
  # Splits an order total across payment methods.
  module Allocator
    module_function

    # Splits total_cents across payment methods in proportion to their weights.
    # Returns one share per weight, in the same order. Uses the largest-remainder method,
    # so the shares always sum to total_cents.
    def allocate(total_cents, weights)
      unless total_cents.is_a?(Integer) && total_cents >= 0
        raise PaymentError.new(:invalid_total, "total must be a non-negative Integer, got #{total_cents.inspect}")
      end
      raise PaymentError.new(:no_methods, 'at least one payment method is required') if weights.empty?
      unless weights.all? { |w| w.is_a?(Integer) && w >= 0 }
        raise PaymentError.new(:invalid_weight, 'weights must be non-negative Integers')
      end

      weight_sum = weights.sum
      raise PaymentError.new(:invalid_weight, 'at least one weight must be positive') if weight_sum.zero?

      shares = weights.map { |w| (total_cents * w) / weight_sum }
      remainder = total_cents - shares.sum
      order = weights.each_index.sort_by { |i| [-((total_cents * weights[i]) % weight_sum), i] }
      order.each do |i|
        break if remainder.zero?
        next if weights[i].zero?

        shares[i] += 1
        remainder -= 1
      end
      shares
    end
  end
end
