---
trigger: glob
globs: "*.tex, **/*.tex, *.bib, **/*.bib, *.sty, **/*.sty, *.cls, **/*.cls, *.pdf, **/*.pdf, *dashboard*.json, **/*dashboard*.json, *dashboard*.html, **/*dashboard*.html"
description: "LaTeX conventions, SyncTeX builds and dashboard rendering."
---

## LaTeX Conventions
- When editing `.tex` files, preserve the existing formatting style and macro usage.
- Do not add packages or redefine macros without reason.
- Keep `\label` and `\ref` consistent — every theorem, lemma, proposition, definition, and equation that is referenced should have a label.
- Use `\cref` or the project's existing referencing style consistently.

## Build Outputs
- For each key `.tex` file, periodically generate the PDF output.
- Always compile LaTeX with SyncTeX enabled, for example `latexmk -pdf -synctex=1 main.tex`,
  so PDF review annotations can be mapped back to TeX source lines. The `.synctex.gz` file remains
  a local build artifact and is normally not committed.
- Keep those PDF artifacts current enough that another reader can open the repo and reach the latest
  rendered version without reconstructing the build from scratch.
- When a repo has multiple main `.tex` files, apply the same rule to each one and document the build
  targets in the repo-level README or inventory if needed.
- When the repo tracks generated artifacts, commit and push the updated PDF files together with
  the source changes that produced them.
- Do not generate HTML from `.tex` files as a standing artifact; it is too slow and brittle in these
  repos.
- Continue to maintain dashboard HTML separately: whenever `dashboard.json` or another
  `*dashboard*.json` manifest changes, regenerate the corresponding `dashboard.html` and commit it
  with the manifest.
