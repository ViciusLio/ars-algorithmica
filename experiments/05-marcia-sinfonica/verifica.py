"""Verifica della partitura: rilegge i FILE scritti (MusicXML e MIDI), non i dati in memoria, e controlla.

PREVISIONI scritte prima di lanciare (se una non si avvera lo si dice):
  1. 21 parti x 111 battute, ogni battuta di 4 tempi esatti.
  2. Ogni nota (riportata in suono reale dalla scrittura trasposta) coincide con quella generata: nessuna perdita nell'export.
  3. Nessuna nota fuori dall'estensione reale dello strumento.
  4. Canto e controcanto: 0 difetti nelle sei sezioni cantate.
  5. Le note di armonia (clarinetti II-III, corni, tuba, sax baritono) sono tutte suoni dell'accordo in carica.
  6. URTI tra melodia e armonia sui tempi forti (seconda minore / settima maggiore): non li prevedo a zero;
     li elenco per l'orecchio, non sono "difetti" automatici.
Uso: python verifica.py  (scrive rapporto_verifica.txt)
"""
from __future__ import annotations

import sys
from pathlib import Path

import music21 as m21

import componi as C
import prototipo_canti as P
from componi import BATT, CARTELLA, CHIAVI, STRUMENTI, T

TOT = 111


def difetti_estensione(chiave: str, eventi) -> list[str]:
    lo, hi = STRUMENTI[chiave][7]
    return [f'{chiave}: altezza {m} fuori estensione {lo}-{hi} (tick {t})' for t, m, d, v in eventi if not lo <= m <= hi]


def prova_estensione() -> None:
    assert difetti_estensione('Fl', [(0, 40, 12, 80)]), 'il controllo di estensione non vede una nota troppo grave'
    assert not difetti_estensione('Fl', [(0, 72, 12, 80)])


def leggi_parte(fp: Path):
    sc = m21.converter.parse(str(fp))
    return sc.stripTies(inPlace=False) if hasattr(sc, 'stripTies') else sc


def main() -> int:
    prova_estensione()
    righe, difetti = [], 0

    def segna(testo: str, brutti: list[str]) -> None:
        nonlocal difetti
        righe.append(f'{testo}: {len(brutti)} difetti')
        righe.extend('   ' + x for x in brutti[:15])
        if len(brutti) > 15:
            righe.append(f'   ... e altri {len(brutti) - 15}')
        difetti += len(brutti)

    sezioni = C.costruisci_sezioni()
    modello = {k: [] for k in CHIAVI}
    off = 0
    for s in sezioni:
        for k in CHIAVI:
            modello[k] += [(t + off, m, d, v) for t, m, d, v in s.parti[k]]
        off += s.n * BATT
    modello = {k: sorted(v) for k, v in modello.items()}

    # 1-3: rilettura del MusicXML della partitura (in tonalita' di scrittura)
    sc = m21.converter.parse(str(CARTELLA / 'marcia_sinfonica.musicxml'))
    parti = list(sc.parts)
    segna('Numero di parti (atteso 21)', [] if len(parti) == 21 else [f'trovate {len(parti)}'])
    b1, b2, b3 = [], [], []
    for chiave, parte in zip(CHIAVI, parti):
        misure = list(parte.getElementsByClass(m21.stream.Measure))
        if len(misure) != TOT:
            b1.append(f'{chiave}: {len(misure)} battute')
        for ms in misure:
            tot = sum(float(e.duration.quarterLength) for e in ms.notesAndRests if not e.duration.isGrace)
            # le note sovrapposte non esistono (parti monofoniche): la somma deve essere 4 semiminime
            if abs(tot - 4.0) > 1e-6:
                b1.append(f'{chiave} batt. {ms.number}: durata {tot}')
        letto = []
        trasp = STRUMENTI[chiave][4]
        for n in parte.stripTies(inPlace=False).flatten().notes:
            if isinstance(n, m21.note.Unpitched):
                letto.append((round(float(n.offset) * T), 0, round(float(n.quarterLength) * T)))
                continue
            m = n.pitch.midi
            if trasp not in (None, 'P1'):
                m -= m21.interval.Interval(trasp).semitones
            letto.append((round(float(n.offset) * T), m, round(float(n.quarterLength) * T)))
        atteso = [(t, m, d) for t, m, d, v in modello[chiave]]
        if sorted(letto) != atteso:
            diff = [x for x in zip(sorted(letto), atteso) if x[0] != x[1]][:3]
            b2.append(f'{chiave}: {len(letto)} note lette, {len(atteso)} attese; prime differenze {diff}')
        if chiave not in ('Tam', 'Gc', 'Pi'):
            b3 += difetti_estensione(chiave, modello[chiave])
    segna('Battute complete (111 per parte, 4 tempi esatti)', b1)
    segna('Rilettura MusicXML = note generate (suono reale)', b2)
    segna('Estensioni reali degli strumenti', b3)

    # MIDI
    mf = m21.midi.MidiFile()
    mf.open(str(CARTELLA / 'marcia_sinfonica.mid'))
    mf.read()
    mf.close()
    n_midi = sum(1 for t in mf.tracks for e in t.events
                 if getattr(e.type, 'name', '') == 'NOTE_ON' and e.velocity > 0)
    n_att = sum(len(v) for v in modello.values())
    segna('Note nel MIDI (attese %d)' % n_att, [] if n_midi == n_att else [f'trovate {n_midi}'])

    # 4: canto e controcanto
    b4 = []
    off = 0
    for s in sezioni:
        if s.contro:
            b4 += P.verifica(s.canto, s.contro, s.arm, s.nome)
            # i raddoppi del controcanto devono coincidere con la parte scritta
            p = {k: [(t, m, d) for t, m, d, v in s.parti[k]] for k in ('Eu', 'Tb1', 'SaxT', 'Tb2')}
            for t, q, d in s.contro:
                if q is not None:
                    for k, tr in (('Eu', 0), ('Tb1', 0), ('SaxT', 0), ('Tb2', -12)):
                        if (t, q + tr, d) not in p[k]:
                            b4.append(f'{s.nome}: {k} non raddoppia il controcanto a tick {t}')
        off += s.n * BATT
    segna('Canto e controcanto (contrappunto invertibile, nessuna quinta parallela)', b4)

    # 5: l'armonia sta nell'accordo
    b5 = []
    for s in sezioni:
        for k in ('Cl2', 'Cl3', 'Cr1', 'Cr2', 'Cr3', 'Cr4', 'Tu', 'SaxB'):
            for t, m, d, v in s.parti[k]:
                a = P.accordo_a(s.arm, t)
                if m % 12 not in P.ACCORDI[a][1]:
                    b5.append(f'{s.nome} {k} batt. {t // BATT + 1}: {P.nome_leggibile(m)} non e\' nell\'accordo {a}')
        if s.nome == 'Intermezzo':
            for t, m, d, v in s.parti['Cl1']:
                if m % 12 not in P.ACCORDI[P.accordo_a(s.arm, t)][1]:
                    b5.append(f'{s.nome} Cl1 arpeggio batt. {t // BATT + 1}: fuori accordo')
    segna("Armonia = suoni dell'accordo in carica", b5)

    # 6: urti melodia/armonia sui tempi forti (solo da ascoltare)
    urti = []
    for s in sezioni:
        mel = [(t, m, d) for t, m, d, v in s.parti['Cl1']] if s.nome != 'Intermezzo' else [(t, m, d) for t, m, d in s.canto]
        for t, m, d in mel:
            if t % 24:
                continue
            for k in ('Cl2', 'Cl3', 'Cr1', 'Cr2', 'Cr3', 'Cr4', 'Tb1', 'Tb2', 'Eu', 'SaxT'):
                for t2, m2, d2, v2 in s.parti[k]:
                    if t2 <= t < t2 + d2 and m2 < m and (m - m2) % 12 in (1, 11):
                        urti.append(f'{s.nome} batt. {t // BATT + 1} tempo {t % BATT // 12 + 1}: {P.nome_leggibile(m)} contro '
                                    f'{k} {P.nome_leggibile(m2)}')
    righe.append(f'URTI (seconda minore / settima maggiore) tra melodia e armonia sui tempi forti: {len(urti)} (da ascoltare)')
    righe.extend('   ' + x for x in urti[:25])

    righe.append('')
    righe.append(f'Battute eseguite: {sum(s.n for s in sezioni)}; parti: {len(CHIAVI)}; difetti automatici: {difetti}')
    testo = '\n'.join(righe)
    (CARTELLA / 'rapporto_verifica.txt').write_text(testo + '\n', encoding='utf-8')
    sys.stdout.reconfigure(encoding='utf-8')
    print(testo)
    return 0 if difetti == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())
