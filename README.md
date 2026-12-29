# ars-algorithmica

**A sound workshop (*una bottega sonora*) for music written as code.**

In a Renaissance *bottega*, apprentices learned a craft by making real pieces under real
constraints. This repository works the same way: each experiment is a piece of music
built from source code, with the rules of its style written down as checks the code
must pass. The output is the kind of material musicians actually use: a score you can open in
MuseScore (MusicXML) and a MIDI file you can listen to.

The idea is not to have a machine "improvise" music, but to treat composition as
engineering in the old sense of the word: plan, materials, transformations,
verification.

## Experiments

| # | Experiment | What it explores |
|---|---|---|
| 01 | [Fuga a due voci in Re minore](experiments/01-fuga-re-minore/) · [listen and read the score](https://viciuslio.github.io/ars-algorithmica/experiments/01-fuga-re-minore/fuga-in-re-minore-ars-algo.html) | A 74-bar two-part fugue for two flutes in the style of J.S. Bach. Subject, tonal answer, invertible countersubject, inversion and strettos are derived by diatonic transformations, and a verifier checks range, parallel fifths/octaves, dissonance treatment, breathing points and every thematic entry. |
| 02 | [Tarantella siciliana in Si minore](experiments/02-tarantella-si-minore/) · [listen and read the score](https://viciuslio.github.io/ars-algorithmica/experiments/02-tarantella-si-minore/tarantella-in-si-minore-ars-algo.html) | A 60-bar tarantella in 6/8 for two flutes, two mandolins, accordion and tambourine: Si minor, Si minor, then A major (the "pipe in A" pattern of the folk tarantella). It introduces the generating cell that the waltz and the mazurka reuse; the verifier checks scale, accents, thirds in the second flute, bass roots and phrase closures. |
| 03 | [Valzer in Fa diesis minore](experiments/03-valzer-fa-diesis-minore/) · [listen and read the score](https://viciuslio.github.io/ars-algorithmica/experiments/03-valzer-fa-diesis-minore/valzer-in-fa-diesis-minore-ars-algo.html) | A 44-bar waltz in 3/4 on the same generating cell (Fa#-Si-Do#-Re), widened: F# minor, then A major, with a "pum-ta-ta" accompaniment, thirds in the second flute and a verifier that also checks for semitone clashes between parts. |
| 04 | [Mazurka in Si minore](experiments/04-mazurka-si-minore/) · [listen and read the score](https://viciuslio.github.io/ars-algorithmica/experiments/04-mazurka-si-minore/mazurka-in-si-minore-ars-algo.html) | A 44-bar mazurka in 3/4 closing the suite: the same cell with a dotted rhythm, the accent on the second beat, a descending bass; B minor, then A major. |
| 05 | [Amarena, marcia sinfonica in Mi bemolle](experiments/05-marcia-sinfonica/) · [listen and read the score](https://viciuslio.github.io/ars-algorithmica/experiments/05-marcia-sinfonica/marcia-sinfonica-ars-algo.html) | *Amarena*: a first draft of a 111-bar concert march for symphonic band (21 parts, 4/4, quarter = 120): introduction, a first tune built on Fibonacci phrase lengths with its countermelody, an intermezzo through the Neapolitan, a varied second tune, and a finale that recalls the first tune modulating to E major. Countermelodies are solved as invertible counterpoint and checked by a verifier; the page has a score and parts viewer with print to PDF. Work in progress. |

Each experiment folder contains its own plan (`PIANO.md`), the generator, the
verifier, the generated score and MIDI, an HTML preview (score, playback with
instrument samples and a clickable map of the form) and a README describing the form bar by bar.
The experiment documents are written in Italian; the code is commented in Italian.

## Principles

- **Plan before code.** Every piece starts from a written plan: materials, form, constraints.
- **Write the material once, derive the rest.** Answers, inversions, transpositions and
  sequences are functions, not copy-paste.
- **Constraints are tests.** Range, voice leading, dissonance treatment and form are
  checked automatically on the exported score, not just on internal data.
- **Plain data first.** Music lives as simple Python data until the last step; music21
  is used only for engraving and export, so the core ideas stay portable.
- **Outputs musicians can use.** MusicXML for notation software, MIDI for listening.

## Getting started

Requires Python 3.10+.

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt     # Linux/macOS: .venv/bin/python
cd experiments/01-fuga-re-minore
../../.venv/Scripts/python componi.py     # writes fuga_re_minore.musicxml and .mid
../../.venv/Scripts/python verifica.py    # verifies the score, writes rapporto_verifica.txt
```

Every experiment is run the same way from its own folder, for example the tarantella:

```bash
cd experiments/02-tarantella-si-minore
../../.venv/Scripts/python componi.py     # writes tarantella_si_minore.musicxml, .mid and the HTML preview
../../.venv/Scripts/python verifica.py    # verifies the score, writes rapporto_verifica.txt
```

Open the `.musicxml` file with [MuseScore](https://musescore.org) to see and hear the score.

## Possible next experiments

- Canons and invertible counterpoint generated from constraints (a small search engine for
  countersubjects and stretto distances).
- Four-part chorale harmonization with a rule checker.
- Process music (phasing, additive rhythms) where the score is a function of time.
- A shared toolkit extracted from the experiments: notation, transformations, analysis.

## Tools

[music21](https://web.mit.edu/music21/) for notation and export ·
[MuseScore](https://musescore.org) to open the scores.

## License

Code: [MIT](LICENSE). Music (scores, MIDI files and the musical material in the code):
[CC BY 4.0](LICENSE-MUSIC.md). Reuse is welcome, just credit the source.
