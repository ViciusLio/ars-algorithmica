# Esperimento 04: Mazurka in Si minore

Terza danza della suite (tarantella, valzer, mazurka), costruita sulla stessa cellula
Fa♯-Si-Do♯-Re. Piano: [PIANO.md](PIANO.md) (scritto in parallelo al codice, vedi lì le scelte da rivedere).

**Organico**: Flauto 1 (melodia), Flauto 2 (terza sopra), due mandolini, fisarmonica, tamburello.
**44 battute, 3/4, Tempo di mazurka, ♩ = 132.** Si minore (dorico), poi La maggiore: sempre le sette note della scala di La.

La mazurka si riconosce dal **ritmo puntato** (croma puntata e semicroma), dall'**accento sul secondo tempo**
(un solo accordo della mano destra, colpo forte del tamburello) e dal **basso discendente** (radice sull'1, la nota sotto sul 3).

## Forma

| Battute | Sezione | Tonalità | Giro armonico |
|---|---|---|---|
| 1-2 | Intro | Si min | Bm Bm |
| 3-10 | A | Si min | Bm Bm A Bm / Bm A F#m Bm |
| 11-18 | A bis | Si min | come A, entra il Flauto 2 nella seconda frase |
| 19-26 | B | La magg | A A D E / A F#m E A |
| 27-34 | B bis | La magg | come B |
| 35-42 | A' | Si min | come A, due flauti |
| 43-44 | Coda | Si min | Bm Bm |

## Come è fatto

```
python componi.py     # scrive mazurka_si_minore.musicxml, .mid e l'anteprima HTML
python verifica.py    # rilegge il MusicXML, controlla le regole, scrive rapporto_verifica.txt
```

Stessa struttura della tarantella (`mazurka/scala.py`, `materiali.py`, `forma.py`, `partitura.py`, `anteprima.py`).
Le melodie sono scritte in semicrome per poter esprimere il ritmo puntato.
Il verificatore è provato su partiture sbagliate apposta (Sol naturale, accento sul 2 mancante, basso che risale,
ritmo non puntato, urto di semitono, frase senza respiro): tutte intercettate.
L'anteprima HTML permette di scegliere gli strumenti da ascoltare (interruttore, "solo", "Tutti").
