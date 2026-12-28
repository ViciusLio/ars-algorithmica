# Esperimento 03: Valzer in Fa diesis minore

Seconda danza della suite (tarantella, valzer, mazurka), costruita sulla stessa cellula
Fa♯-Si-Do♯-Re. Piano: [PIANO.md](PIANO.md) (scritto in parallelo al codice, vedi lì le scelte da rivedere).

**Organico**: Flauto 1 (melodia), Flauto 2 (terza sopra), due mandolini, fisarmonica, tamburello.
**44 battute, 3/4, Valzer lento, ♩ = 132.** Fa♯ minore (eolio), poi La maggiore: sempre le sette note della scala di La.

## Forma

| Battute | Sezione | Tonalità | Giro armonico |
|---|---|---|---|
| 1-2 | Intro | Fa♯ min | F#m F#m |
| 3-10 | A | Fa♯ min | F#m F#m Bm F#m / D E Bm F#m |
| 11-18 | A bis | Fa♯ min | come A, entra il Flauto 2 nella seconda frase |
| 19-26 | B | La magg | A A D E / A F#m E A |
| 27-34 | B bis | La magg | come B |
| 35-42 | A' | Fa♯ min | come A, due flauti |
| 43-44 | Coda | Fa♯ min | Bm F#m |

La cellula compare allargata in A (bb. 3-4), in maggiore in B (bb. 19-20) e invertita (b. 23);
la discesa per gradi Sol♯5-Do♯5 è alla battuta 9. Ogni frase chiude con nota lunga e respiro.

## Come è fatto

```
python componi.py     # scrive valzer_fa_diesis_minore.musicxml, .mid e l'anteprima HTML
python verifica.py    # rilegge il MusicXML, controlla le regole, scrive rapporto_verifica.txt
```

Stessa struttura della tarantella (`valzer/scala.py`, `materiali.py`, `forma.py`, `partitura.py`, `anteprima.py`).
Il verificatore è provato su partiture sbagliate apposta (Sol naturale, urto di semitono, basso sbagliato,
tamburello mancante, frase senza respiro, terza sbagliata): tutte intercettate.
L'anteprima HTML permette di scegliere gli strumenti da ascoltare (interruttore, "solo", "Tutti").
