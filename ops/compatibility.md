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
