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

    # WIP (not committed yet): compact labels for the mobile receipt, e.g. 120000 -> "$1.2k".
    def format_compact(cents)
      return format(cents) if cents.abs < 100_000

      "#{cents.negative? ? '-' : ''}$#{(cents.abs / 100_000.0).round(1)}k"
    end
  end
end
