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
# zona COMODA in suono reale (MIDI): mia tabella di riferimento da manuali di strumentazione, da verificare sui testi
COMODA = {
    'Ott': (76, 100), 'Fl': (62, 91), 'Ob': (60, 84), 'Cl1': (52, 89), 'Cl2': (50, 84), 'Cl3': (50, 80),
    'SaxA': (49, 76), 'SaxT': (44, 71), 'SaxB': (37, 61), 'Tr': (53, 79), 'Cr1': (45, 72), 'Cr2': (45, 72),
    'Cr3': (41, 69), 'Cr4': (38, 65), 'Tb1': (40, 70), 'Tb2': (40, 66), 'Eu': (34, 65), 'Tu': (30, 58),
}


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

    # tessitura SCRITTA: tagli addizionali per chiave, e zona comoda dello strumento (suono reale, mia tabella di riferimento)
    import xml.etree.ElementTree as ET
    radice = ET.parse(CARTELLA / 'marcia_sinfonica.musicxml').getroot()
    dichiarate = {}
    for chiave, pe in zip(CHIAVI, radice.findall('part')):
        tr = pe.find('measure/attributes/transpose')
        if tr is not None:
            dichiarate[chiave] = int(tr.findtext('chromatic', '0')) + 12 * int(tr.findtext('octave-change', '0'))
    b_tag, b_trasp, avvisi = [], [], []
    for chiave, parte in zip(CHIAVI, parti):
        _, _, _, _, interv, _, chiave_mus, _ = STRUMENTI[chiave]
        if chiave_mus == 'perc':
            continue
        # la trasposizione dichiarata nel file (letta dall'XML) deve essere l'inversa di quella usata per scrivere
        att = 0 if interv in (None, 'P1') else -m21.interval.Interval(interv).semitones
        dich = dichiarate.get(chiave, 0)
        if dich != att:
            b_trasp.append(f'{chiave}: trasposizione dichiarata {dich}, attesa {att}')
        base = {'sol': 'E4', 'fa': 'G2', 'tenore': 'D3'}[chiave_mus]
        b0 = m21.pitch.Pitch(base).diatonicNoteNum
        conta = {}
        for n in parte.flatten().notes:
            d = n.pitch.diatonicNoteNum
            tagli = (d - (b0 + 8)) // 2 if d > b0 + 8 else (b0 - d) // 2 if d < b0 else 0
            conta[tagli] = conta.get(tagli, 0) + 1
        tot_n = sum(conta.values())
        soglia = 5 if chiave in ('Ott', 'Fl', 'Ob', 'Cl1', 'Cl2', 'Cl3') else 3     # i legni acuti vivono sopra il rigo
        pesanti = sum(c for k, c in conta.items() if k >= soglia)
        leggeri = sum(c for k, c in conta.items() if k in (1, 2))
        if pesanti:
            b_tag.append(f'{chiave}: {pesanti} note con {soglia} o piu\' tagli addizionali')
        if leggeri:
            avvisi.append(f'{chiave}: {leggeri} note su {tot_n} con 1-2 tagli addizionali')
        lo, hi = COMODA[chiave]
        fuori = [m for t, m, d, v_ in modello[chiave] if not lo <= m <= hi]
        if fuori:
            avvisi.append(f'{chiave}: {len(fuori)} note fuori dalla zona comoda {lo}-{hi} (suono reale {min(fuori)}-{max(fuori)})')
    segna('Trasposizione dichiarata nel MusicXML = quella usata', b_trasp)
    segna('Tagli addizionali (difetto: 5+ per i legni acuti, 3+ per gli altri)', b_tag)
    righe.append('Avvisi di tessitura (da valutare, non difetti):')
    righe.extend('   ' + x for x in avvisi)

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
            p = {k: [(t, m, d) for t, m, d, v in s.parti[k]] for k in ('Eu', 'Tb1', 'SaxT')}
            for t, q, d in s.contro:
                if q is not None:
                    for k, tr in (('Eu', -12), ('Tb1', 0), ('SaxT', 0)):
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
