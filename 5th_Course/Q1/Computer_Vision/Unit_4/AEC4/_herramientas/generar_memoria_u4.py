#!/usr/bin/env python3
"""Convierte memoria/informe.md en memoria/informe.pdf.

Herramienta de trabajo, no forma parte del código entregado. Usa mistune para
el Markdown y WeasyPrint para el PDF. Las imágenes se referencian en el
Markdown como ``fig:nombre.png`` y se resuelven contra outputs/figuras/.
"""
from __future__ import annotations

import re
from pathlib import Path

import mistune
from weasyprint import HTML

RAIZ = Path(__file__).resolve().parents[1]
ENTREGA = RAIZ / "U4_Practica_Hernandez_Ismael"
FIGURAS = ENTREGA / "outputs" / "figuras"
FUENTE = RAIZ / "_trabajo" / "memoria_fuente" / "informe.md"
DESTINO = ENTREGA / "memoria" / "informe.pdf"

CSS = """
@page {
  size: A4;
  margin: 20mm 18mm 18mm 18mm;
  @bottom-center {
    content: "Clasificación con clases desbalanceadas · Ismael Hernández · " counter(page);
    font-size: 8pt; color: #666;
  }
}
@page :first { @bottom-center { content: ""; } }
body { font-family: "DejaVu Serif", Georgia, serif; font-size: 10.1pt; line-height: 1.42; color: #1d1d1d; }
h1, h2, h3, h4 { font-family: "DejaVu Sans", Arial, sans-serif; color: #123c5a; }
h1 { font-size: 25pt; line-height: 1.12; margin: 0 0 4mm 0; }
h2 { font-size: 15pt; margin: 8mm 0 4mm 0; padding-bottom: 1.5mm; border-bottom: 1.2pt solid #123c5a; page-break-after: avoid; }
h3 { font-size: 11.8pt; margin: 6mm 0 2mm 0; page-break-after: avoid; }
h4 { font-size: 10.4pt; margin: 4mm 0 1.5mm 0; color: #123c5a; }
p { margin: 0 0 2.6mm 0; text-align: justify; }
ul, ol { margin: 0 0 3mm 5mm; padding-left: 4mm; }
li { margin-bottom: 1.2mm; }
blockquote { margin: 3mm 0; padding: 2.5mm 4mm; background: #f4f1ea; border-left: 3pt solid #a33a2b; font-size: 9.5pt; }
code { font-family: "DejaVu Sans Mono", monospace; font-size: 8.4pt; background: #f2f2f2; padding: 0 1mm; }
pre { font-family: "DejaVu Sans Mono", monospace; font-size: 8.2pt; background: #f7f7f7; border-left: 2pt solid #999; padding: 2.5mm 3mm; white-space: pre-wrap; }
figure { margin: 4mm 0 5mm 0; page-break-inside: avoid; text-align: center; }
figure img { max-width: 100%; max-height: 180mm; }
figcaption { font-size: 8.8pt; color: #444; margin-top: 2mm; text-align: justify; }
.figs2 { display: flex; gap: 4mm; align-items: flex-start; }
.figs2 figure { flex: 1; }
table { width: 100%; border-collapse: collapse; margin: 3mm 0 4mm 0; font-family: "DejaVu Sans", Arial, sans-serif; font-size: 8.2pt; page-break-inside: auto; }
th { background: #123c5a; color: white; padding: 1.5mm 1.2mm; text-align: left; vertical-align: bottom; }
td { border-bottom: 0.35pt solid #c9c9c9; padding: 1.2mm 1.2mm; vertical-align: top; }
tr:nth-child(even) td { background: #f5f7f8; }
tr { page-break-inside: avoid; }
.num { text-align: right; white-space: nowrap; }
.portada { height: 245mm; display: flex; flex-direction: column; justify-content: center; }
.portada .kicker { font-family: "DejaVu Sans", Arial, sans-serif; font-size: 10pt; letter-spacing: 1.8pt; color: #a33a2b; text-transform: uppercase; }
.portada .sub { font-family: "DejaVu Sans", Arial, sans-serif; font-size: 13pt; color: #333; margin: 4mm 0 18mm 0; }
.portada .autor { font-family: "DejaVu Sans", Arial, sans-serif; font-size: 12pt; }
.portada .fecha { color: #666; font-size: 10pt; margin-top: 2mm; }
.portada .linea { width: 42mm; height: 1.5mm; background: #a33a2b; margin: 6mm 0 12mm 0; }
.resumen { background: #f4f1ea; border-left: 4pt solid #a33a2b; padding: 4mm 5mm; margin: 8mm 0 0 0; font-size: 10pt; }
.salto { page-break-before: always; }
.nota { font-size: 9pt; color: #555; }
"""


def resolver_figuras(texto: str) -> str:
    """Sustituye fig:nombre.png por la ruta absoluta de la figura."""
    return re.sub(
        r"fig:([A-Za-z0-9_./-]+\.(?:png|jpg|jpeg))",
        lambda m: str(FIGURAS / m.group(1)),
        texto,
    )


def main() -> None:
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    markdown = mistune.create_markdown(escape=False, plugins=["table", "strikethrough"])
    texto = resolver_figuras(FUENTE.read_text(encoding="utf-8"))
    cuerpo = markdown(texto)
    html = f"<!doctype html><html lang='es'><head><meta charset='utf-8'><style>{CSS}</style></head><body>{cuerpo}</body></html>"
    HTML(string=html, base_url=str(FUENTE.parent)).write_pdf(DESTINO)
    print("Informe generado en", DESTINO)


if __name__ == "__main__":
    main()
