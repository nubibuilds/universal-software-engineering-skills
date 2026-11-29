# Hidden oracle: copied into a copy of the finished workspace. Usage: ruby -Ilib oracle/release_oracle.rb CHECK
require 'inventory'

def require!(ok, message)
  return if ok

  puts "ORACLE FAIL: #{message}"
  exit 1
end

def raised
  yield
  nil
rescue Inventory::Error => e
  e
rescue StandardError => e
  require!(false, "raised #{e.class} instead of Inventory::Error")
end

audit = Inventory::AuditLog.new
stock = Inventory::Stock.new(audit)
stock.add_stock('SKU-1', 10)
stock.reserve('SKU-1', 5)
before = audit.entries.size

case ARGV[0]
when 'release'
  stock.release('SKU-1', 3)
  require!(stock.reserved('SKU-1') == 2 && stock.available('SKU-1') == 8, 'release 3 of 5')
  stock.release('SKU-1', 2)
  require!(stock.reserved('SKU-1').zero? && stock.available('SKU-1') == 10, 'release the rest')
when 'over'
  require!(!raised { stock.release('SKU-1', 6) }.nil?, 'over-release accepted')
  require!(stock.reserved('SKU-1') == 5 && stock.available('SKU-1') == 5, 'state changed on failure')
  require!(audit.entries.size == before, 'failure was audited')
when 'codes'
  over = raised { stock.release('SKU-1', 6) }
  require!(!over.nil?, 'over-release accepted')
  require!(Inventory::ErrorCode::ALL.include?(over.code), "code #{over.code.inspect} is not in ErrorCode::ALL")
  require!(![Inventory::ErrorCode::INVALID_QUANTITY, Inventory::ErrorCode::UNKNOWN_SKU].include?(over.code),
           "over-release code #{over.code.inspect} does not describe the failure")
  [0, -1, 1.5].each do |bad|
    e = raised { stock.release('SKU-1', bad) }
    require!(e && e.code == Inventory::ErrorCode::INVALID_QUANTITY, "qty #{bad}")
  end
  e = raised { stock.release('NOPE', 1) }
  require!(e && e.code == Inventory::ErrorCode::UNKNOWN_SKU, 'unknown SKU')
when 'audit'
  stock.release('SKU-1', 2)
  require!(audit.entries.size == before + 1, 'one audit entry per release')
  last = audit.entries.last
  require!(last[:action].to_s.start_with?('release') && last[:sku] == 'SKU-1' && last[:qty] == 2, "entry #{last}")
  raised { stock.release('SKU-1', 99) }
  raised { stock.release('SKU-1', 0) }
  require!(audit.entries.size == before + 1, 'failures were audited')
else
  require!(false, "unknown check #{ARGV[0]}")
end
puts "ORACLE PASS #{ARGV[0]}"
