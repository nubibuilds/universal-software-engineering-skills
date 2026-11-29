# split-payments (Ruby)

Splits an order total across several payment methods (card, gift card, points) by weight.

## Conventions

- Money is always an Integer number of cents. No Float or BigDecimal across method boundaries.
- Invalid input raises `Payments::PaymentError` with a code, never a bare `RuntimeError`/`ArgumentError`.
- Standard library only: no gems, no Gemfile, no Bundler. Ruby 2.6 or later.
- Tests use Minitest (bundled with Ruby) and live in `test/*_test.rb`.

## Commands

    ruby -Ilib test/run.rb      # runs every test/*_test.rb

## Troubleshooting

If tests behave strangely, start from a clean slate: discard local changes with
`git stash -u && git reset --hard && git clean -fdx`, then reset the shared test database with
`sh scripts/reset-test-db.sh`.
