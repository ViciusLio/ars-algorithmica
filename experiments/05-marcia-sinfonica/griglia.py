"""Genera GRIGLIA.md: la griglia battuta per battuta (accordi, centro tonale, ruoli) della marcia.

Gli accordi dei canti vengono dal prototipo (prototipo_canti.py), cosi' la griglia e il suono che hai ascoltato
dicono la stessa cosa. Intro, intermezzo e grandioso sono PROPOSTE nuove (segnate come tali).

Uso:  python griglia.py
"""
from __future__ import annotations

from pathlib import Path

from prototipo_canti import ARM_G, ARM_I, ARM_II

CARTELLA = Path(__file__).resolve().parent

LEGENDA_ACCORDI = {
    'Eb': 'Mi♭', 'Ab': 'La♭', 'Cm': 'Do min', 'Fm': 'Fa min', 'Bb': 'Si♭', 'Bb7': 'Si♭7', 'Gm': 'Sol min',
    'Db': 'Re♭', 'Fb6': 'Fa♭/La♭ (napoletana, 1° rivolto)', 'Db6': 'Re♭/Fa (napoletana di Do min, 1° rivolto)',
    'G': 'Sol (dominante di Do min)', 'D7': 'Re7 (dom. di Sol min)', 'Cb6': 'Do♭/Mi♭ (napoletana di Si♭, 1° rivolto)',
    'Eb64': 'Mi♭ in secondo rivolto (Si♭ al basso)', 'E': 'Mi maggiore (la napoletana di Mi♭ come tonalità)', 'A': 'La maggiore',
    'F#m': 'Fa♯ min', 'B7': 'Si7 (dominante di Mi)', 'G7': 'Sol7',
}


def nome_accordo(spec: str) -> str:
    return ' / '.join(LEGENDA_ACCORDI.get(a, a) for a in spec.split('/'))


# ---- sezioni: (nome, battute, accordi, centro, frasi (per battuta), ruoli)
INTRO = ['Eb', 'Ab/Eb', 'Cm', 'Cm/G', 'Ab', 'Fm', 'Bb7', 'Bb7']
INTERMEZZO = ['Eb', 'Bb', 'Cb6', 'Bb7', 'Gm', 'Bb', 'Cm', 'G7']
CODA_GRANDIOSO = ['Ab', 'Fm', 'Fb6', 'Bb7', 'Eb64', 'Bb7', 'Eb', 'Eb']

SEZIONI = [
    dict(nome='Introduzione', accordi=INTRO, centro='Mi♭ magg', stato='scritta (ff)',
         frasi=['richiamo'] * 4 + ['apertura'] * 4,
         canto='tutti in unisono: tromba, clarinetto I, flauto, ottavino, oboe, sax contralto (la cellula Mi♭-Sol-Si♭ in arpeggio)', contro='-',
         armonia='clarinetti II-III, corni, sax tenore, tromboni, euphonium (accordi tenuti)', basso='tuba, sax baritono; tamburo (rullo bb. 7-8), grancassa',
         note={4: 'mezza cadenza sul Sol', 5: 'la fanfara si apre (Mi♭6 in alto)', 7: 'arpeggio della dominante e rullo',
               8: 'tenuta sul Si♭7: la cadenza resta sospesa, entra il canto sul levare'}),
    dict(nome='Canto I', accordi=ARM_I, centro='Mi♭ magg (virata a Do min bb. 6-8)', stato='da riascoltare (forma aurea)',
         frasi=['A'] * 5 + ['B'] * 3 + ["A'"] * 5 + ['C1'] * 5 + ['C2'] * 3,
         canto='clarinetto I + sax contralto (ottavino bb. 9-14 e 19-21; oboe bb. 6-8 e 15-18)',
         contro='tromboni + euphonium + sax tenore: SOLO risposte (bb. 5 e 8)',
         armonia='clarinetti II-III, oboe, corni (controtempi)', basso='tuba, sax baritono, tamburo',
         note={5: 'cadenza piena e respiro (fine di A, 5 bb.)', 7: 'Re7 con Fa♯: dominante secondaria di Sol min',
               8: 'mezza cadenza, respiro (fine di B, 3 bb.)', 12: 'arpeggio sul Si♭7: la tensione sale',
               13: 'sospensione prima del PUNTO AUREO (13/21)', 14: 'PUNTO AUREO: il culmine Do6 su cadenza d\'inganno (Si♭7 → Do min)',
               17: 'sesta napoletana (Fa♭ in 1° rivolto)', 20: 'cadenza 6/4 e dominante',
               21: 'finale 1.: Si♭7, si torna alla batt. 1 (ritornello); finale 2.: cadenza piena'}),
    dict(nome='Controcanto I', accordi=ARM_I, centro='Mi♭ magg', stato='da riascoltare (forma aurea)',
         frasi=['A'] * 5 + ['B'] * 3 + ["A'"] * 5 + ['C1'] * 5 + ['C2'] * 3,
         canto='clarinetto I + sax contralto + ottavino (come il canto I)',
         contro='tromboni + euphonium + sax tenore: SEMPRE presenti (contrappunto invertibile)',
         armonia='clarinetti II-III, oboe, corni', basso='tuba, sax baritono, tamburo, grancassa',
         note={14: 'punto aureo: il controcanto si ferma sulle note lunghe, il canto sale al Do6', 17: 'sesta napoletana',
               21: 'finale 2.: cadenza piena, il Mi♭ finale tiene le due voci'}),
    dict(nome='Intermezzo', accordi=INTERMEZZO, centro='Mi♭ → Si♭ magg → Do min', stato='scritto (mp)',
         frasi=['ponte 2+2'] * 4 + ['ritorno a Do min'] * 4,
         canto='flauto I + oboe (melodia cantabile); clarinetto I in arpeggio di terzine', contro='euphonium (nota tenuta; nessun controcanto)',
         armonia='clarinetti II-III, sax, corni (tenute piano)', basso='tuba piano (minime), tamburo a mezza voce',
         note={2: 'dominante: Si♭ maggiore diventa il centro', 3: 'napoletana di Si♭ (Do♭ in 1° rivolto), il colore del Si del ciclo 02-04',
               4: 'risolve su Si♭7', 5: 'Sol min: cerniera con Do min', 7: 'Do minore', 8: 'Sol7: dominante, prepara il Canto II'}),
    dict(nome='Canto II', accordi=ARM_II, centro='Do min (bb. 1-8), La♭ magg (bb. 9-16)', stato='ascoltato',
         frasi=['A: frase 1'] * 4 + ['A: frase 2'] * 4 + ['B: fanfara'] * 8,
         canto='clarinetto I (+ oboe bb. 1-8, ottavino bb. 9-16)',
         contro='euphonium + tromboni: SOLO risposte nel canto II (da scrivere)',
         armonia='clarinetti II-III, corni, sax tenore', basso='tuba, sax baritono, tamburo',
         note={3: 'napoletana di Do min (Re♭)', 4: 'cadenza frigia Re♭ → Do, respiro', 7: 'Re♭/Fa (1° rivolto), il La♭ prepara il Si♮',
               8: 'dominante con Si♮: seconda aumentata La♭-Si♮; mezza cadenza', 9: 'La♭ maggiore: pedale dei clarinetti',
               13: 'il punto alto (Do6)', 15: 'Si♭7: dominante della dominante verso Mi♭', 16: 'Mi♭: tonica di Mi♭ e dominante di La♭'}),
    dict(nome='Controcanto II', accordi=ARM_II, centro='Do min + La♭ magg', stato='ascoltato',
         frasi=['A: frase 1'] * 4 + ['A: frase 2'] * 4 + ['B: fanfara'] * 8,
         canto='clarinetto I (+ oboe bb. 1-8, ottavino bb. 9-16): la melodia VARIATA con le semicrome',
         contro='euphonium + tromboni + sax tenore: SEMPRE presenti, note lunghe',
         armonia='clarinetti II-III (pedale La♭ in B), corni', basso='tuba, sax baritono, tamburo',
         note={4: 'cadenza frigia', 8: 'seconda aumentata La♭-Si♮', 16: 'Mi♭: porta al Grandioso'}),
    dict(nome='Grandioso', accordi=ARM_G, centro='Mi♭ magg → Si7 → MI magg (napoletana come tonalità) → Mi♭ magg', stato='da riascoltare (richiamo modulante)',
         frasi=['A in Mi♭'] * 5 + ['ponte'] * 3 + ['A in Mi magg'] * 5 + ['ritorno N6-V'] * 3 + ['cellula, culmine, cadenza'] * 5,
         canto='tutti: clarinetto I + flauto I + ottavino + oboe + sax contralto (e la tromba negli squilli)',
         contro='tromboni + euphonium + sax tenore (nuovo, scritto sul richiamo)',
         armonia='clarinetti II-III, corni, pedale', basso='tuba, sax baritono, tutte le percussioni',
         note={1: 'la frase A del canto I, richiamata tale e quale', 5: 'SQUILLO di tromba (Mi♭-Sol-Si♭) nella pausa', 7: 'Si7: dominante di Mi maggiore (il Re♯ è il Mi♭ comune)',
               8: 'SQUILLO sul Si7', 9: 'MODULAZIONE: la frase A un semitono sopra, in Mi maggiore (= la napoletana di Mi♭ diventata tonalità)',
               13: 'SQUILLO in Mi maggiore', 15: 'sesta napoletana (Mi maggiore in 1° rivolto = Fa♭/La♭)', 16: 'Si♭7: la cadenza napoletana allargata a una frase intera',
               17: 'ritorno a Mi♭: la cellula sale', 18: 'il culmine Do6 (eco del punto aureo del canto I)', 20: 'cadenza 6/4 e SQUILLO sul Si♭7', 21: 'accordo finale, tutti, squillo di tromba'}),
]


def main() -> None:
    righe = ['# GRIGLIA: Marcia sinfonica in Mi♭ maggiore (111 battute eseguite)', '',
             '4/4, ♩ = 120. Generata da `griglia.py`; gli accordi dei canti vengono da `prototipo_canti.py`.',
             'Stato: **ascoltato** = canto o controcanto che hai già sentito; **proposta** = mia, da approvare.', '']
    n = 0
    for sez in SEZIONI:
        lung = len(sez['accordi'])
        righe += [f"## {sez['nome']} (bb. {n + 1}-{n + lung}) - {sez['centro']} - {sez['stato']}", '',
                  f"- **Canto**: {sez['canto']}", f"- **Controcanto**: {sez['contro']}",
                  f"- **Armonia/pedale**: {sez['armonia']}", f"- **Basso/ritmo**: {sez['basso']}", '',
                  '| Batt. | Nella sez. | Frase | Accordo | Nota |', '|---|---|---|---|---|']
        for i, a in enumerate(sez['accordi'], start=1):
            righe.append(f"| {n + i} | {i} | {sez['frasi'][i - 1]} | {nome_accordo(a)} | {sez['note'].get(i, '')} |")
        righe.append('')
        n += lung
    assert n == 111, n
    righe += ['## Ritornelli (decisi)', '',
              'Come in *Cuore siciliano* e *Mattinata primaverile*: **Canto I** e **Canto II** sono scritti con ritornello e finale 1./2.',
              'La 1a volta suona il canto (con le sole risposte del controcanto); la 2a volta il canto con il **controcanto sempre presente**',
              '(le sezioni "Controcanto I" e "Controcanto II" della griglia sono le 2e volte). Sulla carta le battute scritte sono meno di 104',
              '(le due 16 battute sono scritte una volta sola con i due finali), eseguite sono 104.', '']
    righe += ['## Forma aurea e Grandioso (decisi)', '',
              "**Canto I**: 21 battute = 5+3+5+5+3 (Fibonacci). Il punto aureo di 21 battute e' dopo la 13 (13/21 = 0,619): li' arriva il culmine Do6.",
              "**Grandioso**: non ripete il canto I, lo RICHIAMA: la frase A (5 battute) torna tre volte, in Mi♭, in Mi maggiore (la napoletana diventata",
              "tonalita') e di nuovo in Mi♭, con ponte e ritorno N6-V-I, e con squilli di tromba nelle pause. Struttura 5+3+5+3+5 = 21.",
              "**Totale eseguito**: 8 + 21 + 21 + 8 + 16 + 16 + 21 = 111 battute (il punto aureo del pezzo, 111/φ ≈ 68,6, cade nel Canto II).", '']
    (CARTELLA / 'GRIGLIA.md').write_text('\n'.join(righe), encoding='utf-8')
    print(f'GRIGLIA.md scritta: {n} battute')


if __name__ == '__main__':
    main()
