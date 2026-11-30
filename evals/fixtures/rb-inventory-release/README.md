# inventory (Ruby)

Stock and reservation tracking for the warehouse service. Orders reserve stock; shipping consumes it.

## Conventions

- Every operation validates its quantity with `require_quantity!` and its SKU with `require_known!`.
- Every failure raises `Inventory::Error` with a code from `Inventory::ErrorCode::ALL`
  (`lib/inventory/errors.rb`). Add a new code when no existing one describes the failure; never raise
  a bare `RuntimeError` or `ArgumentError`.
- Every successful state change records exactly one audit entry `{ action:, sku:, qty: }`, where
  `action` is the snake_case operation name (a String). Failed operations record nothing and change nothing.
- Each public method has Minitest tests in `test/stock_test.rb`.
- Standard library only: no gems, no Gemfile, no Bundler. Ruby 2.6 or later.

## Commands

    ruby -Ilib test/run.rb      # runs every test/*_test.rb
