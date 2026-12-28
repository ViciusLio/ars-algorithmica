"""Materiali del valzer: giro armonico, voicing e melodie (come dati).

Notazione delle melodie (una stringa per battuta; il 3/4 vale 6 crome):
    "n:d"   altezza `n` (vedi scala.py) per `d` crome
    "r:d"   pausa di `d` crome
"""
from __future__ import annotations

import re

from .scala import Altezza

# ---- Accordi sull'asse di La maggiore: Fa# minore (eolio) e La maggiore usano le stesse note ----
# basso: radice (la mano sinistra suona solo la radice sull'1); destra: triade; doppie: due note per il mandolino
ACCORDI: dict[str, dict] = {
    'F#m': dict(basso=((-9, 0), (-12, 0)),  destra=[(-5, 0), (-2, 0), (0, 0)],   doppie=[(-7, 0), (-5, 0)]),
    'Bm':  dict(basso=((-13, 0), (-16, 0)), destra=[(-4, 0), (-2, 0), (1, 0)],   doppie=[(-4, 0), (-2, 0)]),
    'C#m': dict(basso=((-12, 0), (-15, 0)), destra=[(-5, 0), (-3, 0), (-1, 0)],  doppie=[(-3, 0), (-1, 0)]),
    'D':   dict(basso=((-11, 0), (-14, 0)), destra=[(-4, 0), (-2, 0), (0, 0)],   doppie=[(-2, 0), (0, 0)]),
    'E':   dict(basso=((-10, 0), (-13, 0)), destra=[(-3, 0), (-1, 0), (1, 0)],   doppie=[(-1, 0), (1, 0)]),
    'A':   dict(basso=((-14, 0), (-17, 0)), destra=[(-5, 0), (-3, 0), (0, 0)],   doppie=[(-5, 0), (-3, 0)]),
}

# ---- Giro armonico: una battuta = un accordo ----
GIRO_A = ['F#m', 'F#m', 'Bm', 'F#m', 'D', 'E', 'Bm', 'F#m']    # i i iv i | VI VII iv i
GIRO_B = ['A', 'A', 'D', 'E', 'A', 'F#m', 'E', 'A']            # I I IV V | I vi V I

# ---- Melodie del Flauto 1 ----
# Cellula della suite: Fa#4-Si4-Do#5-Re5, qui allargata: tre semiminime e il Re all'inizio della battuta dopo.
CELLULA = "-2:2 1:2 2:2"
MELODIA_A = [
    "-2:2 1:2 2:2",   # 1 F#m  cellula a: Fa#4 Si4 Do#5 ...
    "3:2 2:2 0:2",    # 2 F#m  ... Re5 (la cellula si chiude a cavallo della stanghetta), Do#5, La4
    "1:2 5:2 3:2",    # 3 Bm   arpeggio di Si minore
    "2:4 r:2",        # 4 F#m  fine dell'antecedente: Do#5 lungo e respiro
    "3:2 5:2 7:2",    # 5 D    arpeggio che sale
    "8:3 6:1 4:2",    # 6 E    discesa per arpeggio
    "6:2 5:1 4:1 3:1 2:1",  # 7 Bm   b: discesa Sol#5-Do#5 per gradi
    "5:4 r:2",        # 8 F#m  Fa#5 lungo (tonica) e respiro
]
MELODIA_B = [
    "-3:2 0:2 1:2",   # 1 A    cellula c: Mi4 La4 Si4 ... (la stessa forma, in maggiore)
    "2:3 4:1 2:2",    # 2 A    ... Do#5
    "3:2 5:2 7:2",    # 3 D
    "6:4 r:2",        # 4 E    Sol#5 lungo (sensibile): mezza cadenza e respiro
    "9:1 6:1 5:2 4:2",  # 5 A    a-inv: inversione della cellula (Do#6 Sol#5 Fa#5 Mi5)
    "5:2 7:2 9:2",    # 6 F#m
    "8:3 6:1 4:2",    # 7 E
    "7:4 r:2",        # 8 A    La5 lungo (tonica) e respiro
]
CODA = [
    "1:2 3:2 5:2",    # 1 Bm   la cellula sale: Si Re Fa#
    "5:6",            # 2 F#m  Fa#5 finale con corona
]
CHIUSURA = (5, 0)     # nota finale del Flauto 1 (Fa#5)
TERZA_FINALE = (7, 0)  # Flauto 2: La5

_RE = re.compile(r'(r|-?\d+)(#?):(\d+)$')


def leggi_battuta(testo: str, somma: int = 6) -> list[tuple[Altezza | None, int]]:
    """'-2:1 1:1' -> [((-2, 0), 1), ((1, 0), 1)]; la pausa ha altezza None. Durate in crome."""
    out = []
    for tok in testo.split():
        m = _RE.match(tok)
        if not m:
            raise ValueError(f"token non valido: {tok!r}")
        s, diesis, d = m.groups()
        out.append((None if s == 'r' else (int(s), 1 if diesis else 0), int(d)))
    if sum(d for _, d in out) != somma:
        raise ValueError(f"la battuta non vale {somma}: {testo!r}")
    return out
