"""Marcia sinfonica in Mi bemolle: prima stesura completa (introduzione, canti, controcanti, intermezzo, grandioso).

Uso:  python componi.py
Scrive: marcia_sinfonica.mid (suono reale), marcia_sinfonica.musicxml (partitura in tonalita' di scrittura),
        parti/NN_nome.musicxml (le 21 parti staccate), marcia-sinfonica-ars-algo.html (anteprima).
I canti, i controcanti e le armonie vengono da prototipo_canti.py (gia' ascoltato e approvato);
qui si aggiungono l'introduzione e l'intermezzo e si orchestra tutto su 21 parti.
Il ritornello e' SCRITTO ESTESO (1a e 2a volta una dopo l'altra): 111 battute eseguite.
Unita' di tempo: 12 tick per semiminima, 48 per battuta.
"""
from __future__ import annotations

import base64
from pathlib import Path

import music21 as m21

import prototipo_canti as P
from prototipo_canti import ACCORDI, BATT, T, accordi_battuta, accordo_a, eventi_canto, eventi_contro, midi, risolvi

CARTELLA = Path(__file__).resolve().parent
TITOLO = 'Amarena'
SOTTOTITOLO = 'marcia sinfonica in Mi bemolle per banda (21 parti)'
AUTORE = 'ars-algorithmica · esperimento 05 (Python + music21)'

# ---------------------------------------------------------------- strumenti
# chiave: (nome, abbreviazione, classe, programma GM, intervallo di scrittura, frecce della tonalita' scritta, chiave, estensione reale (MIDI))
STRUMENTI = {
    'Ott':  ('Ottavino', 'Ott.', m21.instrument.Piccolo, 72, '-P8', -3, 'sol', (74, 108)),
    'Fl':   ('Flauto I', 'Fl. I', m21.instrument.Flute, 73, 'P1', -3, 'sol', (60, 96)),
    'Ob':   ('Oboe', 'Ob.', m21.instrument.Oboe, 68, 'P1', -3, 'sol', (58, 91)),
    'Cl1':  ('Clarinetto I in Si♭', 'Cl. I', m21.instrument.Clarinet, 71, 'M2', -1, 'sol', (50, 94)),
    'Cl2':  ('Clarinetto II in Si♭', 'Cl. II', m21.instrument.Clarinet, 71, 'M2', -1, 'sol', (50, 94)),
    'Cl3':  ('Clarinetto III in Si♭', 'Cl. III', m21.instrument.Clarinet, 71, 'M2', -1, 'sol', (50, 94)),
    'SaxA': ('Sax contralto in Mi♭', 'Sax A.', m21.instrument.AltoSaxophone, 65, 'M6', 0, 'sol', (49, 80)),
    'SaxT': ('Sax tenore in Si♭', 'Sax T.', m21.instrument.TenorSaxophone, 66, 'M9', -1, 'sol', (44, 75)),
    'SaxB': ('Sax baritono in Mi♭', 'Sax Bar.', m21.instrument.BaritoneSaxophone, 67, 'M13', 0, 'sol', (37, 68)),
    'Tr':   ('Tromba in Si♭', 'Tr.', m21.instrument.Trumpet, 56, 'M2', -1, 'sol', (52, 84)),
    'Cr1':  ('Corno I in Fa', 'Cr. I', m21.instrument.Horn, 60, 'P5', -2, 'sol', (35, 77)),
    'Cr2':  ('Corno II in Fa', 'Cr. II', m21.instrument.Horn, 60, 'P5', -2, 'sol', (35, 77)),
    'Cr3':  ('Corno III in Si♭', 'Cr. III', m21.instrument.Horn, 60, 'M2', -1, 'sol', (35, 77)),
    'Cr4':  ('Corno IV in Si♭', 'Cr. IV', m21.instrument.Horn, 60, 'M2', -1, 'sol', (35, 77)),
    'Tb1':  ('Trombone I', 'Tbn. I', m21.instrument.Trombone, 57, 'P1', -3, 'tenore', (40, 72)),
    'Tb2':  ('Trombone II', 'Tbn. II', m21.instrument.Trombone, 57, 'P1', -3, 'fa', (40, 72)),
    'Eu':   ('Euphonium in Si♭', 'Euph.', m21.instrument.Trombone, 57, 'M9', -1, 'sol', (34, 72)),
    'Tu':   ('Tuba', 'Tuba', m21.instrument.Tuba, 58, 'P1', -3, 'fa', (28, 65)),
    'Tam':  ('Tamburo', 'Tamb.', m21.instrument.SnareDrum, None, None, None, 'perc', None),
    'Gc':   ('Grancassa', 'Gr. c.', m21.instrument.BassDrum, None, None, None, 'perc', None),
    'Pi':   ('Piatti', 'Piatti', m21.instrument.CrashCymbals, None, None, None, 'perc', None),
}
CHIAVI = list(STRUMENTI)

NOMI_B = ['C', 'D-', 'D', 'E-', 'E', 'F', 'G-', 'G', 'A-', 'A', 'B-', 'B']
NOMI_D = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

Ev = tuple[int, int, int, int]       # (tick, altezza MIDI [0 = colpo di percussione], durata, velocita')


# ---------------------------------------------------------------- mattoni dell'orchestrazione
def da_canto(ev, trasp: int, vel: int, bars: set[int] | None = None, hi: int | None = None) -> list[Ev]:
    out = []
    for t, p, d in ev:
        if p is None or (bars is not None and (t // BATT + 1) not in bars):
            continue
        m = p + trasp
        while hi is not None and m > hi:
            m -= 12
        out.append((t, m, d, vel))
    return out


def lega(arm: list[str], voci: list[tuple[int, int]], attivo, vel: int) -> list[list[Ev]]:
    """Note tenute (una per accordo) che si muovono per il cammino piu' corto; ogni voce prende un suono diverso dell'accordo."""
    prec = [(lo + hi) // 2 for lo, hi in voci]
    out = [[] for _ in voci]
    for b, spec in enumerate(arm):
        parti = accordi_battuta(spec)
        lung = BATT // len(parti)
        for i, a in enumerate(parti):
            pcs = list(ACCORDI[a][1])
            libere = list(pcs)
            for v, (lo, hi) in enumerate(voci):
                ammessi = libere or pcs
                cand = [m for m in range(lo, hi + 1) if m % 12 in ammessi]
                m = min(cand, key=lambda x: abs(x - prec[v]))
                if m % 12 in libere:
                    libere.remove(m % 12)
                prec[v] = m
                if attivo(v, b):
                    out[v].append((b * BATT + i * lung, m, lung, vel))
    return out


def quattro_voci(a: str) -> list[int]:
    ps = sorted(55 + ((pc - 55) % 12) for pc in ACCORDI[a][1])
    if len(ps) == 3:
        ps.append(ps[0] + 12)
    return ps


def basso(arm: list[str], vel: int) -> tuple[list[Ev], list[Ev]]:
    tu, sb = [], []
    for b in range(len(arm)):
        for h in (0, 24):
            t = b * BATT + h
            m = midi(ACCORDI[accordo_a(arm, t)][0])
            tu.append((t, m, 12, vel))
            sb.append((t, m + 12, 12, vel - 8))
    return tu, sb


def controtempi(arm: list[str], vel: int) -> dict[str, list[Ev]]:
    out = {k: [] for k in ('Cr1', 'Cr2', 'Cr3', 'Cr4')}
    for b in range(len(arm)):
        for h in (12, 36):
            t = b * BATT + h
            ps = quattro_voci(accordo_a(arm, t))
            for k, m in zip(('Cr4', 'Cr3', 'Cr2', 'Cr1'), ps):
                out[k].append((t, m, 6, vel))
    return out


def tenute_corni(arm: list[str], vel: int) -> dict[str, list[Ev]]:
    out = {k: [] for k in ('Cr1', 'Cr2', 'Cr3', 'Cr4')}
    for b, spec in enumerate(arm):
        parti = accordi_battuta(spec)
        lung = BATT // len(parti)
        for i, a in enumerate(parti):
            for k, m in zip(('Cr4', 'Cr3', 'Cr2', 'Cr1'), quattro_voci(a)):
                out[k].append((b * BATT + i * lung, m, lung, vel))
    return out


def _rullo(t0: int, da: int, a: int, v0: int, v1: int) -> list[Ev]:
    """Rullo di semicrome da tick `da` a tick `a` della battuta, in crescendo da v0 a v1."""
    n = (a - da) // 3
    return [(t0 + da + 3 * k, 0, 3, v0 + (v1 - v0) * k // max(1, n - 1)) for k in range(n)]


def _marcia(t0: int, v: int) -> list[Ev]:
    return [(t0 + h + o, 0, d, v - dv) for h in (0, 24) for o, d, dv in ((0, 6, 0), (6, 6, 14), (12, 12, 6))]


def _controtempo(t0: int, v: int) -> list[Ev]:
    """Sui tempi 2 e 4: due semicrome e una croma (il rullante marca il controtempo, non il battere)."""
    return [(t0 + h + o, 0, d, v - dv) for h in (12, 36) for o, d, dv in ((0, 3, 0), (3, 3, 8), (6, 6, 0))]


def percussioni(stile: str, n: int) -> tuple[list[Ev], list[Ev], list[Ev]]:
    """Le percussioni cambiano con la sezione (tamburo, grancassa, piatti):
    - intro: fanfara (cassa sui tempi forti, piatti agli attacchi, rullo sulla dominante);
    - canti I e II (1a volta): niente rullante, solo la cassa in battere con la tuba; rullante solo nei respiri e nei finali;
    - canti (2a volta): la cassa con la tuba e il rullante sul controtempo, che si fa piu' fitto nella variazione;
    - intermezzo: nessun ritmo, solo un rullo che cresce sotto il ponte;
    - grandioso: la cassa sul primo tempo, i piatti sugli altri tre, con qualche controtempo di cassa e piatti."""
    tam, gc, pi = [], [], []
    for b in range(n):
        t0, nb = b * BATT, b + 1
        if stile == 'intro':
            if nb <= 6:
                gc += [(t0, 0, 12, 100), (t0 + 24, 0, 12, 88)]
            if nb <= 4:
                tam += _marcia(t0, 96) if nb % 2 else [(t0 + 12, 0, 12, 90), (t0 + 24, 0, 12, 90), (t0 + 36, 0, 12, 96)]
            elif nb <= 6:
                tam += _controtempo(t0, 92)
            elif nb == 7:
                tam += _rullo(t0, 0, 48, 70, 100)
                gc.append((t0, 0, 12, 100))
            else:
                tam += _rullo(t0, 0, 36, 100, 110)
            if nb in (1, 5, 7):
                pi.append((t0, 0, 12, 100))
        elif stile in ('c1a', 'c1b'):
            f = stile == 'c1b'
            gc += [(t0, 0, 12, 76 if f else 58), (t0 + 24, 0, 12, 64 if f else 48)]
            if nb in (4, 8, 12):
                tam += [(t0 + 36, 0, 6, 56), (t0 + 42, 0, 6, 64)]          # breve richiamo nel respiro
            elif nb == 13:
                tam += _rullo(t0, 0, 36, 30, 84)                             # il rullo prepara il punto aureo
            elif f and 9 <= nb <= 12:
                tam += _controtempo(t0, 54)
            elif nb == 21:
                tam += [(t0 + 36, 0, 3, 70), (t0 + 39, 0, 3, 76), (t0 + 42, 0, 6, 86)] if stile == 'c1a' else [(t0, 0, 12, 90)]
            if nb == 14:
                pi.append((t0, 0, 12, 78))                                   # piatto sul culmine
            if nb == 21 and f:
                pi.append((t0, 0, 12, 90))
        elif stile == 'inter':
            if 5 <= nb <= 8:
                tam += _rullo(t0, 0, 48, 18 + 10 * (nb - 5), 28 + 14 * (nb - 5))
            if nb == 8:
                pi.append((t0 + 36, 0, 12, 50))
        elif stile in ('c2a', 'c2b'):
            f = stile == 'c2b'
            parte_b = nb >= 9
            gc += [(t0, 0, 12, (72 if f else 54) if parte_b else (56 if f else 42)),
                   (t0 + 24, 0, 12, (60 if f else 46) if parte_b else (46 if f else 36))]
            if nb in (4, 8):
                tam += [(t0 + 36, 0, 6, 52), (t0 + 42, 0, 6, 60)]
            elif nb == 16:
                tam += [(t0 + 24, 0, 6, 60), (t0 + 30, 0, 6, 66), (t0 + 36, 0, 3, 72), (t0 + 39, 0, 3, 76), (t0 + 42, 0, 6, 88)] \
                    if stile == 'c2a' else [(t0, 0, 12, 90)]
            elif parte_b:
                tam += _marcia(t0, 84 if f else 62)
            elif f:
                tam += _controtempo(t0, 64)
            if nb in (9, 13) or (nb == 16 and f):
                pi.append((t0, 0, 12, 84 if f else 62))
        elif stile == 'gran':
            if nb == 21:
                tam.append((t0, 0, 12, 112))
                gc.append((t0, 0, 12, 112))
                pi.append((t0, 0, 12, 112))
                continue
            gc.append((t0, 0, 12, 108))                                       # un colpo di cassa a terra
            if nb % 4 == 0:                                                   # controtempi: piatto e cassa fuori dal battere
                pi += [(t0 + 12, 0, 12, 92), (t0 + 24, 0, 6, 80), (t0 + 36, 0, 12, 96)]
                gc.append((t0 + 30, 0, 6, 92))
            else:
                pi += [(t0 + 12, 0, 12, 90), (t0 + 24, 0, 12, 84), (t0 + 36, 0, 12, 96)]   # tre di piatti a completare
            if nb in (8, 16):
                tam += _rullo(t0, 24, 48, 50, 100)
            elif nb == 20:
                tam += _rullo(t0, 0, 48, 70, 112)
            elif nb % 2 == 0:
                tam += _controtempo(t0, 80)
            else:
                tam += [(t0 + 12, 0, 12, 82), (t0 + 36, 0, 12, 88)]
    return tam, gc, pi


def unisci(*liste: list[Ev]) -> list[Ev]:
    return sorted(e for l in liste for e in l)


# ---------------------------------------------------------------- sezioni
class Sezione:
    def __init__(self, nome: str, dinamica: str, arm: list[str], sharp: set[int] = frozenset()):
        self.nome, self.dinamica, self.arm, self.sharp = nome, dinamica, arm, set(sharp)
        self.n = len(arm)
        self.lettera = ''
        self.parti: dict[str, list[Ev]] = {k: [] for k in CHIAVI}
        self.canto: list = []        # eventi (t, p, d) del canto e del controcanto, per la verifica
        self.contro: list = []


def sez_canto(nome, dinamica, arm, canto, contro, col, vel, stile, tr=None, sharp=frozenset()) -> Sezione:
    s = Sezione(nome, dinamica, arm, sharp)
    s.canto, s.contro = canto, contro
    n, p = s.n, s.parti
    p['Cl1'] = da_canto(canto, 0, vel)
    p['SaxA'] = da_canto(canto, -12, vel - 12)
    for k, (bars, tr_) in col.items():
        p[k] = da_canto(canto, tr_, vel - 12, bars, hi=STRUMENTI[k][7][1])
    if tr is not None:
        p['Tr'] = tr
    battute_contro = {t // BATT for t, q, d in contro if q}
    for k, trasp in (('Eu', -12), ('Tb1', 0), ('SaxT', 0)):      # l'euphonium canta il controcanto un'ottava sotto (la sua zona comoda)
        p[k] = da_canto(contro, trasp, vel - 6)
    # armonia: oboe (dove non canta), clarinetti II-III
    ob_attivo = set(range(1, n + 1)) - (col['Ob'][0] if 'Ob' in col else set())
    a, b_, c = lega(arm, [(57, 68), (57, 68), (53, 64)], lambda v, b: v != 0 or (b + 1) in ob_attivo, vel - 24)
    if 'Ob' not in col or ob_attivo:
        p['Ob'] = unisci(p['Ob'], a)
    p['Cl2'], p['Cl3'] = b_, c
    # dove il controcanto tace (1a volta) gli ottoni gravi e il tenore tengono l'armonia
    assenti = set(range(n)) - battute_contro
    tb2, tb1, eu, sx = lega(arm, [(40, 51), (47, 58), (50, 61), (55, 66)], lambda v, b: v == 0 or b in assenti, vel - 30)
    p['Tb2'], p['Tb1'], p['Eu'], p['SaxT'] = (unisci(p['Tb2'], tb2), unisci(p['Tb1'], tb1), unisci(p['Eu'], eu),
                                              unisci(p['SaxT'], sx))
    p.update(controtempi(arm, vel - 22))
    p['Tu'], p['SaxB'] = basso(arm, vel)
    p['Tam'], p['Gc'], p['Pi'] = percussioni(stile, n)
    return s


# ---------------------------------------------------------------- introduzione (8 battute, Mi bemolle, fanfara)
INTRO_ARM = ['Eb', 'Ab/Eb', 'Cm', 'Cm/G', 'Ab', 'Fm', 'Bb7', 'Bb7']
INTRO = [
    "Eb5:12 G5:12 Bb5:24",            # 1  Eb      la cellula (Mi b-Sol-Si b) in arpeggio: il richiamo
    "Ab5:18 G5:6 Eb5:12 Bb4:12",      # 2  Ab/Eb
    "C5:12 Eb5:12 G5:12 C6:12",       # 3  Cm      stesso gesto sul relativo
    "Bb5:18 Ab5:6 G5:24",             # 4  Cm/G    mezza cadenza sul Sol
    "Ab5:12 C6:12 Eb6:24",            # 5  Ab      sale: la fanfara si apre
    "C6:18 Bb5:6 Ab5:12 F5:12",       # 6  Fm
    "D5:12 F5:12 Ab5:12 D6:12",       # 7  Bb7     arpeggio della dominante (rullo di tamburo)
    "Bb5:36 r:12",                    # 8  Bb7     tenuta: la dominante prepara l'ingresso del canto
]


def sez_intro() -> Sezione:
    s = Sezione('Introduzione', 'ff', INTRO_ARM)
    mel = eventi_canto(INTRO)
    s.canto = mel
    p, vel = s.parti, 100
    for k, trasp in (('Tr', 0), ('Cl1', 0), ('Fl', 0), ('Ott', 12), ('Ob', 0), ('SaxA', -12)):
        p[k] = da_canto(mel, trasp, vel - (0 if k == 'Tr' else 8), hi=STRUMENTI[k][7][1])
    p['Cl2'], p['Cl3'] = lega(INTRO_ARM, [(57, 68), (50, 61)], lambda v, b: True, vel - 20)
    tb2, tb1, eu, sx = lega(INTRO_ARM, [(40, 51), (47, 58), (50, 61), (55, 66)], lambda v, b: True, vel - 16)
    p['Tb2'], p['Tb1'], p['Eu'], p['SaxT'] = tb2, tb1, eu, sx
    p.update(tenute_corni(INTRO_ARM, vel - 12))
    p['Tu'], p['SaxB'] = basso(INTRO_ARM, vel)
    p['Tam'], p['Gc'], p['Pi'] = percussioni('intro', 8)
    return s


# ---------------------------------------------------------------- intermezzo (8 battute: Mi b -> Si b con napoletana Do b -> Do min)
INTER_ARM = ['Eb', 'Bb', 'Cb6', 'Bb7', 'Gm', 'Bb', 'Cm', 'G7']
INTER = [
    "Bb5:24 G5:12 Eb5:12",            # 1  Eb
    "F5:18 D5:6 Bb4:12 D5:12",        # 2  Bb      si e' arrivati in Si b maggiore
    "Gb5:18 Eb5:6 B4:24",             # 3  Cb6     la napoletana (Do b = Si) in primo rivolto
    "D5:18 F5:6 Ab5:24",              # 4  Bb7
    "D6:18 Bb5:6 G5:24",              # 5  Gm      il colore si volge al minore
    "D6:18 C6:6 Bb5:24",              # 6  Bb
    "C6:18 Eb6:6 D6:12 C6:12",        # 7  Cm      Do minore: si prepara il canto II
    "B5:18 G5:6 F5:12 D5:12",         # 8  G7      dominante
]


def sez_intermezzo() -> Sezione:
    s = Sezione('Intermezzo', 'mp', INTER_ARM)
    mel = eventi_canto(INTER)
    s.canto = mel
    p, vel = s.parti, 62
    p['Fl'] = da_canto(mel, 0, vel + 4)
    p['Ob'] = da_canto(mel, 0, vel - 2)
    # clarinetto I: arpeggio di terzine sotto la melodia (gesto da "Mattinata primaverile")
    arp = []
    for b, a in enumerate(INTER_ARM):
        pcs = ACCORDI[a][1][:3]
        ton = sorted(58 + ((pc - 58) % 12) for pc in pcs)
        for beat in range(4):
            for k, m in enumerate(ton):
                arp.append((b * BATT + beat * 12 + 4 * k, m, 4, vel - 16 + (6 if b == 7 else 0)))
    p['Cl1'] = arp
    p['Cl2'], p['Cl3'], p['SaxA'] = lega(INTER_ARM, [(57, 68), (50, 61), (50, 61)], lambda v, b: True, vel - 22)
    sx, = lega(INTER_ARM, [(52, 63)], lambda v, b: True, vel - 28)
    p['SaxT'] = sx
    p.update(tenute_corni(INTER_ARM, vel - 26))
    tu, sb = [], []
    for b in range(8):
        t = b * BATT
        m = midi(ACCORDI[INTER_ARM[b]][0])
        tu.append((t, m, 24, vel - 10))
        sb.append((t, m + 12, 24, vel - 18))
        tu.append((t + 24, m, 24, vel - 14))
    p['Tu'], p['SaxB'] = tu, sb
    eu, = lega(INTER_ARM, [(46, 57)], lambda v, b: True, vel - 26)
    p['Eu'] = eu
    p['Tam'], p['Gc'], p['Pi'] = percussioni('inter', 8)
    return s


# ---------------------------------------------------------------- costruzione di tutte le sezioni
def costruisci_sezioni() -> list[Sezione]:
    canto_i, canto_ii = eventi_canto(P.CANTO_I), eventi_canto(P.CANTO_II)
    prima_i = eventi_canto(P.CANTO_I[:20] + ["F5:36 r:12"])
    arm_prima_i = P.ARM_I[:20] + ['Bb7']
    ris = [P.RISPOSTE_I.get(b, [-BATT]) for b in range(1, 22)]
    contro_risp = risolvi(prima_i, eventi_contro(ris), arm_prima_i, ['Eb'] * 21)
    contro_i = risolvi(canto_i, eventi_contro(P.RITMO_CONTRO_I), P.ARM_I, ['Eb'] * 21)
    # canto II: 1a volta (finale 1. sulla dominante di Do minore, con due brevi risposte) e 2a volta variata
    canto_ii_pr = eventi_canto(P.CANTO_II[:15] + ["D5:36 r:12"])
    arm_ii_pr = P.ARM_II[:15] + ['G7']
    ris2 = [[-BATT] for _ in range(16)]
    ris2[3], ris2[15] = [-24, 12, 12], [-24, 12, 12]
    contro_ii_risp = risolvi(canto_ii_pr, eventi_contro(ris2), arm_ii_pr, P.SCALE_II)
    canto_ii_var = eventi_canto([P.orna(b, sc) for b, sc in zip(P.CANTO_II, P.SCALA_BATT_II)])
    contro_ii = risolvi(canto_ii_var, eventi_contro(P.RITMO_CONTRO_II), P.ARM_II, P.SCALE_II)
    canto_g = eventi_canto(P.CANTO_G)
    contro_g = risolvi(canto_g, eventi_contro(P.RITMO_CONTRO_G), P.ARM_G, P.SCALE_G)

    # tromba del Grandioso: sostiene il canto e squilla dove il canto respira
    tr = []
    for b in range(21):
        if (b + 1) in P.SQUILLI_G:
            for t, q, d in canto_g:
                if q is not None and t // BATT == b and (t % BATT) + d <= 24:
                    tr.append((t, q if q <= 80 else q - 12, d, 100))
            for t, q, d in eventi_canto(['r:48'] * b + [P.SQUILLI_G[b + 1]]):
                if q is not None and t >= b * BATT:
                    tr.append((t, q, d, 112))
        else:
            tr += da_canto([e for e in canto_g if e[0] // BATT == b], 0, 100, hi=80)
    tr = sorted(set(tr))

    col_i = {'Ott': ({9, 10, 11, 12, 13, 14, 19, 20, 21}, 12), 'Ob': ({6, 7, 8, 15, 16, 17, 18}, 0)}
    col_ii1 = {'Ob': (set(range(1, 9)), 0), 'Ott': (set(range(9, 17)), 12), 'Fl': (set(range(9, 17)), 0)}
    col_ii2 = {'Ob': (set(range(1, 17)), 0), 'Ott': (set(range(9, 17)), 12), 'Fl': (set(range(1, 17)), 0)}
    col_g = {'Fl': (set(range(1, 22)), 0), 'Ott': (set(range(1, 22)), 12), 'Ob': (set(range(1, 22)), 0)}
    sezioni = [
        sez_intro(),
        sez_canto('Canto I (1a volta)', 'mf', arm_prima_i, prima_i, contro_risp, col_i, 82, 'c1a'),
        sez_canto('Canto I (2a volta: con controcanto)', 'f', P.ARM_I, canto_i, contro_i, col_i, 92, 'c1b'),
        sez_intermezzo(),
        sez_canto('Canto II (1a volta)', 'mf', arm_ii_pr, canto_ii_pr, contro_ii_risp, col_ii1, 84, 'c2a'),
        sez_canto('Canto II (2a volta: variato, con controcanto)', 'f', P.ARM_II, canto_ii_var, contro_ii, col_ii2, 94, 'c2b'),
        sez_canto('Grandioso', 'ff', P.ARM_G, canto_g, contro_g, col_g, 104, 'gran', tr=tr, sharp=set(range(9, 16))),
    ]
    for lettera, sez in zip('ABCDEFG', sezioni):
        sez.lettera = lettera
    return sezioni


# ---------------------------------------------------------------- partitura music21
def _nome_nota(m: int, sharp: bool) -> str:
    return (NOMI_D if sharp else NOMI_B)[m % 12] + str(m // 12 - 1)


def _aggiungi(misura, el, off_tick: int) -> None:
    comps = el.splitAtDurations() if el.duration.type == 'complex' else [el]
    o = off_tick
    for c in comps:
        misura.insert(Fractionq(o), c)
        o += int(c.duration.quarterLength * T)


def Fractionq(t):
    from fractions import Fraction
    return Fraction(t, T)


def _durata(d):
    from fractions import Fraction
    return m21.duration.Duration(Fraction(d, T))


def costruisci_parte(chiave: str, sezioni: list[Sezione], concerto: bool, prima: bool) -> m21.stream.Part:
    nome, abbr, classe, prog, interv, ks, chiave_mus, _ = STRUMENTI[chiave]
    parte = m21.stream.Part(id=chiave)
    parte.partName, parte.partAbbreviation = nome, abbr
    strumento = classe()
    strumento.partName, strumento.partAbbreviation = nome, abbr
    if prog is not None:
        strumento.midiProgram = prog
    if interv not in (None, 'P1'):
        strumento.transposition = m21.interval.Interval(interv).reverse()     # suono = scritto - intervallo
    parte.insert(0, strumento)
    inizi = {}
    eventi, off, n_tot, sharp_bars, d7 = [], 0, 0, set(), set()
    for s in sezioni:
        inizi[n_tot + 1] = s
        for t, m, d, v in s.parti[chiave]:
            eventi.append((t + off, m, d, v))
        sharp_bars |= {n_tot + b for b in s.sharp}
        d7 |= {n_tot + b + 1 for b, a in enumerate(s.arm) if 'D7' in a}
        off += s.n * BATT
        n_tot += s.n
    eventi.sort()
    trasf = None if (concerto or interv is None) else m21.interval.Interval(interv)
    pos_ev = 0
    for b in range(n_tot):
        misura = m21.stream.Measure(number=b + 1)
        if b == 0:
            if chiave_mus == 'perc':
                misura.insert(0, m21.clef.PercussionClef())
            else:
                misura.insert(0, {'sol': m21.clef.TrebleClef, 'fa': m21.clef.BassClef, 'tenore': m21.clef.TenorClef}[chiave_mus]())
                misura.insert(0, m21.key.KeySignature(-3 if (concerto or ks is None) else ks))
            misura.insert(0, m21.meter.TimeSignature('4/4'))
            misura.insert(0, m21.tempo.MetronomeMark(text='Tempo di marcia', number=P.BPM,
                                                     referent=m21.duration.Duration(1.0)))
        if (b + 1) in inizi:
            s = inizi[b + 1]
            misura.insert(0, m21.expressions.RehearsalMark(s.lettera))
            if any(s.parti[chiave]):
                misura.insert(0, m21.dynamics.Dynamic(s.dinamica))
        pos = b * BATT
        while pos_ev < len(eventi) and eventi[pos_ev][0] < (b + 1) * BATT:
            t, m, d, v = eventi[pos_ev]
            pos_ev += 1
            if t < pos or t + d > (b + 1) * BATT:
                raise ValueError(f'{chiave} batt. {b + 1}: evento fuori posto {t, m, d}')
            if t > pos:
                _aggiungi(misura, m21.note.Rest(duration=_durata(t - pos)), pos - b * BATT)
            if chiave_mus == 'perc':
                el = m21.note.Unpitched(duration=_durata(d))
                el.storedInstrument = classe()
                el.displayStep, el.displayOctave = {'Tam': ('C', 5), 'Gc': ('F', 3), 'Pi': ('G', 5)}[chiave]
            else:
                nom = _nome_nota(m, (b + 1) in sharp_bars or ((b + 1) in d7 and m % 12 == 6))
                el = m21.note.Note(nom, duration=_durata(d))
                if trasf is not None:
                    el.pitch = el.pitch.transpose(trasf)
            el.volume.velocityIsRelative = False
            el.volume.velocity = max(1, min(127, v))
            _aggiungi(misura, el, t - b * BATT)
            pos = t + d
        if pos < (b + 1) * BATT:
            _aggiungi(misura, m21.note.Rest(duration=_durata((b + 1) * BATT - pos)), pos - b * BATT)
        parte.append(misura)
    parte.getElementsByClass(m21.stream.Measure).last().rightBarline = m21.bar.Barline('final')
    return parte


def costruisci_partitura(sezioni: list[Sezione], concerto: bool, titolo: str = TITOLO) -> m21.stream.Score:
    sc = m21.stream.Score()
    meta = m21.metadata.Metadata()
    meta.title, meta.subtitle, meta.composer = titolo, SOTTOTITOLO, AUTORE
    sc.metadata = meta
    for chiave in CHIAVI:
        sc.insert(0, costruisci_parte(chiave, sezioni, concerto, chiave == CHIAVI[0]))
    return sc


def parti_numero(chiave: str) -> str:
    return f'{CHIAVI.index(chiave) + 1:02d}_' + STRUMENTI[chiave][0].split(' in ')[0].lower().replace(' ', '_')


# ---------------------------------------------------------------- pause multiple nelle parti
def condensa_pause(fp: Path, sottotitolo: str = '', pause: bool = True) -> int:
    """Nelle parti staccate raggruppa le battute di sola pausa (segno di pausa multipla, come in una parte da leggio).
    Una battuta con indicazioni (lettera di prova, dinamica) interrompe il gruppo."""
    import xml.etree.ElementTree as ET
    albero = ET.parse(fp)
    gruppi = 0
    mv = albero.getroot().find('movement-title')
    if mv is not None:
        mv.text = sottotitolo      # il titolo dell'opera una sola volta; sotto, il nome della parte
    for parte in albero.getroot().findall('part') if pause else []:
        ms = parte.findall('measure')
        vuota = [bool(m.findall('note')) and all(n.find('rest') is not None for n in m.findall('note')) for m in ms]
        i = 0
        while i < len(ms):
            if not vuota[i]:
                i += 1
                continue
            j = i + 1
            while j < len(ms) and vuota[j] and ms[j].find('direction') is None:
                j += 1
            if j - i >= 2:
                att = ms[i].find('attributes')
                if att is None:
                    att = ET.Element('attributes')
                    ms[i].insert(0, att)
                stile = ET.SubElement(att, 'measure-style')
                ET.SubElement(stile, 'multiple-rest').text = str(j - i)
                gruppi += 1
            i = j
    albero.write(fp, encoding='utf-8', xml_declaration=True)
    return gruppi


def main() -> None:
    sezioni = costruisci_sezioni()
    tot = sum(s.n for s in sezioni)
    print('Battute eseguite:', tot)
    conc = costruisci_partitura(sezioni, concerto=True)
    mid = CARTELLA / 'marcia_sinfonica.mid'
    conc.write('midi', fp=mid)
    scrit = costruisci_partitura(sezioni, concerto=False)
    scrit.write('musicxml', fp=CARTELLA / 'marcia_sinfonica.musicxml')
    condensa_pause(CARTELLA / 'marcia_sinfonica.musicxml', SOTTOTITOLO, pause=False)
    (CARTELLA / 'parti').mkdir(exist_ok=True)
    elenco_parti = []
    for chiave in CHIAVI:
        sc = m21.stream.Score()
        meta = m21.metadata.Metadata()
        meta.title, meta.subtitle, meta.composer = TITOLO, STRUMENTI[chiave][0], AUTORE
        sc.metadata = meta
        sc.insert(0, costruisci_parte(chiave, sezioni, concerto=False, prima=True))
        fp_parte = CARTELLA / 'parti' / f'{parti_numero(chiave)}.musicxml'
        sc.write('musicxml', fp=fp_parte)
        condensa_pause(fp_parte, STRUMENTI[chiave][0])
        elenco_parti.append((STRUMENTI[chiave][0], fp_parte))
    per = []
    (CARTELLA / 'parti' / 'sezioni').mkdir(exist_ok=True)
    for i, s in enumerate(sezioni):
        fp = CARTELLA / 'parti' / 'sezioni' / f'{i + 1}.mid'
        costruisci_partitura([s], concerto=True).write('midi', fp=fp)
        per.append((s, fp))
    import anteprima
    anteprima.scrivi_html(TITOLO, tot, sezioni, mid, per, CARTELLA / 'marcia_sinfonica.musicxml', elenco_parti,
                          CARTELLA / 'marcia-sinfonica-ars-algo.html')
    print('Scritti: marcia_sinfonica.mid/.musicxml, parti/*.musicxml, marcia-sinfonica-ars-algo.html')


if __name__ == '__main__':
    main()
