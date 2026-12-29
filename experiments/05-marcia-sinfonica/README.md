# Esperimento 05: Amarena, marcia sinfonica in Mi bemolle maggiore

*Amarena* è una marcia sinfonica da concerto (4/4, ♩ = 120) per banda, nello stile di *Cuore siciliano*, *Antoniana*, *Erian*.
Prima stesura completa a **21 parti**, scritta come codice Python con music21.

## Forma (111 battute eseguite)

| Sezione | Battute | Note |
|---|---|---|
| Introduzione | 8 | fanfara in unisono sulla cellula, rullo, sospesa sul Si♭7 |
| Canto I (1ª volta) | 21 | frasi 5+3+5+5+3 (Fibonacci), culmine al punto aureo (batt. 14), controcanto solo in risposta |
| Canto I (2ª volta) | 21 | con il controcanto sempre presente (contrappunto invertibile) |
| Intermezzo | 8 | Mi♭ → Si♭ con la napoletana Do♭ → Do minore |
| Canto II (1ª volta) | 16 | aria in Do minore, poi fanfara in La♭ |
| Canto II (2ª volta) | 16 | variato con le semicrome dei clarinetti, controcanto in note lunghe |
| Grandioso | 21 | richiamo del canto I che modula in Mi maggiore (la napoletana) e torna in Mi♭, squilli di tromba |

I ritornelli sono scritti estesi (nessun segno di ritornello).

## File

- `marcia_sinfonica.musicxml`: partitura (strumenti traspositori in tonalità di scrittura); `parti/`: le 21 parti staccate
- `marcia_sinfonica.mid`: suono reale; `marcia-sinfonica-ars-algo.html`: ascolto (tutta e sezione per sezione) e lettore di partitura e parti (OpenSheetMusicDisplay), con stampa/PDF
- `prototipo_canti.py`: canti, controcanti (risolutore + verificatore) e prototipo d'ascolto; `componi.py`: orchestrazione e export
- `verifica.py` → `rapporto_verifica.txt`; `PIANO.md`, `GRIGLIA.md`: piano e griglia battuta per battuta

## Comandi

```
python prototipo_canti.py   # canti e controcanti, ascolto dei soli canti
python componi.py           # partitura, parti, MIDI, anteprima
python verifica.py          # controlli sui file scritti
```

## Limiti onesti

- Nessun PDF già pronto: nella pagina `marcia-sinfonica-ars-algo.html` si sceglie la parte e si usa "Stampa / salva PDF" (dialogo del browser); in alternativa i MusicXML si aprono in MuseScore.
- Le parti staccate hanno le pause multiple; la partitura generale no.
- Orchestrazione a regole (raddoppi, tenute, controtempi): da giudicare all'ascolto, non è "rifinita a mano".
- Gli omaggi ai maestri non ci sono ancora; urti melodia/armonia sui tempi forti: vedere il rapporto.
