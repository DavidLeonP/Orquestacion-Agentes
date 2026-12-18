#!/usr/bin/env python3
"""Genera presentacion.html (paleta USFQ) y, opcionalmente, el PDF con Chrome headless.

Uso:  python3 build_presentacion.py [--pdf]
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

SECCIONES = [
    "Introducción",
    "Marco teórico",
    "Arquitectura y diseño",
    "Metodología",
    "Resultados",
    "Demostración",
    "Discusión",
    "Trabajos propuestos",
    "Conclusiones",
    "Preguntas",
]

FOOT = "Orquestación multiagente con RAG privado para docencia"

CSS = r"""
@page { size: 1280px 720px; margin: 0; }
:root{
  --red:#CF342D; --red-d:#A82822; --red-t:#FBECEB; --black:#1A1A1A; --ink:#262626;
  --g1:#F4F4F4; --g2:#E3E3E3; --g3:#6B6B6B; --g4:#9A9A9A; --white:#fff;
}
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#fff;font-family:"Helvetica Neue",Helvetica,Arial,sans-serif;color:var(--ink);
  -webkit-print-color-adjust:exact;print-color-adjust:exact;counter-reset:slide}
.slide{width:1280px;height:720px;position:relative;overflow:hidden;page-break-after:always;break-after:page;
  background:#fff;counter-increment:slide;padding:92px 64px 46px}
.slide:last-child{page-break-after:auto}
.hdr{position:absolute;left:0;right:0;top:0;height:74px;padding:0 64px;display:flex;align-items:center;
  justify-content:space-between;border-bottom:1px solid var(--g2);background:#fff}
.hdr .l{display:flex;flex-direction:column;gap:7px}
.trk{display:flex;gap:4px}
.trk i{display:block;width:22px;height:5px;border-radius:2px;background:var(--g2)}
.trk i.p{background:var(--black)} .trk i.c{background:var(--red)}
.kick{font-size:14px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:var(--red)}
.hdr img{height:46px;display:block}
.foot{position:absolute;left:64px;right:64px;bottom:14px;display:flex;justify-content:space-between;
  font-size:12.5px;color:var(--g3);border-top:1px solid var(--g2);padding-top:6px}
.foot .pg::after{content:counter(slide)}
h1{font-family:Georgia,"Times New Roman",serif;font-size:44px;line-height:1.14;color:var(--black);font-weight:700}
h2{font-family:Georgia,"Times New Roman",serif;font-size:35px;line-height:1.14;color:var(--black);font-weight:700;margin-bottom:16px}
h2 .sub{display:block;font-family:"Helvetica Neue",Helvetica,Arial,sans-serif;font-size:17px;font-weight:400;color:var(--g3);margin-top:5px}
h3{font-size:20px;color:var(--black);margin-bottom:5px;font-weight:700}
p,li{font-size:21px;line-height:1.36}
ul{list-style:none}
ul.b li{position:relative;padding-left:22px;margin-bottom:8px}
ul.b li::before{content:"";position:absolute;left:2px;top:10px;width:8px;height:8px;background:var(--red)}
b,strong{color:var(--black)}
.muted{color:var(--g3)} .s{font-size:17px} .xs{font-size:15px}
.red{color:var(--red)}
.g2{display:grid;grid-template-columns:1fr 1fr;gap:20px}
.g3{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.g4{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.c{background:var(--g1);border-left:6px solid var(--red);padding:12px 16px;border-radius:0 8px 8px 0}
.c p,.c li{font-size:19.5px;line-height:1.34}
.c h3{font-size:20.5px}
.c.k{background:var(--black);border-left-color:var(--red);color:#fff}
.c.k h3,.c.k b{color:#fff} .c.k p,.c.k li{color:#e8e8e8}
.c.r{background:var(--red-t)}
.c.w{background:#fff;border:2px solid var(--g2);border-left:6px solid var(--red)}
.nt{border-left:6px solid var(--black);background:var(--g1);padding:11px 18px;border-radius:0 8px 8px 0;font-size:20px;line-height:1.34}
.nt.r{border-left-color:var(--red);background:var(--red-t)}
.nt.k{background:var(--black);color:#fff;border-left-color:var(--red)} .nt.k b{color:#fff}
.simple{border-left:6px solid var(--red);background:var(--red-t);padding:11px 18px;border-radius:0 8px 8px 0;font-size:19px}
.simple::before{content:"En simple: ";font-weight:800;color:var(--red-d)}
.src{font-size:13.5px;color:var(--g3);font-style:italic;font-weight:400}
.tag{display:inline-block;font-size:12.5px;font-weight:800;letter-spacing:1px;text-transform:uppercase;
  padding:2px 9px;border-radius:4px;background:var(--red);color:#fff;vertical-align:middle;margin-left:6px}
.tag.o{background:#fff;color:var(--red);border:1.5px solid var(--red)}
.tag.k{background:var(--black)}
table{border-collapse:collapse;width:100%;font-size:19px}
th{background:var(--black);color:#fff;padding:8px 10px;text-align:left;font-weight:700}
td{padding:9px 10px;border-bottom:1px solid var(--g2);vertical-align:top}
tr:nth-child(even) td{background:#FAFAFA}
tr.hl td{background:var(--red-t)!important;font-weight:700}
tr.tot td{background:var(--black)!important;color:#fff;font-weight:800}
td.n,th.n{text-align:right}
code{font-family:"SF Mono",Menlo,Consolas,monospace;font-size:.84em;background:#EDEDED;padding:1px 5px;border-radius:3px;color:var(--black)}
.nd{border:2px solid var(--black);border-radius:8px;padding:9px 10px;text-align:center;font-size:18.5px;font-weight:700;line-height:1.2;background:#fff;color:var(--black)}
.nd small{display:block;font-weight:400;font-size:14.5px;color:var(--g3);margin-top:2px}
.nd.r{background:var(--red);border-color:var(--red);color:#fff} .nd.r small{color:#fde7e5}
.nd.k{background:var(--black);color:#fff} .nd.k small{color:#cfcfcf}
.nd.g{background:var(--g1);border-color:var(--g4)}
.nd.t{background:var(--red-t);border-color:var(--red)}
.fl{display:flex;align-items:stretch;gap:8px}
.fl .nd{flex:1;display:flex;flex-direction:column;justify-content:center}
.ar{display:flex;align-items:center;font-size:24px;font-weight:700;color:var(--red)}
.lay{display:grid;grid-template-columns:146px 1fr;gap:12px;align-items:stretch;margin-bottom:9px}
.lay .lb{background:var(--black);color:#fff;border-radius:8px;display:flex;flex-direction:column;justify-content:center;
  padding:6px 10px;font-size:12px;letter-spacing:.6px;font-weight:800;text-transform:uppercase}
.lay .lb span{display:block;color:var(--red);font-size:22px;letter-spacing:0;margin-bottom:1px}
.lay .row{display:grid;gap:10px;background:var(--g1);border-radius:8px;padding:8px 10px}
.big{font-family:Georgia,serif;font-size:60px;font-weight:700;line-height:1;color:var(--black)}
.big.r{color:var(--red)}
.lab{font-size:15.5px;color:var(--g3);margin-top:4px}
.hb{height:32px;border-radius:5px;display:flex;align-items:center;padding-left:12px;font-size:17px;font-weight:700;color:#fff;white-space:nowrap}
.shot{overflow:hidden;border-radius:8px;border:2px solid var(--black);background:#14161c;position:relative}
.shot img{display:block;position:absolute}
.cap{font-size:15px;color:var(--g3);margin-top:5px;text-align:center;line-height:1.25}
.center{text-align:center}
/* portada y cierre */
.cover{padding:0;background:#fff}
.cover .band{position:absolute;left:0;right:0;bottom:0;height:150px;background:var(--black);color:#fff;padding:30px 72px}
.cover .band b{color:#fff}
.cover .rule{position:absolute;left:72px;top:316px;width:120px;height:6px;background:var(--red)}
.cover .lg{position:absolute;left:72px;top:42px;height:128px}
.cover .tt{position:absolute;left:72px;right:72px;top:190px}
.cover .tt h1{font-size:42px}
.cover .tt .sb{margin-top:34px;font-size:21px;color:var(--g3);max-width:1000px;line-height:1.38}
.cover .band .m{font-size:20px;line-height:1.55;color:#ddd}
.cover .band .d{position:absolute;right:72px;top:34px;text-align:right;font-size:17px;color:#bbb;line-height:1.6}
.cover .redbar{position:absolute;left:0;top:0;bottom:0;width:18px;background:var(--red)}
.qa .big-q{font-family:Georgia,serif;font-size:96px;color:var(--black);font-weight:700}
"""


def tracker(sec: int) -> str:
    out = []
    for i in range(1, len(SECCIONES) + 1):
        cls = "c" if i == sec else ("p" if i < sec else "")
        out.append(f'<i class="{cls}"></i>')
    return "".join(out)


def slide(sec: int, body: str, extra: str = "") -> str:
    kick = f"{sec} · {SECCIONES[sec - 1]}"
    if extra:
        kick += f" · {extra}"
    return f"""
<section class="slide">
  <div class="hdr"><div class="l"><div class="trk">{tracker(sec)}</div><div class="kick">{kick}</div></div>
  <img src="assets/logo_usfq_posgrados.png" alt="USFQ Posgrados"></div>
  {body}
  <div class="foot"><span>{FOOT} · USFQ Posgrados</span><span class="pg"></span></div>
</section>"""


def backup(body: str, label: str = "Material de apoyo") -> str:
    return f"""
<section class="slide">
  <div class="hdr"><div class="l"><div class="trk">{tracker(10)}</div><div class="kick">Respaldo · {label}</div></div>
  <img src="assets/logo_usfq_posgrados.png" alt="USFQ Posgrados"></div>
  {body}
  <div class="foot"><span>{FOOT} · USFQ Posgrados</span><span class="pg"></span></div>
</section>"""


S: list[str] = []
MV: list[str] = []  # detalle técnico movido a respaldo

# 1 PORTADA ---------------------------------------------------------------
S.append("""
<section class="slide cover">
  <div class="redbar"></div>
  <img class="lg" src="assets/logo_usfq_posgrados.png" alt="USFQ Posgrados">
  <div class="tt">
    <div class="kick" style="margin-bottom:14px">Defensa del proyecto de titulación · Maestría en Inteligencia Artificial</div>
    <h1>Orquestación multiagente con RAG privado para docencia: OpenAI en la nube frente a LLM locales en infraestructura universitaria</h1>
  </div>
  <div class="rule" style="top:520px;display:none"></div>
  <div class="band">
    <div class="m"><b>David León Pilco</b> — Autor<br>David Chushig-Muzo, Ph.D. — Director del trabajo de titulación</div>
    <div class="d">Universidad San Francisco de Quito USFQ<br>Colegio de Posgrados · Quito, diciembre de 2026</div>
  </div>
</section>""")

# 2 AGENDA ----------------------------------------------------------------
S.append(slide(1, """
  <h2>Contenido de la presentación<span class="sub">Exposición ≈ 15 min · preguntas al final</span></h2>
  <div class="g2" style="gap:30px">
    <table>
      <tr><th style="width:44px">#</th><th>Bloque</th><th class="n" style="width:78px">Min</th></tr>
      <tr><td><b class="red">1</b></td><td>Introducción: problema, propuesta y aportes</td><td class="n">2,5</td></tr>
      <tr><td><b class="red">2</b></td><td>Marco teórico: conceptos clave</td><td class="n">0,5</td></tr>
      <tr><td><b class="red">3</b></td><td>Arquitectura y diseño</td><td class="n">4,5</td></tr>
      <tr><td><b class="red">4</b></td><td>Metodología: fases, cuentas y protocolo</td><td class="n">0,75</td></tr>
      <tr><td><b class="red">5</b></td><td>Resultados F1–F5</td><td class="n">3,0</td></tr>
    </table>
    <table>
      <tr><th style="width:44px">#</th><th>Bloque</th><th class="n" style="width:78px">Min</th></tr>
      <tr><td><b class="red">6</b></td><td>Demostración de la aplicación</td><td class="n">0,75</td></tr>
      <tr><td><b class="red">7</b></td><td>Discusión</td><td class="n">0,75</td></tr>
      <tr><td><b class="red">8</b></td><td>Trabajos propuestos</td><td class="n">0,5</td></tr>
      <tr><td><b class="red">9</b></td><td>Conclusiones</td><td class="n">1,0</td></tr>
      <tr><td><b class="red">10</b></td><td>Preguntas</td><td class="n">después</td></tr>
    </table>
  </div>
"""))

# 3 PROBLEMA --------------------------------------------------------------
S.append(slide(1, """
  <h2>El problema: el material existe, pero está disperso</h2>
  <div class="g2" style="gap:26px">
    <div>
      <ul class="b">
        <li style="font-size:23px">Los docentes ya tienen <b>guías en PDF, apuntes y grabaciones</b>.</li>
        <li style="font-size:23px">Convertirlos en un orden de clases, un examen alineado o una respuesta para un estudiante <b>toma muchas horas</b>.</li>
        <li style="font-size:23px">Las universidades quieren IA generativa <b>sin perder el control pedagógico</b>. <span class="src">(UNESCO, 2023; Kasneci et al., 2023)</span></li>
      </ul>
    </div>
    <div style="display:flex;flex-direction:column;gap:12px">
      <div class="c"><h3>Un chatbot común inventa</h3><p>Responde con seguridad cosas que no están en el curso y mezcla materias. <span class="src">(Ji et al., 2023)</span></p></div>
      <div class="c"><h3>Envía todo al exterior</h3><p>Cada pregunta y cada archivo viajan a un proveedor externo.</p></div>
      <div class="c"><h3>Se paga por uso</h3><p>Con GPU propia ya adquirida, pagar cada consulta no tiene sentido económico.</p></div>
    </div>
  </div>
  <div class="nt r" style="margin-top:20px"><b>Brecha operativa:</b> el cuello de botella no es tener archivos, sino <b>operacionalizarlos</b>: dar linealidad a temas sueltos, evaluar con la misma guía, tutorizar con el mismo vocabulario y consultar notas sin salir del entorno institucional.</div>
"""))

# 4 PREGUNTA Y PROPUESTA --------------------------------------------------
S.append(slide(1, """
  <h2>Pregunta de investigación y propuesta</h2>
  <div class="nt k" style="font-size:22px;margin-bottom:16px"><b>Pregunta:</b> ¿puede un sistema de agentes orquestados con base de conocimiento privada (KB), guardrails de cobertura y SQL seguro apoyar al docente de forma medible, sin salirse de su guía y a menor costo en infraestructura propia?</div>
  <div class="g3">
    <div class="c"><h3>Fiel a la guía</h3><p>Búsqueda en la KB privada por cuenta; si no hay cobertura, <code>fuera_contexto</code>.</p></div>
    <div class="c"><h3>Privado y de solo lectura</h3><p>Aislamiento por <code>user_id</code>; SQL únicamente <code>SELECT</code> validado.</p></div>
    <div class="c"><h3>Portable</h3><p>Perfil <code>cloud_openai</code> o <code>vllm_usfq</code> (H200) sin cambiar los contratos de API.</p></div>
  </div>
  <div class="nt r" style="margin-top:14px;font-size:19px"><b>¿Qué es la KB?</b> <i>Knowledge Base</i> = <b>base de conocimiento</b>: el material propio de cada docente (apuntes, exámenes anteriores, rúbricas y currículo) guardado y listo para buscar. Es la <b>única fuente</b> con la que el sistema puede responder.</div>
  <p class="s muted" style="margin:14px 0 8px"><b>Objetivo general:</b> orquestar agentes docentes con RAG privado y comparar el costo y la viabilidad de OpenAI en la nube frente a LLM locales de la USFQ.</p>
  <div class="g3" style="margin-top:6px">
    <div class="nd g">Objetivo 1<small>Diseñar la orquestación y los guardrails</small></div>
    <div class="nd g">Objetivo 2<small>Implementar RAG privado y SQL Agent seguro</small></div>
    <div class="nd g">Objetivo 3<small>Evaluar costo y viabilidad: nube vs H200</small></div>
  </div>
"""))

# 5 APORTES ---------------------------------------------------------------
S.append(slide(1, """
  <h2>Aportes del trabajo</h2>
  <div style="display:flex;flex-direction:column;gap:9px">
    <div class="c"><p><b>1 · KB privada</b> (base de conocimiento: el material del docente) <b>+ RAG híbrido</b> (BM25 + vectores + RRF) aislado por <code>user_id</code>: cada docente solo recupera su guía.</p></div>
    <div class="c"><p><b>2 · Guardrails de cobertura y plantillas de prompt</b> con etiquetas de salida estables: respuesta anclada o rechazo explícito.</p></div>
    <div class="c"><p><b>3 · Agente SQL de solo lectura</b> con tool-calling forzado, validación AST y defensa en profundidad.</p></div>
    <div class="c"><p><b>4 · Perfil de modelo intercambiable</b> (<code>cloud_openai</code> ↔ <code>vllm_usfq</code>) sin cambiar contratos de API.</p></div>
    <div class="c"><p><b>5 · Evaluación empírica</b> con cuatro cuentas docentes; cierre con <b>22/22</b> verificaciones en tres módulos sobre la H200.</p></div>
  </div>
"""))

# 7 CONCEPTOS -------------------------------------------------------------
S.append(slide(2, """
  <h2>Conceptos clave y cómo se usan aquí</h2>
  <div class="g2" style="gap:14px">
    <div class="c w"><h3>LLM</h3><p>Modelo que predice el siguiente token. Con <b>tool calling</b> devuelve una llamada estructurada en lugar de texto libre; el runtime ejecuta la herramienta.</p></div>
    <div class="c w"><h3>Agente (ReAct)</h3><p>Bucle <b>pensar → actuar → observar</b> hasta una condición de parada. Aquí: <code>create_agent</code> con límite <code>MAX_ITERACIONES_REACT</code>.</p></div>
    <div class="c w"><h3>RAG</h3><p>Recuperar fragmentos <b>en tiempo de consulta</b> y añadirlos al prompt. No impide ignorar la evidencia: por eso hay cobertura y contratos de prompt.</p></div>
    <div class="c w"><h3>Agente SQL</h3><p>Pregunta en español → consulta. Aquí es <b>de solo lectura</b>: <code>SELECT</code> validado por AST y respuesta desde filas devueltas.</p></div>
  </div>
  <div class="nt r" style="margin-top:14px;font-size:19px"><b>KB (Knowledge Base, base de conocimiento):</b> el conjunto de documentos del docente ya procesados e indexados. El RAG busca <b>solo ahí</b>; si el tema no está en la KB, el sistema lo rechaza en vez de inventar.</div>
  <div class="simple" style="margin-top:12px">Es como un asistente que primero abre tu cuaderno, busca la página y recién entonces te contesta.</div>
  <p class="xs muted" style="margin-top:10px">Control: <b>LangGraph</b> (router → cobertura → agente) · Fusión de rankings: <b>RRF</b> · Embeddings locales: <b>bge-m3</b> (Chen et al., 2024) · Etiquetas de salida estables: Willard y Louf (2023).</p>
"""))

# 8 ARQUITECTURA GENERAL --------------------------------------------------
S.append(slide(3, """
  <h2>Arquitectura por capas<span class="sub">Backend primero: la UI es un cliente HTTP puro; todo el estado vive en la API y MySQL</span></h2>
  <div class="lay"><div class="lb"><span>1</span>Acceso</div>
    <div class="row" style="grid-template-columns:1fr 1fr 1fr">
      <div class="nd">UI Streamlit<small>Home · Conocimiento · Asistente · Historial · Aprobaciones · SQL</small></div>
      <div class="nd">Scripts / Postman<small>pruebas E2E y evaluación</small></div>
      <div class="nd r">FastAPI + Uvicorn + JWT<small>python-jose · bcrypt · roles docente/alumno</small></div>
    </div></div>
  <div class="lay"><div class="lb"><span>2</span>Orquestación</div>
    <div class="row" style="grid-template-columns:1fr 1fr 1fr 1fr">
      <div class="nd">Router<small>reglas deterministas → LLM estructurado</small></div>
      <div class="nd r">Guardrail de cobertura<small>coseno + solape léxico → <code>fuera_contexto</code></small></div>
      <div class="nd">Agentes ReAct<small>Curriculum · Exam · Rubric · Tutor</small></div>
      <div class="nd">SQL Agent<small>StateGraph propio, solo SELECT</small></div>
    </div></div>
  <div class="lay"><div class="lb"><span>3</span>Conocimiento y memoria</div>
    <div class="row" style="grid-template-columns:1fr 1fr 1fr 1fr">
      <div class="nd t">RAG híbrido<small>BM25 + Chroma HNSW + RRF (k = 60)</small></div>
      <div class="nd g">MySQL<small>users · documents · chunks · chunk_embeddings · requests · approvals</small></div>
      <div class="nd g">ChromaDB<small><code>kb_&lt;modelo&gt;</code> y <code>casos_&lt;modelo&gt;</code></small></div>
      <div class="nd g">Memoria<small>checkpointer (sesión) + MySQL (largo plazo)</small></div>
    </div></div>
  <div class="lay"><div class="lb"><span>4</span>Modelos y datos</div>
    <div class="row" style="grid-template-columns:1fr 1fr 1fr">
      <div class="nd k">Model registry<small><code>LLM_PROFILE</code> → chat + embeddings</small></div>
      <div class="nd g">OpenAI (nube) · vLLM/Ollama USFQ (H200)<small>gpt-4o-mini · qwen2.5 · bge-m3</small></div>
      <div class="nd g">BD académica (<code>AGENT_DB_URI</code>)<small>solo lectura · distinta de los metadatos</small></div>
    </div></div>
  <div class="nt r" style="margin-top:4px;font-size:17px"><b>Aislamiento:</b> todo se filtra por el <code>user_id</code> del JWT; ningún usuario ve documentos, fragmentos ni solicitudes de otro.</div>
"""))

# 9 API Y SEGURIDAD -------------------------------------------------------
MV.append(backup("""
  <h2>API REST: rutas, roles y patrón asíncrono</h2>
  <div class="g2" style="grid-template-columns:1.35fr 1fr;gap:20px">
    <table>
      <tr><th>Área</th><th>Rutas principales</th><th>Acceso</th></tr>
      <tr><td><b>Auth</b></td><td><code>POST /auth/register</code> · <code>/login</code> · <code>GET /auth/me</code></td><td>Público / JWT</td></tr>
      <tr><td><b>Conocimiento</b></td><td><code>/knowledge/{indice}/documents</code> · <code>/ingest</code> · <code>/reprocess</code> · <code>/chunks</code></td><td>JWT</td></tr>
      <tr><td><b>Solicitudes</b></td><td><code>POST /requests</code> (202) · <code>GET /requests/{id}</code> · <code>/events</code></td><td>JWT</td></tr>
      <tr class="hl"><td><b>HITL</b></td><td><code>POST /requests/{id}/approve</code> (<code>si</code> / <code>no</code>)</td><td>Docente</td></tr>
      <tr class="hl"><td><b>SQL Agent</b></td><td><code>POST /sql-queries</code> (202) · <code>GET</code> · <code>/events</code></td><td>Docente</td></tr>
      <tr><td><b>Salud</b></td><td><code>GET /health</code> (incluye modelo activo)</td><td>Público</td></tr>
    </table>
    <div style="display:flex;flex-direction:column;gap:10px">
      <div class="c"><h3>Patrón asíncrono</h3><p>La solicitud arranca como <i>job</i> (<code>running</code>); el cliente hace <i>polling</i> hasta <code>completed</code>, <code>failed</code> o <code>waiting_approval</code>.</p></div>
      <div class="c"><h3>Trazabilidad nodo a nodo</h3><p>Cada paso del grafo queda en <code>request_events</code> (router, agente, tokens, iteraciones). LangSmith es opcional.</p></div>
      <div class="c"><h3>Seguridad de acceso</h3><p>JWT Bearer, roles <code>docente</code> / <code>alumno</code>, SQL solo docente y todo filtrado por <code>user_id</code>.</p></div>
    </div>
  </div>
  <p class="xs muted" style="margin-top:10px">Índices de conocimiento (<code>indice</code>): <code>apuntes</code> · <code>examenes</code> · <code>rubricas</code> · <code>curriculo</code>.</p>
"""))

# 10 ORQUESTADOR ----------------------------------------------------------
S.append(slide(3, """
  <h2>Orquestador LangGraph: patrón supervisor</h2>
  <div class="fl" style="margin-bottom:12px">
    <div class="nd">Petición<small>JWT + rol</small></div><div class="ar">→</div>
    <div class="nd">Router<small>1) reglas: verbo + objeto<br>2) LLM estructurado si es ambiguo</small></div><div class="ar">→</div>
    <div class="nd r">Cobertura KB<small>¿el tema está en el material? si no → <code>fuera_contexto</code></small></div><div class="ar">→</div>
    <div class="nd">Agente ReAct<small>tools RAG + citas</small></div><div class="ar">→</div>
    <div class="nd">Validar<small>solo examen</small></div><div class="ar">→</div>
    <div class="nd k">HITL<small>aprobación docente</small></div>
  </div>
  <div class="g2" style="gap:16px">
    <div style="display:flex;flex-direction:column;gap:9px">
      <div class="c"><h3>Router transparente</h3><p>El alumno va <b>siempre</b> al tutor (sin LLM). El docente pasa primero por reglas (<code>routing.py</code>); el evento <code>router</code> registra <code>metodo=regla|llm</code>.</p></div>
      <div class="c"><h3>Estado tipado con contratos Pydantic</h3><p><code>ExamenGenerado</code>, <code>VeredictoValidacion</code>, <code>PayloadAprobacion</code>, <code>Reflexion</code>, <code>CriteriosRubrica</code>. Las decisiones usan campos (<code>veredicto.aprobado</code>), no subcadenas de texto libre; <code>safe_parse</code> da un fallback seguro.</p></div>
    </div>
    <div style="display:flex;flex-direction:column;gap:9px">
      <div class="c"><h3>Control de riesgos multiagente</h3>
        <ul class="b" style="margin-top:2px"><li style="font-size:17px;margin-bottom:3px">Límites de iteración en cada bucle ReAct (si se agotan: respuesta controlada «no consta evidencia suficiente»).</li>
        <li style="font-size:17px;margin-bottom:3px">Validación cruzada: reglas deterministas y luego Rubric Agent.</li>
        <li style="font-size:17px;margin-bottom:0">Trazabilidad: fuentes citadas + eventos de solicitud.</li></ul></div>
      <div class="c"><h3>Human-in-the-loop reanudable</h3><p><code>interrupt</code> → <code>waiting_approval</code> → <code>/approve</code>. El <code>thread_id</code> = id de la solicitud permite reanudar entre llamadas HTTP.</p></div>
    </div>
  </div>
"""))

# 11 GUARDRAILS -----------------------------------------------------------
S.append(slide(3, """
  <h2>Guardrails: control de cobertura<span class="sub">Se evalúa antes de ejecutar el agente (patrón de guardrails de LangChain)</span></h2>
  <table>
    <tr><th style="width:190px">Capa</th><th>Dónde</th><th>Qué hace</th></tr>
    <tr class="hl"><td>Cobertura documental</td><td><code>rag/cobertura.py</code> + router</td><td>Coseno real (Chroma/MySQL) + solape léxico; si la cobertura es insuficiente, el destino pasa a <code>fuera_contexto</code>.</td></tr>
    <tr><td>Middleware antes/después</td><td><code>agents/guardrails.py</code></td><td><code>GroundingGuardrailMiddleware</code> + <code>PIIMiddleware(email)</code> en cada agente; reverifica la KB y las citas.</td></tr>
    <tr><td>Constraints ancladas</td><td>router → Exam Generator</td><td>Sin valores por defecto inventados; los metadatos de la KB pisan alucinaciones.</td></tr>
    <tr><td>Errores de herramientas</td><td><code>error_como_observacion</code></td><td>Un fallo de tool vuelve como observación ReAct, no como caída de la solicitud.</td></tr>
  </table>
  <div class="g3" style="margin-top:14px">
    <div class="nd g"><code>UMBRAL_COBERTURA_KB</code><small>0,38 · coseno de la puerta</small></div>
    <div class="nd g"><code>UMBRAL_COBERTURA_LEX</code><small>0,20 · solape léxico</small></div>
    <div class="nd g"><code>UMBRAL_COBERTURA_SEM_FUERTE</code><small>0,55 · señal semántica fuerte</small></div>
  </div>
  <div class="nt r" style="margin-top:12px"><b>Ejemplo:</b> «Renacimiento y teoría del color» sobre una guía de electricidad → <code>fuera_contexto</code>. El top-1 vectorial aislado (≈ 0,3) <b>no abre la puerta</b>; se exige evidencia combinada.</div>
"""))

# 12 RAG ------------------------------------------------------------------
S.append(slide(3, """
  <h2>RAG privado: ingesta y recuperación híbrida</h2>
  <p class="s muted" style="margin-bottom:6px"><b>Ingesta</b> (a demanda, <code>POST /knowledge/ingest</code>)</p>
  <div class="fl" style="margin-bottom:12px">
    <div class="nd">PDF · video<small>pypdf · ffmpeg → Whisper (ASR)</small></div><div class="ar">→</div>
    <div class="nd">Documento <code>pending</code><small>texto + metadatos</small></div><div class="ar">→</div>
    <div class="nd">Chunking<small>por <code>user_id</code> e índice</small></div><div class="ar">→</div>
    <div class="nd">Embeddings<small><code>get_embeddings()</code> del registry</small></div><div class="ar">→</div>
    <div class="nd g">MySQL + Chroma<small><code>chunk_embeddings</code> · <code>kb_&lt;modelo&gt;</code></small></div>
  </div>
  <p class="s muted" style="margin-bottom:6px"><b>Recuperación</b> (cada tool <code>buscar_*</code>)</p>
  <div class="fl" style="margin-bottom:12px">
    <div class="nd">Consulta</div><div class="ar">→</div>
    <div class="nd">BM25<small>léxico, en memoria</small></div><div class="ar">+</div>
    <div class="nd">Chroma HNSW<small>coseno, filtro <code>user_id</code></small></div><div class="ar">→</div>
    <div class="nd r">RRF (k = 60)<small>fusión por id de chunk</small></div><div class="ar">→</div>
    <div class="nd">Fragmentos + fuentes<small>anotadas como evidencia</small></div>
  </div>
  <div class="g3">
    <div class="c"><h3>Fuente de verdad</h3><p>MySQL. Chroma es un <b>índice derivado</b>: si faltan vectores, se copian desde <code>chunk_embeddings</code> sin re-embeber.</p></div>
    <div class="c"><h3>Un índice por modelo</h3><p><code>text-embedding-3-small</code> (1536-d) y <code>bge-m3</code> (1024-d) coexisten sin mezclarse; cambiar de modelo exige reindexar.</p></div>
    <div class="c"><h3>Lección operativa</h3><p>Indexar con <code>bge-m3</code> y servir con <code>cloud_openai</code> deja la colección activa vacía: cobertura <code>sem=0,00</code>. Alinear <code>LLM_PROFILE</code>.</p></div>
  </div>
"""))

# 13 AGENTES --------------------------------------------------------------
MV.append(backup("""
  <h2>Agentes especializados y sus herramientas</h2>
  <table>
    <tr><th style="width:130px">Agente</th><th style="width:470px">Herramientas</th><th>Función y salida</th></tr>
    <tr><td><b>Curriculum</b></td><td><code>buscar_curriculo</code> · <code>buscar_apuntes</code></td><td>Estructura unidades y sesiones; programación con materiales citados.</td></tr>
    <tr><td><b>Exam Gen.</b></td><td><code>buscar_examenes_historicos</code> · <code>buscar_apuntes</code> · <code>buscar_rubricas</code></td><td>Examen + solucionario + fuentes bajo constraints (nº de preguntas, dificultad, temas). Pasa a validación y Reflexion.</td></tr>
    <tr><td><b>Rubric</b></td><td><code>buscar_rubricas</code> · <code>buscar_curriculo</code></td><td>Valida material con el contrato <code>VeredictoValidacion</code> (<code>aprobado</code>, motivos) o genera criterios.</td></tr>
    <tr><td><b>Tutor</b></td><td><code>buscar_apuntes</code> (solo una en H200)</td><td>Responde solo con evidencia indexada y cierra con <i>Fuentes consultadas</i>; no resuelve exámenes activos.</td></tr>
    <tr class="hl"><td><b>SQL Agent</b></td><td><code>list_tables</code> · <code>get_schema</code> · <code>ProponerConsultaSQL</code> · <code>SubmitFinalAnswer</code></td><td>Respuesta construida desde filas devueltas por un <code>SELECT</code> validado. Solo rol docente.</td></tr>
  </table>
  <div class="g2" style="margin-top:12px">
    <div class="nt"><b>Plantillas de prompt:</b> texto fijo + variables + etiqueta de salida estable (<code>fuera_contexto</code>, <code>aprobado</code>, <i>Fuentes consultadas</i>).</div>
    <div class="nt r"><b>Modelo débil:</b> en H200 el Tutor tiene <b>una sola tool</b>; con una tool extra vacía, qwen se desviaba.</div>
  </div>
"""))

# 14 REFLEXION ------------------------------------------------------------
MV.append(backup("""
  <h2>Reflexion y memoria: aprender sin cambiar pesos</h2>
  <div class="fl" style="margin-bottom:12px">
    <div class="nd r">Actor<small><code>exam_generator</code></small></div><div class="ar">→</div>
    <div class="nd">Evaluador 1<small>reglas deterministas:<br>nº, puntos, fuentes, criterios</small></div><div class="ar">→</div>
    <div class="nd">Evaluador 2<small>Rubric Agent (solo si pasa)</small></div><div class="ar">→</div>
    <div class="nd g">Reflexionar<small>diagnóstico + lección</small></div><div class="ar">↺</div>
    <div class="nd k">Docente<small>aprueba (HITL)</small></div>
  </div>
  <div class="g2" style="gap:14px">
    <div style="display:flex;flex-direction:column;gap:8px">
      <div class="c"><h3>Reparar o regenerar</h3><p><b>Reparar</b> si hay borrador y falla solo en criterios puntuales (se conserva lo que cumple). <b>Regenerar</b> si no hay preguntas o las fuentes no valen. Máximo <code>MAX_INTENTOS</code>.</p></div>
      <div class="c"><h3>Criterios de rúbrica comprobados en Python</h3><p>Un LLM extrae <b>una vez</b> el contrato <code>CriteriosRubrica</code> (cacheado por usuario y hash); luego se verifican gratis con el tipo y la puntuación de cada pregunta.</p></div>
    </div>
    <div>
      <table>
        <tr><th>Memoria</th><th>Dónde</th><th>Alcance</th></tr>
        <tr><td>Lecciones</td><td>Estado del grafo</td><td>Una petición</td></tr>
        <tr><td>Casos aprobados</td><td>Chroma <code>casos_&lt;modelo&gt;</code></td><td>Por usuario; similitud ≥ 0,75</td></tr>
        <tr><td>Manual de reglas</td><td>JSON versionado</td><td>Global, ≤ 8 reglas</td></tr>
      </table>
      <div class="nt" style="margin-top:8px;font-size:16.5px">Si un reintento empeora el examen, al docente le llega el <b>mejor intento</b>. Un fallo de reglas no gasta la llamada al Rubric Agent.</div>
    </div>
  </div>
"""))

# 15 SQL AGENT ------------------------------------------------------------
S.append(slide(3, """
  <h2>SQL Agent: grafo propio y defensa en profundidad</h2>
  <div class="fl" style="margin-bottom:10px">
    <div class="nd">list_tables</div><div class="ar">→</div>
    <div class="nd">get_schema<small>+ grafo de conocimiento</small></div><div class="ar">→</div>
    <div class="nd r">query_gen<small><code>tool_choice=required</code></small></div><div class="ar">→</div>
    <div class="nd">correct_query<small>limpia fences / tablas inventadas</small></div><div class="ar">→</div>
    <div class="nd">execute_query</div><div class="ar">↺</div>
    <div class="nd k">SubmitFinalAnswer<small>solo si <code>queries_ok</code> &gt; 0</small></div>
  </div>
  <div class="g2" style="grid-template-columns:1.2fr 1fr;gap:16px">
    <table>
      <tr><th style="width:40px">#</th><th>Salvaguarda (ninguna depende del prompt)</th></tr>
      <tr><td><b class="red">1</b></td><td><b>Validación AST</b> (<code>sqlglot</code>): solo <code>SELECT</code>; rechaza DML/DDL, incluso anidado en CTE o subconsulta; solo tablas de la whitelist.</td></tr>
      <tr><td><b class="red">2</b></td><td>Sesión MySQL en <code>SET SESSION TRANSACTION READ ONLY</code>, independiente del validador.</td></tr>
      <tr><td><b class="red">3</b></td><td>Ejecutor «trust no one»: <b>revalida</b> contra la whitelist justo antes de tocar la base.</td></tr>
      <tr><td><b class="red">4</b></td><td><code>tenant</code> (= <code>user_id</code>) obligatorio en cada capa.</td></tr>
      <tr><td><b class="red">5</b></td><td><b>Gate de grounding</b> (<code>exigir_consulta</code>): rechaza una respuesta final sin al menos una consulta ejecutada con éxito.</td></tr>
    </table>
    <div style="display:flex;flex-direction:column;gap:9px">
      <div class="c"><h3>Adaptación a qwen</h3><p><b>Una tool por turno</b> con tool-calling obligatorio: con ambas a la vez, qwen devolvía prosa sin llamadas.</p></div>
      <div class="c"><h3>Hallazgo en pruebas con navegador</h3><p><code>gpt-4o-mini</code> a veces respondía con un dato inventado en el primer turno; el gate de grounding lo corrigió.</p></div>
      <div class="c"><h3>Datos de prueba</h3><p>BD sintética: 500 estudiantes, 6 periodos, 3 paralelos. Límite de autocorrección: <code>MAX_SQL_AGENT_ITERACIONES</code> = 10.</p></div>
    </div>
  </div>
"""))

# 16 REGISTRY Y DESPLIEGUE -----------------------------------------------
MV.append(backup("""
  <h2>Registro de modelos y despliegue<span class="sub">Cambiar de nube a campus no toca agentes, orquestador ni contratos: solo <code>LLM_PROFILE</code></span></h2>
  <table>
    <tr><th>Perfil</th><th>Chat</th><th>Embeddings</th><th>Uso</th></tr>
    <tr><td><code>cloud_openai</code></td><td>gpt-4o-mini</td><td>text-embedding-3-small</td><td>Referencia en la nube</td></tr>
    <tr class="hl"><td><code>vllm_usfq</code></td><td>qwen2.5:latest (Ollama · H200)</td><td>bge-m3:latest</td><td>Campaña principal</td></tr>
    <tr><td><code>local_barato</code></td><td>qwen2.5:3b</td><td>nomic-embed-text</td><td>Prueba económica</td></tr>
    <tr><td><code>local_calidad</code></td><td>qwen2.5:7b</td><td>nomic-embed-text</td><td>Prueba de calidad</td></tr>
  </table>
  <div class="g3" style="margin-top:14px">
    <div class="c"><h3>Resolución de configuración</h3><p>Argumento &gt; variable de entorno (<code>LLM_MODEL</code>, …) &gt; perfil. URLs separadas para chat y embeddings (OpenAI-compatible).</p></div>
    <div class="c"><h3>Despliegue (Docker)</h3><p>API <code>:8000</code> (~700 MB) y UI Streamlit <code>:8501</code> (~400 MB) en la red <code>asistente-net</code>. Build <b>local</b> → <code>docker save | ssh docker load</code> (VPS con poca RAM).</p></div>
    <div class="c"><h3>Pruebas</h3><p><code>pytest</code> sin red con fakes (grafo, Reflexion, RAG, SQL); smoke con LLM real y evaluación con juez externo. H200 vía VPN y HTTP.</p></div>
  </div>
"""))

# 17 METODOLOGÍA ----------------------------------------------------------
S.append(slide(4, """
  <h2>Metodología: cinco fases, cuatro cuentas, un protocolo</h2>
  <div class="g2" style="grid-template-columns:1.15fr 1fr;gap:18px">
    <table>
      <tr><th style="width:56px">Fase</th><th>Pregunta</th><th>Decisión</th></tr>
      <tr><td><b class="red">F1</b></td><td>¿Cuánto cuesta indexar un módulo con video?</td><td>Preferir on-prem si hay mucho ASR</td></tr>
      <tr><td><b class="red">F2</b></td><td>¿Cierran los LLM locales de la USFQ?</td><td>Diseñar tools para el modelo débil</td></tr>
      <tr><td><b class="red">F3</b></td><td>¿JWT + RAG + guardrail cierran el ciclo?</td><td>Nube como referencia</td></tr>
      <tr><td><b class="red">F4</b></td><td>¿Consulta académica segura?</td><td>Tool-calling forzado + AST</td></tr>
      <tr><td><b class="red">F5</b></td><td>¿Escala a 3 docentes reales en H200?</td><td>Una KB aislada por cuenta</td></tr>
    </table>
    <table>
      <tr><th>Cuenta</th><th>Rol en el estudio</th></tr>
      <tr><td><b>Finanzas</b></td><td>Costo (F1); PDF + video</td></tr>
      <tr><td><b>Emprendimiento</b></td><td>Prueba anclada · <code>user_id</code> 81</td></tr>
      <tr><td><b>Legal</b></td><td>Aislamiento léxico · <code>user_id</code> 82</td></tr>
      <tr><td><b>Liderazgo</b></td><td>Recorrido completo · <code>user_id</code> 83</td></tr>
    </table>
  </div>
  <p class="s" style="margin:14px 0 6px"><b>Protocolo por docente</b></p>
  <div class="fl">
    <div class="nd">1 · Registro</div><div class="ar">→</div><div class="nd">2 · Extraer PDF</div><div class="ar">→</div>
    <div class="nd">3 · Entrenar vectores</div><div class="ar">→</div><div class="nd">4 · 2 consultas ancladas</div><div class="ar">→</div>
    <div class="nd r">5 · Sonda fuera de contexto</div><div class="ar">→</div><div class="nd">6 · SQL paralelo B</div>
  </div>
  <p class="xs muted" style="margin-top:8px">Consulta anclada: el tutor responde solo con fragmentos indexados de esa cuenta; si el tema no está, rechaza o declara evidencia faltante.</p>
"""))

# 18 F1 -------------------------------------------------------------------
S.append(slide(5, """
  <h2>F1 · Costo de indexar un módulo con video<span class="sub">Finanzas: 1 PDF + 8 videos = 15,2 h de audio (estimación sin ejecutar la ingesta)</span></h2>
  <div class="g2" style="align-items:center;gap:26px">
    <div>
      <p class="s"><b>OpenAI (nube)</b> · costo variable</p>
      <div class="hb" style="width:100%;background:var(--red);margin:6px 0 20px">≈ 5,48 USD</div>
      <p class="s"><b>USFQ on-prem (H200)</b> · 0 USD de API</p>
      <div class="hb" style="width:5%;min-width:80px;background:var(--black);margin:6px 0 4px"></div>
      <p class="xs muted">≈ 0,14 USD de energía estimada</p>
      <table style="margin-top:18px;font-size:16.5px">
        <tr><th>Ítem</th><th class="n">OpenAI (USD)</th><th class="n">USFQ</th></tr>
        <tr><td>ASR (video)</td><td class="n">5,4719</td><td class="n">3,80 h-GPU</td></tr>
        <tr><td>Embeddings</td><td class="n">0,0043</td><td class="n">0,0035 h-GPU</td></tr>
        <tr class="tot"><td>Total variable</td><td class="n">5,4762</td><td class="n">≈ 0,14 USD</td></tr>
      </table>
    </div>
    <div style="display:flex;flex-direction:column;gap:12px">
      <div class="c"><h3>Lo caro es transcribir</h3><p>5,47 de 5,48 USD son ASR; los embeddings son marginales (≈ 0,004 USD).</p></div>
      <div class="c k"><h3>Decisión</h3><p>Los módulos con mucho video conviene prepararlos en la infraestructura de la universidad.</p></div>
    </div>
  </div>
"""))

# 19 F2 -------------------------------------------------------------------
S.append(slide(5, """
  <h2>F2 · Modelos locales: viables, pero no equivalentes<span class="sub">Perfil <code>vllm_usfq</code> · smoke 14/14 · conjunto <code>prueba</code> (n = 10) con juez LLM <span class="src">(Zheng et al., 2023)</span></span></h2>
  <div class="g2" style="gap:24px;align-items:start">
    <div>
      <p class="s"><b>Puntaje del juez (máx. 1)</b></p>
      <div class="hb" style="width:98%;background:var(--black);margin:6px 0 8px">GLM-5.3-Flash · 0,983</div>
      <div class="hb" style="width:64.5%;background:var(--red)">qwen2.5 · 0,645</div>
      <table style="margin-top:16px">
        <tr><th>LLM</th><th class="n">agent_ok</th><th class="n">Tokens</th><th class="n">t (s)</th></tr>
        <tr><td>GLM-5.3-Flash</td><td class="n">1,00</td><td class="n">5 336</td><td class="n">7,9</td></tr>
        <tr><td>qwen2.5:latest</td><td class="n">0,70</td><td class="n">10 509</td><td class="n">15,1</td></tr>
      </table>
    </div>
    <div style="display:flex;flex-direction:column;gap:10px">
      <div class="c"><h3>Qué ocurrió</h3><p>qwen usa ≈ 2× los tokens, tarda el doble y puntúa menos.</p></div>
      <div class="c k"><h3>Respuesta de diseño (F5)</h3><p><b>Una herramienta por turno</b> en el Tutor y <code>tool_choice=required</code> en el SQL Agent.</p></div>
      <div class="nt r"><b>Conclusión:</b> la confiabilidad vino del <b>diseño del sistema</b>, no solo del modelo.</div>
    </div>
  </div>
"""))

# 20 F3 + F4 --------------------------------------------------------------
S.append(slide(5, """
  <h2>F3 · Ciclo en la nube y F4 · Agente SQL</h2>
  <div class="g2" style="gap:20px">
    <div class="c w" style="padding:16px 20px">
      <h3>F3 · Ciclo docente con <code>cloud_openai</code></h3>
      <div class="big r" style="margin:8px 0 2px">16/16</div>
      <div class="lab" style="margin-bottom:10px">verificaciones PASS con gpt-4o-mini</div>
      <ul class="b"><li style="font-size:18px;margin-bottom:5px">Registro JWT e ingesta de un apunte (ley de Ohm).</li>
      <li style="font-size:18px;margin-bottom:5px">Tutor responde solo desde ese apunte, con fuentes.</li>
      <li style="font-size:18px;margin-bottom:0">«Renacimiento / color» → <code>fuera_contexto</code>.</li></ul>
    </div>
    <div class="c w" style="padding:16px 20px">
      <h3>F4 · Promedio por paralelo (solo SELECT)</h3>
      <div style="display:flex;gap:26px;margin:10px 0 6px">
        <div><div class="big" style="font-size:44px">7,141</div><div class="lab">Paralelo A</div></div>
        <div><div class="big r" style="font-size:44px">7,0</div><div class="lab">Paralelo B</div></div>
        <div><div class="big" style="font-size:44px">7,153</div><div class="lab">Paralelo C</div></div>
      </div>
      <ul class="b" style="margin-top:6px"><li style="font-size:18px;margin-bottom:5px">Lista el esquema, propone <code>SELECT</code>, valida por AST.</li>
      <li style="font-size:18px;margin-bottom:0">Top-10 en <b>&lt; 12 s</b>. El paralelo B es la sonda canónica de F5.</li></ul>
    </div>
  </div>
  <div class="nt" style="margin-top:14px">F3 establece la <b>referencia de comportamiento</b> que luego se reproduce en la H200; F4 fija el <b>contrato SQL</b> reutilizado en cada cuenta.</div>
"""))

# 21 F5 -------------------------------------------------------------------
S.append(slide(5, """
  <h2>F5 · Tres docentes reales en la H200: 22/22 verificaciones<span class="sub"><code>vllm_usfq</code>: qwen2.5 + bge-m3 · Tutor con una sola tool · SQL con <code>tool_choice=required</code></span></h2>
  <table style="font-size:17.5px">
    <tr><th>Módulo</th><th class="n">Págs.</th><th class="n">Chunks</th><th class="n">Extracción</th><th class="n">Indexación</th><th>Anclada</th><th>Fuera ctx.</th><th>SQL</th><th class="n">Checks</th></tr>
    <tr><td>Emprendimiento</td><td class="n">161</td><td class="n">242</td><td class="n">4,7 s</td><td class="n">185 s</td><td>PASS</td><td>PASS</td><td>≈ 7,0</td><td class="n">7/7</td></tr>
    <tr><td>Legal</td><td class="n">262</td><td class="n">291</td><td class="n">6,9 s</td><td class="n">227 s</td><td>PASS</td><td>PASS</td><td>≈ 7,0</td><td class="n">7/7</td></tr>
    <tr><td>Liderazgo</td><td class="n">338</td><td class="n">458</td><td class="n">13,4 s</td><td class="n">145 s</td><td>PASS</td><td>PASS</td><td>≈ 7,0</td><td class="n">8/8</td></tr>
    <tr class="tot"><td>Total</td><td class="n">761</td><td class="n">991</td><td class="n">—</td><td class="n">≈ 557 s</td><td>—</td><td>—</td><td>—</td><td class="n">22/22</td></tr>
  </table>
  <div class="g4" style="margin-top:22px">
    <div class="center"><div class="big r">22/22</div><div class="lab">verificaciones OK</div></div>
    <div class="center"><div class="big">991</div><div class="lab">chunks bge-m3</div></div>
    <div class="center"><div class="big">0,15 h</div><div class="lab">h-GPU de indexación</div></div>
    <div class="center"><div class="big r" style="white-space:nowrap">0 USD</div><div class="lab">API de embeddings (vs ≈ 5,48 USD en nube)</div></div>
  </div>
"""))

# 22 QUE DEMOSTRO ---------------------------------------------------------
MV.append(backup("""
  <h2>Qué demostró la campaña de F5</h2>
  <div style="display:flex;flex-direction:column;gap:10px">
    <div class="c"><p><b>(i) Aislamiento.</b> Cada cuenta recupera solo el léxico de su propia guía (sin mezcla entre Legal, Emprendimiento y Liderazgo).</p></div>
    <div class="c"><p><b>(ii) Respuestas ancladas.</b> Si la pregunta corresponde al módulo, el Tutor responde con fuentes; si no, rechaza.</p></div>
    <div class="c"><p><b>(iii) SQL reproducible.</b> La misma media canónica (7,0) en las tres cuentas tras forzar las llamadas a herramientas.</p></div>
    <div class="c"><p><b>(iv) Costo.</b> 0 USD de API de embeddings a escala multicuenta, confirmando lo anticipado en F1.</p></div>
    <div class="c k"><p><b>(v) El PASS vino de correcciones de ingeniería</b> (Tutor con tools limitadas, SQL forzado), no del modelo por sí solo.</p></div>
  </div>
"""))

# 23 DEMO -----------------------------------------------------------------
S.append(slide(6, """
  <h2>Aplicación web en producción<span class="sub">Streamlit sobre la API · VPS USFQ <code>146.190.151.125:8501</code> · cuenta docente de demostración</span></h2>
  <div class="g4">
    <div><div class="shot" style="height:330px"><img src="../paper/figuras/raw/ui_ingest.png" style="width:128%;left:-12%;top:0"></div>
      <div class="cap"><b>1 · Conocimiento</b><br>estado de Chroma, documentos, carga</div></div>
    <div><div class="shot" style="height:330px"><img src="../paper/figuras/raw/ui_tutor.png" style="width:128%;left:-12%;top:0"></div>
      <div class="cap"><b>2 · Tutor</b><br>respuesta con «Fuentes consultadas»</div></div>
    <div><div class="shot" style="height:330px"><img src="../paper/figuras/raw/ui_fuera_contexto.png" style="width:128%;left:-12%;top:0"></div>
      <div class="cap"><b>3 · Fuera de contexto</b><br>solicitud rechazada</div></div>
    <div><div class="shot" style="height:330px"><img src="../paper/figuras/raw/ui_sql.png" style="width:128%;left:-12%;top:0"></div>
      <div class="cap"><b>4 · Consulta SQL</b><br>promedios por materia, solo lectura</div></div>
  </div>
  <div class="nt k" style="margin-top:14px;font-size:18px"><b>Guion de demo en vivo (≈ 1,5 min):</b> inicio de sesión (JWT) → pregunta cubierta por la guía → pregunta ajena (Renacimiento) → promedio del paralelo B. Respaldo: videos <code>01…05</code> en <code>docs/defensa/</code>.</div>
"""))

# 24 DISCUSION 1 ----------------------------------------------------------
S.append(slide(7, """
  <h2>Discusión: resultados y retos</h2>
  <div class="g2" style="gap:18px">
    <div class="c w"><h3>Resultados</h3><p>Los agentes con KB privada, guardrails de cobertura y SQL validado <b>fortalecen al docente de forma medible</b>: 22/22 verificaciones tras 991 chunks a ≈ 0,15 h-GPU y 0 USD de API de embeddings, frente a ≈ 5,48 USD en nube para un módulo con video.</p></div>
    <div class="c w"><h3>Retos</h3><p>Se concentraron en el <b>modelo local débil</b> (qwen: juez 0,65 vs 0,98 de GLM, ≈ 2× tokens) y en el <b>costo del ASR</b>, no en el contrato RAG. Solución: una tool por turno y SQL con <code>tool_choice=required</code>.</p></div>
  </div>
  <div class="g3" style="margin-top:14px">
    <div class="nd g">Aislamiento por cuenta<small>sin mezcla léxica</small></div>
    <div class="nd g">Respuestas ancladas<small>o rechazo explícito</small></div>
    <div class="nd g">SQL reproducible<small>media canónica 7,0</small></div>
  </div>
  <div class="simple" style="margin-top:16px">Cada vez que el modelo flaqueaba, la salida fue dar menos libertad y más estructura: etiquetas fijas, una herramienta por turno y revisión automática de consultas.</div>
"""))

# 25 LIMITACIONES ---------------------------------------------------------
MV.append(backup("""
  <h2>Limitaciones: lo que este estudio no afirma</h2>
  <div class="g2" style="gap:18px">
    <div>
      <p class="s" style="margin-bottom:6px"><b>De evaluación</b></p>
      <ul class="b">
        <li style="font-size:19px">El «22/22» cuenta <b>checks de pipeline</b> (registro, extracción, índice, consultas ancladas, rechazo, SQL), no un juez externo sobre cada frase <span class="src">(Zheng et al., 2023)</span>.</li>
        <li style="font-size:19px">Finanzas se <b>estimó</b> en costo, pero no se reingestó en F5.</li>
        <li style="font-size:19px">SQL probado con <b>una consulta canónica</b> (paralelo B / MAT101) sobre datos <b>sintéticos</b>.</li>
        <li style="font-size:19px">Corpus: guías PDF; el video en H200 queda fuera del caso principal.</li>
      </ul>
    </div>
    <div>
      <p class="s" style="margin-bottom:6px"><b>De implementación (MVP)</b></p>
      <ul class="b">
        <li style="font-size:19px">Checkpointer <code>MemorySaver</code> en proceso: el HITL no se reanuda tras reiniciar la API.</li>
        <li style="font-size:19px">Un worker Uvicorn; no apto para carga concurrente pesada en el VPS pequeño.</li>
        <li style="font-size:19px">Streamlit sin TLS ni <i>reverse proxy</i> (HTTP plano).</li>
        <li style="font-size:19px">Sin OCR de PDFs escaneados ni subida de MP4 desde la UI.</li>
        <li style="font-size:19px">SQL sin <i>schema linking</i> para esquemas muy grandes.</li>
      </ul>
    </div>
  </div>
  <div class="nt r" style="margin-top:12px">Estas limitaciones definen directamente los <b>trabajos propuestos</b> de la hoja de ruta.</div>
"""))

# 26 TRABAJOS PROPUESTOS: HOJA DE RUTA -----------------------------------
S.append(slide(8, """
  <h2>Trabajos propuestos: hoja de ruta<span class="sub">Propuestas derivadas de los resultados y las limitaciones; ninguna está implementada en esta versión</span></h2>
  <div class="g3" style="gap:14px">
    <div>
      <div class="nd k" style="margin-bottom:8px">Corto plazo · Consolidar<small>3–6 meses</small></div>
      <div style="display:flex;flex-direction:column;gap:8px">
        <div class="c"><h3>Evaluación ampliada</h3><p>Juez externo sobre todo el texto generado y un catálogo de preguntas SQL, no una sola sonda.</p></div>
        <div class="c"><h3>Datos reales</h3><p>Validar con datos académicos institucionales (con anonimización).</p></div>
        <div class="c"><h3>Robustez operativa</h3><p>Checkpointer persistente, varios workers y TLS con <i>reverse proxy</i>.</p></div>
      </div>
    </div>
    <div>
      <div class="nd r" style="margin-bottom:8px">Mediano plazo · Ampliar<small>6–12 meses</small></div>
      <div style="display:flex;flex-direction:column;gap:8px">
        <div class="c"><h3>Herramientas de acción</h3><p>Emisión de documentos y certificados y generación de evaluaciones, invocadas por el router.</p></div>
        <div class="c"><h3>Más medios</h3><p>OCR de escaneados y subida de video con ASR en H200 desde la UI.</p></div>
        <div class="c"><h3>SQL a escala</h3><p><i>Schema linking</i> para esquemas grandes y más tipos de consulta.</p></div>
      </div>
    </div>
    <div>
      <div class="nd k" style="margin-bottom:8px">Largo plazo · Gobernar<small>12+ meses</small></div>
      <div style="display:flex;flex-direction:column;gap:8px">
        <div class="c"><h3>Roles y permisos</h3><p>Control de acceso por rol y por herramienta, antes de habilitar escritura.</p></div>
        <div class="c"><h3>Auditoría</h3><p>Registro inmutable de cada acción de los agentes.</p></div>
        <div class="c"><h3>Interoperabilidad</h3><p>Herramientas como servidores MCP y colaboración entre agentes (A2A).</p></div>
      </div>
    </div>
  </div>
"""))

# 30 CONCLUSIONES GENERALES -----------------------------------------------
S.append(slide(9, """
  <h2>Conclusiones generales y recomendaciones</h2>
  <div class="g2" style="gap:16px">
    <div style="display:flex;flex-direction:column;gap:9px">
      <div class="c"><p><b>1.</b> La orquestación multiagente con RAG privado, guardrails y SQL validado responde a la necesidad docente <b>sin salirse de su guía</b>.</p></div>
      <div class="c"><p><b>2.</b> En la H200: <b>22/22</b> verificaciones y <b>0 USD</b> de API de embeddings, frente a ≈ 5,48 USD de nube por un módulo con video.</p></div>
      <div class="c"><p><b>3.</b> Con modelos locales, la confiabilidad se logra <b>diseñando las herramientas</b>: una por turno y tool-calling obligatorio.</p></div>
      <div class="c"><p><b>4.</b> Un perfil de modelo intercambiable permite <b>decidir por costo y privacidad</b>, no por rediseño.</p></div>
    </div>
    <div style="display:flex;flex-direction:column;gap:9px">
      <div class="c k"><h3>Recomendaciones de adopción</h3>
        <ul class="b" style="margin-top:4px">
          <li style="font-size:17.5px;margin-bottom:5px">Usar la <b>nube como referencia</b> y la H200 para producción y videos.</li>
          <li style="font-size:17.5px;margin-bottom:5px">Alinear <code>LLM_PROFILE</code> con el modelo de indexación.</li>
          <li style="font-size:17.5px;margin-bottom:5px">Mantener <b>humano en el circuito</b> en exámenes y acciones.</li>
          <li style="font-size:17.5px;margin-bottom:0">No habilitar herramientas de escritura sin roles y auditoría.</li>
        </ul></div>
      <div class="c"><h3>Alcance</h3><p>Resultados válidos para checks de pipeline con guías PDF y una consulta SQL canónica; la validación semántica amplia queda como trabajo propuesto.</p></div>
    </div>
  </div>
  <div class="nt r" style="margin-top:12px"><b>Mensaje final:</b> un asistente docente útil no es el que más responde, sino el que <b>responde solo desde la guía del docente</b> y se niega cuando no puede.</div>
"""))

# 31 PREGUNTAS ------------------------------------------------------------
S.append("""
<section class="slide cover qa">
  <div class="redbar"></div>
  <img class="lg" src="assets/logo_usfq_posgrados.png" alt="USFQ Posgrados">
  <div class="tt" style="top:200px">
    <div class="kick" style="margin-bottom:6px">10 · Preguntas</div>
    <div class="big-q">¿Preguntas?</div>
    <div class="sb" style="margin-top:18px">Gracias por su atención. Puedo profundizar en cualquiera de estos temas (respaldo al final):</div>
    <div class="g3" style="margin-top:18px;max-width:1080px">
      <div class="nd g">Metodología y evaluación<small>alcance del 22/22, juez, n</small></div>
      <div class="nd g">Arquitectura, RAG y guardrails<small>umbrales, aislamiento, índices</small></div>
      <div class="nd g">SQL y seguridad<small>AST, solo lectura, gate</small></div>
      <div class="nd g">Costos y despliegue<small>nube vs H200, Docker</small></div>
      <div class="nd g">Trabajos propuestos<small>hoja de ruta</small></div>
      <div class="nd r">Demo en vivo<small>http://146.190.151.125:8501</small></div>
    </div>
  </div>
  <div class="band" style="height:110px;padding:22px 72px">
    <div class="m"><b>David León Pilco</b> · Director: David Chushig-Muzo, Ph.D.</div>
    <div class="d" style="top:26px">Universidad San Francisco de Quito USFQ<br>Maestría en Inteligencia Artificial</div>
  </div>
</section>""")

S.extend(MV)

# RESPALDO: FAQ -----------------------------------------------------------
S.append(backup("""
  <h2>Preguntas frecuentes (1/4) · Metodología y evaluación</h2>
  <table style="font-size:17px">
    <tr><th style="width:360px">Pregunta</th><th>Respuesta breve</th></tr>
    <tr><td><b>¿Qué mide exactamente el 22/22?</b></td><td>Verificaciones del pipeline: registro, extracción, indexación, visibilidad de la KB, dos consultas ancladas, sonda fuera de contexto y consulta SQL por módulo. No es una evaluación semántica de cada frase.</td></tr>
    <tr><td><b>¿Por qué no un juez LLM sobre todo?</b></td><td>El juez (Zheng et al., 2023) se aplicó en F2 con 10 casos. Ampliarlo es el primer trabajo propuesto; el juez es el único que ve la referencia, el grafo nunca.</td></tr>
    <tr><td><b>¿Por qué cuatro cuentas?</b></td><td>Cada una tuvo un rol: costo (Finanzas), consulta anclada (Emprendimiento), aislamiento léxico (Legal) y recorrido completo (Liderazgo).</td></tr>
    <tr><td><b>¿Por qué Finanzas no está en F5?</b></td><td>Se usó como piloto de costo con video; F5 cubre PDF en tres módulos. Queda declarado como limitación.</td></tr>
    <tr><td><b>¿Cómo evitaron sobreajuste del manual de reglas?</b></td><td>Conjuntos separados: <code>prueba</code> (10), <code>entrenamiento</code> (8) y <code>reservado</code> (6) para medir sobreajuste.</td></tr>
    <tr><td><b>¿Es generalizable?</b></td><td>Dentro del alcance: guías PDF y una sonda SQL. La generalización requiere evaluación ampliada y datos reales.</td></tr>
  </table>
"""))

S.append(backup("""
  <h2>Preguntas frecuentes (2/4) · Arquitectura, RAG y guardrails</h2>
  <table style="font-size:17px">
    <tr><th style="width:360px">Pregunta</th><th>Respuesta breve</th></tr>
    <tr><td><b>¿Cómo garantizan el aislamiento?</b></td><td>Todo se filtra por el <code>user_id</code> del JWT: documentos, chunks, solicitudes y colecciones Chroma por usuario e índice.</td></tr>
    <tr><td><b>¿Por qué búsqueda híbrida?</b></td><td>BM25 captura términos exactos y los vectores el significado; RRF (k = 60) fusiona sin calibrar escalas.</td></tr>
    <tr><td><b>¿Qué pasa si cambian el modelo de embeddings?</b></td><td>Cada modelo tiene su colección <code>kb_&lt;modelo&gt;</code> (1536-d vs 1024-d); hay que reindexar y alinear <code>LLM_PROFILE</code>, o la cobertura da <code>sem=0,00</code>.</td></tr>
    <tr><td><b>¿Cómo decide el rechazo?</b></td><td>Coseno + solape léxico con umbrales 0,38 / 0,20 / 0,55; si no hay evidencia combinada, el destino es <code>fuera_contexto</code>.</td></tr>
    <tr><td><b>¿Por qué LangGraph y no una cadena simple?</b></td><td>Necesitamos grafo con estado tipado, <code>interrupt</code> para HITL, checkpoints y reintentos de Reflexion.</td></tr>
    <tr><td><b>¿Qué hace el humano en el circuito?</b></td><td>El docente aprueba cada examen (<code>/approve</code>) y su decisión alimenta la memoria de casos.</td></tr>
  </table>
"""))

S.append(backup("""
  <h2>Preguntas frecuentes (3/4) · Agente SQL y seguridad</h2>
  <table style="font-size:17px">
    <tr><th style="width:360px">Pregunta</th><th>Respuesta breve</th></tr>
    <tr><td><b>¿Puede modificar las notas?</b></td><td>No. Hay cinco capas independientes: AST solo <code>SELECT</code>, sesión <code>READ ONLY</code>, revalidación con whitelist, <code>tenant</code> obligatorio y gate de grounding.</td></tr>
    <tr><td><b>¿Y si el LLM inventa una respuesta?</b></td><td>El grafo rechaza <code>SubmitFinalAnswer</code> si <code>queries_ok == 0</code>: no hay respuesta sin una consulta ejecutada con éxito.</td></tr>
    <tr><td><b>¿Quién puede usarlo?</b></td><td>Solo el rol <code>docente</code>; los datos son institucionales, no de un alumno.</td></tr>
    <tr><td><b>¿Qué se probó?</b></td><td>Medias por paralelo (A 7,141 · B 7,0 · C 7,153) con top-10 en &lt; 12 s sobre una BD sintética de 500 estudiantes.</td></tr>
    <tr><td><b>¿Qué riesgos quedan?</b></td><td>Solo un esquema institucional, sin <i>schema linking</i> para bases muy grandes y sin datos reales aún.</td></tr>
    <tr><td><b>¿PII?</b></td><td><code>PIIMiddleware(email)</code> en cada agente; la ampliación de políticas va con roles y auditoría.</td></tr>
  </table>
"""))

S.append(backup("""
  <h2>Preguntas frecuentes (4/4) · Costos, despliegue y trabajo futuro</h2>
  <table style="font-size:17px">
    <tr><th style="width:360px">Pregunta</th><th>Respuesta breve</th></tr>
    <tr><td><b>¿Cuánto cuesta cada opción?</b></td><td>Nube: ≈ 5,48 USD por un módulo con video (5,47 es ASR). USFQ: 0 USD de API y ≈ 0,14 USD de energía estimada.</td></tr>
    <tr><td><b>¿Por qué qwen si GLM puntúa más?</b></td><td>qwen es el modelo del perfil <code>vllm_usfq</code>; se compensó con diseño de herramientas. Cambiarlo solo requiere el perfil.</td></tr>
    <tr><td><b>¿Cómo se despliega?</b></td><td>Docker: API <code>:8000</code> y UI <code>:8501</code>; build local y <code>docker load</code> en el VPS; H200 vía VPN con Ollama (OpenAI-compatible).</td></tr>
    <tr><td><b>¿Cuál es la siguiente prioridad?</b></td><td>Evaluación ampliada con datos reales, checkpointer persistente y luego herramientas de acción con roles y auditoría.</td></tr>
    <tr><td><b>¿Qué no recomendarían hoy?</b></td><td>Habilitar herramientas con escritura (certificados, documentos) sin permisos por rol ni registro de auditoría.</td></tr>
    <tr><td><b>¿Los videos de la defensa?</b></td><td>Cinco escenas (login, ingesta, tutor, fuera de contexto, SQL) alineadas con el apéndice de interfaz.</td></tr>
  </table>
"""))

# RESPALDO: GLOSARIO ------------------------------------------------------
S.append(backup("""
  <h2 style="font-size:30px">Glosario rápido</h2>
  <table style="font-size:16.5px">
    <tr><th style="width:230px">Término</th><th>Qué significa</th></tr>
    <tr><td><b>LLM</b></td><td>Modelo de lenguaje: programa que redacta texto prediciendo el siguiente token.</td></tr>
    <tr><td><b>Agente / ReAct</b></td><td>Modelo en bucle pensar → usar herramienta → observar.</td></tr>
    <tr><td><b>KB</b></td><td>Knowledge Base (base de conocimiento): el material del docente —apuntes, exámenes, rúbricas, currículo— indexado y consultable.</td></tr>
    <tr><td><b>RAG</b></td><td>Buscar fragmentos útiles en la guía antes de responder.</td></tr>
    <tr><td><b>Chunk / embedding</b></td><td>Fragmento de la guía / vector numérico que representa su significado.</td></tr>
    <tr><td><b>BM25 · RRF</b></td><td>Búsqueda léxica · fusión de rankings por posición (k = 60).</td></tr>
    <tr><td><b>Guardrail</b></td><td>Control que rechaza o corrige antes/después del agente (aquí: cobertura de la KB).</td></tr>
    <tr><td><b>HITL</b></td><td>Human-in-the-loop: el docente aprueba antes de entregar.</td></tr>
    <tr><td><b>JWT</b></td><td>Credencial firmada que identifica al docente y su rol.</td></tr>
    <tr><td><b>ASR</b></td><td>Transcripción automática de audio a texto (Whisper).</td></tr>
    <tr><td><b>AST</b></td><td>Árbol sintáctico de la consulta SQL, usado para permitir solo <code>SELECT</code>.</td></tr>
    <tr><td><b>H200 · vLLM · Ollama</b></td><td>GPU de la USFQ · servidores que exponen modelos locales con API compatible con OpenAI.</td></tr>
    <tr><td><b>MCP · A2A</b></td><td>Protocolos para conectar agentes con herramientas · entre agentes (trabajo propuesto).</td></tr>
  </table>
"""))

# RESPALDO: REFERENCIAS ---------------------------------------------------
refs = [
    "S. Yao et al., «ReAct: Synergizing reasoning and acting in language models,» ICLR 2023.",
    "N. Shinn et al., «Reflexion: Language agents with verbal reinforcement learning,» NeurIPS 2023.",
    "Q. Wu et al., «AutoGen: Enabling next-gen LLM applications via multi-agent conversation,» arXiv:2308.08155, 2023.",
    "P. Lewis et al., «Retrieval-augmented generation for knowledge-intensive NLP tasks,» NeurIPS 2020.",
    "G. V. Cormack et al., «Reciprocal rank fusion outperforms Condorcet…,» SIGIR 2009, pp. 758–759.",
    "J. Chen et al., «BGE M3-Embedding,» arXiv:2402.03216, 2024.",
    "M. Pourreza y D. Rafiei, «DIN-SQL: Decomposed in-context learning of text-to-SQL…,» NeurIPS 2023.",
    "B. T. Willard y R. Louf, «Efficient guided generation for large language models,» arXiv:2307.09702, 2023.",
    "L. Zheng et al., «Judging LLM-as-a-judge with MT-Bench and Chatbot Arena,» NeurIPS D&amp;B 2023.",
    "LangChain, «Guardrails,» docs.langchain.com/oss/python/langchain/guardrails, 2025.",
    "A. Ramos Cerdas, «Gestión del conocimiento en el proceso de docencia…,» Signos 7(2), 31–43, 2015.",
    "E. E. Aveleyra, D. Racero y L. Chiabrando, «Utilización de la IA para el estudio de las ciencias,» TE&amp;ET 42, 12–19, 2025.",
    "UNESCO, «Guidance for generative AI in education and research,» París, 2023.",
    "E. Kasneci et al., «ChatGPT for good?…,» Learn. Individ. Differ. 103, 102274, 2023.",
    "Z. Ji et al., «Survey of hallucination in natural language generation,» ACM Comput. Surv. 55(12), 2023.",
    "L. Labadze et al., «Role of AI chatbots in education: Systematic literature review,» IJETHE 20, 56, 2023.",
]
ref_html = "".join(f'<p style="font-size:14.5px;line-height:1.3;margin-bottom:5px">[{i}] {r}</p>' for i, r in enumerate(refs, 1))
S.append(backup(f"""
  <h2 style="font-size:30px">Referencias del documento</h2>
  <div style="columns:2;column-gap:34px">{ref_html}</div>
  <p class="xs muted" style="margin-top:8px">Las 16 referencias fueron verificadas como disponibles (arXiv, actas, revistas y documentación vigente).</p>
"""))

HTML = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<title>Defensa — Orquestación multiagente con RAG privado para docencia</title>
<style>{CSS}</style></head>
<body>
{''.join(S)}
</body></html>
"""


def main() -> None:
    out = HERE / "presentacion.html"
    out.write_text(HTML, encoding="utf-8")
    print(f"escrito {out} ({len(S)} diapositivas)")
    if "--pdf" in sys.argv:
        pdf = HERE / "Defensa_Orquestacion_Agentes.pdf"
        subprocess.run(
            [CHROME, "--headless=new", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files",
             "--no-pdf-header-footer", f"--print-to-pdf={pdf}", f"file://{out}"],
            check=True, capture_output=True,
        )
        print(f"escrito {pdf}")


if __name__ == "__main__":
    main()
