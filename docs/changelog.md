# Changelog

## Unreleased

- **Assistant in NUScope Studio.** Ask a question and a local model, served by Ollama, runs the Studio's tools to
  answer it. It asks before it saves, signs, packages or changes a pixel size. Numbers that match no tool result are
  marked, and each step it requests is recorded with the model's name in the dataset's history. See
  [Assistant](guide/assistant.md).

## 0.7.0 — 2026-12-17

- **NUScope Studio as a desktop app** for macOS (Apple silicon and Intel) and Windows, with no Python to install.
  `nuscope app` opens the same window from a Python install. See [Desktop app](guide/desktop-app.md).
- New extra `nuscope[formats]`, part of `nuscope[all]`: the packages that Dectris Arina, MRCZ and EDS event-stream
  files need. These formats were listed but could not be read.

## 0.6.1 — 2026-12-16

- **Studio shows a Fourier transform with its spots.** The transform records that its values are on a log scale
  (`intensity.scale` in the metadata), so Studio no longer takes the log a second time, and the default contrast
  runs from the median to the maximum instead of cutting the spots off.
- **Radial profile reads the right period.** It stops at the largest circle inside the image (the corners are a
  few noisy pixels), averages a log-scaled spectrum as linear power, and reports each ring at its own frequency.

## 0.6.0 — 2026-11-27

- **Tags.** `nuscope tag` writes a signed record beside instrument files, which stay untouched; `nuscope verify` and
  `ns.load()` check it. An instrument DOI is recorded only for an exact serial-number match.
- `nuscope verify` reports `unsealed` for an instrument file with no tag.

## 0.5.1 — 2026-10-31

- `nuscope cite` includes the acknowledgment text of each instrument in the dataset's DataCite record.

## 0.5.0 — 2026-10-14

- **DataCite.** Instrument DOIs from the NUANCE registry (nuance-datacite) are recorded in metadata,
  provenance and the seal manifest; `nuscope cite` builds dataset-DOI metadata linked to the instrument
  (`IsCollectedBy`), the seal and the creators' ORCID iDs, and `--draft` registers a draft DOI.
- Acquisition dates are normalized to ISO 8601 for every vendor.
- Studio shows the instrument DOI and any dataset DOI.

## 0.4.1 — 2026-10-14

- Requires Python 3.11 or newer: Zarr 3, which NUScope uses, does not install on 3.10. NUScope 0.4.0
  declared 3.10 by mistake.

## 0.4.0 — 2026-10-13

- **Shared identity.** Signing uses the researcher identity of EMDataBridge (name, validated ORCID iD,
  Ed25519 key), shared with NUScope-TOMO and NUANCE-MCP. Keys made by 0.3 are imported; files signed by 0.3
  still verify. The person in provenance comes from the identity.
- **NUANCE-MCP plugin.** Every acquisition is saved as a sealed, signed `.h5`; new tools `nuscope_describe`,
  `nuscope_verify`, `nuscope_history`, `nuscope_analyze`, `nuscope_list`, `nuscope_identity`.
- `nuscope keys untrust`; one-line CLI errors instead of tracebacks.
- Documentation site.

## 0.3.0

- **Integrity.** SHA-256 hash-chained provenance; a seal in every saved file; Ed25519 signatures,
  countersigning and trust; verification on every read; `nuscope verify | sign | keys`.
- Save as `.h5`.
- **NUScope Studio**: library, calibrated viewer, spectrum and 4D pick, metadata cards, analysis tools,
  history with seal check, save, figure export, RO-Crate.
- Hitachi burned-in data bars removed; stage position in mm.

## 0.2.0

- The NUScope package: readers for Thermo Fisher/FEI, Zeiss, Hitachi and JEOL with one metadata schema,
  RosettaSciIO for 40+ formats, analysis in physical units, W3C PROV provenance, NeXus/Zarr/TIFF, RO-Crate,
  Globus.
