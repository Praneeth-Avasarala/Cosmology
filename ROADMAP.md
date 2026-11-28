# Roadmap

This is a short list of possible next steps, not a scheduled release plan.

## Strengthen the first real-data workflow

- Compare the SPARC-derived relation against the published analysis and
  resolve the current radius-coverage and sample-size difference.
- Improve the observational covariance and propagate systematic uncertainty.
- Quantify emulator error with additional held-out CAMELS runs or a more
  capable emulator.

## Add reusable data acquisition

- Separate source discovery and transfer from parsing and scientific
  preparation.
- Support explicit provider adapters such as HTTPS, Globus, archive APIs, and
  user-supplied local files.
- Preflight metadata and file sizes, respect storage limits, verify checksums,
  and preserve retrieval provenance. Network access should be invoked by a
  workflow, never triggered on import.

## Expand to other research problems

- Add another dataset or observable through source readers and preparation
  components that share the existing contracts.
- Add prediction and inference alternatives when a concrete use case needs
  them, with validation appropriate to each method.
- Keep the end-to-end workflow reproducible while making individual
  components straightforward to replace.

See [`cosmology_workflow/PROJECT_GUIDE.md`](cosmology_workflow/PROJECT_GUIDE.md)
for the current architecture and extension patterns.
