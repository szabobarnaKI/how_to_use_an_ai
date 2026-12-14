# Builds the site from build/pages/*.html fragments into the parent folder.
# Run from anywhere:  python3 build/build.py
import html, os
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
    var y=window.scrollY+90,a=0;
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
  This website was created with the help of Claude AI (Opus 5.5, Anthropic).</p>
  <p>The Stata commands mentioned (ghpull, ghlog, ghrun, awtest, ntfy, alarm, help2pdf, stmutate) were developed with substantial assistance from AI under human supervision.</p>
</footer>'''

NAV = [('index.html', 'Home', 'home'), ('principles.html', 'Principles', 'principles'),
       ('coordinator.html', 'Main chat and threads', 'coord'),
       ('stata.html', 'Stata in practice', 'stata'), ('ai-setup.html', 'AI setup text', 'setup'),
       ('feedback.html', 'Feedback', 'feedback')]

def page(fn, title, desc, frag, active):
    r = '../' * fn.count('/')
    body = rd('pages/' + frag)
    body = body.replace('@@PROMPT@@', html.escape(rd('prompt_general.txt').rstrip(), quote=False))
    body = body.replace('@@COORDPROMPT@@', html.escape(rd('prompt_coordinator.txt').rstrip(), quote=False))
    body = body.replace('@@STATAPROMPT@@', html.escape(rd('prompt_stata.txt').rstrip(), quote=False))
    body = body.replace('@@FORMKEY@@', html.escape(FORM_KEY))
    foot = '' if fn == 'feedback.html' else FOOT.replace('@@ROOT@@', r).replace('@@PAGE@@', fn)
    if not foot:
        foot = FOOT.split(' <a href=')[0] + '<br>' + FOOT.split('<br>', 1)[1]
    li = []
    for h, t, key in NAV:
        opt = ' class="opt"' if key == 'setup' else ''
        act = ' class="active"' if key == active else ''
        li.append(f'    <li{opt}><a href="{r}{h}"{act}>{t}</a></li>')
    items = '\n'.join(li)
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
<div class="layout" id="top">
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
    ('index.html', 'Working with AI on research code', 'Notes from one researcher to another on using AI assistants for analysis plans, statistical code and its testing.', 'home.html', 'home'),
    ('principles.html', 'Principles – Working with AI on research code', 'Principles for working with AI assistants on analysis plans and research code: shared repository, automatic tests, notifications, validation, a knowledge base and handoffs.', 'principles.html', 'principles'),
    ('coordinator.html', 'A main chat with threads – Working with AI on research code', 'Organising AI work when a main chat is restarted automatically and delegates jobs to threads: context gauge, handoff files and standing rules to copy.', 'coordinator.html', 'coord'),
    ('ai-setup.html', 'AI setup text – Working with AI on research code', 'Standing instructions for any AI assistant, with a Stata add-on.', 'ai-setup.html', 'setup'),
       ('glossary.html', 'Glossary – Working with AI on research code', 'Short explanations of the terms used on this site: repository, commit, token, runner, knowledge base and more.', 'glossary.html', 'principles'),
    ('feedback.html', 'Feedback – Working with AI on research code', 'Send feedback, corrections or questions about this site.', 'feedback.html', 'feedback'),
    ('stata.html', 'Stata in practice – Working with AI on research code', 'Developing Stata commands with an AI: ghpull, ghlog, ghrun, awtest, ntfy, alarm, cscripts, mutation testing, knowledge base and publishing.', 'stata.html', 'stata'),
    (S + 'repository.html', 'Repository and token – Stata in practice', 'Setting up a private GitHub repository and a fine-grained access token.', 'stata/repository.html', 'stata'),
    (S + 'ghlog.html', 'ghlog – Stata in practice', 'ghlog: upload a log or any file from Stata to a GitHub repository.', 'stata/ghlog.html', 'stata'),
    (S + 'ghpull.html', 'ghpull – Stata in practice', 'ghpull: fetch updated files from a GitHub repository into Stata and reload them.', 'stata/ghpull.html', 'stata'),
    (S + 'ghrun.html', 'ghrun and awtest – Stata in practice', 'ghrun runs a job from GitHub in a fresh batch Stata; awtest gives test do-files one structure and a summary block.', 'stata/ghrun.html', 'stata'),
    (S + 'testing.html', 'The test file and how it is started – Stata in practice', 'An AI-maintained test do-file built with awtest, started by ghrun or a local runner do-file.', 'stata/testing.html', 'stata'),
    (S + 'notify.html', 'ntfy and alarm – Stata in practice', 'ntfy and alarm: notifications from Stata when a run finishes.', 'stata/notify.html', 'stata'),
    (S + 'workflow.html', 'A debugging round and long projects – Stata in practice', 'One debugging round with the AI, the rules that keep it safe, and handoff notes for long projects.', 'stata/workflow.html', 'stata'),
    (S + 'validation.html', 'Certification and validation – Stata in practice', 'Certification scripts, known answers, identities and external validation of Stata commands.', 'stata/validation.html', 'stata'),
    (S + 'mutation.html', 'Mutation testing – Stata in practice', 'Mutation testing of Stata commands with stmutate: plant one bug at a time and check that the tests catch it.', 'stata/mutation.html', 'stata'),
    (S + 'knowledge-base.html', 'The knowledge base – Stata in practice', 'A Stata/Mata knowledge base that the AI reads before writing code.', 'stata/knowledge-base.html', 'stata'),
    (S + 'publishing.html', 'Publishing a finished command – Stata in practice', 'Version lines, AI disclosure, PDF help files and net install packages.', 'stata/publishing.html', 'stata'),
]
for p in PAGES:
    page(*p)

gp, sp, cp = rd('prompt_general.txt').rstrip(), rd('prompt_stata.txt').rstrip(), rd('prompt_coordinator.txt').rstrip()
open(os.path.join(OUT, 'ai-setup-prompt.md'), 'w', encoding='utf-8').write(
    "# Standing instructions for an AI assistant\n\nPaste the general block into your AI's persistent instructions (custom instructions, memory or project instructions) and fill in the <angle-bracket> parts. If your AI tool has a main chat that delegates to threads (sub-conversations), add the coordinator block. If you develop Stata commands, add the Stata block too.\n\n## General\n\n```text\n" + gp + "\n```\n\n## Main chat and threads add-on\n\n```text\n" + cp + "\n```\n\n## Stata add-on\n\n```text\n" + sp + "\n```\n")
