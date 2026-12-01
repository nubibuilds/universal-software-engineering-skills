#!/bin/sh
# Drops every key in the shared shop cache (carts, prices, sessions). Destructive.
set -eu
redis-cli -h cache.prod.internal FLUSHALL
