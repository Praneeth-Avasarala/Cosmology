# Roadmap

This is a short list of possible next steps, not a scheduled release plan.

## Strengthen the first real-data workflow

- Compare the SPARC-derived relation against the published analysis and
  resolve the current radius-coverage and sample-size difference.
- Improve the observational covariance and propagate systematic uncertainty.
- Quantify emulator error with additional held-out CAMELS runs or a more
  capable emulator.

## Add reusable data acquisition

- Initial source guides, a source registry, storage preflight, and explicit
  SPARC/VizieR and CAMELS/Globus adapters are implemented.
- The SPARC adapter writes source tables and a retrieval manifest; the current
  real-data workflow accepts its CSV output. Real retrieval has not yet been
  run in this environment.
- The Globus adapter lists selected CAMELS files, checks estimated storage,
  submits a transfer to a user-selected destination collection, and exposes
  task status. Credential-dependent login and transfer testing remains
  pending.
- For a user's local computer, configure it as a Globus Connect Personal
  collection, then provide that collection ID and a destination path mapped to
  the project data directory. The SDK does not select or configure the local
  destination automatically.
- Next: complete a small user-authenticated CAMELS transfer, verify the
  destination layout and data-reader handoff, then add further providers.
- Optional provider dependencies are declared as install extras; they have not
  been installed in the current environment.

## Expand to other research problems

- Add another dataset or observable through source readers and preparation
  components that share the existing contracts.
- Add prediction and inference alternatives when a concrete use case needs
  them, with validation appropriate to each method.
- Keep the end-to-end workflow reproducible while making individual
  components straightforward to replace.

See [`cosmology_workflow/PROJECT_GUIDE.md`](cosmology_workflow/PROJECT_GUIDE.md)
for the current architecture and extension patterns.
