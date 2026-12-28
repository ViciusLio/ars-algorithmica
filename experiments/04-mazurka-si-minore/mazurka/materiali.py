"""Materiali della mazurka: giro armonico, voicing e melodie (come dati).

Notazione delle melodie (una stringa per battuta; il 3/4 vale 12 semicrome):
    "n:d"   altezza `n` (vedi scala.py) per `d` SEMICROME (3 = croma puntata, 1 = semicroma)
    "r:d"   pausa di `d` semicrome
"""
from __future__ import annotations

import re

from .scala import Altezza

# ---- Accordi sull'asse di La maggiore (Si dorico e La maggiore usano le stesse sette note) ----
# basso: (radice sull'1, nota sotto sul 3): il basso scende sempre di una quarta
ACCORDI: dict[str, dict] = {
    # Si minore: la mano destra batte la sola quinta Fa#-Si (senza il Re) perche' la cellula ha il Do# sul 2
    'Bm':  dict(basso=((-6, 0), (-9, 0)),   destra=[(-2, 0), (1, 0)],  doppie=[(-4, 0), (-2, 0)]),
    'A':   dict(basso=((-7, 0), (-10, 0)),  destra=[(-5, 0), (-3, 0), (0, 0)],  doppie=[(-5, 0), (-3, 0)]),
    'F#m': dict(basso=((-9, 0), (-12, 0)),  destra=[(-5, 0), (-2, 0), (0, 0)],  doppie=[(-7, 0), (-5, 0)]),
    'E':   dict(basso=((-10, 0), (-13, 0)), destra=[(-3, 0), (-1, 0), (1, 0)],  doppie=[(-1, 0), (1, 0)]),
    'D':   dict(basso=((-11, 0), (-14, 0)), destra=[(-4, 0), (-2, 0), (0, 0)],  doppie=[(-2, 0), (0, 0)]),
}

GIRO_A = ['Bm', 'Bm', 'A', 'Bm', 'Bm', 'A', 'F#m', 'Bm']
GIRO_B = ['A', 'A', 'D', 'E', 'A', 'F#m', 'E', 'A']

# ---- Melodie del Flauto 1 ----
# Cellula della suite: Fa#4-Si4-Do#5-Re5 col ritmo della mazurka: croma puntata + semicroma, poi due semiminime.
CELLULA = "-2:3 1:1 2:4 3:4"
MELODIA_A = [
    "-2:3 1:1 2:4 3:4",       # 1 Bm   cellula a
    "5:3 3:1 1:4 3:4",        # 2 Bm   Fa#5 Re5 Si4 Re5
    "4:3 2:1 0:4 2:4",        # 3 A    Mi5 Do#5 La4 Do#5
    "3:8 r:4",                # 4 Bm   fine dell'antecedente: Re lungo e respiro
    "-2:3 1:1 3:4 5:4",       # 5 Bm   la cellula sale
    "7:3 4:1 2:4 0:4",        # 6 A    discesa per arpeggio
    "5:3 7:1 5:4 5:4",        # 7 F#m  la discesa b comincia sul Fa#5 ...
    "4:2 3:2 2:2 1:4 r:2",    # 8 Bm   b: ... Mi Re Do# Si, Si e respiro
]
MELODIA_B = [
    "-3:3 0:1 1:4 2:4",       # 1 A    cellula c: Mi4 La4 Si4 Do#5 (stessa forma, in maggiore)
    "4:3 2:1 4:4 7:4",        # 2 A
    "5:3 3:1 5:4 7:4",        # 3 D
    "6:8 r:4",                # 4 E    Sol# lungo (sensibile): mezza cadenza e respiro
    "9:3 6:1 5:4 4:4",        # 5 A    a-inv: inversione della cellula (Do#6 Sol#5 Fa#5 Mi5)
    "5:3 7:1 9:4 7:4",        # 6 F#m
    "8:3 6:1 4:4 6:4",        # 7 E
    "7:8 r:4",                # 8 A    La lungo (tonica) e respiro
]
CODA = [
    "1:4 3:4 5:4",            # 1 Bm   la cellula sale: Si Re Fa#
    "1:12",                   # 2 Bm   Si finale con corona
]
CHIUSURA = (1, 0)             # nota finale del Flauto 1 (Si4)
TERZA_FINALE = (3, 0)         # Flauto 2: Re5

_RE = re.compile(r'(r|-?\d+)(#?):(\d+)$')


def leggi_battuta(testo: str, somma: int = 12) -> list[tuple[Altezza | None, int]]:
    """'-2:3 1:1' -> [((-2, 0), 3), ((1, 0), 1)]; la pausa ha altezza None. Durate in semicrome."""
    out = []
    for tok in testo.split():
        m = _RE.match(tok)
        if not m:
            raise ValueError(f"token non valido: {tok!r}")
        s, diesis, d = m.groups()
        out.append((None if s == 'r' else (int(s), 1 if diesis else 0), int(d)))
    if sum(d for _, d in out) != somma:
        raise ValueError(f"la battuta non vale {somma} semicrome: {testo!r}")
    return out
