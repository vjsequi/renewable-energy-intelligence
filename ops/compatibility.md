# Offline build record

**21 December 2026 · [Implementation 7d97d1a](https://github.com/vjsequi/renewable-energy-intelligence/commit/7d97d1a367675ee28d062b5afd0bf7977bda74b9) · Stage 5 developer checks.** Local Python 3.12.14, uv 0.13.9, dbt Core 1.11.17, dbt-bigquery 1.11.3, dbt-duckdb 1.12.0, DuckDB 1.5.6, dbt-metricflow 0.16.0 and MetricFlow 0.214.0. Use the repository root and the locked analytics group. The adapter profile defaults to a private fixture database.

## Reproduce the checks

After installing the locked environment as described in the [README](../README.md), use a fresh working directory for each fixture. The example uses a Bash subshell to keep the environment local to this run.

```bash
(
  set -eu
  export PATH="$PWD/.venv/bin:$PATH"
  export DBT_SEND_ANONYMOUS_USAGE_STATS=false
  export DBT_PROFILES_DIR="$PWD/analytics"
  export REI_DB="$(mktemp -d)/hour.duckdb"
  python -m analytics.fixture "$REI_DB"
  cd analytics
  dbt build --target offline --no-partial-parse
  mf query --metrics energy_mwh --group-by slot__site --where "{{ Dimension('slot__site') }} = 'S01'" --explain
  mf query --metrics energy_mwh --group-by slot__site --where "{{ Dimension('slot__site') }} = 'S01'"
  dbt parse --target bq_parse --no-partial-parse
)
```

| Check | Evidence | Limit |
| --- | --- | --- |
| Local dbt compile and build | Successful DuckDB execution of generation, weather, solar and history models. The constant 6 MW fixture produces 72 slots, 36 MW at one end and 36 MWh over one hour. | Synthetic, single process, no load claims |
| MetricFlow | Generated SQL selects the authorized site with `WHERE slot__site = 'S01'` before grouping. Execution returned only S01 and 6 MWh. | Static reviewed filter. The local demo uses bound SQL on the same dbt views. Wiring dynamic MetricFlow queries and enforcing grain in that service remain open. |
| BigQuery | Project parsing passed. An attempt to compile with introspection and cache population disabled stopped at adapter authentication. | Credentialed compilation and execution are blocked. No cloud trial or source collection was performed. |
| Dependency inputs | `uv lock --check --offline`, `uv sync --frozen --offline --group analytics` and `uv pip check` passed after initial sync. `python -m ops.verify_release` enumerated 119 externally sourced entries across locked variants. | The [lock](../uv.lock) contains direct and transitive versions, PyPI origins and artifact hashes. No base image or build action was introduced. |

The initial lock has SHA-256 `10e4ef45e44e493b0be3a591e2be59a1211141d0c1a77485a182ddd2e4858d1b`. The lock inventory check validates the origin and hash format. uv checks downloaded artifacts against the lock. A signed build, advisory review, dedicated security scans, infrastructure inspection and independent artifact verification remain outstanding. See the [security evidence](../specs/001-portfolio-operations/security/stage-5.md).

## Infrastructure tools

**21 December 2026 · [Implementation 0466d3f](https://github.com/vjsequi/renewable-energy-intelligence/commit/0466d3f0025b710ae7d7af3cde376f786c9acda4)** · [Instructions](../terraform/README.md) · Linux AMD64

| Input | Archive or lock SHA-256 | Verification |
| --- | --- | --- |
| [Terraform 1.17.3](https://releases.hashicorp.com/terraform/1.17.3/) | `c020da3e2b9e6ab1484119034bfe4233aa2b1669fc10e2455edded020ccd0510` | Matched HashiCorp's signed checksums |
| [hashicorp/google 8.12.0](../terraform/.terraform.lock.hcl) | `eed49f8986ec77bed909ea4f64304bb38e66168f62d259d316699d2dfc852390` | Lock file hash. Terraform verified the provider during installation and reused the locked version with backend initialization disabled. |
| [TFLint 0.66.0](https://github.com/terraform-linters/tflint/releases/tag/v0.66.0) | `22be11cadc25cd02401e94c0ccc91aa63467debb8485c2a755d98f4c0a9d1e2e` | Matched release checksum |
| [Google ruleset 0.41.0](https://github.com/terraform-linters/tflint-ruleset-google/releases/tag/v0.41.0) | `efb3910bbc9f0b90bebd76d475ca6cd2cf04a032f6cddc8fa7a334e5011da6d6` | Matched release checksum |

Formatting, validation, lint and eight native Terraform test runs passed. The mock provider cannot verify deployed IAM, service compatibility, cost or runtime behavior. The lint checks and targeted plan inspection leave the independent T045 scans and signed artifact evidence open.

## Coverage and scoped energy

Using the same isolated DuckDB hour and environment as above, run these checks from the analytics directory. The BigQuery target parses the project offline. It has no warehouse execution evidence.

```bash
dbt build --target offline --no-partial-parse --quiet
mf query --metrics energy_mwh,coverage_fraction --group-by slot__site --where "{{ Dimension('slot__site') }} = 'S01'" --explain
mf query --metrics energy_mwh,coverage_fraction --group-by slot__site --where "{{ Dimension('slot__site') }} = 'S01'"
dbt parse --target bq_parse --no-partial-parse --quiet
```

The [generation metrics](../analytics/semantic/generation.yml) returned **6 MWh** and a **coverage fraction of 1** for S01. Both SQL branches filtered to S01 before grouping. The [bounded service](../services/read/pilot.py) enforces site, date and grain restrictions before reading a snapshot. The SQL example uses a fixed synthetic site for verification. The MetricFlow CLI is a developer tool and does not apply the service grants.

[Developer evidence](../specs/001-portfolio-operations/security/stage-5.md#multi-site-solar-development) includes missing readings, retries, corrections and security limits.
