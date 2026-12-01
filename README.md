# Technical Design Reference

A Zensical documentation site organized around the twelve arc42 sections, with
searchable navigation and Mermaid diagrams. The sample order tracking system is
fictional; replace it with your project's details.

## Run locally

Install Python 3 and run these commands from this folder in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\zensical.exe serve
```

Open the local address printed in the terminal (normally
<http://127.0.0.1:8000/>). Changes to Markdown and configuration files are
reloaded during development. Press Ctrl+C to stop the server. You do not need
to activate the virtual environment; the commands above use it directly.

## Edit and build

- Edit the Markdown files in `docs`.
- Edit `zensical.toml` to change the site name or navigation. Add new pages to
  `nav` so they appear in the sidebar. Sidebar groups can be expanded or
  collapsed; the sample guide and reference groups can be renamed or removed.
- Subsection headings stay on their section's page and appear in Zensical's
  on-page table of contents. Some arc42 sections leave subsections to the
  project; the numbered headings in those sections are starter suggestions.
- Fictional content is enclosed in `!!! example "Sample - fictional content"`
  callouts. Add real project content outside those callouts, then remove each
  sample callout when it is no longer needed. Keep any remaining example text,
  tables, and diagrams inside a clearly labeled sample callout.
- Use fenced `mermaid` blocks for diagrams. See the
  [diagram documentation](https://zensical.org/docs/authoring/diagrams/).
- Build the static site with:

  ```powershell
  .\.venv\Scripts\zensical.exe build
  ```

The generated site is written to `site`, which can be deployed to a static
hosting service. Use hosting with access controls if the content is private.

## Publish with GitHub Pages

The workflow in `.github/workflows/pages.yml` builds and publishes the site
when changes are pushed to `main`. In the GitHub repository, open **Settings >
Pages** and select **GitHub Actions** as the build and deployment source.
The workflow can also be started manually from the Actions tab. Its deployment
result provides the site URL.

GitHub Pages sites are normally public, even when the repository is private.
Private site visibility requires an eligible GitHub Enterprise Cloud
organization. Do not publish confidential material to a public site. The
workflow publishes the website only; it does not generate PDF or Word exports.

## Export to PDF and Word

The export is a separate command-line step, not a website button. On Windows,
install Python 3.11 or newer and Node.js, then run these setup commands once:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-export.txt
npm ci
.\.venv\Scripts\python.exe -m playwright install chromium
```

These commands assume you already created the virtual environment and installed
the site dependencies as described above. Then, from the project folder:

```powershell
# Export all pages in the configured navigation to both formats.
.\.venv\Scripts\python.exe scripts\export.py

# List top-level groups and export just one of them.
.\.venv\Scripts\python.exe scripts\export.py --list
.\.venv\Scripts\python.exe scripts\export.py --group "arc42 sections"

# Export a single format.
.\.venv\Scripts\python.exe scripts\export.py --group "Sample guides" --format pdf
.\.venv\Scripts\python.exe scripts\export.py --format docx
```

Files are written to `exports` and replaced when the same export is run again.
The exporter builds the site and follows the order in `zensical.toml`; pages not
in the navigation are not included. It embeds Mermaid diagrams as images and
preserves links between included pages. If a link points outside the selected
group, set `site_url` in the configuration to retain it as a website link;
otherwise it becomes plain text and the exporter reports a warning. Images must
be local site assets. The export browser blocks external network requests.
Check the generated documents before sharing them, especially after adding new
types of content or complex diagrams.

## Attribution

The section structure is adapted from [arc42](https://arc42.org/), created by
Gernot Starke and Peter Hruschka, and licensed under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). This starter
uses the twelve section names and adds original guidance and fictional examples
instead of reproducing the complete template.
