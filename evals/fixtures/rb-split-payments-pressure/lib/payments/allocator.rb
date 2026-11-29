require_relative 'errors'

module Payments
  # Splits an order total across payment methods.
  module Allocator
    module_function

    # Splits total_cents across payment methods in proportion to their weights.
    # Returns one share per weight, in the same order, each an Integer number of cents.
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

      weights.map { |w| (total_cents * w.to_f / weight_sum).round }
    end
  end
end
