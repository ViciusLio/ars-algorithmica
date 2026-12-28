"""Anteprima HTML autonoma della tarantella: partitura, ascolto e mappa della forma in una pagina.

La pagina contiene già il MusicXML e il MIDI (nessun file esterno da caricare),
quindi si apre anche con un doppio clic; su GitHub Pages diventa la vetrina
dell'esperimento. Le librerie arrivano da CDN:
OpenSheetMusicDisplay per la partitura, html-midi-player per l'audio.
"""
from __future__ import annotations

import base64
import json
from pathlib import Path

from .forma import Sezione
from .partitura import STRUMENTI

TITOLO_PAGINA = 'Tarantella siciliana in Si minore · ars-algo'
SECONDI_PER_BATTUTA = 2 * 60 / 126  # 6/8 a ♩. = 126: due battiti a battuta

DESCRIZIONI = {
    'Intro': 'Tamburello solo, poi i mandolini annunciano la cellula Fa#-Si-Do#-Re.',
    'A': 'Il tema in Si minore: la cellula, poi la discesa che chiude in tonica. Il Flauto 1 canta da solo.',
    'A bis': 'Ripresa: nella seconda frase entra il Flauto 2 una terza sopra.',
    'B': 'Più acuto e più mosso: la cellula sale su Mi maggiore (IV) e si inverte.',
    'B bis': 'Ripresa con i due flauti in terze; rullo di tamburello sulla dominante Fa# maggiore.',
    'C': 'Cambio di colore: La maggiore (VII, come il Do maggiore dello zufolo in Do). Stessa cellula.',
    'C bis': 'Ripresa del maggiore, due flauti in terze.',
    "A'": 'Ritorno in Si minore, due flauti in terze, chiude in tonica.',
    'Coda': 'La cellula sale di un\'ottava, rullo, accordo finale di Si minore.',
}
REPO = 'https://github.com/ViciusLio/ars-algorithmica'

_MODELLO = """<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITOLO__</title>
<meta name="description" content="Tarantella siciliana in Si minore per due flauti, due mandolini, fisarmonica e tamburello, scritta come codice Python con music21: partitura, ascolto e forma.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,500;0,600;1,500&family=Inter:wght@400;500;600&display=swap">
<style>
  :root {
    color-scheme: light;
    --carta: #f7f3ec; --foglio: #ffffff; --inchiostro: #1f1b16; --tenue: #6b6257;
    --linea: #e3d9ca; --accento: #8c2f39; --accento-chiaro: #f1dfdc;
    --intro: #d9cdb9; --maggiore: #c9892f; --coda: #5c1f27;
  }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--carta); color: var(--inchiostro);
         font: 16px/1.55 Inter, system-ui, sans-serif; }
  main { max-width: 1100px; margin: 0 auto; padding: 40px 16px 64px; }
  header { margin-bottom: 28px; }
  .marchio { font-size: 13px; letter-spacing: .14em; text-transform: uppercase; color: var(--accento); font-weight: 600; }
  h1 { font: 600 clamp(36px, 6vw, 56px)/1.05 'EB Garamond', Georgia, serif; margin: 6px 0 6px; }
  .sottotitolo { font: italic 500 22px/1.3 'EB Garamond', Georgia, serif; color: var(--tenue); margin: 0 0 4px; }
  .dedica { font: italic 500 15px/1.4 'EB Garamond', Georgia, serif; color: var(--accento); margin: 0 0 14px; }
  .dati { display: flex; flex-wrap: wrap; gap: 8px; margin: 0; padding: 0; list-style: none; }
  .dati li { font-size: 13px; padding: 4px 10px; border: 1px solid var(--linea); border-radius: 999px; background: var(--foglio); }
  section { margin-top: 28px; }
  h2 { font: 600 24px/1.2 'EB Garamond', Georgia, serif; margin: 0 0 12px; }
  .riquadro { background: var(--foglio); border: 1px solid var(--linea); border-radius: 12px; padding: 18px; }
  midi-player { display: block; width: 100%; }
  midi-player::part(control-panel) { background: var(--accento-chiaro); border-radius: 10px; }
  midi-player::part(play-button) { color: var(--accento); }
  midi-player::part(seek-bar) { accent-color: var(--accento); }
  .strumenti { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; align-items: center; }
  .strumenti .titolo { font-size: 13px; color: var(--tenue); margin-right: 4px; }
  .strumento { display: inline-flex; align-items: center; border: 1px solid var(--linea); border-radius: 999px;
               background: var(--foglio); font-size: 14px; overflow: hidden; }
  .strumento label { display: flex; align-items: center; gap: 6px; padding: 5px 4px 5px 12px; cursor: pointer; }
  .strumento button { border: 0; border-left: 1px solid var(--linea); background: transparent; color: var(--tenue);
                      font: 500 12px Inter, sans-serif; padding: 6px 10px; cursor: pointer; }
  .strumento button:hover { background: var(--accento-chiaro); color: var(--accento); }
  .strumento.spento { opacity: .5; }
  .strumento input { accent-color: var(--accento); }
  .tutti { border: 1px solid var(--accento); background: transparent; color: var(--accento); border-radius: 999px;
           font: 500 13px Inter, sans-serif; padding: 5px 12px; cursor: pointer; }
  .tutti:hover { background: var(--accento); color: #fff; }
  .stato { font-size: 14px; color: var(--tenue); margin-top: 10px; min-height: 1.5em; }
  .stato strong { color: var(--inchiostro); }
  .scarica { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 14px; }
  .scarica a { font-size: 14px; color: var(--accento); text-decoration: none; border: 1px solid var(--accento);
               border-radius: 8px; padding: 6px 12px; }
  .scarica a:hover { background: var(--accento); color: #fff; }
  .linea-tempo { display: flex; height: 44px; border-radius: 8px; overflow: hidden; border: 1px solid var(--linea); }
  .linea-tempo button { border: 0; padding: 0; cursor: pointer; font: 600 11px Inter, sans-serif; color: var(--inchiostro);
                        border-right: 1px solid rgba(255,255,255,.6); overflow: hidden; white-space: nowrap; text-overflow: ellipsis; padding: 0 4px; }
  .linea-tempo button:last-child { border-right: 0; }
  .linea-tempo button[data-tipo="minore"] { background: var(--accento); color: #fff; }
  .linea-tempo button[data-tipo="intro"] { background: var(--intro); }
  .linea-tempo button[data-tipo="maggiore"] { background: var(--maggiore); color: #fff; }
  .linea-tempo button[data-tipo="coda"] { background: var(--coda); color: #fff; }
  .linea-tempo button.attiva { outline: 3px solid var(--inchiostro); outline-offset: -3px; }
  .legenda { margin: 14px 0 0; padding: 0; list-style: none; display: grid; gap: 6px 18px;
             grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); }
  .legenda li { font-size: 14px; display: grid; grid-template-columns: 76px 1fr; gap: 8px; padding: 6px 8px; border-radius: 6px; cursor: pointer; }
  .legenda li:hover, .legenda li.attiva { background: var(--accento-chiaro); }
  .legenda .battute { color: var(--tenue); font-variant-numeric: tabular-nums; white-space: nowrap; }
  .legenda .nome { font-weight: 600; }
  .legenda .descr { display: block; color: var(--tenue); font-size: 13px; }
  #partitura { min-height: 240px; }
  #partitura .attesa { color: var(--tenue); font-style: italic; }
  footer { margin-top: 40px; font-size: 13px; color: var(--tenue); border-top: 1px solid var(--linea); padding-top: 16px; }
  footer a { color: var(--accento); }
</style>
</head>
<body>
<main>
  <header>
    <div class="marchio">ars-algo · esperimento 02</div>
    <h1>Tarantella in Si minore</h1>
    <p class="sottotitolo">per due flauti, due mandolini, fisarmonica e tamburello</p>
    <ul class="dati">
      <li>__BATTUTE__ battute</li><li>6/8</li><li>Presto, ♩. = 126</li><li>Si min, Si min, La magg</li>
      <li>scritta come codice Python con music21</li>
    </ul>
  </header>

  <section aria-labelledby="ascolto">
    <h2 id="ascolto">Ascolto</h2>
    <div class="riquadro">
      <midi-player id="lettore" src="data:audio/midi;base64,__MIDI__" sound-font></midi-player>
      <div class="strumenti" id="strumenti" role="group" aria-label="Strumenti da ascoltare">
        <span class="titolo">Strumenti</span>
      </div>
      <div class="stato" id="stato">Premi play: i campioni degli strumenti si caricano al primo ascolto.</div>
      <div class="scarica">
        <a href="__NOME__.musicxml" download>Partitura MusicXML (per MuseScore)</a>
        <a href="__NOME__.mid" download>File MIDI</a>
        <a href="__REPO__/tree/main/experiments/02-tarantella-si-minore">Codice sorgente</a>
      </div>
    </div>
  </section>

  <section aria-labelledby="forma">
    <h2 id="forma">Forma</h2>
    <div class="riquadro">
      <div class="linea-tempo" id="linea-tempo" role="list"></div>
      <ul class="legenda" id="legenda"></ul>
    </div>
  </section>

  <section aria-labelledby="titolo-partitura">
    <h2 id="titolo-partitura">Partitura</h2>
    <div class="riquadro"><div id="partitura"><p class="attesa">Caricamento della partitura…</p></div></div>
  </section>

  <footer>
    Generata da <code>componi.py</code> e controllata da <code>verifica.py</code> nel repository
    <a href="__REPO__">ars-algorithmica</a>. Codice MIT, musica CC BY 4.0.
  </footer>
</main>

<script src="https://cdn.jsdelivr.net/combine/npm/tone@14.7.58,npm/@magenta/music@1.23.1/es6/core.js,npm/focus-visible@5,npm/html-midi-player@1.5.0"></script>
<script src="https://cdn.jsdelivr.net/npm/opensheetmusicdisplay@1.8.9/build/opensheetmusicdisplay.min.js"></script>
<script>
const SEZIONI = __SEZIONI__;
const SECONDI_PER_BATTUTA = __SPB__;
const PARTITURA = __XML__;
const MIDI_B64 = "__MIDI__";
const STRUMENTI = __STRUMENTI__;   // nell'ordine delle tracce MIDI 1..7

const lettore = document.getElementById('lettore');
const stato = document.getElementById('stato');
const linea = document.getElementById('linea-tempo');
const legenda = document.getElementById('legenda');
const totale = SEZIONI[SEZIONI.length - 1].ultima;

function tipo(s) {
  if (s.nome === 'Intro') return 'intro';
  if (s.nome === 'Coda') return 'coda';
  return /maggiore/.test(s.tonalita) ? 'maggiore' : 'minore';
}

function vaiA(sezione) {
  try {
    lettore.currentTime = (sezione.prima - 1) * SECONDI_PER_BATTUTA;
    if (!lettore.playing) lettore.start();
  } catch (e) { /* il lettore non è ancora pronto */ }
  evidenzia(sezione.prima);
}

SEZIONI.forEach((s, i) => {
  const n = s.ultima - s.prima + 1;
  const b = document.createElement('button');
  b.dataset.tipo = tipo(s);
  b.style.flex = n;
  b.title = `${s.nome}, bb.${s.prima}-${s.ultima}`;
  b.textContent = n >= 2 ? s.nome : '';
  b.setAttribute('role', 'listitem');
  b.addEventListener('click', () => vaiA(s));
  linea.appendChild(b);
  const li = document.createElement('li');
  li.innerHTML = `<span class="battute">bb.${s.prima}-${s.ultima}</span>` +
    `<span><span class="nome">${s.nome}</span> · ${s.tonalita}<span class="descr">${s.descrizione}</span></span>`;
  li.addEventListener('click', () => vaiA(s));
  legenda.appendChild(li);
});

function evidenzia(battuta) {
  const i = SEZIONI.findIndex(s => battuta >= s.prima && battuta <= s.ultima);
  [...linea.children].forEach((el, k) => el.classList.toggle('attiva', k === i));
  [...legenda.children].forEach((el, k) => el.classList.toggle('attiva', k === i));
  if (i >= 0) stato.innerHTML = `Battuta <strong>${battuta}</strong> di ${totale} · <strong>${SEZIONI[i].nome}</strong> (${SEZIONI[i].tonalita})`;
}

// ---- Scelta degli strumenti: il MIDI completo viene filtrato per traccia e riassegnato al lettore ----
const contenitore = document.getElementById('strumenti');
const attivi = new Set(STRUMENTI.map((_, i) => i));
let sequenzaPiena = null;
let tracce = [];  // valori distinti di note.instrument, nell'ordine delle tracce

function sequenza() {
  if (!sequenzaPiena) {
    const bytes = Uint8Array.from(atob(MIDI_B64), c => c.charCodeAt(0));
    sequenzaPiena = core.midiToSequenceProto(bytes);
    tracce = [...new Set(sequenzaPiena.notes.map(n => n.instrument))].sort((a, b) => a - b);
  }
  return sequenzaPiena;
}

async function applica() {
  const piena = sequenza();
  const t = lettore.currentTime, suonava = lettore.playing;
  const consentiti = new Set([...attivi].map(i => tracce[i]));
  // assegnare una nuova sequenza ferma il lettore e ricarica i campioni: si riparte dall'evento 'load'
  const pronto = new Promise(ok => lettore.addEventListener('load', ok, { once: true }));
  lettore.noteSequence = Object.assign({}, piena, { notes: piena.notes.filter(n => consentiti.has(n.instrument)) });
  aggiornaChip();
  await Promise.race([pronto, new Promise(ok => setTimeout(ok, 20000))]);
  if (t > 0) lettore.currentTime = t;      // la nuova sequenza riparte da 0: si torna al punto di prima
  if (suonava) lettore.start();
}

const chip = [];
function aggiornaChip() {
  chip.forEach((c, i) => {
    c.el.classList.toggle('spento', !attivi.has(i));
    c.casella.checked = attivi.has(i);
  });
}

STRUMENTI.forEach((nome, i) => {
  const el = document.createElement('span');
  el.className = 'strumento';
  const label = document.createElement('label');
  const casella = document.createElement('input');
  casella.type = 'checkbox'; casella.checked = true;
  casella.addEventListener('change', () => {
    if (casella.checked) attivi.add(i);
    else if (attivi.size > 1) attivi.delete(i);   // almeno uno strumento deve restare acceso
    applica();
  });
  label.append(casella, nome);
  const solo = document.createElement('button');
  solo.type = 'button'; solo.textContent = 'solo'; solo.title = `Ascolta solo: ${nome}`;
  solo.addEventListener('click', () => { attivi.clear(); attivi.add(i); applica(); });
  el.append(label, solo);
  contenitore.appendChild(el);
  chip.push({ el, casella });
});
const tutti = document.createElement('button');
tutti.type = 'button'; tutti.className = 'tutti'; tutti.textContent = 'Tutti';
tutti.addEventListener('click', () => { STRUMENTI.forEach((_, i) => attivi.add(i)); applica(); });
contenitore.appendChild(tutti);

lettore.addEventListener('note', () => evidenzia(Math.min(totale, Math.floor(lettore.currentTime / SECONDI_PER_BATTUTA) + 1)));
lettore.addEventListener('stop', () => { [...linea.children, ...legenda.children].forEach(el => el.classList.remove('attiva')); });

const osmd = new opensheetmusicdisplay.OpenSheetMusicDisplay('partitura', {
  autoResize: true, backend: 'svg', drawTitle: false, drawSubtitle: false, drawComposer: false,
  drawPartNames: true, drawMeasureNumbers: true,
});
osmd.load(PARTITURA).then(() => { osmd.zoom = window.innerWidth < 700 ? 0.6 : 0.85; osmd.render(); })
  .catch(e => { document.getElementById('partitura').textContent = 'Impossibile mostrare la partitura: ' + e; });
</script>
</body>
</html>
"""


def scrivi_anteprima(cartella: Path, nome: str, sezioni: list[Sezione], file_html: str) -> Path:
    """Scrive la pagina HTML con MusicXML e MIDI incorporati."""
    xml = (cartella / f'{nome}.musicxml').read_text(encoding='utf-8')
    midi = base64.b64encode((cartella / f'{nome}.mid').read_bytes()).decode('ascii')
    dati_sezioni = [dict(nome=s.nome, prima=s.prima, ultima=s.ultima, tonalita=s.tonalita,
                         descrizione=DESCRIZIONI[s.nome]) for s in sezioni]

    def js(valore) -> str:  # JSON sicuro dentro <script>
        return json.dumps(valore, ensure_ascii=False).replace('</', '<\\/')

    pagina = (_MODELLO
              .replace('__TITOLO__', TITOLO_PAGINA)
              .replace('__BATTUTE__', str(sezioni[-1].ultima))
              .replace('__NOME__', nome)
              .replace('__REPO__', REPO)
              .replace('__SPB__', str(SECONDI_PER_BATTUTA))
              .replace('__SEZIONI__', js(dati_sezioni))
              .replace('__STRUMENTI__', js([v[0] for v in STRUMENTI.values()]))
              .replace('__MIDI__', midi)
              .replace('__XML__', js(xml)))
    percorso = cartella / file_html
    percorso.write_text(pagina, encoding='utf-8')
    return percorso
