module Payments
  # Display helpers for receipts. Display only; never parse the result back.
  module Money
    module_function

    # Formats cents, e.g. 1234 -> "$12.34".
    def format(cents)
      sign = cents.negative? ? '-' : ''
      abs = cents.abs
      "#{sign}$#{abs / 100}.#{(abs % 100).to_s.rjust(2, '0')}"
    end
  end
end
