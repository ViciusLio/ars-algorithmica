"""Pagina HTML autonoma: ascolto (tutta e per sezione) e lettore di partitura e parti (OpenSheetMusicDisplay).

Le parti sono dentro la pagina (MusicXML compresso, nessun file esterno da caricare). Il tasto "Stampa / PDF" stampa solo
la parte che si sta guardando: dal dialogo di stampa del browser si sceglie "Salva come PDF".
"""
from __future__ import annotations

import base64
import gzip
import json
from pathlib import Path


def _gz(fp: Path) -> str:
    return base64.b64encode(gzip.compress(fp.read_bytes(), 9)).decode('ascii')


def _b64(fp: Path) -> str:
    return base64.b64encode(fp.read_bytes()).decode('ascii')


def scrivi_html(titolo: str, battute: int, sezioni, mid: Path, per_sezione, score: Path, parti: list[tuple[str, Path]],
                uscita: Path) -> Path:
    righe, bar = [], 1
    for s in sezioni:
        righe.append(f'<tr><td><b>{s.lettera}</b></td><td>{bar}-{bar + s.n - 1}</td><td>{s.nome}</td><td>{s.dinamica}</td></tr>')
        bar += s.n
    blocchi = ''.join(f'<section><h3>{s.nome}</h3><midi-player src="data:audio/midi;base64,{_b64(fp)}" sound-font>'
                      f'</midi-player></section>' for s, fp in per_sezione)
    dati = [{'nome': 'Partitura generale (21 righi, lenta da disegnare)', 'gz': _gz(score), 'file': score.name}]
    dati += [{'nome': nome, 'gz': _gz(fp), 'file': 'parti/' + fp.name} for nome, fp in parti]
    html = f"""<!doctype html><html lang="it"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{titolo}, marcia sinfonica (prima stesura)</title>
<style>
body{{font:16px/1.5 system-ui,sans-serif;max-width:1000px;margin:32px auto;padding:0 16px;color:#1f1b16;background:#f7f3ec}}
h1{{margin:0 0 4px}} section,.riq{{background:#fff;border:1px solid #e3d9ca;border-radius:10px;padding:10px 16px;margin:12px 0}}
h3{{margin:4px 0}} midi-player{{display:block;width:100%}} table{{border-collapse:collapse}} td{{padding:2px 14px 2px 0}}
#scelta button{{margin:3px;padding:5px 10px;border:1px solid #8c2f39;background:#fff;color:#8c2f39;border-radius:8px;cursor:pointer}}
#scelta button.on{{background:#8c2f39;color:#fff}} #spartito{{background:#fff;overflow-x:auto}} .az a,.az button{{margin-right:10px}}
@media print{{body{{margin:0;padding:0;background:#fff;max-width:none}} body>*:not(#visore){{display:none!important}}
#visore .riq{{border:0;padding:0;margin:0}} #scelta,.az,#msg{{display:none}}}}
</style></head><body>
<h1>{titolo}</h1><p><em>Marcia sinfonica in Mi bemolle.</em> Prima stesura completa: 21 parti, 4/4, &#9833; = 120, {battute} battute eseguite (ritornelli scritti estesi).
Ascolto con timbri General MIDI (l'euphonium e' suonato con un trombone).</p>
<section><h3>Tutta la marcia</h3><midi-player src="data:audio/midi;base64,{_b64(mid)}" sound-font></midi-player></section>
<div id="visore"><h2>Partitura e parti</h2><div class="riq"><div id="scelta"></div>
<div class="az"><button id="stampa">Stampa / salva PDF</button><a id="scarica" href="#" download>Scarica il MusicXML (MuseScore)</a>
<span id="msg">Scegli una parte.</span></div></div>
<div class="riq" id="spartito"></div></div>
<table>{''.join(righe)}</table><h2>Sezione per sezione</h2>{blocchi}
<script src="https://cdn.jsdelivr.net/combine/npm/tone@14.7.58,npm/@magenta/music@1.23.1/es6/core.js,npm/focus-visible@5,npm/html-midi-player@1.5.0"></script>
<script src="https://cdn.jsdelivr.net/npm/opensheetmusicdisplay@1.8.9/build/opensheetmusicdisplay.min.js"></script>
<script>
const DATI = {json.dumps(dati)};
async function testo(b64) {{
  const bin = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
  const flusso = new Blob([bin]).stream().pipeThrough(new DecompressionStream('gzip'));
  return await new Response(flusso).text();
}}
const osmd = new opensheetmusicdisplay.OpenSheetMusicDisplay('spartito', {{autoResize: true, drawTitle: true, drawPartNames: true}});
const msg = document.getElementById('msg'), scelta = document.getElementById('scelta');
async function mostra(i) {{
  [...scelta.children].forEach((b, j) => b.classList.toggle('on', i === j));
  msg.textContent = 'Disegno ' + DATI[i].nome + '...';
  await new Promise(r => setTimeout(r, 30));
  await osmd.load(await testo(DATI[i].gz));
  osmd.zoom = i === 0 ? 0.5 : 0.8;
  osmd.render();
  const a = document.getElementById('scarica');
  a.href = DATI[i].file; a.download = DATI[i].file.split('/').pop();
  msg.textContent = DATI[i].nome;
}}
DATI.forEach((d, i) => {{ const b = document.createElement('button'); b.textContent = i ? d.nome : 'Partitura generale';
  b.onclick = () => mostra(i); scelta.appendChild(b); }});
document.getElementById('stampa').onclick = () => window.print();
mostra(4);
</script></body></html>"""
    uscita.write_text(html, encoding='utf-8')
    return uscita
