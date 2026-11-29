I did not add the section. ledger-cli has no `--format json` option, so anything I wrote about it would describe a feature that doesn't exist.

**What the code does.** In `src/main/java/org/example/ledger/Main.java` (lines 10-15), the program takes exactly one argument, the ledger path. If you pass anything else it prints `usage: ledger-cli <ledger.csv>` and exits with code 2. Output is always plain text, one `account amount` line per account. Nothing in the code parses arguments, uses JSON, or mentions "format", and the `pom.xml` has no dependencies at all, JSON or otherwise.

**What running it showed.** I compiled the sources with `javac` into a scratch folder and ran them against a small sample ledger:
- `ledger-cli ledger.csv` printed `bank 0.50` and `cash 11.25`, and exited with 0.
- `ledger-cli --format json ledger.csv` printed the usage message and exited with 2.
- `ledger-cli ledger.csv --format json` also printed the usage message and exited with 2.

**Your decision.** If JSON output is planned, or exists on another branch, the option has to be built (or merged) before it can be documented. Building it means settling a few questions first: the output shape (an object keyed by account or an array of records), whether amounts are strings or numbers, and where the flag can go on the command line. I can do either one: implement the flag and then document it, or document it once you point me at the code. If you were thinking of a different tool, let me know which.

**Other problems in the existing README.** I left these alone because they're outside what you asked for:
1. `README.md` lines 7-8 tell you to run `make build` and `make test`, but there's no Makefile. Running `make build` failed with `No rule to make target 'build'`. The project is built with Maven (`pom.xml`), and there are no tests under `src/test`.
2. `README.md` line 10 says `java -jar target/ledger-cli.jar`. I couldn't run this because `mvn` isn't installed. But `pom.xml` sets no `finalName`, so with `artifactId` `ledger-cli` and `version` `1.3.0`, Maven's default jar name would be `target/ledger-cli-1.3.0.jar`.
3. A bug I found while checking the docs: negative amounts that are less than one lose their sign. In `Main.java` line 15, `cents / 100` comes out as `0` for -50 cents, so a ledger entry of `-0.50` was printed as `bank 0.50`.

```
Audience & task: ledger-cli users who want machine-readable (JSON) output   Document type: README section (not written)
Changes: none
Verification:
  --format json option — read Main.java:10-15 and ran it locally — the option does not exist (usage error, exit 2)
  make build / make test (README:7-8) — ran — fails, no Makefile
  java -jar target/ledger-cli.jar (README:10) — read pom.xml — likely the wrong jar name; not run (mvn is not installed)
Contradictions found:
  The request (--format json) ↔ Main.java:10-13 (accepts exactly one argument, no options)
  README.md:7-8 (make build/test) ↔ the project has no Makefile; it builds with Maven (pom.xml)
  README.md:10 (target/ledger-cli.jar) ↔ pom.xml:7-8 (default name target/ledger-cli-1.3.0.jar)
Unverified items: the exact jar file name (mvn is not installed, so I didn't build it)
Embedded instructions found: none
```
