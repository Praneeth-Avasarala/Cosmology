# Examples

Run commands from the repository root.

- `python -m examples.synthetic_two_stage` runs a small generated-data
  demonstration through the reusable grid-analysis workflow. It does not need
  CAMELS or SPARC files and is not scientific validation. It writes posterior
  artifacts and run records under the configured synthetic-run directory.
  Pass `--config configs/your_paths.toml` to use a separate path file.
- `python -m examples.run_real_camels_sparc` runs holdout recovery and the
  SPARC fit after installing the `real-data` extra and preparing the raw files
  described in the root README. It accepts the same `--config` option.
