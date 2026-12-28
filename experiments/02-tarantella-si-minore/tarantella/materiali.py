"""Materiali della tarantella: giro armonico, voicing e melodie (come dati).

Notazione delle melodie (una stringa per battuta, 6 crome per battuta):
    "n:d"   altezza `n` (vedi scala.py) per `d` crome;  "7#:2" = La♯ (n=7 alzato)
    "r:d"   pausa di `d` crome
"""
from __future__ import annotations

import re

from .scala import Altezza

# ---- Accordi (sull'asse di La maggiore). Radice e quinta per il basso, voicing per le mani ----
# basso: (radice, quinta); mano destra: triade; mandolino 2: due note (terza e quinta o simili)
ACCORDI: dict[str, dict] = {
    'Bm': dict(basso=((-13, 0), (-9, 0)),  destra=[(-4, 0), (-2, 0), (1, 0)],  doppie=[(-4, 0), (-2, 0)]),
    'A':  dict(basso=((-14, 0), (-10, 0)), destra=[(-5, 0), (-3, 0), (0, 0)],  doppie=[(-5, 0), (-3, 0)]),
    'F#': dict(basso=((-9, 0), (-12, 0)),  destra=[(-5, 0), (-2, 0), (0, 1)],  doppie=[(-7, 1), (-5, 0)]),
    'E':  dict(basso=((-10, 0), (-13, 0)), destra=[(-3, 0), (-1, 0), (1, 0)],  doppie=[(-1, 0), (1, 0)]),
    'D':  dict(basso=((-11, 0), (-14, 0)), destra=[(-4, 0), (-2, 0), (0, 0)],  doppie=[(-2, 0), (0, 0)]),
}

# ---- Giro armonico: una battuta = un accordo (vedi PIANO.md §4, corretto: IV = Mi maggiore) ----
GIRO_A = ['Bm', 'Bm', 'A', 'Bm', 'Bm', 'A', 'F#', 'Bm']
GIRO_B = ['E', 'A', 'Bm', 'Bm', 'E', 'A', 'F#', 'F#']
GIRO_C = ['A', 'A', 'D', 'A', 'A', 'E', 'A', 'A']

# ---- Melodie del Flauto 1 ----
# Cellula generatrice: "-2:1 1:1 2:1 3:3"  = Fa#4 Si4 Do#5 Re5 (gradi 5-1-2-3 di Si minore)
MELODIA_A = [
    "-2:1 1:1 2:1 3:3",          # 1 Bm  cellula a
    "3:1 2:1 1:1 3:1 2:1 1:1",   # 2 Bm
    "4:1 3:1 2:1 4:2 2:1",       # 3 A
    "3:2 2:1 1:1 3:1 r:1",       # 4 Bm  fine dell'antecedente: respiro
    "-2:1 1:1 2:1 3:1 5:2",      # 5 Bm  cellula a ampliata
    "4:1 5:1 4:1 2:1 0:2",       # 6 A
    "5:1 2:1 5:1 7#:1 5:1 2:1",  # 7 F#  (La# di passaggio: dominante)
    "5:1 4:1 3:2 2:1 1:1",        # 8 Bm  b: discesa Fa#5-Si4 (il Re tenuto sul 4), chiude in tonica
]
MELODIA_B = [
    "4:1 7:1 8:1 9:3",           # 1 E   cellula a trasportata (Mi5-La5-Si5-Do#6)
    "7:1 6:1 4:1 7:1 4:1 2:1",   # 2 A
    "3:1 5:1 8:2 5:1 3:1",       # 3 Bm
    "3:1 5:1 3:1 1:1 3:1 r:1",   # 4 Bm
    "9:1 6:1 5:1 4:3",           # 5 E   a-inv: inversione della cellula
    "4:1 2:1 0:1 2:1 4:1 2:1",   # 6 A
    "5:1 7#:1 9:1 7#:1 5:1 2:1", # 7 F#
    "5:3 7#:2 r:1",              # 8 F#  sospesa sulla sensibile La#, poi respiro; risolve su La (C)
]
MELODIA_C = [
    "-3:1 0:1 1:1 2:3",          # 1 A   cellula c: Mi4-La4-Si4-Do#5 (stessa forma, in maggiore)
    "4:2 2:1 0:2 2:1",           # 2 A
    "3:1 5:1 7:1 5:1 3:2",       # 3 D
    "4:1 2:1 0:1 2:3",           # 4 A
    "0:1 2:1 4:1 7:1 4:1 2:1",   # 5 A
    "6:1 4:1 6:1 8:3",           # 6 E
    "7:1 6:1 4:1 2:1 0:2",       # 7 A
    "0:3 r:3",                   # 8 A   chiude sulla tonica La
]
CELLULA = "-2:1 1:1 2:1 3:3"
CODA = [
    "-2:1 1:1 2:1 3:1 5:1 8:1",  # 1 Bm  cellula che sale di un'ottava
    "1:6",                       # 2 Bm  nota finale (Si4 con corona)
]

_RE = re.compile(r'(r|-?\d+)(#?):(\d+)$')


def leggi_battuta(testo: str) -> list[tuple[Altezza | None, int]]:
    """'-2:1 1:1' -> [((-2, 0), 1), ((1, 0), 1)]; la pausa ha altezza None. Durate in crome."""
    out = []
    for tok in testo.split():
        m = _RE.match(tok)
        if not m:
            raise ValueError(f"token non valido: {tok!r}")
        s, diesis, d = m.groups()
        out.append((None if s == 'r' else (int(s), 1 if diesis else 0), int(d)))
    if sum(d for _, d in out) != 6:
        raise ValueError(f"la battuta non vale 6 crome: {testo!r}")
    return out
