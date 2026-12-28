# Esperimento 02: Tarantella siciliana in Si minore

Prima danza della suite (tarantella, valzer, mazurka) costruita su una stessa cellula.
Piano scritto prima del codice: [PIANO.md](PIANO.md).

**Organico**: Flauto 1 (melodia), Flauto 2 (terza sopra, solo dove ha senso), due mandolini,
fisarmonica (due righi), tamburello. **60 battute, 6/8, Presto, ♩. = 126.**

## Idea armonica

Lo schema è quello della tarantella da zufolo: con lo zufolo in Do si suona Re minore, Re minore,
poi Do maggiore, cioè solo le note della scala di Do. Qui lo strumento è in La, quindi
**Si minore, Si minore, La maggiore**: le sette note sono sempre quelle di La maggiore
(tre diesis in armatura) e cambia solo la nota-casa. Il maggiore è il VII grado abbassato,
non il relativo. Il sesto grado di Si è Sol♯ (dorico); il Sol naturale non compare mai.
Il La♯ non compare mai: la dominante è il Fa♯ minore diatonico (Fa♯-La-Do♯).

## Forma

| Battute | Sezione | Tonalità | Giro armonico (una battuta = un accordo) |
|---|---|---|---|
| 1-2 | Intro | Si min | Bm Bm: tamburello solo, poi i mandolini con la cellula |
| 3-10 | A | Si min | Bm Bm A Bm / Bm A F#m Bm |
| 11-18 | A bis | Si min | come A, nella seconda frase entra il Flauto 2 |
| 19-26 | B | Si min | E A Bm Bm / E A F#m F#m |
| 27-34 | B bis | Si min | come B, due flauti, rullo di tamburello su F#m |
| 35-42 | C | **La magg** | A A D A / A E A A |
| 43-50 | C bis | La magg | come C |
| 51-58 | A' | Si min | come A, due flauti |
| 59-60 | Coda | Si min | la cellula sale di un'ottava, accordo finale di Si minore |

## Materiale comune alla suite

Cellula generatrice: **Fa♯4-Si4-Do♯5-Re5** (gradi 5-1-2-3 di Si minore), in forma di
"salto di quarta e passo congiunto" (+3, +1, +1 gradi della scala).

- **a** (bb. 3, 7, 19, ...): la cellula in Si minore; **c** (b. 35): la stessa forma in La maggiore (Mi4-La4-Si4-Do♯5).
- **a-inv** (b. 23): la cellula rovesciata (Do♯6-Sol♯5-Fa♯5-Mi5).
- **b**: discesa di cinque note (quattro gradi) Fa♯5-Si4 a chiusura di A.

Valzer e mazurka erediteranno questa cellula (allargata nel valzer, puntata nella mazurka).

## Come è fatto

```
python componi.py     # scrive tarantella_si_minore.musicxml, .mid e l'anteprima HTML
python verifica.py    # rilegge il MusicXML, controlla le regole, scrive rapporto_verifica.txt
```

- `tarantella/scala.py`: tutte le altezze sono gradi della scala di La maggiore (il pezzo non esce mai dalle sette note).
- `tarantella/materiali.py`: giro armonico, voicing e melodie come dati.
- `tarantella/forma.py`: ripetizioni scritte per esteso e costruzione delle sette parti.
- `tarantella/partitura.py`: music21, MusicXML e MIDI.
- `verifica.py`: indipendente dal generatore (riscrive il giro armonico dal piano).

Il verificatore è stato provato su partiture sbagliate apposta (Sol naturale, nota fuori
estensione, Flauto 2 non in terza, basso sbagliato, La♯ nel maggiore, tamburello mancante, urto di semitono, basso che risale, frase senza respiro, La♯):
tutte le mutazioni sono intercettate.

Le frasi si sentono: ogni frase di 4 battute chiude con una nota lunga e un respiro del Flauto 1
(per esempio Re lungo e pausa alla battuta 4 di A, Si lungo e pausa alla battuta 8), controllato dalla regola 13.

L'anteprima HTML permette di scegliere gli strumenti da ascoltare: un interruttore per ciascuno,
un tasto "solo" e "Tutti". Il MIDI completo viene filtrato per traccia nel browser.

Accompagnamento: il basso della fisarmonica è sempre discendente (radice sull'1, poi la nota sotto sul 4:
Si3-Fa♯3, La3-Mi3, Mi3-Si2, Re3-La2, Fa♯3-Do♯3), basso e accordo sono colpi brevi (una croma) e il Mandolino 2
tace dove la melodia sta a un semitono; il Flauto 2 evita le terze che urterebbero l'accordo
(dove la terza urterebbe sale di una quarta). Il verificatore controlla che non
restino seconde minori o settime maggiori tra parti diverse (regola 11).

I mandolini sono scritti con le note lunghe ripetute a crome (il tremolo per esteso);
nel MIDI il mandolino usa il timbro "chitarra a corde d'acciaio" perché il General MIDI non ha il mandolino.
