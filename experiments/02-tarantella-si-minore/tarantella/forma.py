"""Forma della tarantella: sezioni, ripetizioni scritte per esteso e parti strumentali.

Unità di tempo: la semicroma (1/16). Una battuta di 6/8 vale 12 semicrome = 6 crome.
Ogni parte è una lista di battute; ogni battuta è una lista di `Ev` che sommano 12.
"""
from __future__ import annotations

from dataclasses import dataclass

from . import materiali as mat
from .scala import LETTERE, Altezza, midi

BATTUTA = 12
STRUMENTI = ['Fl1', 'Fl2', 'Mand1', 'Mand2', 'Acc_md', 'Acc_ms', 'Tamb']


@dataclass(frozen=True)
class Ev:
    altezze: tuple[Altezza, ...] = ()  # vuoto = pausa
    durata: int = 0                    # in semicrome
    velocita: int = 80
    corona: bool = False
    percussione: bool = False          # colpo di tamburello (senza altezza)

    @property
    def pausa(self) -> bool:
        return not self.altezze and not self.percussione


@dataclass(frozen=True)
class Sezione:
    nome: str
    prima: int       # prima battuta (1-based)
    ultima: int
    tonalita: str
    dinamica: str    # segno scritto sul Flauto 1 ('mp' 'mf' 'f' 'ff')


VEL = {'mp': 66, 'mf': 80, 'f': 96, 'ff': 108}


def pausa(d: int) -> Ev:
    return Ev(durata=d)


def _verifica(battute: list[list[Ev]], nome: str) -> None:
    for i, b in enumerate(battute, start=1):
        if sum(e.durata for e in b) != BATTUTA:
            raise ValueError(f"{nome}: battuta {i} non vale 12 semicrome")


# ---------- Scontri: seconde minori e settime maggiori tra note che suonano insieme ----------

def _scontro(x: int, y: int) -> bool:
    return abs(x - y) % 12 in (1, 11)


def _classi_accordo(accordo: str) -> list[int]:
    """Classi di altezza (midi % 12) delle note dell'accordo, basso compreso."""
    a = mat.ACCORDI[accordo]
    return [midi(x) % 12 for x in list(a['destra']) + list(a['basso'])]


def _terza_per(accordo: str):
    """Flauto 2: la terza diatonica sopra la melodia, ma mai a un semitono da una nota dell'accordo.
    Ordine di preferenza: terza; La naturale -> La# (sull'accordo di Fa# maggiore); quarta."""
    classi = _classi_accordo(accordo)

    def scegli(a: Altezza) -> Altezza:
        candidati = [(a[0] + 2, 0)]
        if LETTERE[(a[0] + 2) % 7] == ('A', 0):
            candidati.append((a[0] + 2, 1))
        candidati.append((a[0] + 3, 0))
        for c in candidati:
            if not any(_scontro(midi(c), k) for k in classi):
                return c
        return candidati[-1]
    return scegli


def _senza_scontri(doppie: list[Ev], melodie: list[list[Ev]]) -> list[Ev]:
    """Mandolino 2: toglie l'accordo di una croma se la melodia, in quel momento, sta a un semitono."""
    sonanti = {}  # semicroma -> midi sonanti
    for voce in melodie:
        t = 0
        for ev in voce:
            for t2 in range(t, t + ev.durata):
                sonanti.setdefault(t2, []).extend(midi(a) for a in ev.altezze)
            t += ev.durata
    out, t = [], 0
    for ev in doppie:
        if ev.altezze and any(_scontro(midi(a), m) for t2 in range(t, t + ev.durata)
                              for a in ev.altezze for m in sonanti.get(t2, [])):
            out.append(pausa(ev.durata))
        else:
            out.append(ev)
        t += ev.durata
    return out


# ---------- Costruttori delle singole battute ----------

def _melodia(testo: str, vel: int, trasforma=None) -> list[Ev]:
    out = []
    for alt, d in mat.leggi_battuta(testo):
        if alt is None:
            out.append(pausa(2 * d))
        else:
            out.append(Ev((trasforma(alt) if trasforma else alt,), 2 * d, vel))
    return out


def _tremolo(testo: str, vel: int) -> list[Ev]:
    """Mandolino: ogni nota lunga è ripetuta a crome (il tremolo scritto per esteso)."""
    out = []
    for alt, d in mat.leggi_battuta(testo):
        if alt is None:
            out.append(pausa(2 * d))
        else:
            out += [Ev((alt,), 2, vel) for _ in range(d)]
    return out


def _doppie(accordo: str, vel: int) -> list[Ev]:
    """Mandolino 2: accordi di due note sui tempi deboli (crome 2, 3, 5, 6)."""
    dop = tuple(mat.ACCORDI[accordo]['doppie'])
    return [pausa(2), Ev(dop, 2, vel), Ev(dop, 2, vel), pausa(2), Ev(dop, 2, vel), Ev(dop, 2, vel)]


def _basso(accordo: str, vel: int) -> list[Ev]:
    """Mano sinistra staccata: radice sul 1 e quinta sul 4 (una croma ciascuna), 'bum-ciaf'.
    Le note brevi non restano sotto i passaggi della melodia."""
    radice, quinta = mat.ACCORDI[accordo]['basso']
    return [Ev((radice,), 2, vel), pausa(4), Ev((quinta,), 2, vel), pausa(4)]


def _destra(accordo: str, vel: int) -> list[Ev]:
    """Mano destra: un colpo d'accordo di una croma sul 4."""
    return [pausa(6), Ev(tuple(mat.ACCORDI[accordo]['destra']), 2, vel), pausa(4)]


def _tamburello(tipo: str, vel: int) -> list[Ev]:
    colpo = lambda d, v: Ev(durata=d, velocita=v, percussione=True)
    forte, piano = min(127, vel + 22), vel - 10
    if tipo == 'N':   # X . x x . x
        return [colpo(2, forte), pausa(2), colpo(2, piano), colpo(2, piano), pausa(2), colpo(2, piano)]
    if tipo == 'F':   # X x x X x x   (riempimento a fine frase)
        return [colpo(2, forte), colpo(2, piano), colpo(2, piano),
                colpo(2, forte - 12), colpo(2, piano), colpo(2, piano)]
    if tipo == 'R':   # rullo a semicrome, accento sul 1 e sul 4
        return [colpo(1, forte if i in (0, 6) else piano) for i in range(12)]
    if tipo == 'H':   # colpo finale
        return [colpo(2, forte), pausa(10)]
    raise ValueError(tipo)


def _tamb_tipo(sezione: str, k: int, n: int) -> str:
    """Schema del tamburello: base N, riempimento F alle battute 4 e 8, rullo R al culmine."""
    if sezione.startswith('B') and k in (7, 8):
        return 'R'
    if sezione == 'Coda':
        return 'R' if k == 1 else 'H'
    if sezione == 'Intro':
        return 'N'
    return 'F' if k % 4 == 0 else 'N'


# ---------- Piano delle sezioni ----------
# (nome, tonalità, dinamica, giro, melodia, battute con Flauto 2)
TUTTE = {1, 2, 3, 4, 5, 6, 7, 8}
PIANO = [
    ('A',    'Si minore',  'mf', mat.GIRO_A, mat.MELODIA_A, set()),
    ('A bis', 'Si minore', 'mf', mat.GIRO_A, mat.MELODIA_A, {5, 6, 7, 8}),
    ('B',    'Si minore',  'f',  mat.GIRO_B, mat.MELODIA_B, {5, 6, 7, 8}),
    ('B bis', 'Si minore', 'f',  mat.GIRO_B, mat.MELODIA_B, TUTTE),
    ('C',    'La maggiore', 'mf', mat.GIRO_C, mat.MELODIA_C, TUTTE),
    ('C bis', 'La maggiore', 'mf', mat.GIRO_C, mat.MELODIA_C, TUTTE),
    ("A'",   'Si minore',  'f',  mat.GIRO_A, mat.MELODIA_A, TUTTE),
]


def componi() -> tuple[dict[str, list[list[Ev]]], list[Sezione]]:
    parti: dict[str, list[list[Ev]]] = {s: [] for s in STRUMENTI}
    sezioni: list[Sezione] = []

    def aggiungi(nome: str, tonalita: str, dinamica: str, k: int, n: int, accordo: str,
                 melodia: str | None, con_fl2: bool, mand1_testo: str | None = None) -> None:
        v = VEL[dinamica]
        fl1 = _melodia(melodia, v) if melodia else [pausa(BATTUTA)]
        fl2 = _melodia(melodia, v - 8, _terza_per(accordo)) if (melodia and con_fl2) else [pausa(BATTUTA)]
        testo_m1 = mand1_testo or melodia
        m1 = _tremolo(testo_m1, v - 8) if testo_m1 else [pausa(BATTUTA)]
        parti['Fl1'].append(fl1)
        parti['Fl2'].append(fl2)
        parti['Mand1'].append(m1)
        parti['Mand2'].append(_senza_scontri(_doppie(accordo, v - 14), [fl1, fl2, m1])
                              if nome != 'Intro' or k == 2 else [pausa(BATTUTA)])
        parti['Acc_md'].append(_destra(accordo, v - 12) if nome != 'Intro' or k == 2 else [pausa(BATTUTA)])
        parti['Acc_ms'].append(_basso(accordo, v - 6) if nome != 'Intro' or k == 2 else [pausa(BATTUTA)])
        parti['Tamb'].append(_tamburello(_tamb_tipo(nome, k, n), v))

    battuta = 0

    def sezione(nome: str, tonalita: str, dinamica: str, n: int) -> None:
        nonlocal battuta
        sezioni.append(Sezione(nome, battuta + 1, battuta + n, tonalita, dinamica))

    # Introduzione: battuta 1 solo tamburello, battuta 2 mandolini e fisarmonica con la cellula
    sezione('Intro', 'Si minore', 'mp', 2)
    aggiungi('Intro', 'Si minore', 'mp', 1, 2, 'Bm', None, False)
    aggiungi('Intro', 'Si minore', 'mp', 2, 2, 'Bm', None, False, mand1_testo=mat.CELLULA)
    battuta += 2

    for nome, tonalita, dinamica, giro, melodia, fl2 in PIANO:
        sezione(nome, tonalita, dinamica, 8)
        for k in range(1, 9):
            aggiungi(nome, tonalita, dinamica, k, 8, giro[k - 1], melodia[k - 1], k in fl2)
        battuta += 8

    # Coda: la cellula sale di un'ottava e si chiude sull'accordo di Si minore
    sezione('Coda', 'Si minore', 'ff', 2)
    aggiungi('Coda', 'Si minore', 'ff', 1, 2, 'Bm', mat.CODA[0], True)
    k = 2
    v = VEL['ff']
    parti['Fl1'].append([Ev(((1, 0),), BATTUTA, v, corona=True)])
    parti['Fl2'].append([Ev(((3, 0),), BATTUTA, v - 8, corona=True)])
    parti['Mand1'].append([Ev(((1, 0),), 2, v - 8) for _ in range(6)])
    parti['Mand2'].append([Ev(tuple(mat.ACCORDI['Bm']['doppie']), BATTUTA, v - 14, corona=True)])
    parti['Acc_md'].append([Ev(tuple(mat.ACCORDI['Bm']['destra']), BATTUTA, v - 12, corona=True)])
    parti['Acc_ms'].append([Ev((mat.ACCORDI['Bm']['basso'][0],), BATTUTA, v - 6, corona=True)])
    parti['Tamb'].append(_tamburello('H', v))
    battuta += 2

    for nome, battute in parti.items():
        _verifica(battute, nome)
    return parti, sezioni
