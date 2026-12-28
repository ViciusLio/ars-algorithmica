"""Genera la mazurka: mazurka_si_minore.musicxml, .mid (e l'anteprima HTML).

Uso:  python componi.py
"""
from __future__ import annotations

from pathlib import Path

from mazurka.forma import componi
from mazurka.anteprima import scrivi_anteprima
from mazurka.partitura import costruisci_partitura, esporta

CARTELLA = Path(__file__).resolve().parent
NOME = 'mazurka_si_minore'
ANTEPRIMA = 'mazurka-in-si-minore-ars-algo.html'


def main() -> None:
    parti, sezioni = componi()
    print(f"Battute: {len(parti['Fl1'])}")
    for s in sezioni:
        print(f"  bb.{s.prima:>2}-{s.ultima:<2}  {s.nome:<7} {s.tonalita}")
    partitura = costruisci_partitura(parti, sezioni)
    xml, mid = esporta(partitura, CARTELLA, NOME)
    html = scrivi_anteprima(CARTELLA, NOME, sezioni, ANTEPRIMA)
    print(f"Scritti: {xml.name}, {mid.name}, {html.name}")


if __name__ == '__main__':
    main()
