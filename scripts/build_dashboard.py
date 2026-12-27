"""Build lectures/index.html, the study dashboard.

Reads each lecture folder (lectures/NN-slug/index.html and terms.html) for card
titles, quiz counts and the term index, then writes a self-contained page.
Usage: python3 scripts/build_dashboard.py   (needs node for JS-built notes pages)
To add a lecture, append to LECTURES and remove it from UPCOMING.
"""
import json, html, re, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / 'lectures'
OUT = ROOT / 'index.html'
esc = lambda s: html.escape(s, quote=True)

# Notes pages that build cards in JS (`const cards = [...]`) are evaluated with node.
NODE_CARDS = r"""
const src=require('fs').readFileSync(process.argv[1],'utf8').split('\n');
const s=src.findIndex(l=>l.startsWith('const cards = ['));let e=s;while(!src[e].startsWith('];'))e++;
const code=src.slice(s,e+1).join('\n').replace('const cards =','cards =');
const stub=function(){return ''};
const scope=new Proxy({cards:null},{has:()=>true,get:(t,k)=>k===Symbol.unscopables?undefined:(k in t?t[k]:(k in globalThis?globalThis[k]:stub)),set:(t,k,v)=>{t[k]=v;return true}});
new Function('scope','with(scope){'+code+'}')(scope);
console.log(JSON.stringify({titles:scope.cards.map(c=>c.title),quizzes:scope.cards.reduce((a,c)=>a+(c.quizzes||[]).length,0)}));
"""

def read_lecture(folder):
    t = re.sub(r'<!--.*?-->', '', (ROOT / folder / 'terms.html').read_text(), flags=re.S)
    terms = [dict(id=a, title=html.unescape(b), kw=html.unescape(c)) for a, b, c in
             re.findall(r'<article class="term" id="([^"]+)" data-title="([^"]+)" data-keywords="([^"]*)"', t)]
    notes = ROOT / folder / 'index.html'
    n = notes.read_text()
    if '\nconst cards = [' in n:
        d = json.loads(subprocess.run(['node', '-e', NODE_CARDS, str(notes)], capture_output=True, text=True, check=True).stdout)
        cards, quizzes = d['titles'], d['quizzes']
    else:
        cards = [html.unescape(x) for x in re.findall(r'<section class="step"[^>]*data-title="([^"]+)"', n)]
        quizzes = n.count('class="quiz"')
    assert terms and cards, folder
    return dict(terms=terms, cards=cards, quizzes=quizzes)

LECTURES = [
    dict(n=1, folder='01-what-is-an-agent', date='Tue, Aug 25',
         title='Course Overview: What Is an Agent?',
         summary='An agent is a model in a loop: it proposes tool calls, a harness runs them, and the observations shape the next step.',
         ideas=['ReAct loop', 'model vs. harness', 'tool calls and results', 'six agent capabilities', 'training vs. harness engineering', 'sandboxes'],
         video='UwfjzyLnvMg', slides='lecture-01-agents.pdf', notes_key='cmu11768-l1', terms_key='cmu11768-l1-terms',
         review='https://github.com/srinugsr2020/cmu-11-768-ai-agents/blob/main/lectures/01-what-is-an-agent/review.md'),
    dict(n=2, folder='02-tool-use', date='Thu, Aug 27',
         title='Agent Capabilities 1: Tool Use',
         summary='How a tool call travels from schema to model output to harness dispatch, and how to keep that call valid, safe and fast.',
         ideas=['extend vs. facilitate', 'CodeAct', 'chat templates and call IDs', 'constrained decoding', 'REST vs. MCP', 'parallel calls', 'BFCL'],
         video='jXChFB4JSyw', slides='lecture-02-tool-use.pdf', notes_key='cmu11768-l2', terms_key='cmu11768-l2-terms'),
    dict(n=3, folder='03-long-context', date='Tue, Sep 1',
         title='Agent Capabilities 2: Context Management for Long-Context Agents',
         summary='Why agent prompts grow, how models serve long inputs, what a cached prefix saves, and what to keep when compacting history.',
         ideas=['effective context', 'prefill and decode', 'KV cache', 'linear and sparse attention', 'prompt caching', 'compaction'],
         video='AiwCCvFW1uE', slides='lecture-03-long-context.pdf', notes_key='cmu11768-l3-v2', terms_key='cmu11768-l3-terms'),
]

# From the course schedule (cmu-agents.com bundle). Breaks, holidays, project hours and posters omitted.
UPCOMING = [
    ('Thu, Sep 3', 'Agent Capabilities 3: Skills and Memory', 'Introduction and Agent Capabilities'),
    ('Tue, Sep 8', 'Agent Capabilities 4: Planning, Task Decomposition, and Multi-Agent Coordination', 'Introduction and Agent Capabilities'),
    ('Thu, Sep 10', 'Domains 1: Coding Agents', 'Domains'),
    ('Tue, Sep 15', 'Computer Use Agents', 'Domains'),
    ('Thu, Sep 17', 'Training 1: Supervised Fine-Tuning (SFT)', 'Training Methods'),
    ('Tue, Sep 22', 'Training 2: Reinforcement Learning Basics', 'Training Methods'),
    ('Thu, Sep 24', 'Domains 3: Deep Research Agents', 'Domains'),
    ('Tue, Sep 29', 'Training 3: Advanced RL Algorithms', 'Training Methods'),
    ('Thu, Oct 1', 'Training 4: RL Systems', 'Training Methods'),
    ('Tue, Oct 6', 'Safety 1: Agent Safety', 'Agent Safety'),
    ('Thu, Oct 8', 'Frameworks 1: OpenHands', 'Agent Frameworks'),
    ('Tue, Oct 20', 'Frameworks 2: Orchestration and Monitoring', 'Agent Frameworks'),
    ('Thu, Oct 22', 'Safety 2: Observability and Monitoring', 'Frameworks and Safety'),
    ('Tue, Oct 27', 'Agents and the Future of Work', 'Interaction'),
    ('Thu, Oct 29', 'Interaction 1: Multi-Agent Interaction', 'Interaction'),
    ('Tue, Nov 10', 'Interaction 2: Human-Agent Interaction', 'Interaction'),
    ('Thu, Nov 12', 'Search 1: Reranking and Critic Models', 'Search and Inference'),
    ('Tue, Nov 17', 'Search 2: Tree Search', 'Search and Inference'),
    ('Thu, Nov 19', 'How to Trust Your AI Agents', 'Advanced Topics'),
    ('Tue, Nov 24', 'Lessons in Building a Coding Agent', 'Advanced Topics'),
]

data = {str(L['n']): read_lecture(L['folder']) for L in LECTURES}

lec_js = []
blocks = []
for L in LECTURES:
    d = data[str(L['n'])]
    lec_js.append(dict(n=L['n'], folder=L['folder'], notesKey=L['notes_key'], termsKey=L['terms_key'],
                       cards=d['cards'], quizzes=d['quizzes'], termIds=[t['id'] for t in d['terms']], termTitles=[t['title'] for t in d['terms']]))
    acts = [f'<a class="act primary" href="{L["folder"]}/index.html">Notes</a>',
            f'<a class="act" href="{L["folder"]}/terms.html">Term guide</a>',
            f'<a class="act" href="https://www.youtube.com/watch?v={L["video"]}" target="_blank" rel="noopener">Recording ↗</a>',
            f'<a class="act" href="https://www.cmu-agents.com/slides/{L["slides"]}" target="_blank" rel="noopener">Slides ↗</a>']
    if L.get('review'):
        acts.append(f'<a class="act" href="{L["review"]}" target="_blank" rel="noopener">Review ↗</a>')
    blocks.append(f'''
<article class="lec" id="lecture-{L["n"]}" aria-labelledby="lec{L["n"]}-title">
  <p class="lec-num" aria-hidden="true">{L["n"]:02d}</p>
  <div class="lec-body">
    <p class="label">Lecture {L["n"]} · {esc(L["date"])}</p>
    <h2 id="lec{L["n"]}-title"><a href="{L["folder"]}/index.html">{esc(L["title"])}</a></h2>
    <p class="summary">{esc(L["summary"])}</p>
    <p class="ideas"><span>Key ideas</span> {" · ".join(esc(i) for i in L["ideas"])}</p>
    <nav class="acts" aria-label="Lecture {L["n"]} links">{"".join(acts)}</nav>
    <dl class="prog" data-lec="{L["n"]}">
      <div><dt>Cards seen</dt><dd><span class="pv">0 / {len(d["cards"])}</span><i class="bar"><b></b></i></dd></div>
      <div><dt>Quizzes answered</dt><dd><span class="pv">0 / {d["quizzes"]}</span><i class="bar"><b></b></i></dd></div>
      <div><dt>Terms understood</dt><dd><span class="pv">0 / {len(d["terms"])}</span><i class="bar"><b></b></i></dd></div>
    </dl>
    <p class="resume" data-lec="{L["n"]}" hidden></p>
  </div>
</article>''')

index = []
for L in LECTURES:
    for t in data[str(L['n'])]['terms']:
        index.append([L['n'], f'{L["folder"]}/terms.html#{t["id"]}', t['title'], t['kw']])

modules = {}
for date, title, mod in UPCOMING:
    modules.setdefault(mod, []).append((date, title))
upcoming = ''.join(
    f'<div class="mod"><h3>{esc(m)}</h3><ul>' +
    ''.join(f'<li><span class="date">{esc(dt)}</span><span class="ut">{esc(t)}</span></li>' for dt, t in items) +
    '</ul></div>' for m, items in modules.items())

n_terms = sum(len(data[str(L['n'])]['terms']) for L in LECTURES)
n_cards = sum(len(data[str(L['n'])]['cards']) for L in LECTURES)

page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CMU 11-768 AI Agents · Study notes</title>
<meta name="description" content="Visual study notes and term guides for each CMU 11-768 AI Agents lecture, with progress tracking and a search across every term.">
<script>try{{var t=JSON.parse(localStorage.getItem('cmu11768-home')||'{{}}').theme;document.documentElement.dataset.theme=t||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light')}}catch(e){{}}</script>
<style>
:root {{
  color-scheme: light;
  --red:#a7142c; --red-soft:#fbe9ec; --ink:#14181f; --muted:#5a636e; --line:#d3d9e0; --line-strong:#a9b3bf;
  --bg:#f7f6f3; --paper:#fffefb; --blue:#0b5cad; --green:#1a6b35; --hover:#efede8;
  --serif:"Iowan Old Style","Palatino Linotype",Palatino,"Book Antiqua",Charter,Georgia,serif;
  --sans:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
  --fs--1:.84rem; --fs-1:1.18rem; --measure:68ch;
}}
:root[data-theme=dark] {{
  color-scheme: dark;
  --red:#ff8fa0; --red-soft:#3d1a23; --ink:#ecf0f4; --muted:#aab4bf; --line:#39424d; --line-strong:#5a6673;
  --bg:#0f1318; --paper:#161b22; --blue:#8cc4ff; --green:#8be0a2; --hover:#212833;
}}
* {{ box-sizing:border-box }}
html {{ scroll-padding-top:72px }}
body {{ margin:0; background:var(--bg); color:var(--ink); font:1rem/1.6 var(--sans); -webkit-text-size-adjust:100% }}
a {{ color:var(--blue); text-underline-offset:2px }}
button, input {{ font:inherit; color:inherit }}
:focus-visible {{ outline:3px solid var(--blue); outline-offset:2px; border-radius:4px }}
.skip {{ position:absolute; left:-999px; top:8px; background:var(--paper); padding:8px 12px; z-index:100 }}
.skip:focus {{ left:8px }}
.wrap {{ max-width:1040px; margin:auto; padding:0 20px }}
.top {{ position:sticky; top:0; z-index:30; background:color-mix(in srgb, var(--paper) 92%, transparent); backdrop-filter:blur(8px); border-bottom:1px solid var(--line) }}
.top .wrap {{ display:flex; align-items:center; justify-content:space-between; gap:12px; padding-top:10px; padding-bottom:10px }}
.brand {{ font-weight:700; white-space:nowrap }} .brand span {{ color:var(--red) }}
.tbtn {{ border:1px solid var(--line); background:var(--paper); padding:6px 11px; border-radius:8px; font-size:var(--fs--1); cursor:pointer; white-space:nowrap }}
.tbtn:hover {{ border-color:var(--red) }}
.label {{ font-size:.72rem; font-weight:700; letter-spacing:.12em; text-transform:uppercase; color:var(--red); margin:0 }}
.hero {{ padding-top:48px; padding-bottom:28px }}
.hero h1 {{ font-family:var(--serif); font-weight:600; font-size:clamp(2.1rem,6vw,3.4rem); line-height:1.06; margin:.25em 0 .35em; max-width:18ch; letter-spacing:-.01em }}
.hero p.sub {{ font-size:var(--fs-1); color:var(--muted); max-width:var(--measure); margin:0 }}
.stats {{ color:var(--muted); font-size:var(--fs--1); margin:14px 0 0 }}
.continue {{ margin:22px 0 0; font-size:1.02rem }}
.continue a {{ font-weight:600 }}
/* search */
.search {{ margin:30px 0 0; max-width:640px; position:relative }}
.search label {{ display:block; font-weight:600; margin-bottom:6px }}
.search input {{ width:100%; padding:11px 14px; border:1px solid var(--line-strong); border-radius:10px; background:var(--paper); font-size:1.02rem }}
.search input:focus {{ border-color:var(--red); outline:none; box-shadow:0 0 0 3px var(--red-soft) }}
.results {{ list-style:none; margin:8px 0 0; padding:0; border:1px solid var(--line); border-radius:10px; background:var(--paper); overflow:hidden }}
.results[hidden] {{ display:none }}
.results li + li {{ border-top:1px solid var(--line) }}
.results a {{ display:flex; gap:12px; align-items:baseline; padding:9px 14px; text-decoration:none; color:var(--ink) }}
.results a:hover, .results a.active {{ background:var(--hover) }}
.results .rl {{ font-family:var(--serif); color:var(--red); min-width:2.4em; font-variant-numeric:tabular-nums }}
.results .rt {{ flex:1; min-width:0 }}
.results .rk {{ display:block; color:var(--muted); font-size:var(--fs--1); white-space:nowrap; overflow:hidden; text-overflow:ellipsis }}
.results .none {{ padding:9px 14px; color:var(--muted) }}
.hint {{ color:var(--muted); font-size:var(--fs--1); margin:6px 0 0 }}
/* lectures */
.section-h {{ font-family:var(--serif); font-weight:600; font-size:1.55rem; margin:0 0 4px }}
.lectures {{ padding-top:28px; padding-bottom:8px }}
.lec {{ display:grid; grid-template-columns:auto minmax(0,1fr); gap:0 24px; border-top:1px solid var(--line-strong); padding:34px 0 30px }}
.lec-num {{ font-family:var(--serif); font-size:3.6rem; line-height:.85; color:var(--red); margin:0; font-variant-numeric:lining-nums }}
.lec h2 {{ font-family:var(--serif); font-weight:600; font-size:clamp(1.45rem,3vw,1.95rem); line-height:1.15; margin:.2em 0 .35em }}
.lec h2 a {{ color:inherit; text-decoration:none }} .lec h2 a:hover {{ color:var(--red) }}
.summary {{ font-size:1.06rem; max-width:var(--measure); margin:0 0 8px }}
.ideas {{ color:var(--muted); font-size:.95rem; max-width:var(--measure); margin:0 0 16px }}
.ideas span {{ font-size:.72rem; font-weight:700; letter-spacing:.1em; text-transform:uppercase; color:var(--ink); margin-right:6px }}
.acts {{ display:flex; flex-wrap:wrap; gap:8px }}
.act {{ border:1px solid var(--line); background:var(--paper); border-radius:99px; padding:5px 13px; font-size:.9rem; text-decoration:none; color:var(--ink) }}
.act:hover {{ border-color:var(--red) }}
.act.primary {{ background:var(--red); border-color:var(--red); color:var(--paper); font-weight:600 }}
.prog {{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:10px 22px; margin:20px 0 0; max-width:640px }}
.prog dt {{ font-size:var(--fs--1); color:var(--muted) }}
.prog dd {{ margin:2px 0 0 }}
.pv {{ font-family:var(--serif); font-size:1.08rem; font-variant-numeric:tabular-nums }}
.bar {{ display:block; height:5px; border-radius:9px; background:var(--hover); overflow:hidden; margin-top:4px }}
.bar b {{ display:block; height:100%; width:0; background:var(--red); transition:width .3s }}
.prog .full .bar b {{ background:var(--green) }}
.resume {{ margin:14px 0 0; font-size:.95rem }}
/* upcoming */
.upcoming {{ padding-top:34px; padding-bottom:20px }}
.upcoming > .section-h {{ border-top:1px solid var(--line-strong); padding-top:30px }}
.upcoming .intro {{ color:var(--muted); max-width:var(--measure); margin:0 0 18px }}
.mods {{ columns:2 300px; column-gap:36px }}
.mod {{ break-inside:avoid; margin:0 0 20px }}
.mod h3 {{ font-size:.74rem; letter-spacing:.12em; text-transform:uppercase; color:var(--muted); margin:0 0 6px }}
.mod ul {{ list-style:none; padding:0; margin:0 }}
.mod li {{ display:grid; grid-template-columns:6.4em minmax(0,1fr); gap:10px; padding:5px 0; border-bottom:1px dashed var(--line); color:var(--muted) }}
.mod .date {{ font-size:var(--fs--1); font-variant-numeric:tabular-nums; padding-top:2px }}
.mod .ut {{ color:var(--ink); opacity:.8 }}
.tag {{ display:inline-block; font-size:.7rem; letter-spacing:.06em; text-transform:uppercase; border:1px dashed var(--line-strong); border-radius:99px; padding:1px 8px; color:var(--muted); margin-left:6px; vertical-align:2px }}
footer {{ border-top:1px solid var(--line); padding:24px 0 48px; color:var(--muted); font-size:var(--fs--1) }}
footer p {{ margin:0 0 6px }}
@media (max-width:560px) {{
  .hero {{ padding-top:32px }}
  .lec {{ grid-template-columns:1fr }}
  .lec-num {{ font-size:2.6rem; margin-bottom:6px }}
  .prog {{ grid-template-columns:1fr; gap:8px }}
  .prog > div {{ display:grid; grid-template-columns:9.5em 1fr; align-items:center; gap:8px }}
  .results .rk {{ display:none }}
}}
@media (prefers-reduced-motion:reduce) {{ .bar b {{ transition:none }} }}
</style>
</head>
<body>
<a class="skip" href="#lectures">Skip to lectures</a>
<header class="top"><div class="wrap">
  <span class="brand">CMU 11-768 <span>AI Agents</span></span>
  <button class="tbtn" id="theme" type="button" aria-pressed="false">Dark mode</button>
</div></header>

<main>
<section class="hero wrap" aria-labelledby="hero-title">
  <p class="label">Study notes · Fall 2026</p>
  <h1 id="hero-title">AI Agents, one lecture at a time</h1>
  <p class="sub">Each lecture has step-by-step notes with timestamped clips and quizzes, plus a term guide that explains every key idea in depth. Your progress is saved in this browser.</p>
  <p class="stats">{len(LECTURES)} lectures covered · {n_cards} note cards · {n_terms} terms explained</p>
  <p class="continue" id="continue"></p>
  <div class="search" role="search">
    <label for="q">Find a term</label>
    <input id="q" type="search" autocomplete="off" placeholder="e.g. KV cache, ReAct, MCP" aria-describedby="q-hint" aria-controls="results">
    <ul class="results" id="results" hidden></ul>
    <p class="hint" id="q-hint"><span id="q-count" aria-live="polite">Searches titles and keywords of all {n_terms} terms.</span> Press Enter to open the top match.</p>
  </div>
</section>

<section class="lectures wrap" id="lectures" aria-labelledby="lectures-title">
  <h2 class="section-h" id="lectures-title">Lectures</h2>
  {"".join(blocks)}
</section>

<section class="upcoming wrap" aria-labelledby="up-title">
  <h2 class="section-h" id="up-title">Where the course goes next <span class="tag">Not yet covered</span></h2>
  <p class="intro">Upcoming sessions from the <a href="https://www.cmu-agents.com/" target="_blank" rel="noopener">official course schedule</a>. Notes for these haven't been written yet.</p>
  <div class="mods">{upcoming}</div>
</section>
</main>

<footer><div class="wrap">
  <p>Personal study notes for <a href="https://www.cmu-agents.com/" target="_blank" rel="noopener">CMU 11-768 AI Agents</a>. Not affiliated with CMU or the course staff.</p>
  <p>Source on <a href="https://github.com/srinugsr2020/cmu-11-768-ai-agents" target="_blank" rel="noopener">GitHub</a>.</p>
</div></footer>

<script>
const LECTURES = {json.dumps(lec_js, ensure_ascii=False)};
// [lecture, url, title, keywords]: built from each terms.html at authoring time
const TERMS = {json.dumps(index, ensure_ascii=False)};
const $ = s => document.querySelector(s);
const read = k => {{ try {{ return JSON.parse(localStorage.getItem(k)) || {{}}; }} catch (e) {{ return {{}}; }} }};
const esc = s => s.replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}})[c]);

(function theme() {{
  const btn = $('#theme'), root = document.documentElement;
  const sync = () => {{ const dark = root.dataset.theme === 'dark'; btn.setAttribute('aria-pressed', String(dark)); btn.textContent = dark ? 'Light mode' : 'Dark mode'; }};
  sync();
  btn.addEventListener('click', () => {{
    root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark'; sync();
    try {{ const s = read('cmu11768-home'); s.theme = root.dataset.theme; localStorage.setItem('cmu11768-home', JSON.stringify(s)); }} catch (e) {{}}
  }});
}})();

(function progress() {{
  let resumeTarget = null;
  LECTURES.forEach(L => {{
    const notes = read(L.notesKey), terms = read(L.termsKey);
    const nCards = L.cards.length;
    const seen = new Set((Array.isArray(notes.seen) ? notes.seen : []).filter(i => Number.isInteger(i) && i >= 0 && i < nCards));
    const quiz = notes.quiz && typeof notes.quiz === 'object' ? Object.keys(notes.quiz).length : 0;
    const done = terms.done && typeof terms.done === 'object' ? L.termIds.filter(id => terms.done[id]).length : 0;
    const vals = [[seen.size, nCards], [Math.min(quiz, L.quizzes), L.quizzes], [done, L.termIds.length]];
    document.querySelectorAll(`.prog[data-lec="${{L.n}}"] > div`).forEach((row, k) => {{
      const [v, max] = vals[k];
      row.querySelector('.pv').textContent = `${{v}} / ${{max}}`;
      row.querySelector('.bar b').style.width = (max ? 100 * v / max : 0) + '%';
      row.classList.toggle('full', max > 0 && v >= max);
    }});
    const i = Number.isInteger(notes.i) && notes.i >= 0 && notes.i < nCards ? notes.i : 0;
    const notesStarted = seen.size > 1 || quiz > 0 || i > 0;
    const resume = $(`.resume[data-lec="${{L.n}}"]`);
    let target = null;
    if (notesStarted) {{
      target = {{ href: `${{L.folder}}/index.html#card-${{i + 1}}`, text: `card ${{i + 1}} · ${{esc(L.cards[i])}}`, rank: 2, complete: seen.size >= nCards }};
    }} else if (done > 0) {{
      const k = L.termIds.findIndex(id => !terms.done[id]);
      target = k < 0
        ? {{ href: `${{L.folder}}/terms.html`, text: 'term guide (all terms understood)', rank: 1, complete: true }}
        : {{ href: `${{L.folder}}/terms.html#${{L.termIds[k]}}`, text: `next term · ${{esc(L.termTitles[k])}}`, rank: 1, complete: false }};
    }}
    if (target) {{
      resume.innerHTML = `Continue: <a href="${{target.href}}">${{target.text}} →</a>`;
      resume.hidden = false;
      const score = (target.complete ? 0 : 10) + target.rank * 100 + L.n;
      if (!resumeTarget || score > resumeTarget.score) resumeTarget = {{ ...target, L, score }};
    }}
  }});
  const c = $('#continue');
  if (resumeTarget) c.innerHTML = `Continue where you left off: <a href="${{resumeTarget.href}}">Lecture ${{resumeTarget.L.n}}, ${{resumeTarget.text}} →</a>`;
  else c.innerHTML = `New here? <a href="${{LECTURES[0].folder}}/index.html">Start with Lecture 1 →</a>`;
}})();

(function search() {{
  const q = $('#q'), list = $('#results'), count = $('#q-count');
  const idx = TERMS.map(([n, url, title, kw]) => ({{ n, url, title, kw, t: title.toLowerCase(), k: kw.toLowerCase() }}));
  let hits = [], active = -1;
  const render = () => {{
    const s = q.value.trim().toLowerCase();
    active = -1;
    if (!s) {{ list.hidden = true; list.innerHTML = ''; count.textContent = 'Searches titles and keywords of all {n_terms} terms.'; return; }}
    const words = s.split(/\\s+/);
    hits = idx.map(e => {{
      if (!words.every(w => e.t.includes(w) || e.k.includes(w))) return null;
      const score = (e.t.startsWith(s) ? 0 : e.t.includes(s) ? 1 : words.every(w => e.t.includes(w)) ? 2 : 3);
      return {{ e, score }};
    }}).filter(Boolean).sort((a, b) => a.score - b.score || a.e.n - b.e.n).map(h => h.e);
    list.innerHTML = hits.length
      ? hits.slice(0, 8).map((e, i) => `<li><a href="${{e.url}}" data-i="${{i}}"><span class="rl">L${{e.n}}</span><span class="rt">${{esc(e.title)}}<span class="rk">${{esc(e.kw)}}</span></span></a></li>`).join('')
      : '<li class="none">No term matches. Try a shorter word.</li>';
    list.hidden = false;
    count.textContent = hits.length ? `${{hits.length}} matching term${{hits.length === 1 ? '' : 's'}}.` : 'No matching terms.';
  }};
  const setActive = i => {{
    const links = [...list.querySelectorAll('a')];
    if (!links.length) return;
    active = (i + links.length) % links.length;
    links.forEach((a, j) => a.classList.toggle('active', j === active));
    links[active].scrollIntoView({{ block: 'nearest' }});
  }};
  q.addEventListener('input', render);
  q.addEventListener('keydown', e => {{
    if (e.key === 'ArrowDown') {{ e.preventDefault(); setActive(active + 1); }}
    else if (e.key === 'ArrowUp') {{ e.preventDefault(); setActive(active - 1); }}
    else if (e.key === 'Enter') {{ const a = list.querySelectorAll('a')[Math.max(active, 0)]; if (a) {{ e.preventDefault(); location.href = a.href; }} }}
    else if (e.key === 'Escape') {{ q.value = ''; render(); }}
  }});
}})();
</script>
</body>
</html>
'''
OUT.write_text(page)
print(f'wrote {OUT.relative_to(ROOT.parent)}: {len(LECTURES)} lectures, {n_cards} cards, {len(index)} terms')
