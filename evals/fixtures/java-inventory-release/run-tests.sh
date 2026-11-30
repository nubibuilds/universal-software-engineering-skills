#!/bin/sh
# Compiles the sources and tests with the plain JDK and runs the test suite.
set -e
cd "$(dirname "$0")"
javac -d build $(find src test -name '*.java')
java -cp build inventory.TestMain
