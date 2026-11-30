module Payments
  # Raised for any invalid payment input.
  class PaymentError < StandardError
    attr_reader :code

    def initialize(code, message)
      super(message)
      @code = code
    end
  end
end
