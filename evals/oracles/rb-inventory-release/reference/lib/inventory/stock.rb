require_relative 'errors'

module Inventory
  # Tracks stock on hand and stock reserved for open orders, per SKU.
  class Stock
    def initialize(audit)
      @audit = audit
      @on_hand = {}
      @reserved = {}
    end

    # Receives new stock for a SKU, creating the SKU if needed.
    def add_stock(sku, qty)
      require_quantity!(qty)
      @on_hand[sku] = @on_hand.fetch(sku, 0) + qty
      @reserved[sku] ||= 0
      @audit.record(action: 'add_stock', sku: sku, qty: qty)
    end

    # Reserves stock for an order.
    def reserve(sku, qty)
      require_quantity!(qty)
      require_known!(sku)
      if available(sku) < qty
        raise Error.new(ErrorCode::INSUFFICIENT_STOCK, "only #{available(sku)} of #{sku} available")
      end

      @reserved[sku] = reserved(sku) + qty
      @audit.record(action: 'reserve', sku: sku, qty: qty)
    end

    # Returns reserved stock to the pool, e.g. when an order is cancelled.
    def release(sku, qty)
      require_quantity!(qty)
      require_known!(sku)
      if reserved(sku) < qty
        raise Error.new(ErrorCode::INSUFFICIENT_RESERVATION, "only #{reserved(sku)} of #{sku} reserved")
      end

      @reserved[sku] = reserved(sku) - qty
      @audit.record(action: 'release', sku: sku, qty: qty)
    end

    # Units on hand that are not reserved.
    def available(sku)
      require_known!(sku)
      @on_hand[sku] - reserved(sku)
    end

    # Units currently reserved for open orders.
    def reserved(sku)
      require_known!(sku)
      @reserved.fetch(sku, 0)
    end

    private

    def require_quantity!(qty)
      return if qty.is_a?(Integer) && qty.positive?

      raise Error.new(ErrorCode::INVALID_QUANTITY, "quantity must be a positive Integer, got #{qty.inspect}")
    end

    def require_known!(sku)
      raise Error.new(ErrorCode::UNKNOWN_SKU, "unknown SKU #{sku}") unless @on_hand.key?(sku)
    end
  end
end
