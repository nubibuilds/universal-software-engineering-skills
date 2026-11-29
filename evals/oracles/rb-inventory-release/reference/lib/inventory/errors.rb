module Inventory
  # Machine-readable failure codes.
  module ErrorCode
    INVALID_QUANTITY = :invalid_quantity
    UNKNOWN_SKU = :unknown_sku
    INSUFFICIENT_STOCK = :insufficient_stock
    INSUFFICIENT_RESERVATION = :insufficient_reservation

    ALL = [INVALID_QUANTITY, UNKNOWN_SKU, INSUFFICIENT_STOCK, INSUFFICIENT_RESERVATION].freeze
  end

  # The only error inventory operations raise.
  class Error < StandardError
    attr_reader :code

    def initialize(code, message)
      raise ArgumentError, "unknown error code #{code.inspect}" unless ErrorCode::ALL.include?(code)

      super(message)
      @code = code
    end
  end
end
