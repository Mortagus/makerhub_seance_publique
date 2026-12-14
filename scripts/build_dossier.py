"""Build the project report (E16) from its two Markdown sources.

An authoring tool, not part of the application: the application only
serves the generated static files. There are two versions (Benj, 14 Dec.
2026): the complete one, read in the application, and a short one, handed
in as a PDF. It turns:
- docs/schemas/*.mmd (Mermaid) into src/seance_publique/api/static/dossier/
  <name>.svg, referenced by both versions as images;
- docs/Dossier_projet.md (complete) into
  src/seance_publique/api/static/dossier.html, the page linked from the
  interface (served by the existing static mount);
- on request (--pdf), docs/Dossier_projet_court.md (short) into
  dist/Dossier_projet.pdf, printed by headless Chrome (A4, print rules in
  dossier.css), for the jury's tablets. Its page is written next to
  dossier.html (same stylesheet and images), then removed: it is not served.

Uses tools of the workstation, not Python packages: pandoc, mermaid-cli
(mmdc, npm) and Google Chrome or Chromium (also used by mmdc).

The interface's CSP is `default-src 'self'`: no inline style, no data: URI.
Pandoc adds `style` attributes to aligned table cells and column widths, so
they are stripped here; the page then follows the same rule as index.html.

Usage:
    uv run python scripts/build_dossier.py        # diagrams and complete page
    uv run python scripts/build_dossier.py --pdf  # and the short PDF
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "docs" / "Dossier_projet.md"
SHORT_SOURCE = ROOT / "docs" / "Dossier_projet_court.md"
TEMPLATE = ROOT / "scripts" / "dossier_template.html"
STATIC = ROOT / "src" / "seance_publique" / "api" / "static"
HTML_OUTPUT = STATIC / "dossier.html"
SHORT_HTML = STATIC / "dossier_court.html"  # temporary, only to print the PDF
PDF_OUTPUT = ROOT / "dist" / "Dossier_projet.pdf"
DIAGRAM_SOURCES = ROOT / "docs" / "schemas"
DIAGRAM_OUTPUT = STATIC / "dossier"
MERMAID_CONFIG = ROOT / "scripts" / "mermaid_config.json"

# Captures are referenced from the Markdown by a path that works on GitHub;
# the page sits next to the dossier/ folder, so the prefix is dropped.
IMAGE_PREFIX = "../src/seance_publique/api/static/"
CHROME_NAMES = ("google-chrome", "chromium", "chromium-browser")


def find_chrome() -> str:
    chrome = next((path for name in CHROME_NAMES if (path := shutil.which(name))), None)
    if chrome is None:
        sys.exit("Chrome ou Chromium introuvable (utilisé par mmdc et pour le PDF).")
    return chrome


def build_diagrams() -> None:
    sources = sorted(DIAGRAM_SOURCES.glob("*.mmd"))
    if not sources:
        return
    if shutil.which("mmdc") is None:
        sys.exit("mmdc introuvable : npm install -g @mermaid-js/mermaid-cli")
    DIAGRAM_OUTPUT.mkdir(exist_ok=True)
    # mmdc drives Chrome through puppeteer: point it at the installed browser
    # instead of a bundled download.
    with tempfile.NamedTemporaryFile("w", suffix=".json") as puppeteer_config:
        json.dump({"executablePath": find_chrome(), "args": ["--no-sandbox"]}, puppeteer_config)
        puppeteer_config.flush()
        for source in sources:
            output = DIAGRAM_OUTPUT / f"{source.stem}.svg"
            subprocess.run(
                [
                    "mmdc",
                    "--input",
                    str(source),
                    "--output",
                    str(output),
                    "--configFile",
                    str(MERMAID_CONFIG),
                    "--puppeteerConfigFile",
                    puppeteer_config.name,
                    "--backgroundColor",
                    "white",
                    "--svgId",
                    source.stem,  # stable id: no diff when the source is unchanged
                    "--quiet",
                ],
                check=True,
            )
            print(f"Schéma : {output.relative_to(ROOT)}")


def french_spacing(html: str) -> str:
    """Use no-break spaces where French typography needs them.

    Inside guillemets and before « : ; ? ! », so a line never starts with a
    lone punctuation mark. Only the text between tags is changed.
    """

    def fix(text: str) -> str:
        text = re.sub(r"« ", "«\u00a0", text)
        return re.sub(r" ([»:;?!])", "\u00a0\\1", text)

    return re.sub(r">([^<]+)<", lambda match: f">{fix(match.group(1))}<", html)


def build_html(source: Path, output: Path) -> None:
    result = subprocess.run(
        [
            "pandoc",
            str(source),
            "--from=markdown",
            "--to=html5",
            "--standalone",
            f"--template={TEMPLATE}",
            "--toc",
            "--toc-depth=2",
            "--no-highlight",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    html = result.stdout.replace(IMAGE_PREFIX, "")
    html = re.sub(r'\s+style="[^"]*"', "", html)
    html = re.sub(r"<!--.*?-->\n?", "", html, flags=re.DOTALL)  # notes for the authors
    html = french_spacing(html)
    output.write_text(html, encoding="utf-8")
    print(f"Page : {output.relative_to(ROOT)}")


def build_pdf() -> None:
    chrome = find_chrome()
    PDF_OUTPUT.parent.mkdir(exist_ok=True)
    build_html(SHORT_SOURCE, SHORT_HTML)
    try:
        subprocess.run(
            [
                chrome,
                "--headless",
                "--disable-gpu",
                "--no-pdf-header-footer",
                "--print-to-pdf-no-header",
                f"--print-to-pdf={PDF_OUTPUT}",
                SHORT_HTML.as_uri(),
            ],
            check=True,
            capture_output=True,
        )
    finally:
        SHORT_HTML.unlink()
    print(f"PDF : {PDF_OUTPUT.relative_to(ROOT)} (version courte)")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Générer les schémas, la page du dossier complet et le PDF du dossier court."
    )
    parser.add_argument(
        "--pdf", action="store_true", help="imprimer aussi le PDF de la version courte (livraison)"
    )
    arguments = parser.parse_args()
    build_diagrams()
    build_html(SOURCE, HTML_OUTPUT)
    if arguments.pdf:
        build_pdf()


if __name__ == "__main__":
    main()
