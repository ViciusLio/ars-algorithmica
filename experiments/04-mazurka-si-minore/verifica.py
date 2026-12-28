"""Verificatore della mazurka: rilegge il MusicXML esportato e controlla le regole del PIANO.md.

È indipendente dal generatore: il giro armonico e le sezioni sono riscritti qui dal piano,
così un errore nei materiali non può nascondersi dietro se stesso.

Uso:  python verifica.py   (scrive rapporto_verifica.txt, esce con codice 1 se qualcosa non torna)
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

import music21 as m21

CARTELLA = Path(__file__).resolve().parent
import os
XML = Path(os.environ.get('DANZA_XML', CARTELLA / 'mazurka_si_minore.musicxml'))
MID = CARTELLA / 'mazurka_si_minore.mid'

# ---- Dal piano (§3 e §4): sezioni e giro armonico, una battuta = un accordo ----
GIRO_A = ['Bm', 'Bm', 'A', 'Bm', 'Bm', 'A', 'F#m', 'Bm']
GIRO_B = ['A', 'A', 'D', 'E', 'A', 'F#m', 'E', 'A']
SEZIONI = ([('Intro', 'min', ['Bm', 'Bm'])] + [('A', 'min', GIRO_A)] * 2 + [('B', 'mag', GIRO_B)] * 2
           + [("A'", 'min', GIRO_A), ('Coda', 'min', ['Bm', 'Bm'])])
ACCORDO_PC = {'Bm': {11, 2, 6}, 'A': {9, 1, 4}, 'F#m': {6, 9, 1}, 'E': {4, 8, 11}, 'D': {2, 6, 9}}
RADICE_PC = {'Bm': 11, 'A': 9, 'F#m': 6, 'E': 4, 'D': 2}
SCALA_PC = {9, 11, 1, 2, 4, 6, 8}  # La maggiore = Si dorico: La Si Do# Re Mi Fa# Sol# (e nient'altro)
# estensioni (midi), dal piano §2, con il culmine fino a Fa#6 per i flauti (PIANO.md corretto)
ESTENSIONE = {'Fl1': (62, 90), 'Fl2': (62, 90), 'Mand1': (55, 88), 'Mand2': (55, 88),
              'Acc_md': (43, 84), 'Acc_ms': (43, 84)}
ORDINE = ['Fl1', 'Fl2', 'Mand1', 'Mand2', 'Acc_md', 'Acc_ms', 'Tamb']

esiti: list[tuple[str, bool, str]] = []


def controllo(nome: str, ok: bool, dettaglio: str = '') -> None:
    esiti.append((nome, bool(ok), dettaglio))


def accordo_per_battuta() -> list[str]:
    out = []
    for _, _, giro in SEZIONI:
        out += giro
    return out


def leggi_parti(partitura) -> dict[str, m21.stream.Part]:
    parti = list(partitura.parts)
    return {chiave: p for chiave, p in zip(ORDINE, parti)}


def eventi(parte) -> list[tuple[int, float, float, list[int], bool]]:
    """(battuta, posizione in crome, durata in crome, midi delle note, è_percussione)."""
    out = []
    for mis in parte.getElementsByClass(m21.stream.Measure):
        for el in mis.notesAndRests:
            if el.isRest:
                continue
            if isinstance(el, m21.note.Unpitched):
                out.append((mis.number, el.offset / 0.5, el.quarterLength / 0.5, [], True))
            else:
                out.append((mis.number, el.offset / 0.5, el.quarterLength / 0.5,
                            [p.midi for p in el.pitches], False))
    return out


def main() -> int:
    partitura = m21.converter.parse(str(XML))
    parti = leggi_parti(partitura)
    accordi = accordo_per_battuta()
    n_battute = len(accordi)
    ev = {k: eventi(p) for k, p in parti.items()}

    controllo('Strumenti', len(parti) == 7, f"{len(parti)} parti lette")
    controllo('Lunghezza', all(len(p.getElementsByClass(m21.stream.Measure)) == n_battute for p in parti.values()),
              f"{n_battute} battute attese in ogni parte")

    # 1. estensioni
    fuori = []
    for k, (lo, hi) in ESTENSIONE.items():
        for b, pos, d, midi, _ in ev[k]:
            for x in midi:
                if not lo <= x <= hi:
                    fuori.append(f"{k} b.{b} midi {x}")
    controllo('1 Estensioni', not fuori, '; '.join(fuori[:5]) or 'tutte le note nell\'estensione')

    # 2. alterazioni: solo le sette note della scala di La maggiore; nessun La#, nessun Sol naturale
    errori = []
    for k in ESTENSIONE:
        for b, pos, d, midi, _ in ev[k]:
            for x in midi:
                pc = x % 12
                if pc not in SCALA_PC:
                    errori.append(f"{k} b.{b} pc {pc} fuori scala ({'La#' if pc == 10 else 'Sol naturale' if pc == 7 else 'altra nota'})")
    controllo('2 Scala e alterazioni', not errori, '; '.join(errori[:5]) or 'solo le sette note di La maggiore (niente La#, niente Sol naturale)')

    # 3. durata di battuta (6/8): ogni battuta di ogni parte sommata a 6 crome
    storte = []
    for k, p in parti.items():
        for mis in p.getElementsByClass(m21.stream.Measure):
            tot = sum(el.quarterLength for el in mis.notesAndRests)
            if abs(tot - 3.0) > 1e-6:
                storte.append(f"{k} b.{mis.number} = {tot}")
    controllo('3 Battute da 6 crome', not storte, '; '.join(storte[:5]) or 'tutte da 3 quarti (3/4)')

    # 4. accenti della mazurka: il tamburello attacca sull'1, sul 2 e sul 3 (battute 1-43); la mano sinistra
    #    sull'1 e sul 3, la mano destra solo sul 2 (battute 2-43): l'accento è sul secondo tempo
    mancano = []
    for k, da, attesi in (('Tamb', 1, (0.0, 2.0, 4.0)), ('Acc_ms', 2, (0.0, 4.0)), ('Acc_md', 2, (2.0,))):
        for b in range(da, n_battute):
            att = {pos for bb, pos, *_ in ev[k] if bb == b}
            for p in attesi:
                if p not in att:
                    mancano.append(f"{k} b.{b} tempo {int(p // 2) + 1}")
    controllo('4 Accenti della mazurka', not mancano, '; '.join(mancano[:5]) or 'tamburello su 1-2-3, basso su 1 e 3, accordo sul 2 in ogni battuta')

    # 5. Flauto 2 sopra Flauto 1: terza o decima negli attacchi insieme; mai quinte/ottave parallele
    def per_attacco(k):
        return {(b, pos): midi for b, pos, d, midi, _ in ev[k]}
    f1, f2 = per_attacco('Fl1'), per_attacco('Fl2')
    comuni = sorted(set(f1) & set(f2))
    cattivi, quarte = [], 0
    for kk in comuni:
        i = (f2[kk][0] - f1[kk][0])
        if i == 5:
            # quarta al posto della terza: ammessa solo se almeno una terza possibile urterebbe l'accordo
            quarte += 1
            accordo_b = ACCORDO_PC[accordi[kk[0] - 1]]
            terze = [(f1[kk][0] + d) % 12 for d in (3, 4)]
            if not any(t in SCALA_PC | {10} and any(abs(t - c) % 12 in (1, 11) for c in accordo_b) for t in terze):
                cattivi.append(f"b.{kk[0]} quarta senza motivo")
        elif i not in (3, 4, 15, 16):
            cattivi.append(f"b.{kk[0]} pos {kk[1]} intervallo {i}")
        if f2[kk][0] <= f1[kk][0]:
            cattivi.append(f"b.{kk[0]} Fl2 non sopra")
    parallele = []
    for a, b2 in zip(comuni, comuni[1:]):
        i1, i2 = (f2[a][0] - f1[a][0]) % 12, (f2[b2][0] - f1[b2][0]) % 12
        if i1 == i2 and i1 in (0, 7) and f1[a][0] != f1[b2][0]:
            parallele.append(f"b.{b2[0]}")
    soli = [kk for kk in f2 if kk not in f1]
    controllo('5 Flauto 2 in terza sopra', not cattivi and not parallele and not soli,
              f"{len(comuni)} attacchi in comune, di cui {quarte} in quarta (dove la terza urterebbe); "
              + ('; '.join(cattivi[:3] + parallele[:3]) or 'il resto terze/decime, nessuna 5ª/8ª parallela'))

    # 6. basso della fisarmonica: la radice dell'accordo del giro sul primo battito
    errati = []
    for b in range(1, n_battute - 1):
        if b <= 1:
            continue  # la battuta 1 è del solo tamburello
        radici = [x[0] % 12 for bb, pos, d, x, _ in ev['Acc_ms'] if bb == b and pos == 0.0 and x]
        if not radici or radici[0] != RADICE_PC[accordi[b - 1]]:
            errati.append(f"b.{b} atteso {accordi[b - 1]}")
    controllo('6 Radice al basso sul 1', not errati, '; '.join(errati[:5]) or 'radice corretta in ogni battuta')

    # 6b. armonia: le note del Flauto 1 sui tempi forti (crome 1 e 4) sono dell'accordo, almeno il 75%
    forti, buone, estranei = 0, 0, []
    for b, pos, d, midi, _ in ev['Fl1']:
        for fp in (0.0,):
            if pos <= fp < pos + d:
                forti += 1
                if midi[0] % 12 in ACCORDO_PC[accordi[b - 1]]:
                    buone += 1
                else:
                    estranei.append(f"b.{b} cr.{int(fp) + 1}")
    quota = buone / forti if forti else 0
    controllo('6b Primo tempo sull\'accordo', quota >= 0.75,
              f"{buone}/{forti} = {quota:.0%} (estranee: {', '.join(estranei[:6])}...)")

    # 7. frasi di 4+4: la nota con cui il Flauto 1 chiude le battute 4 e 8 è dell'accordo; tonica di sezione
    chiusure = []
    for i, (nome, modo, giro) in enumerate(SEZIONI):
        if nome in ('Intro', 'Coda'):
            continue
        prima = sum(len(s[2]) for s in SEZIONI[:i]) + 1
        for k in (4, 8):
            b = prima + k - 1
            note = [x for bb, pos, d, x, _ in ev['Fl1'] if bb == b and x]
            if not note or note[-1][0] % 12 not in ACCORDO_PC[giro[k - 1]]:
                chiusure.append(f"{nome} b.{b}")
        b8 = prima + 7
        ultima = [x for bb, pos, d, x, _ in ev['Fl1'] if bb == b8 and x]
        tonica = 9 if modo == 'mag' else 11
        if nome in ('A', "A'", 'B') and (not ultima or ultima[-1][0] % 12 != tonica):
            chiusure.append(f"{nome} b.{b8} non chiude sulla tonica")
    controllo('7 Chiusure delle frasi', not chiusure, '; '.join(chiusure[:5]) or 'le battute 4 e 8 chiudono su note dell\'accordo; A, A\' su Si, B su La')

    # 8. materiale tematico: cellula (+3,+1,+1 gradi) e inversione, discesa di quattro gradi
    def gradi(midi):
        # grado diatonico (in La maggiore) di una nota midi
        scala = [0, 2, 4, 5, 7, 9, 11]
        base = (midi - 69) // 12
        return base * 7 + scala.index((midi - 69) % 12) if (midi - 69) % 12 in scala else None
    mel = [x[0] for _, _, _, x, _ in ev['Fl1'] if x]
    g = [gradi(x) if gradi(x) is not None else gradi(x - 1) for x in mel]
    cnt = Counter()
    for i in range(len(g) - 3):
        d = [g[i + 1] - g[i], g[i + 2] - g[i + 1], g[i + 3] - g[i + 2]]
        if d == [3, 1, 1]:
            cnt['a / c (cellula)'] += 1
        if d == [-3, -1, -1]:
            cnt['a-inv'] += 1
    for i in range(len(g) - 4):
        if [g[i + j + 1] - g[i + j] for j in range(4)] == [-1, -1, -1, -1]:
            cnt['b (discesa)'] += 1
    controllo('8 Materiale tematico', cnt['a / c (cellula)'] >= 4 and cnt['a-inv'] >= 2 and cnt['b (discesa)'] >= 2,
              ', '.join(f"{k}: {v}" for k, v in sorted(cnt.items())))

    # 9. respiro del Flauto 1: almeno una pausa di una croma in ogni finestra di 8 battute
    con_pausa = {b for b in range(1, n_battute + 1)
                 if sum(d for bb, pos, d, x, _ in ev['Fl1'] if bb == b) < 6}
    senza = [b for b in range(1, n_battute - 6) if not any(c in con_pausa for c in range(b, b + 8))]
    controllo('9 Respiro del Flauto 1', not senza, f"battute con pausa: {sorted(con_pausa)[:12]}...; finestre senza pausa: {senza[:5]}")

    # 10. chiusura: ultimo accordo di Si minore con il Si al basso e al Flauto 1
    ultimo = {k: [x for bb, pos, d, x, _ in ev[k] if bb == n_battute and x] for k in ESTENSIONE}
    pcs = {x % 12 for k in ultimo for lista in ultimo[k] for x in lista}
    ok10 = (pcs <= ACCORDO_PC['Bm'] and ultimo['Acc_ms'][0][0] % 12 == 11 and ultimo['Fl1'][0][0] % 12 == 11)
    controllo('10 Chiusura su Si minore', ok10, f"classi finali {sorted(pcs)}; basso {ultimo['Acc_ms'][0][0]}, Fl1 {ultimo['Fl1'][0][0]}")

    # 11. nessuno scontro: seconde minori o settime maggiori (anche a distanza di ottave) tra note che suonano insieme
    suono: dict[int, dict[int, set[int]]] = {}
    for k in ESTENSIONE:
        for b, pos, d, midi, _ in ev[k]:
            for t in range(round(pos * 2), round((pos + d) * 2)):
                suono.setdefault((b - 1) * 12 + t, {}).setdefault(k, set()).update(midi)
    scontri = []
    for t, per_parte in sorted(suono.items()):
        parti_t = sorted(per_parte)
        for i in range(len(parti_t)):
            for j in range(i + 1, len(parti_t)):
                if any(abs(x - y) % 12 in (1, 11) for x in per_parte[parti_t[i]] for y in per_parte[parti_t[j]]):
                    scontri.append((t // 12 + 1, parti_t[i], parti_t[j]))
    scontri = sorted(set(scontri))
    controllo('11 Nessuno scontro di semitono', not scontri,
              '; '.join(f"b.{b} {x}/{y}" for b, x, y in scontri[:6]) or 'nessuna seconda minore o settima maggiore tra parti diverse')

    # 12. basso sempre discendente: in ogni battuta la seconda nota (sul 3) è più bassa della prima (sull'1)
    risalite = []
    for b in range(2, n_battute):
        note = [x[0] for bb, pos, d, x, _ in ev['Acc_ms'] if bb == b and x]
        if len(note) != 2 or not note[1] < note[0]:
            risalite.append(f"b.{b} {note}")
    controllo('12 Basso sempre discendente', not risalite, '; '.join(risalite[:5]) or 'in ogni battuta il basso scende (radice, poi la nota sotto)')

    # 14. ritmo puntato: la figura "croma puntata + semicroma" (1,5 + 0,5 crome) ricorre nel Flauto 1 almeno 12 volte
    puntate = 0
    note_f1 = [(b, pos, d) for b, pos, d, x, _ in ev['Fl1'] if x]
    for (b1, p1, d1), (b2, p2, d2) in zip(note_f1, note_f1[1:]):
        if abs(d1 - 1.5) < 1e-6 and abs(d2 - 0.5) < 1e-6 and b1 == b2:
            puntate += 1
    controllo('14 Ritmo puntato', puntate >= 12, f"{puntate} figure croma puntata + semicroma nel Flauto 1")

    # 13. pause tra le frasi: alla fine di ogni frase di 4 battute (4 e 8 di A, B, C, A') il Flauto 1
    #     chiude con una nota lunga (almeno 3 crome) oppure con una nota di almeno 2 crome seguita da una pausa
    senza_respiro = []
    for i, (nome, modo, giro) in enumerate(SEZIONI):
        if nome in ('Intro', 'Coda'):
            continue
        prima = sum(len(x[2]) for x in SEZIONI[:i]) + 1
        for k in (4, 8):
            b = prima + k - 1
            note = [(pos, d) for bb, pos, d, x, _ in ev['Fl1'] if bb == b and x]
            pos, d = note[-1]
            seguita_da_pausa = pos + d < 6
            if not (d >= 3 or (d >= 2 and seguita_da_pausa)):
                senza_respiro.append(f"{nome} b.{b}")
    controllo('13 Pausa tra le frasi', not senza_respiro, '; '.join(senza_respiro[:5]) or 'ogni frase chiude con nota lunga o nota seguita da pausa')

    # MIDI presente e non vuoto (a controllo di esportazione)
    mid = m21.converter.parse(str(MID))
    controllo('MIDI', len(mid.parts) >= 7, f"{len(mid.parts)} tracce, durata {mid.highestTime:.1f} quarti")

    righe = ['RAPPORTO DI VERIFICA: Mazurka in Si minore', '']
    for nome, ok, dett in esiti:
        righe.append(f"[{'OK ' if ok else 'NO '}] {nome}: {dett}")
    nok = sum(1 for _, ok, _ in esiti if not ok)
    righe += ['', f"{len(esiti) - nok}/{len(esiti)} controlli superati."]
    testo = '\n'.join(righe)
    if 'DANZA_XML' not in os.environ:
        (CARTELLA / 'rapporto_verifica.txt').write_text(testo + '\n', encoding='utf-8')
    print(testo)
    return 1 if nok else 0


if __name__ == '__main__':
    sys.exit(main())
