"""Prototipo dei quattro canti della marcia (canto I, controcanto I, canto II, controcanto II).

Serve ad ASCOLTARE le melodie prima di scrivere la partitura intera. Non è la marcia:
sotto i canti ci sono solo un accompagnamento minimo (basso, controtempi, pedale).

- I due CANTI sono scritti a mano (dati sotto).
- I due CONTROCANTI sono cercati da un piccolo risolutore: per ogni nota del controcanto
  sceglie l'altezza che costa meno secondo regole scritte (consonanza sui tempi forti,
  niente quinte/ottave parallele, passi di grado, moto contrario, contrappunto invertibile).
- Poi un verificatore INDIPENDENTE ricontrolla il risultato (e prima prova se stesso
  su un caso con errori noti).

Uso:  python prototipo_canti.py     (scrive prototipo/*.mid e prototipo/ascolta-i-canti.html)
Unità di tempo: 12 "tick" per semiminima (la terzina di crome vale 4 tick, la croma 6).
"""
from __future__ import annotations

import base64
from fractions import Fraction
from pathlib import Path

import music21 as m21

CARTELLA = Path(__file__).resolve().parent
USCITA = CARTELLA / 'prototipo'
T = 12          # tick per semiminima
BATT = 48       # tick per battuta (4/4)
BPM = 120

# ---------------------------------------------------------------- altezze
_LETTERA = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
_NOMI = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'Gb', 'G', 'Ab', 'A', 'Bb', 'B']


def midi(nome: str) -> int:
    i, alt = 1, 0
    while nome[i] in 'b#':
        alt += -1 if nome[i] == 'b' else 1
        i += 1
    return 12 * (int(nome[i:]) + 1) + _LETTERA[nome[0]] + alt


def nome_m21(m: int) -> str:
    return _NOMI[m % 12].replace('b', '-') + str(m // 12 - 1)


def nome_leggibile(m: int) -> str:
    return _NOMI[m % 12] + str(m // 12 - 1)


SCALE_CORSE = {'Eb': {3, 5, 7, 8, 10, 0, 2}, 'Ab': {8, 10, 0, 1, 3, 5, 7}, 'Cmh': {0, 2, 3, 5, 7, 8, 11},
               'Cfr': {0, 1, 3, 5, 7, 8, 10}}


def _prossima(m: int, pcs: set[int], verso: int) -> int:
    m += verso
    while m % 12 not in pcs:
        m += verso
    return m


def _pos(m: int, pcs: list[int]) -> int:
    return (m // 12) * len(pcs) + pcs.index(m % 12)


def _alt(pos: int, pcs: list[int]) -> int:
    return 12 * (pos // len(pcs)) + pcs[pos % len(pcs)]


def onda(p: int, q: int, forma: str, pcs_set: set[int]) -> list[tuple[int, int]]:
    """Mezza battuta (24 tick) di scala continua da p verso q (escluso): sale a una cima ('^') o scende a una valle ('v')
    e torna a q. Con somma dei gradi pari sono 8 semicrome; con somma dispari una croma + 6 semicrome (7 note)."""
    pcs = sorted(pcs_set)
    a, b = _pos(p, pcs), _pos(q, pcs)
    pari = (a + b) % 2 == 0
    n = 8 if pari else 7
    if forma == '^':
        h = (n + a + b) // 2
        if h < max(a, b):
            raise ValueError(f'onda impossibile {p}->{q} {forma}')
        tragitto = list(range(a, h + 1)) + list(range(h - 1, b, -1))
    else:
        h = (a + b - n) // 2
        if h > min(a, b):
            raise ValueError(f'onda impossibile {p}->{q} {forma}')
        tragitto = list(range(a, h - 1, -1)) + list(range(h + 1, b))
    assert len(tragitto) == n, (p, q, forma, tragitto)
    note = [_alt(x, pcs) for x in tragitto]
    return [(m, 6 if (not pari and i == 0) else 3) for i, m in enumerate(note)]


def fiorita(p: int, q: int, pcs: set[int], n: int = 4) -> list[int]:
    """n semicrome che partono da p e vanno verso q (escluso) per gradi della scala; se il cammino e' corto
    si avanti-indietro (gruppetto), cosi' la nota-guida cade sul tempo e il resto e' scala."""
    verso = 1 if q > p else -1
    cammino, m = [p], p
    while True:
        m = _prossima(m, pcs, verso)
        if (verso > 0 and m >= q) or (verso < 0 and m <= q):
            break
        cammino.append(m)
    if len(cammino) >= n:
        return cammino[:n]
    out = list(cammino)
    if len(cammino) == 1:
        vicino = _prossima(p, pcs, -verso)
        while len(out) < n:
            out.append(vicino if len(out) % 2 else p)
        return out
    i, passo = len(cammino) - 2, -1
    while len(out) < n:
        out.append(cammino[i])
        if i + passo < 0 or i + passo >= len(cammino):
            passo = -passo
        i += passo
    return out


def leggi(testo: str) -> list[tuple[int | None, int]]:
    """Token: 'Bb4:18' (nota:tick), 'r:12' (pausa), 'R:Db5:+:4:Ab' = corsa di 4 semicrome da Re b5 in su nella scala di La b."""
    out = []
    for tok in testo.split():
        if tok.startswith('L:'):      # L:P:Q:forma:scala = mezza battuta di scala da P verso Q (forma ^ cima, v valle)
            _, a, b, forma, sc = tok.split(':')
            for m, d in onda(midi(a), midi(b), forma, SCALE_CORSE[sc]):
                out.append((m, d))
            continue
        if tok.startswith('W:'):      # W:P:Q:scala = un tempo di 4 semicrome: parte da P e va verso Q
            _, a, b, sc = tok.split(':')
            if midi(a) % 12 not in SCALE_CORSE[sc]:
                raise ValueError(f'la figura parte da una nota fuori scala: {tok}')
            for m in fiorita(midi(a), midi(b), SCALE_CORSE[sc]):
                out.append((m, 3))
            continue
        if tok.startswith('R:'):
            _, n, verso, quante, sc = tok.split(':')
            m = midi(n)
            if m % 12 not in SCALE_CORSE[sc]:
                raise ValueError(f'la corsa parte da una nota fuori scala: {tok}')
            for _ in range(int(quante)):
                out.append((m, 3))
                m = _prossima(m, SCALE_CORSE[sc], 1 if verso == '+' else -1)
            continue
        n, d = tok.split(':')
        out.append((None if n == 'r' else midi(n), int(d)))
    if sum(d for _, d in out) != BATT:
        raise ValueError(f'la battuta non vale {BATT} tick: {testo!r}')
    return out


# ---------------------------------------------------------------- accordi
# (basso, classi di altezza degli accordi)
ACCORDI = {
    'Eb':  ('Eb2', [3, 7, 10]),
    'Ab':  ('Ab2', [8, 0, 3]),
    'Cm':  ('C3',  [0, 3, 7]),
    'Fm':  ('F2',  [5, 8, 0]),
    'Bb':  ('Bb2', [10, 2, 5]),
    'Gm':  ('G2',  [7, 10, 2]),
    'Db':  ('Db3', [1, 5, 8]),
    'Fb6': ('Ab2', [8, 11, 4]),    # napoletana di Mi bemolle: Fa bemolle in primo rivolto (Fab = Mi)
    'Db6': ('F2',  [1, 5, 8]),     # napoletana di Do minore in primo rivolto
    'G':   ('G2',  [7, 11, 2]),    # dominante di Do minore (con il Si naturale)
    'Bb7': ('Bb2', [10, 2, 5, 8]), # dominante di Mi bemolle con la settima
    'Eb64': ('Bb2', [3, 7, 10]),   # Mi bemolle in secondo rivolto (cadenza)
    'E':   ('E2',  [4, 8, 11]),    # Mi maggiore = la napoletana di Mi bemolle come TONALITA'
    'A':   ('A2',  [9, 1, 4]),
    'F#m': ('F#2', [6, 9, 1]),
    'B7':  ('B2',  [11, 3, 6, 9]),
    'D7':  ('D3',  [2, 6, 9, 0]),  # dominante di Sol minore: il Fa diesis e' il colore
    'Cb6': ('Eb3', [3, 6, 11]),    # napoletana di Si bemolle (Do bemolle = Si) in primo rivolto
    'G7':  ('G2',  [7, 11, 2, 5]), # dominante di Do minore con la settima
}
# note del modo che urterebbero con le note alterate dell'accordo (Si/Si b, Re/Re b, Fa/Fa b)
ESCLUSE = {'G7': {10}, 'G': {10}, 'Db': {2}, 'Db6': {2}, 'Fb6': {5}, 'Bb': {1}, 'Bb7': {1}, 'D7': {5}}
SCALA = {'Eb': {3, 5, 7, 8, 10, 0, 2}, 'Ab': {8, 10, 0, 1, 3, 5, 7}, 'E': {4, 6, 8, 9, 11, 1, 3}}

# ---------------------------------------------------------------- i canti (scritti a mano)
# FORMA (sezione aurea). 21 battute = 5+3+5+5+3, numeri di Fibonacci: 21 = 13 + 8, 13 = 8 + 5, 8 = 5 + 3.
# Il punto aureo di 21 battute cade dopo la battuta 13 (13/21 = 0,619): li' arriva il culmine (Do6, battuta 14), con una
# cadenza d'inganno (Si b7 -> Do min). Le frasi non sono "quadrate": A (5), B (3), A' (5), C1 (5), C2 (3).
CANTO_I = [
    # VENTOSO e meno quadrato: entrate sul levare (pausa sul primo tempo), raggruppamenti 3+3+2 (18+18+12 tick) che slittano
    # contro il 4/4, note lunghe che respirano e RAFFICHE di sestine (2 tick per nota) che salgono e scendono.
    "r:12 Bb4:6 Eb5:6 F5:6 G5:18",         # 1  Eb        A (5 bb.): entra sul secondo tempo, la cellula si stira
    "Bb5:18 Ab5:18 G5:12",                 # 2  Eb        3+3+2: discesa che dondola
    "C5:6 Eb5:6 Ab5:12 G5:2 F5:2 Eb5:2 D5:2 C5:2 Bb4:2 C5:12",   # 3  Ab   raffica discendente di sestine
    "F5:18 Ab5:18 D5:12",                  # 4  Fm/Bb7    3+3+2
    "Eb5:24 r:24",                         # 5  Eb        cadenza piena e respiro: qui risponde il controcanto
    "G5:30 F5:6 Eb5:12",                   # 6  Cm        B (3 bb.): nota lunga che scivola oltre il battere
    "D5:30 C5:6 Bb4:12",                   # 7  D7/Gm
    "C5:24 r:24",                          # 8  Fm/Bb7    mezza cadenza e respiro
    "r:12 Bb4:6 Eb5:6 G5:6 Bb5:18",        # 9  Eb        A' (5 bb.): ancora sul levare, sale piu' in alto
    "Ab5:18 G5:18 Eb5:12",                 # 10 Cm
    "F5:6 Ab5:6 G5:12 F5:2 Eb5:2 D5:2 C5:2 Bb4:2 Ab4:2 C5:12",   # 11 Fm  raffica che scende
    "D5:12 F5:2 G5:2 Ab5:2 Bb5:2 C6:2 D6:2 Ab5:24",              # 12 Bb7  raffica che sale: il vento si alza
    "Bb5:36 r:12",                         # 13 Bb7       sospensione: un respiro prima del punto aureo
    "C6:30 Bb5:6 Ab5:12",                  # 14 Cm        PUNTO AUREO: il culmine (Do6) su cadenza d'inganno
    "G5:18 F5:18 D5:12",                   # 15 Fm        C1 (5 bb.): discesa
    "C5:6 Eb5:6 Ab5:18 G5:18",             # 16 Ab
    "Ab5:18 Fb5:6 Fb5:24",                 # 17 Fb6       sesta napoletana
    "D5:30 F5:6 D5:12",                    # 18 Bb7
    "r:12 Bb4:6 Eb5:6 F5:6 G5:18",         # 19 Eb        C2 (3 bb.): la cellula torna sul levare
    "Bb5:18 G5:18 D5:12",                  # 20 Eb64/Bb7
    "Eb5:36 r:12",                         # 21 Eb        cadenza piena (finale 2.)
]
# 'A/B/C/D' = un accordo per tempo. Colori: dominanti con settima (Bb7), dominante secondaria di Sol minore (D7 con Fa#)
ARM_I = ['Eb', 'Eb', 'Ab', 'Fm/Bb7', 'Eb', 'Cm', 'D7/D7/D7/Gm', 'Fm/Fm/Fm/Bb7', 'Eb', 'Cm', 'Fm', 'Bb7', 'Bb7',
         'Cm', 'Fm', 'Ab', 'Fb6', 'Bb7', 'Eb', 'Eb64/Bb7', 'Eb']

CANTO_II = [
    # A (Do minore): una frase CANTATA, note lunghe e arcate larghe come un'aria. La cellula Sol-Do-Re-Mi b e' il primo gesto;
    # poi la melodia sale al Fa, si posa sulla napoletana (Re b) e chiude con un respiro. Le semicrome stanno nella ripetizione.
    "G4:12 C5:24 D5:6 Eb5:6",                     # 1  Cm   Sol (quarto), Do (minima), Re-Mi b: la cellula cantata
    "F5:18 Eb5:6 D5:12 C5:12",                    # 2  Fm   Fa lungo, appoggiatura Mi b, discesa
    "Ab4:12 F5:24 Eb5:6 Db5:6",                   # 3  Db   salto di sesta al Fa, scende sulla napoletana
    "C5:36 r:12",                                 # 4  Cm   Re b -> Do: cadenza frigia, nota lunga e respiro
    "G4:12 C5:24 Eb5:6 G5:6",                     # 5  Cm   la cellula riparte e sale al Sol
    "Bb5:18 Ab5:6 G5:12 F5:12",                   # 6  Gm   culmine (Si b), appoggiatura La b, discesa
    "F5:12 Db5:24 Ab4:12",                        # 7  Db6  arpeggio discendente (Fa-Re b-La b)
    "B4:18 C5:6 D5:24",                           # 8  G    La b -> Si naturale (seconda aumentata); mezza cadenza sul Re
    # B (La bemolle maggiore): fanfara cantabile con la stessa ritmica puntata
    "Eb5:9 F5:3 Ab5:12 C6:12 Bb5:6 Ab5:6",        # 9  Ab
    "G5:9 Ab5:3 Bb5:12 Ab5:12 G5:6 F5:6",         # 10 Ab
    "F5:9 G5:3 Ab5:12 Db6:12 C6:6 Bb5:6",         # 11 Db
    "G5:6 Bb5:6 G5:6 Eb5:6 F5:12 G5:12",          # 12 Eb
    "Eb5:9 F5:3 Ab5:12 C6:24",                    # 13 Ab   il punto alto
    "Ab5:9 G5:3 F5:12 Ab5:12 C6:6 Ab5:6",         # 14 Fm
    "D5:6 F5:6 Ab5:12 G5:6 F5:6 D5:12",           # 15 Bb7
    "Eb5:36 r:12",                                # 16 Eb
]
# scala di ogni battuta, per i gruppetti della variazione
SCALA_BATT_II = ['Eb', 'Eb', 'Cfr', 'Eb', 'Eb', 'Eb', 'Cfr', 'Cmh', 'Ab', 'Ab', 'Ab', 'Ab', 'Ab', 'Ab', 'Eb', 'Ab']


def orna(battuta: str, sc: str) -> str:
    """Variazione virtuosistica: ogni nota lunga (un tempo o piu') finisce con un gruppetto di quattro semicrome
    (nota, vicina sopra, nota, vicina sotto). La melodia resta la stessa e si riconosce."""
    pcs = SCALE_CORSE[sc]
    out = []
    for tok in battuta.split():
        n, d = tok.split(':')
        d = int(d)
        if n == 'r' or d < 12 or d > 24:
            out.append(tok)
            continue
        m = midi(n)
        su, giu = _prossima(m, pcs, 1), _prossima(m, pcs, -1)
        nome = lambda x: _NOMI[x % 12] + str(x // 12 - 1)
        if d > 12:
            out.append(f'{n}:{d - 12}')
        out.append(f'{n}:3 {nome(su)}:3 {n}:3 {nome(giu)}:3')
    return ' '.join(out)


ARM_II = ['Cm', 'Fm', 'Db', 'Cm', 'Cm', 'Gm', 'Db6', 'G', 'Ab', 'Ab', 'Db', 'Eb', 'Ab', 'Fm', 'Bb7', 'Eb']
SCALE_II = ['Eb'] * 8 + ['Ab'] * 8

# ---------------------------------------------------------------- Grandioso: richiamo del canto I che modula, con squilli
# 21 battute = 5+3+5+3+5. La frase A del canto I (5 battute) torna TRE volte, ogni volta in un luogo diverso:
#   1. in Mi b (casa), 2. in MI MAGGIORE = la napoletana di Mi b diventata tonalita' (un semitono sopra), 3. di nuovo in Mi b,
#   conclusa dal culmine (Do6) e dalla cadenza. Tra una e l'altra: un ponte (Mi b -> Si7, dominante di Mi) e il ritorno
#   Mi -> sesta napoletana -> Si b7 -> Mi b, cioe' la cadenza napoletana "allargata" a una frase intera.
# Gli squilli di tromba cadono dove il canto respira (sono nella parte della tromba, a parte).


def trasponi(testo: str, k: int) -> str:
    out = []
    for tok in testo.split():
        n, d = tok.split(':')
        out.append(tok if n == 'r' else f'{nome_leggibile(midi(n) + k)}:{d}')
    return ' '.join(out)


_A5 = CANTO_I[:4] + ["Eb5:24 r:24"]
CANTO_G = (
    _A5                                                                    # 1-5   Mi b  (frase A)
    + ["G5:30 Bb5:6 G5:12", "Gb5:12 A5:6 B5:6 Eb6:24", "B5:24 r:24"]       # 6-8   ponte verso Si7
    + [trasponi(b, 1) for b in _A5]                                        # 9-13  MI maggiore (frase A, un semitono sopra)
    + ["E6:30 B5:6 Ab5:12", "Ab5:18 E5:6 E5:24", "D5:12 F5:6 Ab5:6 Bb5:24"]  # 14-16 Mi -> N6 -> Si b7
    + ["r:12 Bb4:6 Eb5:6 G5:6 Bb5:18", "C6:30 Bb5:6 Ab5:12", "Ab5:18 G5:18 F5:12",
       "Bb5:18 G5:18 D5:12", "Eb5:48"]                                     # 17-21 Mi b: cellula, culmine, cadenza
)
_AC = ['Eb', 'Eb', 'Ab', 'Fm/Bb7', 'Eb']
_RN = {'Eb': 'E', 'Ab': 'A', 'Fm/Bb7': 'F#m/B7'}
ARM_G = (_AC + ['Eb', 'B7', 'B7'] + [_RN[a] for a in _AC] + ['E', 'Fb6', 'Bb7'] + ['Eb', 'Ab', 'Fm', 'Eb64/Bb7', 'Eb'])
SCALE_G = ['Eb'] * 8 + ['E'] * 5 + ['E', 'Eb', 'Eb'] + ['Eb'] * 5
SQUILLI_G = {5: "r:24 Eb5:9 G5:3 Bb5:12", 8: "r:24 B4:9 Eb5:3 Gb5:12", 13: "r:24 E5:9 Ab5:3 B5:12",
             20: "r:24 Bb4:9 D5:3 F5:12", 21: "Eb5:48"}
RITMO_CONTRO_G = [
    [24, 12, 12], [12, 6, 6, 12, 12], [24, 12, 12], [12, 12, 12, 12], [12, 12, 18, 6],
    [24, 12, 12], [12, 12, 12, 12], [12, 12, 18, 6],
    [24, 12, 12], [12, 6, 6, 12, 12], [24, 12, 12], [12, 12, 12, 12], [12, 12, 18, 6],
    [24, 24], [24, 24], [12, 12, 12, 12],
    [24, 12, 12], [24, 24], [24, 12, 12], [24, 24], [48],
]

# ---------------------------------------------------------------- ritmi del controcanto (tick; negativo = pausa)
# risposte nel canto I: il controcanto parla solo dove il canto respira
RISPOSTE_I = {5: [-24, 18, 6], 8: [-24, 18, 6]}
RITMO_CONTRO_I = [
    [24, 12, 12], [12, 6, 6, 12, 12], [24, 12, 12], [12, 12, 12, 12], [12, 12, 18, 6],
    [12, 6, 6, 24], [12, 12, 12, 12], [12, 12, 18, 6],
    [24, 12, 12], [12, 6, 6, 12, 12], [24, 12, 12], [24, 24], [12, 12, 12, 12],
    [24, 24], [24, 24], [24, 12, 12], [24, 24], [12, 12, 12, 12],
    [24, 12, 12], [24, 24], [48],
]
RITMO_CONTRO_II = [
    [24, 24], [24, 24], [24, 24], [24, 12, 12],
    [24, 24], [24, 24], [24, 24], [24, 12, 12],
    [24, 12, 12], [24, 24], [24, 12, 12], [24, 24],
    [24, 12, 12], [24, 24], [24, 12, 12], [48],
]

# ---------------------------------------------------------------- eventi
Evento = tuple[int, int | None, int]      # (inizio tick, altezza MIDI o None, durata)


def eventi_canto(battute: list[str]) -> list[Evento]:
    ev, t = [], 0
    for b in battute:
        for p, d in leggi(b):
            ev.append((t, p, d))
            t += d
    return ev


def eventi_contro(ritmi: list[list[int]]) -> list[Evento]:
    """Gli eventi del controcanto con altezza ancora da scegliere (0 = nota, None = pausa)."""
    ev, t = [], 0
    for r in ritmi:
        if sum(abs(d) for d in r) != BATT:
            raise ValueError(f'ritmo non quadrato: {r}')
        for d in r:
            ev.append((t, None if d < 0 else 0, abs(d)))
            t += abs(d)
    return ev


def canto_in(ev: list[Evento], t: int) -> int | None:
    for s, p, d in ev:
        if s <= t < s + d:
            return p
    return None


def sonorita_della_nota(canto: list[Evento], t: int, d: int) -> list[tuple[int, int]]:
    """Le sonorità che una nota del controcanto attraversa: all'inizio e a ogni attacco del canto."""
    out = []
    k0 = canto_in(canto, t)
    if k0 is not None:
        out.append((t, k0))
    for s, p, _ in canto:
        if t < s < t + d and p is not None:
            out.append((s, p))
    return out


# ---------------------------------------------------------------- regole (usate dal risolutore E dal verificatore)
CONSONI_FORTI = {3, 4, 8, 9}          # terze e seste: restano consonanti se i due si scambiano di registro
CONSONI_DEBOLI = {0, 3, 4, 5, 7, 8, 9}
PERFETTI = {0, 7}


def costo_sonorita(t: int, c: int, k: int) -> float:
    """Costo dell'intervallo tra controcanto c e canto k all'istante t (0 = nessun difetto)."""
    d = k - c
    if d <= 0:
        return 300.0                   # il controcanto non supera il canto
    ic = d % 12
    forte = (t % 24 == 0)
    costo = 0.0
    if d < 3:
        costo += 40
    elif d > 19:
        costo += 3 * (d - 19)
    if forte:
        if ic not in CONSONI_FORTI:
            costo += 120
    else:
        if ic not in CONSONI_DEBOLI:
            costo += 7
    return costo


def accordi_battuta(spec: str) -> list[str]:
    return spec.split('/')


def accordo_a(accordi: list[str], t: int) -> str:
    parti = accordi_battuta(accordi[t // BATT])
    return parti[((t % BATT) * len(parti)) // BATT]


def tonale(c: int, accordo: str) -> bool:
    return (c % 12) in ACCORDI[accordo][1]


# ---------------------------------------------------------------- risolutore (programmazione dinamica)
LO, HI = 52, 72


def risolvi(canto: list[Evento], contro: list[Evento], accordi: list[str], scale: list[str]) -> list[Evento]:
    note = [i for i, (_, p, _) in enumerate(contro) if p is not None]
    cand = []
    for i in note:
        t = contro[i][0]
        b = t // BATT
        pool = set(SCALA[scale[b]]) | set(ACCORDI[accordo_a(accordi, t)][1])   # accordo in carica a quell'istante
        for a in accordi_battuta(accordi[b]):
            pool -= ESCLUSE.get(a, set())          # niente false relazioni con le note alterate dell'accordo
        cand.append([m for m in range(LO, HI + 1) if m % 12 in pool])
    sons = [sonorita_della_nota(canto, contro[i][0], contro[i][2]) for i in note]

    def locale(n: int, c: int) -> float:
        t, _, d = contro[note[n]]
        b = t // BATT
        costo = sum(costo_sonorita(s, c, k) for s, k in sons[n])
        if t % 24 == 0 and not tonale(c, accordo_a(accordi, t)):
            costo += 12
        if not sons[n]:
            costo += 0
        return costo

    def transizione(n: int, p: int, c: int) -> float:
        salto = abs(c - p)
        if salto == 0:
            costo = 2.0
        elif salto <= 2:
            costo = 0.0
        elif salto <= 4:
            costo = 1.0
        elif salto <= 7:
            costo = 3.5
        elif salto == 12:
            costo = 9.0
        else:
            costo = 60.0
        i_prec, i_cur = note[n - 1], note[n]
        contigue = contro[i_prec][0] + contro[i_prec][2] == contro[i_cur][0]
        if sons[n - 1] and sons[n] and contigue:
            (_, k1), (_, k2) = sons[n - 1][-1], sons[n][0]
            if k1 != k2 and p != c:
                ic1, ic2 = (k1 - p) % 12, (k2 - c) % 12
                if ic1 == ic2 and ic1 in PERFETTI:
                    costo += 300                       # quinte e ottave parallele
                elif ic2 in PERFETTI and (k2 - k1) * (c - p) > 0:
                    costo += 12                        # quinta/ottava per moto retto
                if (k2 - k1) * (c - p) < 0:
                    costo -= 1.5                       # moto contrario
                elif (k2 - k1) * (c - p) > 0:
                    costo += 0.5
        # dissonanza di passaggio sul debole: ci si arriva e si esce di grado
        t_cur = contro[i_cur][0]
        if sons[n] and t_cur % 24 != 0 and (sons[n][0][1] - c) % 12 not in CONSONI_DEBOLI and salto > 2:
            costo += 25
        return costo

    migliore = [{c: (locale(0, c), None) for c in cand[0]}]
    for n in range(1, len(note)):
        riga = {}
        for c in cand[n]:
            lc = locale(n, c)
            best = min(((migliore[n - 1][p][0] + transizione(n, p, c), p) for p in cand[n - 1]))
            riga[c] = (best[0] + lc, best[1])
        migliore.append(riga)
    fine = min(migliore[-1], key=lambda c: migliore[-1][c][0])
    scelte = [fine]
    for n in range(len(note) - 1, 0, -1):
        scelte.append(migliore[n][scelte[-1]][1])
    scelte.reverse()
    out = list(contro)
    for n, i in enumerate(note):
        s, _, d = contro[i]
        out[i] = (s, scelte[n], d)
    return out


# ---------------------------------------------------------------- verificatore indipendente
def verifica(canto: list[Evento], contro: list[Evento], accordi: list[str], nome: str) -> list[str]:
    """Ricontrolla le due voci ricostruendo tutte le sonorità. Restituisce i difetti."""
    difetti = []
    istanti = sorted({s for s, _, _ in canto} | {s for s, _, _ in contro})
    prec = None
    for t in istanti:
        c, k = canto_in(contro, t), canto_in(canto, t)
        if c is None or k is None:
            prec = None
            continue
        ic = (k - c) % 12
        b, tempo = t // BATT + 1, (t % BATT) / T + 1
        if k <= c:
            difetti.append(f'{nome} b.{b} t.{tempo:.2f}: il controcanto supera il canto')
        if t % 24 == 0 and ic not in CONSONI_FORTI:
            difetti.append(f'{nome} b.{b} t.{tempo:.2f}: intervallo {ic} (dissonante o non invertibile) sul tempo forte')
        if prec is not None:
            c0, k0 = prec
            if c0 != c and k0 != k and (k0 - c0) % 12 == ic and ic in PERFETTI:
                difetti.append(f'{nome} b.{b} t.{tempo:.2f}: quinte/ottave parallele')
        prec = (c, k)
    for s, p, d in contro:
        if p is not None and not (LO <= p <= HI):
            difetti.append(f'{nome}: nota fuori estensione {nome_leggibile(p)}')
    return difetti


def prova_del_verificatore() -> None:
    """Prima di fidarsi: due voci con errori noti devono essere trovate."""
    canto = [(0, midi('G5'), 24), (24, midi('A5'), 24)]
    contro = [(0, midi('C5'), 24), (24, midi('D5'), 24)]          # quinte parallele (G-C, A-D)
    brutte = verifica(canto, contro, ['Eb'], 'prova')
    assert any('parallele' in x for x in brutte), 'il verificatore non vede le quinte parallele'
    canto2 = [(0, midi('G5'), 24)]
    contro2 = [(0, midi('F5'), 24)]                               # seconda sul tempo forte
    assert verifica(canto2, contro2, ['Eb'], 'prova'), 'il verificatore non vede la dissonanza'
    contro3 = [(0, midi('C5'), 12)]
    canto3 = [(0, midi('Eb5'), 12)]                               # terza minore: va bene
    assert not verifica(canto3, contro3, ['Eb'], 'prova')


# ---------------------------------------------------------------- accompagnamento minimo
def voicing(accordo: str, base: int = 58) -> list[int]:
    out = []
    for pc in ACCORDI[accordo][1]:
        m = base + (pc - base) % 12
        out.append(m)
    return sorted(out)


def accompagnamento(accordi: list[str]):
    basso, controtempi, pedale = [], [], []
    for b, spec in enumerate(accordi):
        t0 = b * BATT
        parti = accordi_battuta(spec)
        for t in (t0, t0 + 24):
            basso.append((t, midi(ACCORDI[accordo_a(accordi, t)][0]), 10))
        for t in (t0 + 12, t0 + 36):
            controtempi.append((t, voicing(accordo_a(accordi, t)), 8))
        lung = BATT // len(parti)
        for i, a in enumerate(parti):
            pedale.append((t0 + i * lung, voicing(a, 55)[:2], lung))
    return basso, controtempi, pedale


# ---------------------------------------------------------------- MIDI
def _ql(x: int) -> Fraction:
    return Fraction(x, T)


def parte(nome: str, programma: int, strumento_cls, note: list, velocita: int, con_tempo=False) -> m21.stream.Part:
    p = m21.stream.Part()
    p.partName = nome
    s = strumento_cls()
    s.midiProgram = programma
    p.insert(0, s)
    if con_tempo:
        p.insert(0, m21.tempo.MetronomeMark(number=BPM))
        p.insert(0, m21.meter.TimeSignature('4/4'))
    for t, altezza, d in note:
        if altezza is None:
            continue
        if isinstance(altezza, list):
            el = m21.chord.Chord([nome_m21(x) for x in altezza], quarterLength=_ql(d))
        else:
            el = m21.note.Note(nome_m21(altezza), quarterLength=_ql(d))
        el.volume.velocity = velocita
        p.insert(_ql(t), el)
    return p


# colori d'orchestra: (nome, programma GM, classe, battute (1-16), trasposizione in semitoni, velocita')
COLORI_I = [
    ('Ottavino (colore)', 72, m21.instrument.Piccolo, {9, 10, 11, 12, 13, 14, 19, 20, 21}, 12, 62),
    ('Oboe (colore)', 68, m21.instrument.Oboe, {6, 7, 8, 15, 16, 17, 18}, 0, 66),
]
COLORI_II = [
    ('Oboe (canto)', 68, m21.instrument.Oboe, set(range(1, 9)), 0, 70),
    ('Ottavino (colore)', 72, m21.instrument.Piccolo, set(range(9, 17)), 12, 60),
]


COLORI_G = [
    ('Flauto I (canto)', 73, m21.instrument.Flute, set(range(1, 22)), 0, 66),
    ('Ottavino (canto)', 72, m21.instrument.Piccolo, set(range(1, 22)), 12, 58),
    ('Oboe (canto)', 68, m21.instrument.Oboe, set(range(1, 22)), 0, 62),
    ('Sax contralto (canto)', 65, m21.instrument.AltoSaxophone, set(range(1, 22)), 0, 62),
]


def nelle_battute(ev: list[Evento], battute: set[int], trasp: int) -> list[Evento]:
    return [(t, None if p is None else p + trasp, d) for t, p, d in ev if (t // BATT + 1) in battute]


def scrivi_midi(nome_file: str, canto: list[Evento], contro: list[Evento], accordi: list[str],
                colori: list, extra: list | None = None) -> Path:
    basso, controtempi, pedale = accompagnamento(accordi)
    sc = m21.stream.Score()
    sc.insert(0, parte('Clarinetto I (canto)', 71, m21.instrument.Clarinet, canto, 88, con_tempo=True))
    for nome_c, prog, cls, battute, trasp, vel in colori:
        sc.insert(0, parte(nome_c, prog, cls, nelle_battute(canto, battute, trasp), vel))
    for nome_x, prog, cls, ev, vel in (extra or []):
        sc.insert(0, parte(nome_x, prog, cls, ev, vel))
    sc.insert(0, parte('Euphonium (controcanto)', 57, m21.instrument.Trombone, contro, 76))
    sc.insert(0, parte('Clarinetti II-III (pedale)', 71, m21.instrument.Clarinet, pedale, 40))
    sc.insert(0, parte('Corni (controtempi)', 60, m21.instrument.Horn, controtempi, 52))
    sc.insert(0, parte('Tuba (basso)', 58, m21.instrument.Tuba, basso, 70))
    USCITA.mkdir(exist_ok=True)
    fp = USCITA / nome_file
    sc.write('midi', fp=fp)
    return fp


# ---------------------------------------------------------------- pagina di ascolto
def scrivi_html(sezioni: list[tuple[str, str, Path, str]]) -> Path:
    blocchi = []
    for titolo, descr, mid, testo in sezioni:
        b64 = base64.b64encode(mid.read_bytes()).decode('ascii')
        blocchi.append(f"""<section><h2>{titolo}</h2><p>{descr}</p>
<midi-player src="data:audio/midi;base64,{b64}" sound-font></midi-player>
<pre>{testo}</pre></section>""")
    html = f"""<!doctype html><html lang="it"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Marcia sinfonica: ascolta i canti (prototipo)</title>
<style>
body{{font:16px/1.5 system-ui,sans-serif;max-width:860px;margin:32px auto;padding:0 16px;color:#1f1b16;background:#f7f3ec}}
h1{{font-size:28px;margin:0 0 4px}} h2{{margin:28px 0 4px;font-size:20px}}
section{{background:#fff;border:1px solid #e3d9ca;border-radius:10px;padding:14px 18px;margin:16px 0}}
midi-player{{display:block;width:100%}} pre{{font-size:12px;white-space:pre-wrap;color:#6b6257}}
</style></head><body>
<h1>Marcia sinfonica in Mi bemolle: i canti</h1>
<p>Prototipo da ascoltare: 4/4, &#9833; = 120. Clarinetto I canta, l'euphonium (qui timbro di trombone) fa il controcanto;
sotto solo pedale, controtempi e basso. <strong>Non e' la marcia</strong>: serve a giudicare le melodie.</p>
{''.join(blocchi)}
<script src="https://cdn.jsdelivr.net/combine/npm/tone@14.7.58,npm/@magenta/music@1.23.1/es6/core.js,npm/focus-visible@5,npm/html-midi-player@1.5.0"></script>
</body></html>"""
    fp = USCITA / 'ascolta-i-canti.html'
    fp.write_text(html, encoding='utf-8')
    return fp


def righe_voce(ev: list[Evento], etichetta: str) -> str:
    righe = []
    for b in range(len(ev) and (ev[-1][0] + ev[-1][2]) // BATT):
        parti = []
        for s, p, d in ev:
            if b * BATT <= s < (b + 1) * BATT:
                parti.append('r' if p is None else nome_leggibile(p))
        righe.append(f'{b + 1:>2}: ' + ' '.join(parti))
    return etichetta + '\n' + '\n'.join(righe)


# ---------------------------------------------------------------- main
def main() -> None:
    prova_del_verificatore()
    print('Prova del verificatore: ok (trova quinte parallele e dissonanze note)')
    canto_i, canto_ii = eventi_canto(CANTO_I), eventi_canto(CANTO_II)
    # RITORNELLO del canto I: la 1a volta la battuta 16 e' il finale 1. (dominante, si torna alla battuta 1);
    # la 2a volta (con il controcanto) e' il finale 2. (cadenza piena)
    prima_i = eventi_canto(CANTO_I[:20] + ["F5:36 r:12"])
    arm_prima_i = ARM_I[:20] + ['Bb7']
    canto_ii_var = eventi_canto([orna(b, sc) for b, sc in zip(CANTO_II, SCALA_BATT_II)])
    scale_i = ['Eb'] * 21

    ritmi_risp = [RISPOSTE_I.get(b, [-BATT]) for b in range(1, 22)]
    contro_risp = risolvi(prima_i, eventi_contro(ritmi_risp), arm_prima_i, scale_i)
    contro_i = risolvi(canto_i, eventi_contro(RITMO_CONTRO_I), ARM_I, scale_i)
    contro_ii = risolvi(canto_ii_var, eventi_contro(RITMO_CONTRO_II), ARM_II, SCALE_II)

    rapporto = []
    for nome, c, k, arm in [('Canto I (risposte)', prima_i, contro_risp, arm_prima_i),
                            ('Controcanto I', canto_i, contro_i, ARM_I),
                            ('Controcanto II', canto_ii_var, contro_ii, ARM_II)]:
        d = verifica(c, k, arm, nome)
        rapporto.append(f'{nome}: {len(d)} difetti')
        rapporto += ['   ' + x for x in d]
    print('\n'.join(rapporto))

    testi = {
        'ci': righe_voce(canto_i, 'Canto I') + '\n\n' + righe_voce(contro_risp, 'Risposte (controcanto nel canto I)'),
        'cci': righe_voce(contro_i, 'Controcanto I'),
        'cii': righe_voce(canto_ii, 'Canto II'),
        'ccii': righe_voce(canto_ii_var, 'Canto II variato (semicrome)') + '\n\n' + righe_voce(contro_ii, 'Controcanto II'),
    }
    canto_g = eventi_canto(CANTO_G)
    arm_g = ARM_G
    contro_g = risolvi(canto_g, eventi_contro(RITMO_CONTRO_G), arm_g, SCALE_G)
    squilli = eventi_canto([SQUILLI_G.get(b, 'r:48') for b in range(1, 22)])
    dg = verifica(canto_g, contro_g, arm_g, 'Grandioso')
    print(f'Grandioso: {len(dg)} difetti', *['   ' + x for x in dg], sep='\n')
    m5 = scrivi_midi('05_grandioso.mid', canto_g, contro_g, arm_g, COLORI_G,
                     extra=[('Tromba (squilli)', 56, m21.instrument.Trumpet, squilli, 90)])
    m1 = scrivi_midi('01_canto_I.mid', prima_i, contro_risp, arm_prima_i, COLORI_I)
    m2 = scrivi_midi('02_controcanto_I.mid', canto_i, contro_i, ARM_I, COLORI_I)
    m3 = scrivi_midi('03_canto_II.mid', canto_ii, [(0, None, BATT * 16)], ARM_II, COLORI_II)
    m4 = scrivi_midi('04_controcanto_II.mid', canto_ii_var, contro_ii, ARM_II, COLORI_II)
    html = scrivi_html([
        ('1. Canto I', 'Mi bemolle maggiore, 21 battute: frasi 5+3+5+5+3 (Fibonacci), culmine (Do6) al punto aureo, battuta 14. VENTOSO: entrate sul levare, raggruppamenti 3+3+2 che slittano sul 4/4, note lunghe che respirano e raffiche di sestine che salgono e scendono. 1a volta del ritornello (finale 1.). Il controcanto risponde solo dove il canto respira (bb. 5 e 8). Ottavino e oboe colorano.', m1, testi['ci']),
        ('2. Controcanto I', '2a volta del ritornello: lo stesso canto con il controcanto sempre presente e il finale 2. (cadenza piena).', m2, testi['cci']),
        ('3. Canto II', 'Una melodia da cantare: nel Do minore una frase larga (Sol-Do-Re-Mi b, poi il Fa, la napoletana, il respiro), poi la fanfara cantabile in La bemolle maggiore. Oboe e ottavino colorano.', m3, testi['cii']),
        ('4. Controcanto II', 'La stessa melodia VARIATA: i clarinetti la ornano con le semicrome (gruppetti) e il controcanto sta sotto in note lunghe.', m4, testi['ccii']),
        ('5. Grandioso', 'Il richiamo puntuale del canto I (la frase A, 5 battute) che MODULA: Mi bemolle, poi MI MAGGIORE (la napoletana diventata tonalita\'), poi di nuovo Mi bemolle con il culmine Do6 e la cadenza. Squilli di tromba dove il canto respira.', m5, righe_voce(contro_g, 'Controcanto del Grandioso')),
    ])
    print('Scritti:', ', '.join(p.name for p in (m1, m2, m3, m4, m5, html)))


if __name__ == '__main__':
    main()
