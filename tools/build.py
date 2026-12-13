import re,os,shutil,sys
SRC='/mnt/project-files/scriptorium/index.html'
ART='/home/user/work/art/'
OUT=sys.argv[1]
s=open(SRC).read()
def rep(old,new,count=1):
    global s
    assert s.count(old)==count,(old[:60],s.count(old))
    s=s.replace(old,new)
splash=open(ART+'splash.svg').read()
still=open(ART+'still.svg').read()

HEAD='''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>The Lantern Scriptorium</title>
<meta name="claude:search" content="A cozy reading and study game set in a candlelit scriptorium. You read classic books at an oak desk, earn ink, take quizzes from a pet familiar, keep notes and quests, and run a candle focus timer. Hand-drawn style art with a night window, sleeping cat, lantern and bookshelves; installable on a phone home screen.">
<meta name="description" content="A cozy study game: read classic books by candlelight, earn ink, and take quizzes from your familiar.">
<meta name="theme-color" content="#2a1f18">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Scriptorium">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" type="image/png" sizes="32x32" href="icons/favicon-32.png">
<link rel="icon" type="image/svg+xml" href="icons/icon.svg">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
'''
rep('<title>The Lantern Scriptorium</title>\n','')
s=HEAD+s
rep('<style>\n/* Layout:','<style>\n[hidden]{display:none!important}\nbody{margin:0}\n/* Layout:')

CSS='''
/* ---------- welcome screen ---------- */
.splash{position:fixed;inset:0;z-index:90;background:linear-gradient(180deg,#6b4a2e,#3d2614);display:flex;flex-direction:column;justify-content:flex-end;align-items:center;transition:opacity .7s ease,visibility .7s;overflow:hidden}
.splash.gone{opacity:0;visibility:hidden}
.splash>svg{position:absolute;left:0;top:0;width:100%;height:calc(100% - 250px - env(safe-area-inset-bottom,0px))}
.splash>svg{}
@media (min-aspect-ratio:3/4){.splash>svg{width:auto;aspect-ratio:400/560;left:50%;transform:translateX(-50%);top:24px;height:calc(100% - 270px);border-radius:18px;box-shadow:0 12px 40px rgba(0,0,0,.5)}}
.splash .sflame{animation:flick 1.6s ease-in-out infinite;transform-box:fill-box;transform-origin:50% 100%}
.steam{animation:steam 3.2s ease-in-out infinite}
@keyframes steam{0%,100%{opacity:.15;transform:translateY(2px)}50%{opacity:.6;transform:translateY(-3px)}}
.splash .card{position:relative;text-align:center;color:#f3e8cf;padding:0 24px calc(40px + env(safe-area-inset-bottom,0px));width:100%;}
.splash h1{font-family:var(--font-display);font-weight:400;font-size:clamp(34px,9vw,52px);line-height:1.05;margin:0 0 6px;text-shadow:0 2px 12px rgba(0,0,0,.6)}
.splash p{font-family:var(--font-read);font-style:italic;font-size:18px;margin:0 0 18px;color:#e9d9b8}
.splash .go{font-family:var(--font-head);font-size:20px;padding:12px 34px;border-radius:999px;border:0;background:linear-gradient(180deg,#f0cc77,#b48a32);color:#2a1d08;box-shadow:0 6px 24px rgba(242,181,65,.35);min-height:48px}
.splash .hint{display:block;margin-top:14px;font-size:13.5px;color:#cbb791;font-family:var(--font-ui)}
/* ---------- desk still life ---------- */
.still{display:block;width:100%;max-width:300px;margin:4px auto 0;opacity:.95}
/* ---------- phone polish ---------- */
.inkline{gap:8px}
.mobtabs button svg{display:block;width:22px;height:22px;margin:0 auto 2px}
@media (max-width:980px){
  .mobtabs button{min-height:56px;font-size:15px}
  .bookbar{padding:10px 12px;gap:6px}
  .bookbar .ttl{flex:1 1 100%}
  .bookbar select{flex:1 1 auto;min-width:0;max-width:60%}
  .bookbar .btn.small{min-height:36px;min-width:36px}
  .desk{padding-block:12px}
}
@media (max-width:560px){
  .leaf p{text-align:left}
  .desk{padding-left:max(10px,env(safe-area-inset-left,0px));padding-right:max(10px,env(safe-area-inset-right,0px))}
}
@media (display-mode: standalone){
  .scene{padding-top:env(safe-area-inset-top,0px);height:calc(150px + env(safe-area-inset-top,0px))}
  .hud{padding-top:calc(12px + env(safe-area-inset-top,0px))}
  @media (max-width:980px){.scene{height:calc(118px + env(safe-area-inset-top,0px))}}
}
'''
rep('@media (prefers-reduced-motion:reduce)','\n'+CSS+'\n@media (prefers-reduced-motion:reduce)')

SPL=f'''<div class="splash" id="splash" role="dialog" aria-label="Welcome">
{splash}
  <div class="card">
    <h1>The Lantern Scriptorium</h1>
    <p>Pull up a chair. The candle is lit.</p>
    <button class="go" id="splashGo">Open the book</button>
    <span class="hint" id="installHint"></span>
  </div>
</div>
'''
rep('<div class="app" id="app">',SPL+'<div class="app" id="app">')

# still life under the candle card
rep('''<button class="btn gold small" id="candleBtn">Light</button>
          </div>
        </div>
      </div>''','''<button class="btn gold small" id="candleBtn">Light</button>
          </div>
        </div>
      </div>
      '''+still.replace('<svg ','<svg class="still" ',1))

# tab icons
ic={'desk':'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3c2 3 2 5 0 7-2-2-2-4 0-7z" fill="currentColor"/><rect x="9.5" y="10" width="5" height="8" rx="1" fill="currentColor"/><path d="M5 20h14" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    'read':'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 6q5-2 10 1q5-3 10-1v13q-5-2-10 1q-5-3-10-1z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M12 7v13" stroke="currentColor" stroke-width="1.8"/></svg>',
    'notes':'<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="3" width="14" height="18" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M8.5 8h7M8.5 12h7M8.5 16h4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>'}
for v,label in [('desk','Desk'),('read','Book'),('notes','Notebook')]:
    rep(f'data-view="{v}" aria-selected="{"true" if v=="read" else "false"}">{label}</button>',
        f'data-view="{v}" aria-selected="{"true" if v=="read" else "false"}">{ic[v]}{label}</button>')

# wall extras: ivy, fairy lights, sleeping cat on shelf, plant on sill
WALL=r'''
  // cozy extras: ivy along the top, string lights, a cat asleep on a shelf, plants on the sills
  let ivy=`<g fill="#5e8f4a" opacity=".95">`;for(let x=0;x<1200;x+=26){const y=4+Math.sin(x/40)*4;ivy+=`<ellipse cx="${x}" cy="${y+6}" rx="6" ry="9" transform="rotate(${(x%52)?35:-35} ${x} ${y+6})"/>`;if(x%78===0){for(let k=1;k<4;k++)ivy+=`<ellipse cx="${x+(k%2?4:-4)}" cy="${y+6+k*11}" rx="4" ry="6" transform="rotate(${k%2?30:-30} ${x} ${y+6+k*11})"/>`}}
  ivy+=`</g><path d="M0 8${Array.from({length:24},(_,i)=>` Q${i*50+25} ${16} ${i*50+50} 8`).join("")}" stroke="#4a7338" stroke-width="2" fill="none"/>`;s+=ivy;
  let lights=`<path d="M260 30Q440 70 600 40Q760 70 940 30" stroke="#3a2a18" stroke-width="1.2" fill="none"/>`;
  const lp=(t,a,b,c)=>{const u=1-t;return u*u*a+2*u*t*b+t*t*c};
  for(let i=1;i<12;i++){const t=i/12;const x=lp(t,260,440,600),y=lp(t,30,70,40);lights+=`<circle class="fl" cx="${x}" cy="${y+3}" r="3.2" fill="${["#f2b541","#f6c76a","#e98a6a","#9fd0a0"][i%4]}" style="animation-delay:${(i*0.37)%2}s"/>`;const x2=lp(t,600,760,940),y2=lp(t,40,70,30);lights+=`<circle class="fl" cx="${x2}" cy="${y2+3}" r="3.2" fill="${["#f6c76a","#f2b541","#9fd0a0","#e98a6a"][i%4]}" style="animation-delay:${(i*0.53)%2}s"/>`}
  s+=lights;
  s+=`<g transform="translate(1092,4)"><path d="M0 14q-2-16 20-17q20 0 22 17z" fill="#d48a4a"/><circle cx="34" cy="4" r="8" fill="#d48a4a"/><path d="M29-2l2-8 5 7zM36-2l4-7 2 8z" fill="#d48a4a"/><path d="M30 5q1.5 1 3 0M36 5q1.5 1 3 0" stroke="#5a3418" stroke-width="1.1" fill="none"/><path d="M2 13q-8 0-6-8" stroke="#d48a4a" stroke-width="4" fill="none" stroke-linecap="round"/></g>`;
  const pot=(x)=>`<g transform="translate(${x},124)"><path d="M0 0h18l-3 12H3z" fill="#b5653a"/><g fill="#5e8f4a"><ellipse cx="9" cy="-6" rx="3" ry="8"/><ellipse cx="3" cy="-3" rx="3" ry="6" transform="rotate(-35 3 -3)"/><ellipse cx="15" cy="-3" rx="3" ry="6" transform="rotate(35 15 -3)"/></g></g>`;
  s+=pot(160)+pot(1022);
  w.innerHTML=s;'''
rep('  w.innerHTML=s;\n}',WALL+'\n}')
rep('.flame{animation:flick','.fl{animation:twinkle 2.4s ease-in-out infinite}\n@keyframes twinkle{0%,100%{opacity:1}50%{opacity:.45}}\n.flame{animation:flick')

# splash + service worker + install hint
JS=r'''
/* ================= welcome screen & app install ================= */
(function(){
  const sp=document.getElementById("splash");if(!sp)return;
  let seen=false;try{seen=sessionStorage.getItem("lantern-splash")==="1"}catch{}
  if(seen){sp.remove();return}
  const hint=document.getElementById("installHint");
  const standalone=matchMedia("(display-mode: standalone)").matches||navigator.standalone;
  const ios=/iphone|ipad|ipod/i.test(navigator.userAgent);
  const inClaude=!!window.claude;
  if(!standalone&&!inClaude){hint.textContent=ios?"Tip: tap Share, then “Add to Home Screen” to keep it as an app.":"Tip: open your browser menu and choose “Install app” or “Add to Home screen”."}
  document.getElementById("splashGo").addEventListener("click",()=>{sp.classList.add("gone");try{sessionStorage.setItem("lantern-splash","1")}catch{}setTimeout(()=>sp.remove(),800)});
})();
if("serviceWorker" in navigator&&location.protocol==="https:"&&!window.claude){window.addEventListener("load",()=>{navigator.serviceWorker.register("sw.js").catch(()=>{})})}
'''
rep('</script>\n','</script>\n<script>'+JS+'</script>\n')
s=s.rstrip()+'\n</body>\n</html>\n'
# body tag after head: original content starts with <meta claude:viewport...> etc; close head before splash
rep(SPL,'</head>\n<body>\n'+SPL)
os.makedirs(OUT,exist_ok=True)
open(OUT+'/index.html','w').write(s)
