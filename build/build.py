# Builds the site from build/pages/*.html fragments into the parent folder.
# Run from anywhere:  python3 build/build.py
import html, os, re
B = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(B)
rd = lambda p: open(os.path.join(B, p), encoding='utf-8').read()
style = rd('style.html')

# Web3Forms access key for the feedback form (public by design: it only lets the
# form send to the address it was created for; it does not reveal that address).
# Create one at https://web3forms.com/ and paste it here, then rebuild.
FORM_KEY = '1ac73871-edc1-4136-a744-85f9fbd99b8e'

JS = '''<script>
document.querySelectorAll('.codewrap').forEach(function(w){
  var b=document.createElement('button');b.className='btn';b.type='button';b.textContent='Copy';w.appendChild(b);
  b.addEventListener('click',function(){
    var t=w.querySelector('pre').innerText;
    if(navigator.clipboard){navigator.clipboard.writeText(t).then(function(){b.textContent='Copied';setTimeout(function(){b.textContent='Copy'},1500)},function(){})}
  });
});
(function(){
  var s=document.querySelector('.subnav'),c=s&&s.querySelector('.active');if(c)s.scrollLeft=c.offsetLeft-60;
})();
(function(){
  var hs=[].slice.call(document.querySelectorAll('main h2, main h3')),otp=document.getElementById('otp'),n=0;
  if(hs.length<2){otp.parentNode.classList.add('empty');return}
  hs.forEach(function(h){
    if(!h.id)h.id='s'+(++n);
    var li=document.createElement('li');
    li.innerHTML='<a href="#'+h.id+'"'+(h.tagName==='H3'?' class="sub"':'')+'>'+h.textContent+'</a>';
    otp.appendChild(li);
  });
  var links=[].slice.call(otp.querySelectorAll('a'));
  function spy(){
    var y=window.scrollY+130,a=0;
    hs.forEach(function(h,i){if(h.offsetTop<=y)a=i});
    links.forEach(function(l,i){l.classList.toggle('active',i===a)});
  }
  window.addEventListener('scroll',spy,{passive:true});spy();
})();
(function(){
  var f=document.getElementById('fbform');if(!f)return;
  var r=document.getElementById('fbresult'),b=f.querySelector('.send');
  try{var m=/[?&]from=([^&]*)/.exec(location.search);document.getElementById('fbpage').value=m?decodeURIComponent(m[1]):''}catch(e){}
  if(/^YOUR_/.test(f.access_key.value)){r.textContent='The feedback form is not set up yet.';r.className='fbresult err';b.disabled=true;return}
  f.addEventListener('submit',function(e){
    e.preventDefault();
    if(f.botcheck.checked)return;
    var d={};new FormData(f).forEach(function(v,k){d[k]=v});
    b.disabled=true;r.className='fbresult';r.textContent='Sending…';
    fetch(f.action,{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},body:JSON.stringify(d)})
      .then(function(x){return x.json().then(function(j){return {ok:x.ok,j:j}})})
      .then(function(o){
        if(o.ok){f.reset();r.className='fbresult ok';r.textContent='Thank you, your message has been sent.'}
        else{r.className='fbresult err';r.textContent='Sorry, the message could not be sent'+(o.j&&o.j.message?' ('+o.j.message+')':'')+'. Please try again later.'}
      })
      .catch(function(){r.className='fbresult err';r.textContent='Sorry, the message could not be sent. Please check your connection and try again.'})
      .then(function(){b.disabled=false});
  });
})();
</script>'''

FOOT = '''<footer>
  <p>Written by Barna Szabó-Söderberg. <a href="@@ROOT@@feedback.html?from=@@PAGE@@">Send feedback</a><br>
  This website was created with the help of Claude AI (Opus 5.5 and 5.6, Anthropic).</p>
  <p>@@DISC@@</p>
</footer>'''

# last line of the footer, by section
DISC = {
    'ai': 'The Stata commands mentioned (ghpull, ghlog, ghrun, awtest, ntfy, alarm, help2pdf, stmutate) were developed with substantial assistance from AI under human supervision.',
    'pk': 'The Stata packages were developed or improved with the help of AI under human supervision; the help file of each package gives the details.',
}
DISC['home'] = DISC['fb'] = DISC['pk']

# Top bar: (file, label, group). A page belongs to one group.
NAV = [('index.html', 'Home', 'home'), ('ai-workflow.html', 'AI workflow', 'ai'),
       ('packages.html', 'Stata packages', 'pk'), ('feedback.html', 'Feedback', 'fb')]

# Second bar: the pages of a group: (file, label, key)
SUB = {
    'ai': [('ai-workflow.html', 'Overview', 'aihome'), ('principles.html', 'Principles', 'principles'),
           ('coordinator.html', 'Main chat and threads', 'coord'), ('stata.html', 'Stata in practice', 'stata'),
           ('ai-setup.html', 'AI setup text', 'setup'), ('glossary.html', 'Glossary', 'gloss')],
}

# Package pages: name, group on packages.html, one-line description, Stata version, help PDF in the repository
PK = [
    ('ghoshlin', 'Survival and recurrent events', 'Ghosh-Lin and Fine-Gray models: recurrent or first events when death is a competing event', '16.1', True),
    ('stcoxem', 'Survival and recurrent events', 'Cox model with shared gamma frailty, fast enough for large registry data', '16', True),
    ('stpaf', 'Survival and recurrent events', 'Population attributable fractions after stcox, with time-varying risk factors', '15', True),
    ('ipwadh', 'Clinical trials', 'On-treatment analysis with inverse probability weights for non-adherence', '15 (16 for multiply imputed data and frame())', True),
    ('stcoxni', 'Clinical trials', 'Noninferiority test after stcox with relative and absolute margins', '16', True),
    ('power_lwyy', 'Clinical trials', 'Power and sample size for trials with recurrent events (LWYY model)', '15', False),
    ('assumptiontest', 'Checking and showing data', 'Tests the assumptions of the last regression model in one command', '17', True),
    ('stdotplot', 'Checking and showing data', 'Follow-up, events and treatment of every subject in one graph', '15', True),
    ('consort', 'Reporting and sharing', 'CONSORT diagrams and other flowcharts as Stata graphs', '16', True),
    ('docx', 'Reporting and sharing', 'Formatted Word reports with fewer putdocx commands, TOC and other extended features', '16', True),
    ('dopack', 'Reporting and sharing', 'Collects every file that is needed to run a do-file somewhere else', '16', True),
]
SUB['pk'] = [('packages.html', 'Overview', 'pkhome')] + [(f'packages/{p[0]}.html', p[0], p[0]) for p in PK]
GROUP = {k: g for g, l in SUB.items() for _, _, k in l}
GROUP.update(home='home', feedback='fb')
RAW = 'https://raw.githubusercontent.com/szabobarnaKI/'
GH = 'https://github.com/szabobarnaKI/'

def pkbox(name):
    p = [x for x in PK if x[0] == name][0]
    pdf = f' · <a href="{GH}{name}/blob/main/{name}.pdf">Help file (PDF)</a>' if p[4] else ''
    return f'''<div class="callout"><span class="label">Installing</span>
[[code]]
net install {name}, from("{RAW}{name}/main/") replace
help {name}
[[/code]]
<p>Requires Stata {p[3]} or later. <a href="{GH}{name}">Repository on GitHub</a>{pdf}</p>
</div>'''

def pklist():
    out, g = [], None
    for n, grp, d, *_ in PK:
        if grp != g:
            out.append(('</ul>\n' if g else '') + f'<h2>{grp}</h2>\n<ul class="links">')
            g = grp
        out.append(f'  <li><a href="packages/{n}.html"><strong>{n}</strong></a> – {d}.</li>')
    return '\n'.join(out) + '\n</ul>'

# Markup in the package pages (build/pages/packages/*.html):
#   [[code]]...[[/code]]        Stata code; also run by the examples job
#   [[code norun]]...[[/code]]  shown, not run
#   [[run]]...[[/run]]          run by the job, not shown (saving figures, sample files)
#   [[out]]...[[/out]]          Stata output typed into the page
#   [[res]] or [[res 2]]        output of the last (2) commands of the code block above, from build/results/
#   [[fig name|caption|alt]]    packages/img/name.png
#   @@ORIGIN@@                  build/origin/<package>_description.txt and _first_message.txt, verbatim
#                               (a line with ---- separates two messages)
# Results, figures and texts that don't exist yet are shown as a dashed box and listed when the site is built.
MISSING = []
def pending(what, key):
    MISSING.append(key)
    return f'<p class="pending">{what}</p>'

BLOCK = re.compile(r'\[\[(code|run|out)( norun)?\]\]\n(.*?)\[\[/\1\]\]\n?|\[\[res(?: (\d+))?\]\]|\[\[fig ([^|\]]+)\|([^|\]]*)\|([^\]]*)\]\]|<h[23] id="([^"]+)"', re.S)

def blocks(t, pkg=''):
    st = {'sec': '', 'n': 0}
    def f(m):
        if m.group(8):
            st.update(sec=m.group(8), n=0)
            return m.group(0)
        kind = m.group(1)
        if kind == 'run':
            return ''
        if kind:
            x = html.escape(m.group(3).strip('\n'), quote=False)
            if kind == 'out':
                return f'<pre class="out" tabindex="0">{x}</pre>\n'
            if not m.group(2):
                st['n'] += 1
            return f'<div class="codewrap"><pre><code>{x}</code></pre></div>\n'
        if m.group(5):
            n, cap, alt = m.group(5), m.group(6), m.group(7)
            if not os.path.exists(os.path.join(OUT, 'packages', 'img', n + '.png')):
                return pending('Figure: ' + cap + ' (comes from the Stata run)', n + '.png')
            return (f'<figure><img src="img/{n}.png" alt="{html.escape(alt)}" loading="lazy">\n'
                    f'<figcaption>{cap}</figcaption></figure>')
        key = f'{pkg}_{st["sec"]}_{st["n"]}.txt'
        fn = os.path.join(B, 'results', key)
        if not os.path.exists(fn):
            return pending('Stata output (comes from the Stata run)', key)
        return f'<pre class="out" tabindex="0">{html.escape(open(fn, encoding="utf-8").read().rstrip(), quote=False)}</pre>'
    return BLOCK.sub(f, t)

def origin(pkg):
    out = ['<h2 id="origin">Developing such a package with my AI workflow is this simple</h2>',
           '<p>This is how I started the package. These are my own words, unedited. The rest was conversation and testing, as described in <a href="../ai-workflow.html">AI workflow</a>.</p>']
    for part, label in (('description', 'The project description'), ('first_message', 'My first message')):
        fn = os.path.join(B, 'origin', f'{pkg}_{part}.txt')
        if os.path.exists(fn):
            x = html.escape(open(fn, encoding='utf-8').read().strip(), quote=False).split('\n----\n')
            out.append(f'<h3>{label}{"s" if len(x) > 1 else ""}</h3>\n'
                       + '\n'.join(f'<blockquote class="origin">{m}</blockquote>' for m in x))
        else:
            out.append(pending(f'{label} (original text to be added)', f'origin/{pkg}_{part}.txt'))
    return '\n'.join(out)

def page(fn, title, desc, frag, active):
    r = '../' * fn.count('/')
    body = rd('pages/' + frag)
    body = body.replace('@@PROMPT@@', html.escape(rd('prompt_general.txt').rstrip(), quote=False))
    body = body.replace('@@COORDPROMPT@@', html.escape(rd('prompt_coordinator.txt').rstrip(), quote=False))
    body = body.replace('@@STATAPROMPT@@', html.escape(rd('prompt_stata.txt').rstrip(), quote=False))
    body = body.replace('@@FORMKEY@@', html.escape(FORM_KEY))
    body = body.replace('@@PKBOX@@', pkbox(active) if '@@PKBOX@@' in body else '').replace('@@PKLIST@@', pklist())
    if '@@ORIGIN@@' in body:
        body = body.replace('@@ORIGIN@@', origin(active))
    body = blocks(body, active)
    group = GROUP[active]
    foot = '' if fn == 'feedback.html' else FOOT.replace('@@ROOT@@', r).replace('@@PAGE@@', fn).replace('@@DISC@@', DISC[group])
    if not foot:
        foot = FOOT.split(' <a href=')[0] + '<br>' + FOOT.split('<br>', 1)[1].replace('@@DISC@@', DISC[group])
    def bar(rows, cur):
        return '\n'.join('    <li><a href="%s%s"%s>%s</a></li>' % (
            r, h, ' class="active" aria-current="true"' if k == cur else '', t) for h, t, k in rows)
    items = bar(NAV, group)
    sub = ''
    if group in SUB:
        sub = f'''<nav class="subnav" aria-label="This section">
  <ul>
{bar(SUB[group], active)}
  </ul>
</nav>'''
    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{style}
</head>
<body>
<nav class="topnav" aria-label="Site">
  <a class="brand" href="{r}index.html">Barna Szabó-Söderberg</a>
  <ul>
{items}
  </ul>
</nav>
{sub}
<div class="layout{' has-sub' if sub else ''}" id="top">
<main>
{body}
{foot}
</main>
<aside class="toc-right" aria-label="On this page"><p>On this page</p><ul id="otp"></ul></aside>
</div>
{JS}
</body>
</html>
'''
    path = os.path.join(OUT, fn)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(doc)

S = 'stata/'
PAGES = [
    ('index.html', 'Barna Szabó-Söderberg – AI in research coding, and Stata packages', 'How an AI assistant can be part of a coding process under IT restrictions, and Stata packages for medical research developed or improved with AI.', 'home.html', 'home'),
    ('ai-workflow.html', 'AI workflow – Working with AI on research code', 'Notes from one researcher to another on using AI assistants for analysis plans, statistical code and its testing.', 'ai-workflow.html', 'aihome'),
    ('packages.html', 'Stata packages', 'Stata packages for survival analysis, clinical trials, model checking and reporting.', 'packages.html', 'pkhome'),
    ('principles.html', 'Principles – Working with AI on research code', 'Principles for working with AI assistants on analysis plans and research code: shared repository, automatic tests, notifications, validation, a knowledge base and handoffs.', 'principles.html', 'principles'),
    ('coordinator.html', 'A main chat with threads – Working with AI on research code', 'Organising AI work when a main chat is restarted automatically and delegates jobs to threads: context gauge, handoff files and standing rules to copy.', 'coordinator.html', 'coord'),
    ('ai-setup.html', 'AI setup text – Working with AI on research code', 'Standing instructions for any AI assistant, with a Stata add-on.', 'ai-setup.html', 'setup'),
       ('glossary.html', 'Glossary – Working with AI on research code', 'Short explanations of the terms used on this site: repository, commit, token, runner, knowledge base and more.', 'glossary.html', 'gloss'),
    ('feedback.html', 'Feedback – Working with AI on research code', 'Send feedback, corrections or questions about this site.', 'feedback.html', 'feedback'),
    ('stata.html', 'Stata in practice – Working with AI on research code', 'Developing Stata commands with an AI: ghpull, ghlog, ghrun, awtest, ntfy, alarm, cscripts, mutation testing, knowledge base and publishing.', 'stata.html', 'stata'),
    (S + 'repository.html', 'Repository and token – Stata in practice', 'Setting up a private GitHub repository and a fine-grained access token.', 'stata/repository.html', 'stata'),
    (S + 'ghlog.html', 'ghlog – Stata in practice', 'ghlog: upload a log or any file from Stata to a GitHub repository.', 'stata/ghlog.html', 'stata'),
    (S + 'ghpull.html', 'ghpull – Stata in practice', 'ghpull: fetch updated files from a GitHub repository into Stata and reload them.', 'stata/ghpull.html', 'stata'),
    (S + 'ghrun.html', 'ghrun and awtest – Stata in practice', 'ghrun runs a job from GitHub in a fresh batch Stata; awtest gives test do-files one structure and a summary block.', 'stata/ghrun.html', 'stata'),
    (S + 'testing.html', 'The test file and how it is started – Stata in practice', 'An AI-maintained test do-file built with awtest, started by ghrun.', 'stata/testing.html', 'stata'),
    (S + 'notify.html', 'ntfy and alarm – Stata in practice', 'ntfy and alarm: notifications from Stata when a run finishes.', 'stata/notify.html', 'stata'),
    (S + 'workflow.html', 'A debugging round and long projects – Stata in practice', 'One debugging round with the AI, the rules that keep it safe, and handoff notes for long projects.', 'stata/workflow.html', 'stata'),
    (S + 'validation.html', 'Certification and validation – Stata in practice', 'Certification scripts, known answers, identities and external validation of Stata commands.', 'stata/validation.html', 'stata'),
    (S + 'mutation.html', 'Mutation testing – Stata in practice', 'Mutation testing of Stata commands with stmutate: plant one bug at a time and check that the tests catch it.', 'stata/mutation.html', 'stata'),
    (S + 'knowledge-base.html', 'The knowledge base – Stata in practice', 'A Stata/Mata knowledge base that the AI reads before writing code.', 'stata/knowledge-base.html', 'stata'),
    (S + 'publishing.html', 'Publishing a finished command – Stata in practice', 'Version lines, AI disclosure, PDF help files and net install packages.', 'stata/publishing.html', 'stata'),
] + [(f'packages/{p[0]}.html', f'{p[0]} – Stata packages', html.escape(p[2]) + '.', f'packages/{p[0]}.html', p[0]) for p in PK]
for p in PAGES:
    page(*p)

gp, sp, cp = rd('prompt_general.txt').rstrip(), rd('prompt_stata.txt').rstrip(), rd('prompt_coordinator.txt').rstrip()
open(os.path.join(OUT, 'ai-setup-prompt.md'), 'w', encoding='utf-8').write(
    "# Standing instructions for an AI assistant\n\nPaste the general block into your AI's persistent instructions (custom instructions, memory or project instructions) and fill in the <angle-bracket> parts. If your AI tool has a main chat that delegates to threads (sub-conversations), add the coordinator block. If you develop Stata commands, add the Stata block too.\n\n## General\n\n```text\n" + gp + "\n```\n\n## Main chat and threads add-on\n\n```text\n" + cp + "\n```\n\n## Stata add-on\n\n```text\n" + sp + "\n```\n")
if MISSING:
    print(len(MISSING), 'texts, results or figures still missing:', ' '.join(MISSING))
