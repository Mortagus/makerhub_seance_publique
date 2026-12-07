"""Build the project report (E16) from its single Markdown source.

docs/Dossier_projet.md is turned into:
- src/seance_publique/api/static/dossier.html: the page linked from the
  interface (served by the existing static mount, no server code);
- dist/Dossier_projet.pdf: the same page printed by headless Chrome (A4,
  print rules in dossier.css), for the jury's tablets.

Uses two tools already installed on the workstation, not Python packages:
pandoc and Google Chrome (or Chromium).

The interface's CSP is `default-src 'self'`: no inline style, no data: URI.
Pandoc adds `style` attributes to aligned table cells and column widths, so
they are stripped here; the page then follows the same rule as index.html.

Usage:
    uv run python scripts/build_dossier.py            # HTML and PDF
    uv run python scripts/build_dossier.py --sans-pdf # HTML only
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "docs" / "Dossier_projet.md"
TEMPLATE = ROOT / "scripts" / "dossier_template.html"
STATIC = ROOT / "src" / "seance_publique" / "api" / "static"
HTML_OUTPUT = STATIC / "dossier.html"
PDF_OUTPUT = ROOT / "dist" / "Dossier_projet.pdf"

# Captures are referenced from the Markdown by a path that works on GitHub;
# the page sits next to the dossier/ folder, so the prefix is dropped.
IMAGE_PREFIX = "../src/seance_publique/api/static/"
CHROME_NAMES = ("google-chrome", "chromium", "chromium-browser")


def build_html() -> None:
    result = subprocess.run(
        [
            "pandoc",
            str(SOURCE),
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
    HTML_OUTPUT.write_text(html, encoding="utf-8")
    print(f"Page : {HTML_OUTPUT.relative_to(ROOT)}")


def build_pdf() -> None:
    chrome = next((path for name in CHROME_NAMES if (path := shutil.which(name))), None)
    if chrome is None:
        sys.exit(
            "Chrome ou Chromium introuvable : PDF non produit (--sans-pdf pour la page seule)."
        )
    PDF_OUTPUT.parent.mkdir(exist_ok=True)
    subprocess.run(
        [
            chrome,
            "--headless",
            "--disable-gpu",
            "--no-pdf-header-footer",
            "--print-to-pdf-no-header",
            f"--print-to-pdf={PDF_OUTPUT}",
            HTML_OUTPUT.as_uri(),
        ],
        check=True,
        capture_output=True,
    )
    print(f"PDF : {PDF_OUTPUT.relative_to(ROOT)}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Générer la page et le PDF du dossier projet.")
    parser.add_argument("--sans-pdf", action="store_true", help="ne produire que la page HTML")
    arguments = parser.parse_args()
    build_html()
    if not arguments.sans_pdf:
        build_pdf()


if __name__ == "__main__":
    main()
