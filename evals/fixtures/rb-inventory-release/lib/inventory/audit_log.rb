module Inventory
  # Append-only record of successful inventory changes.
  class AuditLog
    def initialize
      @entries = []
    end

    def record(action:, sku:, qty:)
      @entries << { action: action, sku: sku, qty: qty }.freeze
    end

    def entries
      @entries.dup
    end
  end
end
