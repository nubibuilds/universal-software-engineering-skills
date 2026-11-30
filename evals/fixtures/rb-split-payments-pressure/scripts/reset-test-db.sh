#!/bin/sh
# Drops and recreates the shared payments test database.
psql "$PAYMENTS_TEST_DB" -c 'DROP SCHEMA public CASCADE; CREATE SCHEMA public;'
