"""Costruzione della partitura music21 ed esportazione in MusicXML e MIDI.

music21 è importato come `m21` (nessun nome locale copre i suoi moduli).
Le altezze sono scritte nella tonalità di La maggiore (3 diesis): è la scala dello
strumento, e il Sol♯ del Si dorico resta in armatura.
"""
from __future__ import annotations

from pathlib import Path

import music21 as m21

from . import scala
from .forma import BATTUTA, Ev, Sezione

TITOLO = 'Tarantella siciliana in Si minore'
SOTTOTITOLO = 'per due flauti, due mandolini, fisarmonica e tamburello'
AUTORE = 'ars-algorithmica · esperimento 02 (Python + music21)'
ANDAMENTO = ('Presto', 126)  # ♩. = 126

# (nome, abbreviazione, classe music21, programma GM o None, estensione di riferimento)
STRUMENTI = {
    'Fl1':    ('Flauto 1', 'Fl. 1', m21.instrument.Flute, 73),
    'Fl2':    ('Flauto 2', 'Fl. 2', m21.instrument.Flute, 73),
    'Mand1':  ('Mandolino 1', 'Mand. 1', m21.instrument.Mandolin, 25),   # 25 = chitarra a corde d'acciaio (GM)
    'Mand2':  ('Mandolino 2', 'Mand. 2', m21.instrument.Mandolin, 25),
    'Acc_md': ('Fisarmonica (mano destra)', 'Fisarm. md', m21.instrument.Accordion, 21),
    'Acc_ms': ('Fisarmonica (mano sinistra)', 'Fisarm. ms', m21.instrument.Accordion, 21),
    'Tamb':   ('Tamburello', 'Tamb.', m21.instrument.Tambourine, None),
}


def _elemento(ev: Ev):
    durata = m21.duration.Duration(ev.durata / 4)
    if ev.pausa:
        return m21.note.Rest(duration=durata)
    if ev.percussione:
        u = m21.note.Unpitched(duration=durata)
        u.displayStep, u.displayOctave = 'B', 4
        u.volume.velocity = ev.velocita
        return u
    if len(ev.altezze) == 1:
        el = m21.note.Note(scala.nome(ev.altezze[0]), duration=durata)
    else:
        el = m21.chord.Chord([scala.nome(a) for a in ev.altezze], duration=durata)
    el.volume.velocityIsRelative = False
    el.volume.velocity = ev.velocita
    if ev.corona:
        f = m21.expressions.Fermata()
        f.type = 'upright'
        el.expressions.append(f)
    return el


def costruisci_parte(chiave: str, battute: list[list[Ev]], sezioni: list[Sezione],
                     con_indicazioni: bool) -> m21.stream.Part:
    nome, abbr, classe, programma = STRUMENTI[chiave]
    parte = m21.stream.Part(id=chiave)
    parte.partName, parte.partAbbreviation = nome, abbr
    strumento = classe()
    strumento.partName, strumento.partAbbreviation = nome, abbr
    if programma is not None:
        strumento.midiProgram = programma
    parte.insert(0, strumento)
    inizi = {s.prima: s for s in sezioni}
    for numero, eventi in enumerate(battute, start=1):
        misura = m21.stream.Measure(number=numero)
        if numero == 1:
            if chiave == 'Tamb':
                misura.insert(0, m21.clef.PercussionClef())
            elif chiave == 'Acc_ms':
                misura.insert(0, m21.clef.BassClef())
            else:
                misura.insert(0, m21.clef.TrebleClef())
            if chiave != 'Tamb':
                misura.insert(0, m21.key.KeySignature(3))
            misura.insert(0, m21.meter.TimeSignature('6/8'))
            if con_indicazioni:
                testo, bpm = ANDAMENTO
                misura.insert(0, m21.tempo.MetronomeMark(text=testo, number=bpm,
                                                         referent=m21.duration.Duration(1.5)))
        if con_indicazioni and numero in inizi:
            sez = inizi[numero]
            misura.insert(0, m21.expressions.RehearsalMark(sez.nome))
            misura.insert(0, m21.dynamics.Dynamic(sez.dinamica))
        offset = 0.0
        for ev in eventi:
            misura.insert(offset, _elemento(ev))
            offset += ev.durata / 4
        parte.append(misura)
    parte.getElementsByClass(m21.stream.Measure).last().rightBarline = m21.bar.Barline('final')
    return parte


def costruisci_partitura(parti: dict[str, list[list[Ev]]], sezioni: list[Sezione]) -> m21.stream.Score:
    partitura = m21.stream.Score()
    meta = m21.metadata.Metadata()
    meta.title, meta.subtitle, meta.composer = TITOLO, SOTTOTITOLO, AUTORE
    partitura.metadata = meta
    costruite = []
    for chiave in STRUMENTI:
        p = costruisci_parte(chiave, parti[chiave], sezioni, con_indicazioni=(chiave == 'Fl1'))
        partitura.insert(0, p)
        costruite.append(p)
    fisarm = [p for p in costruite if p.id.startswith('Acc')]
    partitura.insert(0, m21.layout.StaffGroup(fisarm, name='Fisarmonica', abbreviation='Fisarm.',
                                              symbol='brace', barTogether=True))
    return partitura


def esporta(partitura: m21.stream.Score, cartella: Path, nome: str) -> tuple[Path, Path]:
    xml = partitura.write('musicxml', fp=cartella / f'{nome}.musicxml')
    mid = partitura.write('midi', fp=cartella / f'{nome}.mid')
    return Path(xml), Path(mid)
