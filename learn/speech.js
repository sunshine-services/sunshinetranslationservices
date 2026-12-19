/* Shared speech for the Learning tools: one default voice per language, and the Edge pop-up when a browser has no voice for a language. */
(function(){
const PREF={en:[/Microsoft (Aria|Jenny|Guy) Online/i,/Google US English/i,/Natural/i,/Samantha/i],
            ru:[/Microsoft (Svetlana|Dmitry) Online/i,/Google русский/i,/Natural/i,/Milena/i],
            uk:[/Microsoft (Polina|Ostap) Online/i,/Google українськ/i,/Natural/i,/Lesya/i]};
const LOC={en:'en-US',ru:'ru-RU',uk:'uk-UA'};
const NAME={en:'English',ru:'Russian',uk:'Ukrainian'};
let voices=[];
const load=()=>{try{voices=speechSynthesis.getVoices();}catch(e){}};
load();try{speechSynthesis.addEventListener('voiceschanged',load);}catch(e){}
const pick=lang=>{const pre=lang==='en'?'en-us':lang;const list=voices.filter(v=>v.lang.toLowerCase().replace('_','-').startsWith(pre)&&!/Irina|Pavel/i.test(v.name));
  for(const re of PREF[lang]||[]){const v=list.find(x=>re.test(x.name));if(v)return v;}return list[0]||null;};
function pop(lang){
  const ua=navigator.userAgent,isWin=/Windows/.test(ua),isEdge=/Edg\//.test(ua),isChrome=/Chrome\//.test(ua)&&!isEdge;
  const msg=lang==='uk'
    ?(isChrome?'Chrome does not have a built-in Ukrainian voice. Ukrainian plays in Microsoft Edge, which comes with every Windows PC.':'This browser does not have a Ukrainian voice. Ukrainian plays in Microsoft Edge, which comes with every Windows PC.')
    :'This browser does not have a '+NAME[lang]+' voice.';
  let d=document.getElementById('nvpop');
  if(!d){d=document.createElement('div');d.id='nvpop';d.setAttribute('role','dialog');d.setAttribute('aria-modal','true');
    d.innerHTML='<div class="nvbox"><h3></h3><p></p><div class="nvbtns"></div></div>';document.body.append(d);
    d.addEventListener('click',e=>{if(e.target===d||e.target.dataset.close)d.hidden=true;});
    document.addEventListener('keydown',e=>{if(e.key==='Escape')d.hidden=true;});
    const st=document.createElement('style');st.textContent="#nvpop{position:fixed;inset:0;z-index:100;background:rgba(10,20,40,.45);display:grid;place-items:center;padding:16px}#nvpop[hidden]{display:none}#nvpop .nvbox{background:#fff;color:#14203a;max-width:440px;border-radius:12px;padding:22px 22px 18px;box-shadow:0 18px 50px rgba(0,0,0,.3);font:16px/1.5 Inter,system-ui,sans-serif}#nvpop h3{margin:0 0 8px;font:700 21px/1.2 'Cormorant Garamond',serif}#nvpop p{margin:0 0 16px}#nvpop .nvbtns{display:flex;gap:10px;flex-wrap:wrap}#nvpop .nvbtns>*{font:600 14px Inter,sans-serif;padding:9px 16px;border-radius:999px;border:1px solid #cfd8e6;background:#fff;color:#14203a;cursor:pointer;text-decoration:none}#nvpop .nvbtns a{background:#2f69c2;border-color:#2f69c2;color:#fff}";
    document.head.append(st);}
  d.querySelector('h3').textContent='No '+NAME[lang]+' voice in this browser';d.querySelector('p').textContent=msg;
  d.querySelector('.nvbtns').innerHTML=(lang==='uk'&&isWin&&!isEdge?'<a href="microsoft-edge:'+location.href.replace(/"/g,'')+'">Open this page in Edge</a>':'')+'<button type="button" data-close="1">Close</button>';
  d.hidden=false;d.querySelector('.nvbtns > *').focus();
}
let tok=0;
function speak(lang,text,opt={}){
  if(!voices.length)load();
  if(voices.length&&!pick(lang)){pop(lang);opt.onend&&opt.onend(false);return false;}
  try{speechSynthesis.cancel();}catch(e){}
  const me=++tok;
  setTimeout(()=>{if(me!==tok)return;try{const u=new SpeechSynthesisUtterance(text);const v=pick(lang);if(v){u.voice=v;u.lang=v.lang;}else u.lang=LOC[lang];
    u.rate=opt.rate||1;const end=()=>{if(me===tok&&opt.onend)opt.onend(true);};u.onend=end;u.onerror=end;speechSynthesis.speak(u);}catch(e){opt.onend&&opt.onend(false);}},60);
  return true;
}
function stop(){tok++;try{speechSynthesis.cancel();}catch(e){}}
window.STS_SPEECH={speak,stop,pick,pop,NAME};
})();
