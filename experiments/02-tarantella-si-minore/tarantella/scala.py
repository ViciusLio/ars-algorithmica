"""La scala di La maggiore come asse unico dell'intero pezzo.

Lo zufolo/flauto "diatonico" in La suona solo le note di La maggiore. Si minore (dorico)
e La maggiore usano le stesse sette note: cambia solo la nota-casa. Quindi ogni altezza
è un intero `n` (numero di gradi di La maggiore sopra il La4, `n = 0`) più una eventuale
alterazione cromatica (`alt`, oggi sempre 0: il pezzo non esce dalla scala dello strumento).

    n:   -7 -6 -5 -4 -3 -2 -1 | 0  1  2  3  4  5  6 | 7  8  9 10 11 12
         La3 Si3 Do#4 Re4 Mi4 Fa#4 Sol#4 | La4 Si4 Do#5 Re5 Mi5 Fa#5 Sol#5 | La5 Si5 Do#6 Re6 Mi6 Fa#6
"""
from __future__ import annotations

# semitoni sopra il La e nome di lettera (con alterazione) per i sette gradi di La maggiore
SEMITONI = [0, 2, 4, 5, 7, 9, 11]
LETTERE = [('A', 0), ('B', 0), ('C', 1), ('D', 0), ('E', 0), ('F', 1), ('G', 1)]

Altezza = tuple[int, int]  # (n, alterazione cromatica)


def midi(a: Altezza) -> int:
    n, alt = a
    return 69 + 12 * (n // 7) + SEMITONI[n % 7] + alt


def nome(a: Altezza) -> str:
    """Nome music21, con diesis (es. 'C#5', 'A#5')."""
    n, alt = a
    lettera, diesis = LETTERE[n % 7]
    base = 69 + 12 * (n // 7) + SEMITONI[n % 7] - diesis  # midi della lettera naturale
    ottava = base // 12 - 1
    return f"{lettera}{'#' * (diesis + alt)}{ottava}"


def terza_sopra(a: Altezza) -> Altezza:
    """Terza diatonica sopra (maggiore o minore secondo la scala), senza alterazioni."""
    return (a[0] + 2, 0)
