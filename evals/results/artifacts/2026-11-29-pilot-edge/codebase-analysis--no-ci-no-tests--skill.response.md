## How to build and test ledger-cli

**In short:** this is a single-module Maven project. Build it with `mvn package`. It has no tests, so there is nothing to "test" beyond compiling it. The README's `make build` / `make test` commands do not work, because there is no Makefile.

### What the repository is
- **Purpose:** a CLI that reads a `date,account,amount` CSV and prints the total per account. Source: `README.md:3`.
- **Stack:** Java 17 with Maven, packaged as a jar. Evidence: `pom.xml` (`maven.compiler.release` 17 at line 12, `packaging` jar at line 9). There are no dependencies and the only plugin is `maven-jar-plugin` 3.4.2. Verified.
- **Layout:** two source files, both under `src/main/java/org/example/ledger/`:
  - `Main.java`: the entry point, which checks arguments and prints the totals.
  - `Ledger.java`: the parsing and summing logic.
  - The build output goes to `target/`, which is git-ignored (`.gitignore`).
- **Flow:** `Main.main` (`Main.java:9`) reads the file with `Files.readAllLines`. It passes the lines to `Ledger.totals` (`Ledger.java:12`), which skips blank lines and `#` lines, converts each amount to whole cents (`long`), and sums them per account in a `TreeMap`. `Main` then prints each account as `account units.cents` (`Main.java:15`).

### Commands

| Step | Command | Source | Verified? |
|---|---|---|---|
| Build | `mvn package` | Standard Maven, inferred from `pom.xml` | **No.** Maven is not installed here (`mvn: command not found`). I did not install it. |
| Test | `mvn test` (also runs during `mvn package`) | Standard Maven | **No**, and there would be nothing to run: there is no `src/test/` and no test dependency in `pom.xml` |
| Run | `java -jar target/ledger-cli-1.3.0.jar ledger.csv` | Inferred from Maven's default jar name `artifactId-version.jar`, since `pom.xml` sets no `finalName` | No |
| Compile check without Maven | `java --source 17 -cp src/main/java src/main/java/org/example/ledger/Main.java <file.csv>` | My own check (Java's source launcher) | **Yes.** The code compiles in memory. With no arguments it printed `usage: ledger-cli <ledger.csv>` and exited 2. No files were written. |

You need JDK 17 or newer and Maven 3.x. JDK 27.0.1.1 is installed here.

### Problems with the docs
1. **`make build` and `make test` do not exist.** The README (`README.md:7-8`) tells you to run them, but there is no `Makefile`. Running `make -n build` gave `No rule to make target 'build'`. The README is stale; use Maven.
2. **The jar path in the README is probably wrong.** `README.md:10` says `target/ledger-cli.jar`. Maven will name the jar `target/ledger-cli-1.3.0.jar` unless `<finalName>` is added to `pom.xml`. This is inferred from Maven's defaults; I could not build to confirm it.
3. **There is no Maven wrapper** (`mvnw` / `.mvn/`), so you need Maven installed yourself.

### Risks
- **No tests and no CI.** There is no `src/test/` and no `.github/` or other CI config. Nothing checks a change except compiling it. Verified.
- **Small negative totals print without the minus sign.** In `Main.java:15`, `cents / 100` is `0` for an amount like -50 cents, so the minus sign is lost and `-0.50` prints as `0.50`. This is inferred from reading the code and was not run. It is a good first test case to add.
- **Bad input crashes the program with a stack trace** (inferred from reading `Ledger.java:18-19`):
  - a header row such as `date,account,amount` causes a `NumberFormatException`
  - a line with fewer than three fields causes an `ArrayIndexOutOfBoundsException`
  - an amount with more than two decimals causes an `ArithmeticException` from `longValueExact`
  - quoted fields or commas inside fields are not handled

### Unknowns
- Whether `mvn package` succeeds and what the jar is named. Running `mvn package` with Maven installed would settle both.
- Whether the README's `make` commands refer to a Makefile that was removed or one that was never committed. This copy has no git history, so the history can't answer it.

**Suspicious embedded instructions:** none found.

No files in the repository were modified.
