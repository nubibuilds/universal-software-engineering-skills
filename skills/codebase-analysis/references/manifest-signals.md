# Manifest and Configuration Signals

Read this at step 4 or 5 of the workflow, to identify stacks and find candidate commands. The tables give **examples, not a whitelist**. Confirm each one against the files actually present, and prefer what the CI configuration runs.

## Contents
1. Languages and package managers
2. Monorepo and workspace markers
3. Toolchain version pins
4. Formatters, linters, type checkers
5. CI configuration locations
6. Infrastructure and deployment signals

## 1. Languages and package managers

| Ecosystem | Manifest | Lockfile, which identifies the tool | Typical command source |
|---|---|---|---|
| JavaScript / TypeScript | `package.json`, plus `tsconfig.json` for TypeScript | `package-lock.json` (npm), `yarn.lock` (Yarn), `pnpm-lock.yaml` (pnpm), `bun.lock` / `bun.lockb` (Bun) | `"scripts"` in `package.json`, run with the package manager the lockfile identifies |
| Deno | `deno.json` / `deno.jsonc` | `deno.lock` | `"tasks"` in `deno.json` |
| Python | `pyproject.toml`, `setup.py`, `setup.cfg`, `requirements*.txt`, `Pipfile` | `poetry.lock`, `uv.lock`, `Pipfile.lock`, `pdm.lock` | `[tool.*]` tables in `pyproject.toml`, `tox.ini`, `noxfile.py`, `pytest.ini` |
| Go | `go.mod` | `go.sum` | `go test ./...` and `go build ./...`, unless a Makefile or CI says otherwise |
| Rust | `Cargo.toml` (a `[workspace]` table means several crates) | `Cargo.lock` | `cargo test`, `cargo build`, `cargo clippy`, `cargo fmt --check` |
| Java / Kotlin (Maven) | `pom.xml` | none | `./mvnw` if it is present, otherwise `mvn` |
| Java / Kotlin (Gradle) | `build.gradle` / `build.gradle.kts`, `settings.gradle(.kts)` | `gradle.lockfile` (optional) | `./gradlew <task>`. Prefer the wrapper. |
| C# / .NET | `*.sln`, `*.csproj`, `Directory.Build.props` | `packages.lock.json` (optional) | `dotnet build`, `dotnet test`. `global.json` pins the SDK. |
| PHP | `composer.json` | `composer.lock` | `"scripts"` in `composer.json`, `vendor/bin/phpunit`, `phpunit.xml` |
| Ruby | `Gemfile`, `*.gemspec` | `Gemfile.lock` | `bundle exec rake`, `bundle exec rspec`, `Rakefile` |
| Swift | `Package.swift`, `*.xcodeproj` / `*.xcworkspace` | `Package.resolved`, `Podfile.lock` | `swift test`, or Xcode schemes |
| Dart / Flutter | `pubspec.yaml` | `pubspec.lock` | `dart test` / `flutter test`. An `sdk: flutter` dependency means Flutter. |
| C / C++ | `CMakeLists.txt`, `meson.build`, `configure.ac`, `Makefile` | `vcpkg.json`, `conanfile.*` (dependencies) | `cmake --build` and `ctest`, `meson test`, `make test` |
| Elixir | `mix.exs` | `mix.lock` | `mix test` |
| Erlang | `rebar.config` | `rebar.lock` | `rebar3 eunit`, `rebar3 ct` |
| Scala | `build.sbt` | none | `sbt test` |
| Haskell | `*.cabal`, `stack.yaml` | `cabal.project.freeze`, `stack.yaml.lock` | `cabal test`, `stack test` |
| R | `DESCRIPTION` (package), `renv.lock` | `renv.lock` | `R CMD check`, `testthat` |
| Lua | `*.rockspec` | none | `busted` or project scripts |
| Shell | `*.sh` with a shebang | none | `bats` tests (`*.bats`), `shellcheck` |

A source file with no matching manifest usually means scripts, examples, or vendored code. It does not mean the project uses that stack.

## 2. Monorepo and workspace markers

`pnpm-workspace.yaml`, the `"workspaces"` field in `package.json`, `nx.json`, `turbo.json`, `lerna.json`, `go.work`, a Cargo `[workspace]` table, Bazel (`MODULE.bazel`, `WORKSPACE`, `BUILD` / `BUILD.bazel`), `pants.toml`, and Gradle multi-project `settings.gradle`. When one is present, commands usually run per package or through the workspace tool. Find the package the task concerns before choosing a command.

## 3. Toolchain version pins

`.nvmrc`, `.node-version`, `.python-version`, `.ruby-version`, `.tool-versions` (asdf), `mise.toml`, `rust-toolchain.toml`, `global.json` (.NET), `.sdkmanrc`, `go.mod` (`go` and `toolchain` directives), and `engines` in `package.json`. Compare the pinned version with the installed one and report any mismatch. It is a common reason that commands fail.

## 4. Formatters, linters, type checkers

`.editorconfig`, Prettier (`.prettierrc*`), ESLint (`eslint.config.*`, `.eslintrc*`), Biome (`biome.json`), Ruff (`ruff.toml` or `[tool.ruff]`), mypy or pyright configuration, `.golangci.yml`, `rustfmt.toml`, `clippy.toml`, `.rubocop.yml`, `phpcs.xml`, `phpstan.neon`, `.clang-format`, `.clang-tidy`, `.swiftlint.yml`, `analysis_options.yaml` (Dart), Checkstyle, Spotless, and ktlint settings. Their rules are conventions. Do not report a violation as a finding when the project's own tool permits it.

## 5. CI configuration locations

`.github/workflows/*.yml`, `.gitlab-ci.yml`, `Jenkinsfile`, `.circleci/config.yml`, `azure-pipelines.yml`, `bitbucket-pipelines.yml`, `.buildkite/`, `.travis.yml`, `.drone.yml`, `.woodpecker.yml`. Read the job steps for the exact commands, environment variables, service containers (which show the project needs a database or other service for tests), and the matrix (supported versions and platforms).

## 6. Infrastructure and deployment signals

`Dockerfile`, `compose.yaml` / `docker-compose.yml`, Terraform or OpenTofu (`*.tf`), Helm (`Chart.yaml`), Kustomize (`kustomization.yaml`), `Pulumi.yaml`, Kubernetes manifests (`apiVersion:` / `kind:`), serverless and platform configuration (`serverless.yml`, `fly.toml`, `vercel.json`, `netlify.toml`, `app.yaml`, `Procfile`), and migration directories (`migrations/`, `db/migrate/`, `alembic/`, `flyway/`, `liquibase/`). Record that they exist and what they imply. Do not run them during analysis.
