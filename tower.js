/* The Study Tower: the game's home screen, with one floor per subject.
   The Lantern Scriptorium (index.html) is the ground floor. Every other floor is data:
   floors/floors.json lists the tower from top to bottom, and each open floor has its own
   floors/<id>.json with its look, ranks and study stations. To add a floor, add a line to
   floors.json (with "planned": true it shows boarded up), then write floors/<id>.json.
   A floor gets a generic scene from its colours unless SCENES below has one for it.
   Shared across floors: scholar, familiar, ink, saves, daily goal and the Polymath rank. */
(function(){
"use strict";
const L=window.Lantern;if(!L)return;
const $=s=>document.querySelector(s);
const esc=L.esc;
let FLOORS=[],DATA={},cur=null,station=null;

/* ---------- state (kept inside the scriptorium save) ---------- */
function T(){const S=L.S;S.tower=S.tower||{};const t=S.tower;t.xp=t.xp||{};t.done=t.done||{};t.box=t.box||{};t.sec=t.sec||{};return t}
const xpOf=id=>T().xp[id]||0;
function doneSet(id){return T().done[id]||(T().done[id]={})}
function award(id,xp,ink,why){
  const t=T(),before=rankIdx(id);t.xp[id]=(t.xp[id]||0)+xp;
  if(ink)L.gainInk(ink,why);else L.save();
  const after=rankIdx(id);
  if(after>before){const r=DATA[id].ranks[after];L.toast(`New ${(DATA[id].rankLabel||DATA[id].subject).toLowerCase()} rank: ${r.name}!`,true)}
  renderLadder();renderChip();
}

/* ---------- ranks ---------- */
function rankIdx(id){
  if(id==="scriptorium")return L.rankOf(L.S.ink);
  const rs=DATA[id]?.ranks;if(!rs)return 0;let i=0;rs.forEach((r,k)=>{if(xpOf(id)>=r.at)i=k});return i}
function rankFrac(id){const n=id==="scriptorium"?L.RANKS.length:DATA[id].ranks.length;return rankIdx(id)/(n-1)}
const POLY=[
  ["Wanderer","Where every scholar begins"],
  ["Apprentice of the Tower","Reach the second rank on two floors"],
  ["Journeyman of the Tower","Reach the second rank on every open floor"],
  ["Polymath","Get halfway up the ranks on every open floor"],
  ["Sage of the Tower","Reach the top rank on every open floor"]];
function polyIdx(){
  const open=FLOORS.filter(f=>!f.planned&&(f.kind==="scriptorium"||DATA[f.id])).map(f=>f.id);
  const second=open.filter(id=>rankIdx(id)>=1).length,half=open.every(id=>rankFrac(id)>=.5),top=open.every(id=>rankFrac(id)>=1);
  return top?4:half?3:second===open.length?2:second>=2?1:0}

/* ---------- study time: a minute of real study on a floor is 1 xp and 1 ink, and counts toward today's goal ---------- */
let lastAct=0,secBank=0;
["pointerdown","keydown","scroll"].forEach(e=>addEventListener(e,()=>{lastAct=Date.now()},{passive:true,capture:true}));
setInterval(()=>{
  if(!cur||cur==="tower"||!DATA[cur]||document.hidden||Date.now()-lastAct>120000)return;
  secBank+=15;const t=T();t.sec[cur]=(t.sec[cur]||0)+15;
  if(secBank>=60){secBank-=60;const d=L.day();d.min=(d.min||0)+1;award(cur,1,1);L.renderGoal()}
},15000);

/* ---------- pixel helpers ---------- */
const R=(x,y,w,h,f,x2="")=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${f}" ${x2}/>`;
let seed=7;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
const dots=(n,x0,y0,w,h,c)=>{let o="";for(let i=0;i<n;i++)o+=R(x0+Math.floor(rnd()*w),y0+Math.floor(rnd()*h),1,1,c);return o};
const arch=(x,y,w,h,f)=>{let o="";const r=w/2;for(let k=0;k<r;k++){const d=Math.round(Math.sqrt(r*r-(r-k)**2));o+=R(x+r-d,y+k,d*2,1,f)}return o+R(x,y+r,w,h-r,f)};
const bricks=(c,step=10)=>{let o="";for(let y=0;y<90;y+=step)for(let x=(y/step)%2?0:step;x<160;x+=step*2)o+=R(x,y,step*2-1,step-1,c);return o};
const SCENES={
  observatory(){let o="";[[0,10,"#123a40"],[10,12,"#1f5c5a"],[22,12,"#5b8fb9"],[34,12,"#c3a6e0"],[46,14,"#3f9e7a"],[60,10,"#8fd3a0"],[70,20,"#164448"]].forEach(([y,h,c])=>o+=R(0,y,160,h,c));
    for(let x=0;x<160;x+=4)o+=R(x,22,2,1,"#123a40")+R(x+2,34,2,1,"#5b8fb9")+R(x,46,2,1,"#c3a6e0");
    [12,130].forEach(x=>{o+=arch(x,22,18,38,"#d9f0c8")+arch(x+2,24,14,36,"#0d1f2a")+R(x+8,26,1,34,"#d9f0c8")+R(x+2,44,14,1,"#d9f0c8")+dots(6,x+2,28,14,30,"#fff")});
    o+=R(64,0,32,70,"#e8a83a")+R(66,0,28,70,"#0d1f2a")+dots(16,66,2,28,60,"#e6eaff");
    o+=`<circle cx="80" cy="16" r="7" fill="#f3c9a0"/>${R(73,13,14,1,"#c98a5a")+R(73,18,14,1,"#c98a5a")}<circle cx="83" cy="15" r="7" fill="#0d1f2a"/><circle cx="74" cy="40" r="2" fill="#d9f0c8"/><circle cx="74" cy="40" r="4" fill="none" stroke="#f9c74f"/>`;
    [[40,30],[52,18],[110,26],[122,14]].forEach(([x,h])=>{o+=R(x,0,1,h,"#3f9e7a");for(let y=2;y<h;y+=5)o+=R(x+1,y,2,1,"#8fd3a0");o+=R(x,h,2,2,"#f28c74")});
    o+=`<g transform="rotate(-40 98 60)">${R(76,56,44,9,"#8fd3a0")+R(76,58,44,2,"#d9f0c8")+R(116,54,8,13,"#e8a83a")}</g><polygon points="88,70 96,58 104,70" fill="none" stroke="#e8a83a" stroke-width="2"/>`;return o},
  laboratory(){let o=R(0,0,160,90,"#2a231c")+bricks("#332a21");
    o+=R(8,22,50,3,"#6b4a2a")+R(8,44,50,3,"#6b4a2a");
    ["#5ee6d0","#9b5de5","#7cf0c8","#e8b04a","#5ee6d0"].forEach((c,i)=>{o+=R(11+i*9,13,6,9,"#dff")+R(12+i*9,16,4,6,c)+R(12+i*9,11,4,2,"#6b4428")});
    [["#9b5de5",14,36],["#e58fa0",30,40],["#5ee6d0",44,38]].forEach(([c,x,y])=>{o+=`<polygon points="${x},${y+8} ${x+3},${y} ${x+6},${y+8}" fill="${c}"/>`});
    o+=R(0,72,160,18,"#1a1510");for(let x=0;x<160;x+=7)o+=R(x,71,4,1,"#5d7a3a")+R(x+1,70,2,1,"#7a8f4a");
    [[100,"#9b5de5"],[110,"#b98cf0"],[118,"#7a3fc4"],[136,"#5ee6d0"],[144,"#3fbfa8"]].forEach(([x,c],i)=>{const h=14+(i%3)*8;o+=`<polygon points="${x},72 ${x+5},${72-h} ${x+10},72" fill="${c}"/>`});
    o+=R(60,58,40,4,"#5a4a3a")+R(64,62,3,10,"#3a2e24")+R(93,62,3,10,"#3a2e24")+`<g opacity=".18"><circle cx="80" cy="30" r="16" fill="#f0a840" class="tw-flick"/></g>`+R(76,24,8,10,"#5a3a1c")+R(77,26,6,6,"#ffd27a")+R(79,18,2,6,"#6b4a2a");
    return o+`<polygon points="72,58 75,50 78,58" fill="#e8b04a"/>`+R(84,54,6,4,"#c8c8d0")},
  anatomy(){let o=R(0,0,160,90,"#2e1e22")+bricks("#36242a",12);
    for(let i=0;i<4;i++)o+=R(0,58+i*4,160,4,i%2?"#4a2f33":"#55363a");
    o+=arch(66,4,28,44,"#c9b48a")+arch(68,6,24,41,"#f3e6c8");
    o+=`<g fill="none" stroke="#b23a48" stroke-width="1.5"><path d="M80 14 v28 M80 20 h-6 v10 M80 20 h6 v10 M80 30 l-4 8 M80 30 l4 8"/></g><circle cx="80" cy="12" r="3" fill="#e8a0a8"/><circle cx="80" cy="24" r="2.5" fill="#b23a48"/>`;
    o+=R(10,20,40,3,"#6b4a2a")+R(110,20,40,3,"#6b4a2a");
    ["#e8a0a8","#b23a48","#f3e6c8","#7aa6c9"].forEach((c,i)=>{o+=R(13+i*9,10,6,10,"#e8eef0")+R(14+i*9,13,4,7,c)});
    o+=`<g transform="translate(120 4)">${R(2,6,6,10,"#e8eef0")}<circle cx="5" cy="4" r="3" fill="#f3e6c8"/>${R(16,6,10,10,"#e8eef0")+R(18,9,6,6,"#e8a0a8")}</g>`;
    o+=R(0,74,160,16,"#1f1416")+R(52,62,56,4,"#8a6a4a")+R(56,66,3,8,"#5a4030")+R(101,66,3,8,"#5a4030")+R(70,58,20,4,"#f3e6c8");
    return o+`<g opacity=".18"><circle cx="40" cy="40" r="16" fill="#f2b544" class="tw-flick"/></g>`+R(38,42,4,10,"#efe2c0")+R(39,38,2,4,"#f2b544")}
};
function genericScene(th){let o=R(0,0,160,90,th.bg)+bricks(th.panel)+R(0,72,160,18,"#00000055");return o+arch(66,10,28,44,th.ac2)+arch(68,12,24,41,th.bg)+dots(10,69,14,22,30,th.ac)}
function sceneHTML(id){seed=id.length*97+3;const th=DATA[id].theme;
  const p=L.S.profile,f=L.S.familiar;
  return `<div class="tw-scene"><svg viewBox="0 0 160 90" preserveAspectRatio="xMidYMid slice" aria-hidden="true">${(SCENES[id]||(()=>genericScene(th)))()}</svg><span class="tw-sch">${L.scholarSVG(p)}</span><span class="tw-fam">${L.famSVG(f.kind)}</span></div>`}

/* ---------- styles ---------- */
document.head.insertAdjacentHTML("beforeend",`<style>
#tower{position:fixed;inset:0;z-index:30;overflow-y:auto;overscroll-behavior:contain;background:var(--t-bg);color:var(--t-ink);font:17px/1.5 "EB Garamond",Georgia,serif;transition:background .4s;
  --t-bg:#16100d;--t-panel:#241914;--t-ink:#f1e4cc;--t-dim:#b8a68a;--t-ac:#e0b14a;--t-ac2:#7a1f2b;--t-glow:#f2b544;--t-line:#d9a441;--t-card-ink:var(--t-ink);--t-head:"Cinzel",serif}
#tower[hidden]{display:none}
#tower *{box-sizing:border-box;min-width:0}
#tower .tw-in{max-width:620px;margin:0 auto;padding:calc(14px + env(safe-area-inset-top,0px)) 14px calc(40px + env(safe-area-inset-bottom,0px))}
#tower h1,#tower h2,#tower h3{font-family:var(--t-head);margin:0;line-height:1.15}
#tower h1{font-family:"Cinzel Decorative","Cinzel",serif;color:#d9a441;font-size:clamp(26px,7vw,38px)}
#tower h2{color:var(--t-ac);font-size:clamp(21px,5.4vw,28px)}
#tower h3{color:var(--t-ac);font-size:17px;margin-bottom:6px}
#tower p{margin:.4em 0}
#tower button{font:inherit;color:inherit;cursor:pointer}
#tower button:focus-visible{outline:2px solid var(--t-ac);outline-offset:2px}
#tower svg{display:block;width:100%;height:auto;shape-rendering:crispEdges}
#tower .sm{font-size:15px;color:var(--t-dim)}
#tower .card{background:var(--t-panel);color:var(--t-card-ink);border:1px solid color-mix(in srgb,var(--t-line) 55%,transparent);border-radius:6px;padding:14px;margin-top:14px}
#tower .card .sm{color:var(--t-card-dim,var(--t-dim))}
#tower .bar{height:8px;background:#0005;border-radius:4px;overflow:hidden;margin-top:4px}#tower .bar i{display:block;height:100%;background:var(--t-ac)}
.tw-me{display:flex;gap:12px;align-items:center}.tw-me .pic{width:48px;flex:none}
.tw-land{position:relative;margin:calc(-14px - env(safe-area-inset-top,0px)) -14px 0;overflow:hidden;max-width:560px}
.tw-land svg{position:absolute;inset:0;width:100%;height:100%}
.tw-land h1{position:absolute;top:calc(14px + env(safe-area-inset-top,0px));left:0;right:0;text-align:center;color:#fdf3dc!important;text-shadow:0 2px 8px #000b}
.tw-win{position:absolute;left:0;right:0;min-height:44px;background:none;border:0;padding:0;display:flex;align-items:center;justify-content:flex-end;padding-right:4%}
.tw-win span{font:600 15px Cinzel,serif;color:#fdf3dc;background:#16100dd0;border:1px solid #d9a441;border-radius:16px;padding:6px 12px;position:relative;min-width:128px;text-align:center}
.tw-win span:before{content:"";position:absolute;right:100%;top:50%;width:18px;border-top:1px dashed #d9a441}
.tw-win.off span{opacity:.6;border-color:#887}
.tw-win.on span{background:#d9a441;color:#16100d}
.tw-climb{margin-top:12px;min-height:48px;padding:10px 18px;border:0;border-radius:6px;background:#f9c74f;color:#16100d!important;font:600 16px Cinzel,serif}
.tw-dome{width:56%;margin:14px auto -1px}
.tw-floor{display:flex;align-items:center;gap:12px;width:100%;min-height:92px;padding:12px 14px;border:0;border-left:6px solid #3b302b;border-right:6px solid #3b302b;border-top:4px solid #3b302b;text-align:start;background:linear-gradient(90deg,color-mix(in srgb,var(--g,#000) 16%,transparent),transparent 60%),repeating-linear-gradient(0deg,transparent 0 15px,#0003 15px 16px),#2b2420}
.tw-floor .win{width:60px;height:70px;flex:none;border-radius:30px 30px 2px 2px;border:3px solid #574437}
.tw-floor b{display:block;font-family:Cinzel,serif;font-size:17px;color:#d9a441;line-height:1.1}
.tw-floor span{font-size:15px;color:#cbb898}
.tw-floor .rk{margin-left:auto;font-size:13px;color:#cbb898;text-align:end;flex:none;max-width:34%}
.tw-floor:not([disabled]):hover .win{box-shadow:0 0 18px var(--g)}
.tw-floor[disabled]{cursor:default;filter:saturate(.25) brightness(.7)}
.tw-ground{height:10px;background:#3a2a1c;border-radius:2px;margin:0 -10px}
.tw-cellar{border-color:#22302d;background:linear-gradient(90deg,color-mix(in srgb,var(--g) 16%,transparent),transparent 60%),repeating-linear-gradient(0deg,transparent 0 15px,#0004 15px 16px),#1d2422}
.tw-top{display:flex;align-items:center;gap:10px;margin-bottom:10px}
.tw-btn{background:none;border:1px solid var(--t-line);color:var(--t-line);border-radius:4px;padding:8px 12px;min-height:44px;font-family:Cinzel,serif;font-size:14px;flex:none}
.tw-chip{margin-left:auto;font-size:13px;color:var(--t-dim);text-align:end}
.tw-scene{position:relative;border:3px solid var(--t-line);border-radius:4px;overflow:hidden;aspect-ratio:16/8;box-shadow:0 0 40px color-mix(in srgb,var(--t-glow) 30%,transparent)}
.tw-scene>svg{position:absolute;inset:0;height:100%}
.tw-sch{position:absolute;left:22%;bottom:6%;width:13%}.tw-fam{position:absolute;left:37%;bottom:6%;width:10%}
.tw-sch svg,.tw-fam svg{shape-rendering:crispEdges}
.tw-say{margin-top:10px;font-size:16px}.tw-say b{color:var(--t-ac)}
.tw-st{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px;margin-top:12px}
.tw-st button,.tw-opt{min-height:44px;background:var(--t-btn,color-mix(in srgb,var(--t-ac2) 28%,var(--t-panel)));color:var(--t-card-ink);border:1px solid color-mix(in srgb,var(--t-ac) 50%,transparent);border-radius:4px;padding:8px 12px;text-align:start}
.tw-st button b{display:block;font-family:var(--t-head);color:var(--t-ac);font-size:15px}.tw-st button span{font-size:14px;color:var(--t-card-dim,var(--t-dim))}
.tw-st button[aria-pressed=true]{box-shadow:0 0 0 2px var(--t-ac) inset}
.tw-opts{display:grid;gap:8px;margin-top:10px}
.tw-opt.ok{background:color-mix(in srgb,#3fa36b 55%,var(--t-panel));border-color:#7fe0a5}
.tw-opt.no{opacity:.55;text-decoration:line-through}
.tw-opt.pick{box-shadow:0 0 0 2px var(--t-ac) inset}
.tw-chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}.tw-chips .tw-opt{padding:8px 12px}
.tw-chips .tw-opt.on{box-shadow:0 0 0 2px var(--t-ac) inset}
.tw-msg{min-height:1.4em;color:var(--t-ac);font-weight:600;margin-top:8px}
.tw-lbl{font-family:Cinzel,serif;font-size:13px;letter-spacing:.04em;color:var(--t-ac);margin:6px 0 2px}
.tw-screen{background:radial-gradient(ellipse at 50% 0%,#0f3a44 0%,#061419 70%) !important;color:#bff7ec !important;border:2px solid #2fd6c3 !important;box-shadow:0 0 0 1px #0a2a30,0 0 18px #2fd6c355,inset 0 0 30px #00000088;position:relative;overflow:hidden;border-radius:14px}
.tw-screen::after{content:"";position:absolute;inset:0;pointer-events:none;background:repeating-linear-gradient(0deg,#ffffff08 0 1px,transparent 1px 3px)}
.tw-screen::before{content:"";position:absolute;inset:6px;pointer-events:none;border:1px solid #2fd6c333;border-radius:10px}
.tw-screen h3{color:#7dffe6 !important;text-shadow:0 0 6px #2fd6c399;font-size:18px}.tw-scr-k{font:600 11px/1.4 ui-monospace,Menlo,Consolas,monospace;letter-spacing:.12em;color:#5fd8c4;display:block}
.tw-screen h3 .tw-scr-k[style]{display:inline;margin-top:-18px}
.tw-blink{font-style:normal;animation:twBl 1s steps(1) infinite}@keyframes twBl{50%{opacity:0}}
.tw-screen .tw-lad>div{border-bottom:1px solid #2fd6c322;padding:8px 0;grid-template-columns:44px 1fr auto;align-items:center}.tw-screen .tw-lad small{grid-column:2/4}.tw-screen .tw-lad>div:last-child{display:block}.tw-screen .tw-lad b{color:#e9fffb}.tw-screen .tw-lad small,.tw-screen .tw-lad .h,.tw-screen .sm{color:#7fb8ae !important}
.tw-screen .tw-lad .no{opacity:.45;filter:grayscale(.7)}.tw-screen .tw-lad .cur .tw-rk{box-shadow:0 0 0 2px #7dffb0,0 0 14px #7dffb0aa;animation:twPulse 2s ease-in-out infinite}@keyframes twPulse{50%{box-shadow:0 0 0 2px #7dffb0,0 0 4px #7dffb044}}
.tw-rk{display:inline-grid;place-items:center;width:38px;height:38px;border-radius:9px;background:#0a2830;border:1px solid #2fd6c366;margin-right:6px;flex:none}.tw-rk-ic{width:32px;height:32px}
.tw-screen .bar{background:#0a2830;border:1px solid #2fd6c366;height:10px;border-radius:2px}.tw-screen .bar i{background:repeating-linear-gradient(90deg,#7dffb0 0 6px,transparent 6px 8px);box-shadow:0 0 8px #7dffb0aa}
@media (prefers-reduced-motion:reduce){.tw-blink,.tw-screen .cur .tw-rk{animation:none}}
.tw-story{border:1px solid var(--t-ac);border-radius:12px;padding:10px;margin:10px 0;background:#0b0e2208}
.tw-tl{display:flex;gap:4px;overflow-x:auto;padding-bottom:6px;position:relative}.tw-tl button{flex:none;border:1px solid var(--t-ac);background:transparent;color:inherit;border-radius:12px;padding:3px 9px;font-size:13px;cursor:pointer}.tw-tl button.past{opacity:.6}.tw-tl button.on{background:var(--t-ac);color:#fff}
.tw-ch{display:grid;grid-template-columns:auto 1fr;gap:10px;align-items:start;margin:6px 0}.tw-ch canvas{width:80px !important;height:auto !important;aspect-ratio:auto;border-radius:8px}.tw-ch canvas.tw-thumb-sq{width:72px !important;height:72px !important}.tw-ch b{font-family:var(--t-head);color:var(--t-ac)}.tw-ch p{margin:4px 0 0;font-size:16.5px;line-height:1.4}
.tw-nav{display:flex;gap:8px}.tw-nav .tw-opt{flex:1;text-align:center}.tw-nav .tw-opt[disabled]{opacity:.4}
.tw-photo-pr img{object-fit:contain;background:#000}
.tw-map{position:relative;margin:8px 0 0;line-height:0}.tw-map canvas{border-radius:8px;max-width:100%}
.tw-pin{position:absolute;transform:translate(-50%,-50%);width:26px;height:26px;border-radius:50%;border:2px solid #7dffb0;background:transparent;color:#eafff2;font:700 12px/1 sans-serif;padding:0;cursor:pointer;box-shadow:0 0 0 3px #0006}.tw-pin b{position:absolute;right:-12px;top:-14px;font-size:11px;background:#1f4a3a;border:1px solid #7dffb0;border-radius:9px;padding:2px 5px;line-height:1}
.tw-pin:active{transform:translate(-50%,-50%) scale(.92)}
.tw-ship{position:absolute;width:8px;height:8px;margin:-4px 0 0 -4px;background:#ffe27a;box-shadow:0 0 6px 2px #ffd24a;opacity:0;pointer-events:none;image-rendering:pixelated}
.tw-seg{display:inline-flex;border:1px solid var(--t-ac);border-radius:20px;overflow:hidden;margin:6px 0}.tw-seg button{background:transparent;color:inherit;border:0;padding:6px 14px;font:inherit;font-size:15px;cursor:pointer}.tw-seg button.on{background:var(--t-ac);color:var(--t-bg,#111)}
.tw-now{border:1px solid var(--t-ac);border-radius:10px;padding:8px 10px;margin:8px 0;background:#00000022}
canvas.px{image-rendering:pixelated;image-rendering:crisp-edges}canvas.tw-thumb{width:80px;height:56px;padding:0}canvas.tw-thumb-sq{width:60px;height:60px}canvas.tw-art{max-width:100%}
.tw-photo{margin:10px 0 4px;text-align:center}.tw-photo img{width:100%;max-width:420px;aspect-ratio:4/3;object-fit:cover;border-radius:12px;border:2px solid var(--t-ac);box-shadow:0 4px 14px #0005;background:#0003}.tw-photo figcaption{font-size:12px;opacity:.75;margin-top:4px}.tw-photo a{color:inherit}
.tw-log{border-left:4px solid var(--t-ac);padding:6px 10px;margin-top:8px;font-size:16px;background:#00000014}
.tw-timer{display:flex;align-items:center;gap:10px;margin-top:12px;font-family:Cinzel,serif;font-size:13px}.tw-timer b{font-family:Cinzel,serif;font-size:20px;color:var(--t-ac)}.tw-timer .bar{flex:1;margin:0!important}
.tw-lad{display:grid;gap:10px;margin-top:6px}
.tw-lad>div{display:grid;grid-template-columns:22px 1fr auto;gap:4px 10px;align-items:start}
.tw-lad em{width:16px;height:16px;margin:4px 3px;border:2px solid var(--t-ac);transform:rotate(45deg);display:block}
.tw-lad .got em{background:var(--t-ac)}.tw-lad .no{opacity:.75}
.tw-lad b{font-family:var(--t-head);font-size:15px}.tw-lad small{grid-column:2/4;font-size:14px;color:var(--t-card-dim,var(--t-dim))}
.tw-lad .h{font-size:13px;color:var(--t-card-dim,var(--t-dim));text-align:end}
.tw-stats{display:grid;grid-template-columns:auto 1fr;gap:2px 12px;margin-top:8px}.tw-stats dt{color:var(--t-card-dim,var(--t-dim))}.tw-stats dd{margin:0}
.tw-star{cursor:pointer;shape-rendering:geometricPrecision}
.tw-sky{background:#070a20;border-radius:4px;shape-rendering:geometricPrecision!important}
@keyframes twf{50%{opacity:.7}}.tw-flick{animation:twf 2.4s infinite alternate}
@media(prefers-reduced-motion:reduce){.tw-flick{animation:none}}
.hbtn#btnTower svg{width:16px;height:16px}
.tw-ctl{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}.tw-ctl .tw-btn{font-size:13px;padding:6px 10px}
.tw-stairs{display:flex;flex-direction:column;gap:8px;align-items:center;margin-top:20px}.tw-stairs .tw-btn{min-width:min(100%,300px)}
.tw-bub{display:flex;gap:10px;align-items:flex-start;margin:10px 0}.tw-bub .pic{width:44px;flex:none}.tw-bub>div:last-child{position:relative;background:#fff8e8;color:#2a1c16;border-radius:10px;padding:8px 12px;font-size:16px;line-height:1.45}
.tw-bub>div:last-child::before{content:"";position:absolute;left:-7px;top:14px;border:7px solid transparent;border-left:0;border-right-color:#fff8e8}.tw-bub b{color:#7a1f2b}.tw-bub ol{margin:6px 0 0;padding-left:22px}
.tw-step{font-family:Cinzel,serif;font-size:14px;color:var(--t-ac);margin:14px 0 4px}
.tw-crs{margin-top:14px}.tw-crs h3{display:flex;gap:8px;align-items:baseline}.tw-crs h3 small{margin-left:auto;font:13px/1.2 "EB Garamond",serif;color:var(--t-card-dim,var(--t-dim))}.tw-grp{font-size:14px;color:var(--t-card-dim,var(--t-dim));margin:8px 0 4px;font-style:italic}
.tw-tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(98px,1fr));gap:8px;margin:6px 0}.tw-tiles .tw-opt{display:flex;flex-direction:column;align-items:center;gap:2px;padding:6px 4px;text-align:center;font-size:14px;line-height:1.2;min-height:0}.tw-tiles .tw-opt .sm{font-size:12px}.tw-thumb{width:72px;height:50px;display:block;background:#0d1026;border-radius:5px;padding:2px}
.tw-art{display:block;width:100%;height:auto;border-radius:6px;margin:10px 0 6px}.tw-keys{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}.tw-keys span{background:#00000022;border-radius:12px;padding:3px 10px;font-size:14px}
.tw-xtal{margin:10px 0 4px;background:#16100d;border-radius:6px;padding:6px 6px 10px;color:#f1e4cc}.tw-xtal svg{display:block;width:100%;height:auto}.tw-xtal figcaption{font-size:15px;line-height:1.4;padding:0 6px;color:#e6d6b8}.tw-xtal b{color:#f5d76e}
.tw-term{border-left:3px solid var(--t-ac);padding:4px 10px;margin:8px 0;font-size:15px;background:#00000018}.tw-term b{color:var(--t-ac);margin-right:4px}
.tw-hud{display:flex;align-items:flex-start;justify-content:space-between;gap:10px;margin-bottom:10px}.tw-crest{flex:1;min-width:0}.tw-crest .who{font-family:Cinzel,serif;font-size:13px;color:var(--t-dim);letter-spacing:.05em}.tw-crest h2{font-size:clamp(19px,5vw,24px)}.tw-crest .tw-chip{display:block;margin:2px 0 0;text-align:start;font-size:13px}.tw-crest .bar{max-width:220px}
#tower .tw-pills{flex-direction:column;align-items:flex-end;gap:6px;flex:none}#tower .tw-pills .hbtn svg{width:16px;height:16px;flex:none;display:block}#tower .tw-pills .hbtn{display:inline-flex;align-items:center;gap:6px;border-radius:999px;background:#f3e6cf;border:1px solid #c9a86a;box-shadow:0 2px 6px #0006;color:#2a1c16;font:600 13px "EB Garamond",Georgia,serif;min-height:34px;padding:4px 12px}#tower .tw-pills .hbtn .lbl{display:inline}
#tower .tw-st{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}#tower .tw-st button{display:grid;grid-template-columns:40px 1fr;grid-template-rows:auto auto auto;column-gap:10px;align-items:start;border-radius:14px;padding:12px;background:linear-gradient(160deg,color-mix(in srgb,var(--t-btn,var(--t-panel)) 100%,#fff 6%),var(--t-btn,var(--t-panel)));border:1px solid color-mix(in srgb,var(--t-ac) 35%,transparent);box-shadow:0 4px 14px #0004;transition:transform .15s}
#tower .tw-st button:active{transform:scale(.98)}#tower .tw-st .tw-ic{grid-row:1/4;width:40px;height:40px;border-radius:12px;background:color-mix(in srgb,var(--t-ac) 22%,transparent);color:var(--t-ac);display:grid;place-items:center}#tower .tw-st .tw-ic svg{width:24px;height:24px}
#tower .tw-st button b{font-size:15px;line-height:1.15}#tower .tw-st button span{font-size:13.5px;line-height:1.3}#tower .tw-st button small{font-size:12px;color:var(--t-ac);margin-top:4px;opacity:.9}#tower .tw-st button[aria-pressed=true]{box-shadow:0 0 0 2px var(--t-ac) inset,0 4px 14px #0004}
@media (max-width:360px){#tower .tw-st{grid-template-columns:1fr}}
#tower .tw-st-scr button{grid-template-columns:1fr;background:linear-gradient(180deg,#0c2a31,#071a1f);border:1.5px solid #2fd6c3aa;box-shadow:0 0 12px #2fd6c333,0 4px 14px #0006;color:#bff7ec;padding:8px 8px 10px}
#tower .tw-st-scr .tw-ic{grid-row:auto;width:auto;height:66px;border-radius:8px;margin-bottom:8px;position:relative;overflow:hidden;color:#7dffe6;background:radial-gradient(circle at 50% 55%,#12505a 0%,#06161b 75%);border:1px solid #2fd6c355;box-shadow:inset 0 0 18px #000a}
#tower .tw-st-scr .tw-ic svg{width:34px;height:34px;filter:drop-shadow(0 0 4px #2fd6c3)}
#tower .tw-st-scr .tw-ic::before{content:attr(data-n) " · ONLINE";position:absolute;left:6px;top:4px;font:600 9px/1 ui-monospace,Menlo,Consolas,monospace;letter-spacing:.12em;color:#5fd8c4;opacity:.85}
#tower .tw-st-scr .tw-ic::after{content:"";position:absolute;inset:0;background:repeating-linear-gradient(0deg,#ffffff0a 0 1px,transparent 1px 3px),linear-gradient(90deg,transparent 0%,#7dffe633 50%,transparent 52%);background-size:auto,250% 100%;animation:twSweep 3.2s linear infinite}
@keyframes twSweep{from{background-position:0 0,120% 0}to{background-position:0 0,-120% 0}}
#tower .tw-st-scr button b{color:#e9fffb;text-shadow:0 0 6px #2fd6c366}#tower .tw-st-scr button span{color:#8fc9be}#tower .tw-st-scr button small{color:#7dffb0;font:600 11px/1.4 ui-monospace,Menlo,Consolas,monospace;letter-spacing:.04em}
#tower .tw-st-scr button[aria-pressed=true]{box-shadow:0 0 0 2px #7dffb0 inset,0 0 18px #7dffb066}
#tower .tw-st-scr button[aria-pressed=true] .tw-ic{background:radial-gradient(circle at 50% 55%,#1a6a5a 0%,#06161b 75%)}
@media (prefers-reduced-motion:reduce){#tower .tw-st-scr .tw-ic::after{animation:none}}
.tw-fact{margin-top:8px;font-size:14px;color:var(--t-card-dim,var(--t-dim))}
.tw-fact summary{cursor:pointer;min-height:32px;padding:4px 0}
.tw-fact b{color:var(--t-card-ink)}.tw-fact ul{margin:4px 0;padding-left:20px}.tw-fact a{color:var(--t-ac)}.tw-fact p{margin:4px 0}
.tw-conf{display:inline-block;vertical-align:middle;margin:0 6px 2px 2px;width:42px;height:7px;border-radius:4px;background:#0003;overflow:hidden;flex:none}.tw-conf i{display:block;height:100%;background:var(--t-ac)}
</style>`);

/* ---------- root ---------- */
const root=document.createElement("div");root.id="tower";root.hidden=true;root.innerHTML=`<div class="tw-in" id="twIn"></div>`;document.body.append(root);
const IN=()=>$("#twIn");
function theme(th){const s=root.style;const map={bg:"--t-bg",panel:"--t-panel",ink:"--t-ink",dim:"--t-dim",ac:"--t-ac",ac2:"--t-ac2",glow:"--t-glow",line:"--t-line",cardInk:"--t-card-ink",btn:"--t-btn",cardDim:"--t-card-dim",head:"--t-head"};
  for(const[k,v]of Object.entries(map))s.removeProperty(v);if(th)for(const[k,v]of Object.entries(th))if(map[k])s.setProperty(map[k],v)}

/* home screen: the tower on its hill at dusk. Each floor of floors.json is a window; tap anywhere on a floor's row. */
function landscape(fl){
  let o="";const Rr=(x,y,w,h,f,op)=>{o+=`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${f}"${op?` opacity="${op}"`:""}/>`};seed=11;
  const up=fl.filter(f=>!f.cellar),FH=14,tx=154,tw=32,top=150-FH*up.length;
  [["#123a40",0,30],["#1f4a5e",30,18],["#3b5a86",48,14],["#6b6aa8",62,12],["#a98cc8",74,10],["#d9a0b8",84,9],["#f2b89a",93,8],["#f9d27a",101,9]].forEach(([c,y,h])=>Rr(0,y,320,h,c));
  for(let i=0;i<70;i++)Rr(Math.floor(rnd()*320),Math.floor(rnd()*60),1,1,rnd()<.15?"#f9c74f":"#e6eaff");
  o+=`<circle cx="232" cy="24" r="7" fill="#fdf3dc"/><circle cx="235" cy="22" r="6" fill="#123a40"/><circle cx="118" cy="36" r="4" fill="#e3cf9a"/><ellipse cx="118" cy="36" rx="8" ry="1.6" fill="none" stroke="#f9c74f"/>`;
  const ridge=(b,amp,c,sd)=>{seed=sd;let y=b;for(let x=0;x<320;x+=2){y+=Math.round((rnd()-.5)*amp);y=Math.max(b-14,Math.min(b+6,y));Rr(x,y,2,180-y,c)}};ridge(100,4,"#5b4a7a",3);ridge(112,3,"#3f5a6a",7);
  Rr(0,124,320,56,"#2c4f63");seed=4;for(let y=126;y<150;y+=3)for(let x=(y%2)*5;x<320;x+=14+Math.floor(rnd()*10))Rr(x,y,4+Math.floor(rnd()*5),1,y<136?"#f2b89a":"#5b8fb9");
  for(let x=0;x<320;x+=2){const y=Math.round(138+10*Math.sin(x/38)+6*Math.sin(x/13));Rr(x,y,2,180-y,"#2f6b4a")}
  for(let x=110;x<230;x+=2){const d=Math.abs(x-170)/60,y=Math.round(150+d*d*24);Rr(x,y,2,180-y,"#357a55")}
  const tree=(x,y,z,c)=>{Rr(x+z,y,2,z*2,"#3a2a1c");for(let k=0;k<z;k++)Rr(x+k,y-z*2+k*2,z*2+2-k*2,2,c)};[[120,148,3],[206,148,3],[128,166,4],[200,166,4]].forEach(([x,y,z],i)=>tree(x,y-z*2,z,i%2?"#1f5a3a":"#2a7a4a"));
  for(let i=0;i<14;i++){const y=180-i*2;Rr(Math.round(170+8*Math.sin(i/3))-2,y,5,2,"#c9a26a")}
  for(let k=0;k<12;k++){const d=Math.round(Math.sqrt(144-(12-k)**2)*1.4);Rr(170-d,top-12+k,d*2,1,"#4a3a44")}
  Rr(167,top-12,6,12,"#0d1f2a");Rr(169,top-9,1,1,"#fff");Rr(170,top-5,1,1,"#f9c74f");Rr(169,top-17,2,5,"#d9a441");o+=`<g transform="rotate(-35 176 ${top-6})"><rect x="172" y="${top-8}" width="14" height="3" fill="#8fd3a0"/></g>`;
  up.forEach((f,i)=>{const fy=top+i*FH,lit=!f.planned;Rr(tx,fy,tw,FH,i%2?"#4a3c36":"#544640");Rr(tx,fy,tw,1,"#2e2420");
    for(const wx of[tx+6,tx+20]){Rr(wx,fy+3,6,9,"#2e2420");Rr(wx+1,fy+4,4,8,lit?f.glow:"#1a1614");if(lit)Rr(wx-3,fy,12,15,f.glow,".2")}});
  for(let v=0;v<FH*2;v+=3)Rr(tx+tw,top+4+v,1,2,"#3f9e7a");
  const gy=150;Rr(tx-4,gy,tw+8,3,"#3a2a1c");Rr(166,gy-9,8,9,"#2e2420");Rr(167,gy-8,6,8,"#f2b544");Rr(159,gy-5,2,3,"#f9d27a");Rr(179,gy-5,2,3,"#f9d27a");
  const cel=fl.find(f=>f.cellar);if(cel){Rr(160,gy+6,20,8,"#2a231c");Rr(161,gy+7,8,6,"#f0a840");Rr(171,gy+7,8,6,"#9b5de5");o+=`<ellipse cx="170" cy="${gy+10}" rx="16" ry="7" fill="${cel.glow}" opacity=".18"/>`}
  return {svg:o,top,FH,gy};
}
let pick=null;
function renderTower(){
  theme(null);
  const p=L.S.profile,pi=polyIdx(),nx=POLY[pi+1];
  const {svg,top,FH,gy}=landscape(FLOORS);
  const vx=112,vw=116,vy=Math.max(0,top-40),vh=Math.min(180-vy,gy+18-vy);
  const up=FLOORS.filter(f=>!f.cellar);
  const pos=(y,h)=>`top:${(y-vy)/vh*100}%;height:${h/vh*100}%`;
  const rows=FLOORS.map(f=>{const i=up.indexOf(f),y=f.cellar?gy+5:top+i*FH,h=f.cellar?11:FH;
    return `<button class="tw-win${f.planned?" off":""}${pick===f.id?" on":""}" data-k="${f.id}" style="${pos(y,h)}" aria-label="${esc(f.name)}"><span>${esc(f.label||f.name)}</span></button>`}).join("");
  IN().innerHTML=`<div class="tw-land" style="aspect-ratio:${vw}/${vh}"><svg viewBox="${vx} ${vy} ${vw} ${vh}" preserveAspectRatio="none" aria-hidden="true">${svg}</svg><h1>The Study Tower</h1>${rows}</div>
  <div class="card" id="twPick"></div>
  <div class="card tw-me"><div class="pic">${L.scholarSVG(p)}</div><div style="flex:1"><h3 style="margin:0">${esc(p.name)} · ${POLY[pi][0]}</h3>
  <div class="sm">${L.S.ink.toLocaleString()} ink · ${nx?"Next, "+nx[0]+": "+nx[1].toLowerCase():"The highest rank in the tower"}</div><div class="bar"><i style="width:${(pi/(POLY.length-1))*100}%"></i></div></div></div>
  <div class="card"><h3>The Polymath rank</h3><p class="sm">Every floor has its own rank ladder. The Polymath rank rises as you climb on more than one.</p><div class="tw-lad">${POLY.map((r,i)=>`<div class="${i<=pi?"got":"no"}"><em></em><b>${r[0]}</b><span></span><small>${r[1]}</small></div>`).join("")}</div></div>`;
  IN().querySelectorAll(".tw-win").forEach(b=>b.onclick=()=>{pick=b.dataset.k;IN().querySelectorAll(".tw-win").forEach(c=>c.classList.toggle("on",c===b));pickCard()});
  pickCard();
}
function pickCard(){
  const f=FLOORS.find(x=>x.id===pick)||FLOORS.find(x=>x.id===(T().last||"scriptorium"))||FLOORS[0];pick=f.id;
  IN().querySelectorAll(".tw-win").forEach(c=>c.classList.toggle("on",c.dataset.k===pick));
  const box=$("#twPick");if(!box)return;
  if(f.planned||(!f.kind&&!DATA[f.id])){box.innerHTML=`<h3>${esc(f.name)}</h3><p class="sm">${esc(f.subject)}. This floor is still being built. Its window will light up when it opens.</p>`;return}
  const scr=f.kind==="scriptorium",k=rankIdx(f.id),rk=scr?L.RANKS[k][1]:DATA[f.id].ranks[k].name,n=scr?L.RANKS.length:DATA[f.id].ranks.length;
  box.innerHTML=`<h3>${esc(f.name)}</h3><p class="sm">${esc(f.subject)} · ${esc(f.short)} · you are ${esc(rk)}</p><div class="bar"><i style="width:${k/(n-1)*100}%"></i></div><button class="tw-climb" id="twGo">${esc(stairWord(f))}</button>`;
  $("#twGo").onclick=()=>go(f.id);
}

/* stairs always say where they go, in the true direction (the Scriptorium is the ground floor) */
const OPEN=()=>FLOORS.filter(f=>!f.planned&&(f.kind||DATA[f.id]));
function stairWord(f,from){
  const ord=FLOORS.map(x=>x.id),a=ord.indexOf(from||"scriptorium"),b=ord.indexOf(f.id),nm=f.name;
  if(f.kind==="scriptorium"&&!from)return "Enter the Scriptorium";
  return b<a?`Up to the ${nm}`:`Down to the ${nm}`}
function stairsHTML(id){
  const o=OPEN(),i=o.findIndex(f=>f.id===id),upF=o[i-1],dnF=o[i+1];
  return `<div class="tw-stairs">${upF?`<button class="tw-btn" data-go="${upF.id}">↑ ${esc(stairWord(upF,id))}</button>`:""}${dnF?`<button class="tw-btn" data-go="${dnF.id}">↓ ${esc(stairWord(dnF,id))}</button>`:""}<button class="tw-btn" data-go="tower">Back to the whole tower</button></div>`}
/* the scholar's own controls (wardrobe, music) work on every floor: they press the Scriptorium's buttons */
const ICON={tower:`<path d="M2 14h4v-3h3V8h3V5h2V3h-4v3H7v3H4v3H2z" fill="currentColor"/>`,wardrobe:`<circle cx="8" cy="5" r="3" fill="currentColor"/><path d="M2 15c0-3.5 2.7-5.5 6-5.5s6 2 6 5.5z" fill="currentColor"/>`,music:`<path d="M6 2.5l8-1.5v9.2a2.2 2.2 0 1 1-1.4-2V4.2L7.4 5.2v7a2.2 2.2 0 1 1-1.4-2z" fill="currentColor"/>`};
const pill=(attrs,ic,lbl)=>`<button class="hbtn" ${attrs}><svg viewBox="0 0 16 16" aria-hidden="true">${ICON[ic]}</svg><span class="lbl">${lbl}</span></button>`;
function ctlHTML(){const m=$("#musicLbl");return `<div class="hud-btns tw-pills">${pill('id="twBack" title="Back to the whole tower"',"tower","Tower")}${pill('data-ctl="btnWardrobe" title="Change your scholar and familiar"',"wardrobe","Wardrobe")}${pill('data-ctl="btnMusic" title="Background music"',"music",`<span id="twMus">${esc(m?m.textContent:"Music")}</span>`)}</div>`}
function ctlHTMLold(){const m=$("#musicLbl");return `<div class="tw-ctl"><button class="tw-btn" data-ctl="btnWardrobe">Wardrobe</button><button class="tw-btn" data-ctl="btnMusic" id="twMus">${esc(m?m.textContent:"Music")}</button></div>`}
function wireCtl(box){box.querySelectorAll("[data-ctl]").forEach(b=>b.onclick=()=>{const t=document.getElementById(b.dataset.ctl);if(!t)return;t.click();const m=$("#musicLbl"),x=$("#twMus");if(m&&x)x.textContent=m.textContent})}
/* the familiar speaks the steps */
function say(html){const f=L.S.familiar;return `<div class="tw-bub"><div class="pic">${L.famSVG(f.kind)}</div><div><b>${esc(f.name)}:</b> ${html}</div></div>`}
/* the four courses: any list can be shown under the floor's courses, then by its "group" field */
function byCourse(list,btn,doneKey,cls="tw-opts"){
  const C=DATA[cur].courses;const groups=(arr)=>{const g=[];arr.forEach(x=>{let e=g.find(y=>y.k===(x.it.group||""));if(!e)g.push(e={k:x.it.group||"",xs:[]});e.xs.push(x)});
    return g.map(e=>`${e.k?`<p class="tw-grp">${esc(e.k)}</p>`:""}<div class="${cls}">${e.xs.map(x=>btn(x.it,x.i)).join("")}</div>`).join("")};
  const all=list.map((it,i)=>({it,i}));
  if(!C)return groups(all);
  const ds=doneSet(cur);
  return C.map(c=>{const xs=all.filter(x=>x.it.course===c.id),n=doneKey?xs.filter(x=>ds[doneKey(x.it)]).length:0;
    if(!xs.length&&!doneKey)return "";return `<div class="tw-crs"><h3>${esc(c.id)} · ${esc(c.name)}${xs.length&&doneKey?`<small>${n} of ${xs.length} done</small>`:""}</h3>${xs.length?groups(xs):`<p class="sm">Coming when this course opens.</p>`}</div>`}).join("")+
   (all.some(x=>!C.find(c=>c.id===x.it.course))?`<div class="tw-crs"><h3>More</h3>${groups(all.filter(x=>!C.find(c=>c.id===x.it.course)))}</div>`:"")}
const ST_ICON={
  lessons:`<path d="M3 5c3-1.5 6-1.5 9 0v14c-3-1.5-6-1.5-9 0z M12 5c3-1.5 6-1.5 9 0v14c-3-1.5-6-1.5-9 0z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>`,
  quiz:`<path d="M4 4h16v12H9l-5 4z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M10 8.2a2 2 0 1 1 2.8 1.8c-.6.3-.8.7-.8 1.3M12 13.4v.2" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linecap="round"/>`,
  identify:`<circle cx="10" cy="10" r="6" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M14.5 14.5L20 20" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/><path d="M8 9l2-2 2 2-2 3z" fill="currentColor"/>`,
  cabinet:`<rect x="4" y="3" width="16" height="18" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M4 9h16M4 15h16M10 6h4M10 12h4M10 18h4" stroke="currentColor" stroke-width="1.8"/>`,
  mission:`<path d="M4 15l11-6 2 3.5-11 6z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M15 9l3-1.6 2 3.4-3 1.7M10 15l2 6M10 15l-3 6" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linecap="round"/>`,
  sky:`<path d="M12 3l2.3 5.4 5.7.5-4.3 3.8 1.3 5.6L12 15.4 7 18.3l1.3-5.6L4 8.9l5.7-.5z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>`,
  probes:`<rect x="9" y="9" width="6" height="6" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M2 8h6v8H2zM16 8h6v8h-6z" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M12 9V4M10 4h4" stroke="currentColor" stroke-width="1.8"/>`,
  link:`<path d="M14 4h6v6M20 4l-9 9M18 14v6H4V6h6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>`};
function stProgress(s){const d=doneSet(cur),n=(p,arr)=>arr.filter(x=>d[p+x]).length;
  if(s.type==="lessons")return `${n("L:",s.units.map(u=>u.id))} of ${s.units.length} lessons`;
  if(s.type==="mission")return `${n("M:",s.missions.map(m=>m.id))} of ${s.missions.length} missions`;
  if(s.type==="sky")return `${n("S:",s.sets.map(c=>c.name))} of ${s.sets.length} star maps`;
  if(s.type==="probes")return `${n("P:",(s.items||[]).map(p=>p.id))} of ${(s.items||[]).length} probes`;
  if(s.type==="identify")return `${n("I:",s.items.map(x=>x.name))} of ${s.items.length} identified`;
  if(s.type==="quiz"){const b=T().box[cur]||{};return `${Object.values(b).filter(v=>v>0).length} of ${s.questions.length} answered right`}
  if(s.type==="cabinet")return `${(s.items||[]).length} to explore`;
  return "";}
function renderChip(){const c=$("#twChip");if(!c||!DATA[cur])return;const d=DATA[cur],k=rankIdx(cur),xp=xpOf(cur),nx=d.ranks[k+1];c.textContent=d.ranks[k].name+(nx?` · ${(nx.at-xp).toLocaleString()} to ${nx.name}`:"");const b=$("#twChipBar");if(b)b.style.width=(nx?Math.min(100,(xp-d.ranks[k].at)/(nx.at-d.ranks[k].at)*100):100)+"%"}
/* little rank icons (16x16, drawn as pixel sprites) for floors whose ranks name an "icon" */
const RANK_IC={
  cadet:`<path d="M8 1l2 4h4l-3 3 1 5-4-2-4 2 1-5-3-3h4z" fill="#ffd866" stroke="#7a5a10" stroke-width=".6"/>`,
  stargazer:`<path d="M2 10l9-5 1.6 3-9 5z" fill="#9fe8ff" stroke="#1c4a5a" stroke-width=".6"/><path d="M7 11l-2 4M8 11l2 4" stroke="#c9ccd2" stroke-width="1"/><circle cx="14" cy="2.5" r="1.2" fill="#fff6c0"/>`,
  explorer:`<path d="M8 1c3 2 4 6 3 10H5C4 7 5 3 8 1z" fill="#e8ecf2" stroke="#3a3f48" stroke-width=".6"/><circle cx="8" cy="6" r="1.4" fill="#4ab0ff"/><path d="M5 9l-2 3h2zM11 9l2 3h-2z" fill="#e0503a"/><path d="M6.5 11.5h3l-1.5 3.5z" fill="#ffb02a"/>`,
  scientist:`<ellipse cx="8" cy="8" rx="7" ry="2.6" fill="none" stroke="#7dffb0" stroke-width="1"/><ellipse cx="8" cy="8" rx="7" ry="2.6" transform="rotate(60 8 8)" fill="none" stroke="#7dffb0" stroke-width="1"/><ellipse cx="8" cy="8" rx="7" ry="2.6" transform="rotate(-60 8 8)" fill="none" stroke="#7dffb0" stroke-width="1"/><circle cx="8" cy="8" r="1.8" fill="#ff7ad9"/>`,
  researcher:`<path d="M2 10a7 7 0 0 1 10-7z" fill="#e8ecf2" stroke="#3a3f48" stroke-width=".6"/><path d="M7 7l3 -3" stroke="#3a3f48" stroke-width="1"/><path d="M5 10l-1 5h8l-2-5" fill="#9aa0a8"/><path d="M12 2a3 3 0 0 1 2 2M12.5 0.5a5 5 0 0 1 3 3" stroke="#7dffb0" stroke-width=".8" fill="none"/>`
};
function rankIcon(r,i){const ic=RANK_IC[r.icon];return ic?px(`<svg viewBox="0 0 16 16">${ic}</svg>`,16,16,"tw-rk-ic",1,r.name):"<em></em>"}
function renderLadder(){
  const box=$("#twLad");if(!box||!DATA[cur])return;const d=DATA[cur],k=rankIdx(cur),xp=xpOf(cur),nxt=d.ranks[k+1];
  const mins=Math.round((T().sec[cur]||0)/60);
  $("#twLadH").textContent=`${d.rankLabel||d.subject} ranks · you are ${d.ranks[k].name}`;
  const scr=d.ladderStyle==="screen";box.closest(".card").classList.toggle("tw-screen",scr);
  if(scr)$("#twLadH").innerHTML=`<span class="tw-scr-k">// RANK SYSTEM</span>${esc(d.rankLabel||d.subject)} ranks<span class="tw-scr-k" style="float:right">YOU: ${esc(d.ranks[k].name.toUpperCase())}<i class="tw-blink">_</i></span>`;
  box.innerHTML=d.ranks.map((r,i)=>`<div class="${i<=k?"got":"no"}${i===k?" cur":""}">${scr?`<span class="tw-rk">${rankIcon(r,i)}</span>`:"<em></em>"}<b>${scr?`<span class="tw-scr-k">${String(i+1).padStart(2,"0")} </span>`:""}${esc(r.name)}</b><span class="h">${r.hours?"about "+r.hours.toLocaleString()+" hrs":"start"}</span><small>${esc(r.equiv)}</small></div>`).join("")+
   `<div style="display:block"><div class="bar"><i style="width:${nxt?Math.min(100,(xp-d.ranks[k].at)/(nxt.at-d.ranks[k].at)*100):100}%"></i></div><p class="sm">${mins} min studied here · ${xp.toLocaleString()} study points${nxt?`, ${(nxt.at-xp).toLocaleString()} more to ${esc(nxt.name)}`:""}. A minute of study is 1 point; right answers add more.</p></div>`;
}

function renderFloor(id){
  const d=DATA[id];theme(d.theme);station=null;
  IN().innerHTML=`<div class="tw-hud"><div class="tw-crest"><div class="who">${esc(L.S.profile.name)}</div><h2>${esc(d.name)}</h2><span class="tw-chip" id="twChip"></span><div class="bar"><i id="twChipBar"></i></div></div>${ctlHTML()}</div>
  ${sceneHTML(id)}<p class="tw-say"><b>${esc(L.S.familiar.name)}:</b> ${esc(d.greet)}</p>
  <div class="tw-st${d.tileStyle==="screen"?" tw-st-scr":""}" id="twSt">${d.stations.map((s,i)=>`<button data-i="${i}" aria-pressed="false"><i class="tw-ic" data-n="STN-${String(i+1).padStart(2,"0")}"><svg viewBox="0 0 24 24" aria-hidden="true">${ST_ICON[s.type]||ST_ICON.link}</svg></i><b>${esc(s.title)}</b><span>${esc(s.blurb)}</span><small>${esc(stProgress(s))}</small></button>`).join("")}</div>
  <div class="card" id="twWork" hidden></div>
  <div class="card"><h3 id="twLadH"></h3><div class="tw-lad" id="twLad"></div></div>
  ${d.links?`<div class="card"><h3>Further study</h3>${d.links.map(l=>`<p><a href="${esc(l.url)}" style="color:var(--t-ac)" target="_blank" rel="noopener">${esc(l.title)}</a> <span class="sm">${esc(l.note||"")}</span></p>`).join("")}</div>`:""}
  ${stairsHTML(id)}`;
  $("#twBack").onclick=()=>go("tower");IN().querySelectorAll("[data-go]").forEach(b=>b.onclick=()=>go(b.dataset.go));wireCtl(IN());
  $("#twSt").querySelectorAll("button").forEach(b=>b.onclick=()=>{$("#twSt").querySelectorAll("button").forEach(c=>c.setAttribute("aria-pressed",c===b));openStation(+b.dataset.i)});
  renderChip();renderLadder();root.scrollTop=0;
}
function openStation(i){stopTimer();const s=DATA[cur].stations[i];station=s;const w=$("#twWork");w.hidden=false;(KINDS[s.type]||(()=>{w.textContent="Coming soon."}))(w,s);w.scrollIntoView({behavior:"smooth",block:"start"})}

/* ---------- sources and "how sure is science?" ----------
   Any fact-bearing entry may carry sources: [{title,url,kind,licence} or a string id into the floor's
   "library"], confidence (0-100: the chance the statement is true as worded) and confWhy (one line).
   An entry without them inherits from its unit, mission or station. The old single "source" string also works. */
const SURE=[[97,"settled, measured again and again"],[85,"strong consensus"],[70,"good evidence, but the numbers are uncertain"],[40,"a leading idea, still debated"],[0,"speculative"]];
function srcList(arr){const lib=DATA[cur]?.library||{};return (arr||[]).map(x=>typeof x==="string"?(lib[x]||(/^https?:/.test(x)?{title:x.replace(/^https?:\/\/(www\.)?/,"").split("/")[0],url:x}:{title:x})):x).filter(Boolean)}
function fact(...chain){
  chain=chain.filter(x=>x&&typeof x==="object");
  const conf=chain.find(x=>x.confidence!=null)?.confidence,why=chain.find(x=>x.confWhy)?.confWhy;
  let src=chain.find(x=>x.sources?.length)?.sources;if(!src){const old=chain.find(x=>x.source)?.source;if(old)src=[old]}
  const list=srcList(src);if(conf==null&&!list.length)return "";
  const lab=conf!=null?SURE.find(([t])=>conf>=t)[1]:"";
  return `<details class="tw-fact"><summary>${conf!=null?`<span class="tw-conf"><i style="width:${conf}%"></i></span>How sure is science? <b>${conf}%</b>, ${lab}`:"Where this comes from"}${list.length?` · ${list.length} source${list.length>1?"s":""}`:""}</summary>${why?`<p>${esc(why)}</p>`:""}${list.length?`<ul>${list.map(x=>`<li>${x.url?`<a href="${esc(x.url)}" target="_blank" rel="noopener">${esc(x.title||x.url)}</a>`:esc(x.title)}${x.kind?` <span class="sm">(${esc(x.kind)}${x.licence?", "+esc(x.licence):""})</span>`:""}</li>`).join("")}</ul>`:""}</details>`;
}

/* ---------- crystal diagrams ----------
   A mineral may carry "diagram": {shape, deco, labels:[[text,[x,y,z]]], system, habit, cleavage}.
   Shapes are point clouds; the solid is their convex hull, drawn from a fixed viewpoint, lit from the upper left.
   Anchors are in the shape's own coordinates (y is up, each shape fits in about -1..1). */
const SHAPES=(()=>{
  const ring=(n,r,y,o=0)=>Array.from({length:n},(_,i)=>{const a=(i/n+o)*Math.PI*2;return [r*Math.cos(a),y,r*Math.sin(a)]});
  const box=(a,b,c,f=p=>p)=>[-1,1].flatMap(x=>[-1,1].flatMap(y=>[-1,1].map(z=>f([x*a,y*b,z*c]))));
  const d=1/Math.sqrt(3);
  return {
    cube:()=>box(.6,.6,.6),
    octahedron:()=>[[.85,0,0],[-.85,0,0],[0,.85,0],[0,-.85,0],[0,0,.85],[0,0,-.85]],
    rhombohedron:()=>box(.55,.55,.55,p=>{const k=(p[0]+p[1]+p[2])*d*.45;return [p[0]-k*d,p[1]-k*d,p[2]-k*d]}).map(([x,y,z])=>{const c=Math.cos(.6),s=Math.sin(.6);return [x*c-z*s,y,x*s+z*c]}),
    quartz:()=>[...ring(6,.42,-.85,1/12),...ring(6,.42,.3,1/12),[0,.95,0]],
    barrel:()=>[...ring(6,.28,-.95,1/12),...ring(6,.5,-.45,1/12),...ring(6,.5,.45,1/12),...ring(6,.28,.95,1/12)],
    plate:()=>[...ring(6,.85,-.13,1/12),...ring(6,.85,.13,1/12)],
    book:()=>[...ring(6,.75,-.3,1/12),...ring(6,.75,.3,1/12)],
    blade:()=>box(.32,.85,.1,([x,y,z])=>[x+.28*y,y,z]),
    prism:()=>box(.42,.62,.32,([x,y,z])=>[x,y+(y>0?.22*x:0),z]),
    wedge:()=>[...box(.34,.45,.42),[0,.78,.28],[0,.78,-.28],[0,-.78,.28],[0,-.78,-.28]]
  };
})();
function hull(P){
  const sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],cr=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dt=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
  const C=P.reduce((s,p)=>[s[0]+p[0]/P.length,s[1]+p[1]/P.length,s[2]+p[2]/P.length],[0,0,0]),F=[];
  for(let i=0;i<P.length;i++)for(let j=i+1;j<P.length;j++)for(let k=j+1;k<P.length;k++){
    let n=cr(sub(P[j],P[i]),sub(P[k],P[i]));const L=Math.hypot(...n);if(L<1e-6)continue;n=n.map(v=>v/L);let o=dt(n,P[i]);
    if(dt(n,C)>o){n=n.map(v=>-v);o=-o}
    if(P.some(p=>dt(n,p)>o+1e-6))continue;
    if(F.some(f=>dt(f.n,n)>1-1e-6&&Math.abs(f.o-o)<1e-6))continue;
    const on=P.filter(p=>Math.abs(dt(n,p)-o)<1e-6),c=on.reduce((s,p)=>[s[0]+p[0]/on.length,s[1]+p[1]/on.length,s[2]+p[2]/on.length],[0,0,0]);
    const u=sub(on[0],c),v=cr(n,u);on.sort((a,b)=>Math.atan2(dt(sub(a,c),v),dt(sub(a,c),u))-Math.atan2(dt(sub(b,c),v),dt(sub(b,c),u)));
    F.push({n,o,pts:on,c})}
  return F;
}
function crystalSVG(dg,color,thumb){
  const S=SHAPES[dg.shape];if(!S)return "";const P=S(),F=hull(P);
  const ay=-.55,ax=.38,cy=Math.cos(ay),sy=Math.sin(ay),cx=Math.cos(ax),sx=Math.sin(ax);
  const rot=([x,y,z])=>{const x1=x*cy+z*sy,z1=-x*sy+z*cy;return [x1,y*cx-z1*sx,y*sx+z1*cx]};
  const W=340,H=220,K=86,ox=170,oy=110,pr=p=>{const r=rot(p);return [ox+r[0]*K,oy-r[1]*K]};
  const hex=color&&/^#[0-9a-f]{6}$/i.test(color)?color:"#c8c0b0",rgb=[1,3,5].map(i=>Math.max(78,parseInt(hex.slice(i,i+2),16)));
  const shade=t=>"rgb("+rgb.map(v=>Math.round(t<1?v*t:v+(255-v)*(t-1))).join(",")+")";
  const Lt=[-.45,.75,.5],ln=Math.hypot(...Lt);let o="";
  const vis=F.filter(f=>rot(f.n)[2]>1e-3);
  vis.forEach(f=>{const n=rot(f.n),b=Math.max(0,(n[0]*Lt[0]+n[1]*Lt[1]+n[2]*Lt[2])/ln);
    o+=`<polygon points="${f.pts.map(p=>pr(p).map(v=>v.toFixed(1)).join(",")).join(" ")}" fill="${shade(.55+b*.6)}" stroke="#2a1c16" stroke-width="1.4" stroke-linejoin="round"/>`;
    /* surface lines: growth striations or the edges of thin sheets */
    const lines=(k,m)=>{const vs=f.pts.map(p=>p[k]),lo=Math.min(...vs),hi=Math.max(...vs);for(let i=1;i<m;i++){const lv=lo+(hi-lo)*i/m,seg=[];
      f.pts.forEach((p,j)=>{const q=f.pts[(j+1)%f.pts.length];if((p[k]-lv)*(q[k]-lv)<0){const t=(lv-p[k])/(q[k]-p[k]);seg.push(p.map((v,e)=>v+(q[e]-v)*t))}});
      if(seg.length===2){const[a,c]=seg.map(pr);o+=`<line x1="${a[0].toFixed(1)}" y1="${a[1].toFixed(1)}" x2="${c[0].toFixed(1)}" y2="${c[1].toFixed(1)}" stroke="#2a1c16" stroke-width=".7" opacity=".45"/>`}}};
    const ax3=f.n.map(Math.abs),big=ax3.indexOf(Math.max(...ax3));
    if(dg.deco==="striped-cube")lines([2,0,1][big],6);
    if((dg.deco==="side-lines"||dg.deco==="sheets")&&Math.abs(f.n[1])<.2)lines(1,dg.deco==="sheets"?9:7);
  });
  if(thumb)return `<svg viewBox="${ox-K*1.15} ${oy-K*1.1} ${K*2.3} ${K*2.2}" class="tw-thumb" aria-hidden="true">${o}</svg>`;
  /* labels in two columns with leader lines */
  const FF=vis.slice().sort((a,b)=>rot(b.n)[2]-rot(a.n)[2]);
  const L=(dg.labels||[]).map(([t,a])=>{const p=pr(typeof a==="string"?(a[0]==="f"?FF[+a.slice(2)].c:P[+a.slice(2)]):a);
    const words=t.split(" "),rows=[""];words.forEach(w=>{if((rows[rows.length-1]+" "+w).trim().length>14&&rows[rows.length-1])rows.push(w);else rows[rows.length-1]=(rows[rows.length-1]+" "+w).trim()});
    return {t,p,rows,h:rows.length*14,left:p[0]<ox}});
  ["left","right"].forEach(side=>{const g=L.filter(l=>(side==="left")===l.left).sort((a,b)=>a.p[1]-b.p[1]);let last=4;
    g.forEach(l=>{l.y=Math.max(l.p[1]-l.h/2,last+8);last=l.y+l.h});const over=last-(H-4);if(over>0)g.forEach(l=>l.y-=over);
    g.forEach(l=>{const tx=l.left?4:W-4,ex=l.left?96:W-96,my=l.y+l.h/2-4;
      o+=`<path d="M${ex} ${my.toFixed(1)} L${l.p[0].toFixed(1)} ${l.p[1].toFixed(1)}" stroke="#f5d76e" stroke-width="1.1" fill="none"/><circle cx="${l.p[0].toFixed(1)}" cy="${l.p[1].toFixed(1)}" r="3" fill="#f5d76e" stroke="#2a1c16" stroke-width=".8"/>`+
        `<text y="${(l.y+10).toFixed(1)}" text-anchor="${l.left?"start":"end"}" font-size="13" fill="currentColor" font-family="EB Garamond,Georgia,serif">${l.rows.map((r,i)=>`<tspan x="${tx}" dy="${i?14:0}">${esc(r)}</tspan>`).join("")}</text>`})});
  return `<figure class="tw-xtal"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc((dg.habit||"Crystal")+" diagram")}">${o}</svg><figcaption>${dg.habit?`<b>${esc(dg.habit)}</b>`:""}${dg.system?` · ${esc(dg.system)} crystal system`:""}${dg.cleavage?`<br>Cleavage: ${esc(dg.cleavage)}`:""}</figcaption></figure>`;
}

/* ---------- pixel art: turns any drawing into true pixel art on a grid ----------
   px(svg,w,h,cls,sprite) gives a canvas w x h pixels. The drawing is shrunk to that grid, colours snap to a small
   palette, and sprites get hard edges with a dark outline. Canvases with "px-fit" grow only by whole-number steps,
   so every art pixel stays square and lined up. */
const PXQ=[];
function px(svg,w,h,cls,sprite,label){const i=PXQ.push({svg,sprite})-1;return `<canvas class="px ${cls||""}" width="${w}" height="${h}" data-px="${i}" role="img" aria-label="${esc(label||"")}"></canvas>`}
function pxFit(c){if(!c.classList.contains("px-fit"))return;const W=(c.parentElement&&c.parentElement.clientWidth)||320,k=Math.max(1,Math.floor(W/c.width));c.style.width=c.width*k+"px";c.style.height=c.height*k+"px"}
function pxDraw(c){const q=PXQ[c.dataset.px];c.dataset.done=1;if(!q)return;PXQ[c.dataset.px]=null;const w=c.width,h=c.height;
  const src=q.svg.replace(/^<svg /,`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" `);
  const im=new Image();im.onload=()=>{const x=c.getContext("2d");x.drawImage(im,0,0,w,h);const d=x.getImageData(0,0,w,h),a=d.data;
    for(let i=0;i<a.length;i+=4){a[i+3]=q.sprite?(a[i+3]>110?255:0):255;for(let k=0;k<3;k++)a[i+k]=Math.min(255,Math.round(a[i+k]/32)*32)}
    if(q.sprite){const edge=[];for(let y=0;y<h;y++)for(let X=0;X<w;X++){if(a[(y*w+X)*4+3])continue;
      if([[1,0],[-1,0],[0,1],[0,-1]].some(([dx,dy])=>{const u=X+dx,v=y+dy;return u>=0&&v>=0&&u<w&&v<h&&a[(v*w+u)*4+3]===255}))edge.push((y*w+X)*4)}
      edge.forEach(j=>{a[j]=20;a[j+1]=18;a[j+2]=34;a[j+3]=255})}
    x.putImageData(d,0,0);pxFit(c)};
  im.src="data:image/svg+xml;charset=utf-8,"+encodeURIComponent(src)}
function pxScan(){document.querySelectorAll("canvas.px:not([data-done])").forEach(pxDraw)}
new MutationObserver(pxScan).observe(document.documentElement,{childList:true,subtree:true});
addEventListener("resize",()=>document.querySelectorAll("canvas.px-fit").forEach(pxFit));

/* ---------- pictures drawn in code: probes and worlds ----------
   probeSVG(p) draws a spacecraft from p.look (a preset name, defaults to the probe id) over its destination.
   worldSVG(item) draws a world from item.look (defaults to its name). Both are flat, original drawings. */
const WORLDS={
  mercury:{c:"#9a9086",cr:1},venus:{c:"#e6c98a",band:"#d8b46a"},earth:{c:"#3a78c4",land:"#5d9a4a",cap:1},mars:{c:"#c8623a",cap:1,dark:"#9a4428"},
  jupiter:{c:"#d9a679",bands:["#b9805a","#efd6b0","#a86c48","#f2e0c0"],spot:"#b5452f"},saturn:{c:"#e3cc92",bands:["#cbb07a","#efe0b4"],ring:1},
  uranus:{c:"#9fd8dc",thin:1},neptune:{c:"#4d72d6",bands:["#3f63c4"],spot:"#2b3f8a"},pluto:{c:"#c9a989",heart:1},
  "the moon":{c:"#b9b4ac",cr:1},europa:{c:"#e8dcc4",cracks:1},titan:{c:"#e0a64a",haze:1},
  io:{c:"#e8d35a",cr:1},sun:{c:"#ffcf4a",sun:1},asteroid:{c:"#8c8070",lump:1}
};
function worldDisc(cx,cy,r,key,id){
  const w=WORLDS[key]||{c:"#aaa"};const cl=`<clipPath id="${id}"><circle cx="${cx}" cy="${cy}" r="${r}"/></clipPath>`;let o="",back="";
  if(w.sun)return `<circle cx="${cx}" cy="${cy}" r="${r*1.6}" fill="#ffcf4a" opacity=".18"/><circle cx="${cx}" cy="${cy}" r="${r*1.25}" fill="#ffd866" opacity=".3"/><circle cx="${cx}" cy="${cy}" r="${r}" fill="#ffcf4a"/><circle cx="${cx-r*.3}" cy="${cy-r*.3}" r="${r*.5}" fill="#fff2b0" opacity=".6"/>`;
  if(w.lump)return `<path d="M${cx-r} ${cy} q${r*.2} ${-r*.9} ${r*.9} ${-r*.8} q${r*.9} ${r*.1} ${r*1.1} ${r*.7} q0 ${r*.9} ${-r*.9} ${r*.9} q${-r*.9} 0 ${-r*1.1} ${-r*.8}z" fill="${w.c}" stroke="#3a322a" stroke-width="1"/><circle cx="${cx+r*.2}" cy="${cy-r*.1}" r="${r*.2}" fill="#6e6458"/><circle cx="${cx-r*.4}" cy="${cy+r*.3}" r="${r*.13}" fill="#6e6458"/>`;
  if(w.ring)back=`<ellipse cx="${cx}" cy="${cy}" rx="${r*2.1}" ry="${r*.55}" fill="none" stroke="#d9c38c" stroke-width="${r*.32}" opacity=".85"/><ellipse cx="${cx}" cy="${cy}" rx="${r*1.65}" ry="${r*.42}" fill="none" stroke="#a8925e" stroke-width="${r*.08}"/>`;
  o+=`<circle cx="${cx}" cy="${cy}" r="${r}" fill="${w.c}"/>`;
  (w.bands||[]).forEach((b,i,a)=>{for(let k=-2;k<=2;k++){const y=cy+(k*a.length+i)*r/(a.length*2.6);o+=`<rect x="${cx-r}" y="${y.toFixed(1)}" width="${2*r}" height="${(r/(a.length*5)).toFixed(1)}" fill="${b}"/>`}});
  if(w.band)o+=`<path d="M${cx-r} ${cy-r*.2} q${r} ${r*.3} ${2*r} 0" stroke="${w.band}" stroke-width="${r*.25}" fill="none"/>`;
  if(w.spot)o+=`<ellipse cx="${cx+r*.35}" cy="${cy+r*.3}" rx="${r*.22}" ry="${r*.13}" fill="${w.spot}"/>`;
  if(w.land)o+=`<path d="M${cx-r*.6} ${cy-r*.5} q${r*.4} ${-r*.2} ${r*.6} ${r*.2} q${-r*.1} ${r*.5} ${-r*.5} ${r*.6} q${-r*.3} ${-r*.3} ${-r*.1} ${-r*.8}z M${cx+r*.2} ${cy+r*.1} q${r*.5} ${-r*.1} ${r*.5} ${r*.4} q${-r*.2} ${r*.4} ${-r*.5} ${r*.2}z" fill="${w.land}"/>`;
  if(w.dark)o+=`<path d="M${cx-r*.7} ${cy+r*.1} q${r*.6} ${-r*.3} ${r*1.3} ${r*.1}" stroke="${w.dark}" stroke-width="${r*.18}" fill="none"/>`;
  if(w.cap)o+=`<ellipse cx="${cx}" cy="${cy-r*.93}" rx="${r*.45}" ry="${r*.16}" fill="#f4f6fa"/>`;
  if(w.cr)[[-.4,-.3,.16],[.3,.2,.22],[.1,-.5,.1],[-.2,.45,.12]].forEach(([x,y,s])=>o+=`<circle cx="${cx+x*r}" cy="${cy+y*r}" r="${s*r}" fill="#000" opacity=".16"/>`);
  if(w.heart)o+=`<path d="M${cx+r*.05} ${cy+r*.55} l${-r*.45} ${-r*.45} a${r*.22} ${r*.22} 0 0 1 ${r*.45} ${-r*.2} a${r*.22} ${r*.22} 0 0 1 ${r*.45} ${r*.2}z" fill="#f2e4cc"/>`;
  if(w.cracks)o+=`<path d="M${cx-r} ${cy-r*.3} l${r*.8} ${r*.5} l${r*1.2} ${-r*.2} M${cx-r*.5} ${cy+r*.7} l${r*.6} ${-r*.9} l${r*.9} ${r*.4}" stroke="#b46a48" stroke-width="${r*.06}" fill="none"/>`;
  if(w.haze)o+=`<circle cx="${cx}" cy="${cy}" r="${r*1.06}" fill="none" stroke="#f0c070" stroke-width="${r*.12}" opacity=".5"/>`;
  if(w.thin)o+=`<ellipse cx="${cx}" cy="${cy}" rx="${r*.25}" ry="${r*1.35}" fill="none" stroke="#cfeef0" stroke-width="${r*.05}" opacity=".7"/>`;
  const shade=`<circle cx="${cx+r*.35}" cy="${cy+r*.3}" r="${r*1.05}" fill="#000" opacity=".28" clip-path="url(#${id}s)"/>`;
  return `<defs>${cl}<clipPath id="${id}s"><circle cx="${cx}" cy="${cy}" r="${r}"/></clipPath><radialGradient id="${id}g" cx=".35" cy=".3" r=".8"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".5"/></radialGradient></defs>${back}<g clip-path="url(#${id})">${o}</g><circle cx="${cx}" cy="${cy}" r="${r}" fill="url(#${id}g)"/>${w.ring?`<path d="M${cx-r*2.1} ${cy} a${r*2.1} ${r*.55} 0 0 0 ${r*4.2} 0" fill="none" stroke="#d9c38c" stroke-width="${r*.32}" opacity=".85"/>`:""}`;
}
let artN=0;
function stars(w,h,n,s){let o="",x=s;const r=()=>(x=(x*9301+49297)%233280)/233280;for(let i=0;i<n;i++)o+=`<circle cx="${(r()*w).toFixed(1)}" cy="${(r()*h).toFixed(1)}" r="${(r()*.9+.3).toFixed(2)}" fill="#e8ecff" opacity="${(r()*.6+.3).toFixed(2)}"/>`;return o}
function worldSVG(item,big){const key=(item.look||item.name).toLowerCase(),id="w"+(artN++);
  return big?px(`<svg viewBox="0 0 320 150"><rect width="320" height="150" fill="#0d1026"/>${stars(320,150,40,key.length*7)}${worldDisc(160,75,WORLDS[key]?.ring?36:52,key,id)}</svg>`,160,75,"tw-art px-fit",0,item.name)
    :px(`<svg viewBox="0 0 60 60">${worldDisc(30,30,WORLDS[key]?.ring?13:20,key,id)}</svg>`,30,30,"tw-thumb tw-thumb-sq",1)}
/* spacecraft parts, in a 100x70 box centred on (50,35) */
const PART={
  dish:(x,y,r)=>`<path d="M${x-r} ${y} q${r} ${r*.7} ${2*r} 0z" fill="#eef0f2" stroke="#3a3f48" stroke-width="1"/><line x1="${x}" y1="${y+r*.35}" x2="${x}" y2="${y-r*.5}" stroke="#3a3f48" stroke-width="1.2"/>`,
  bus:(x,y,w,h,c="#d9a441")=>`<rect x="${x-w/2}" y="${y-h/2}" width="${w}" height="${h}" fill="${c}" stroke="#3a2a10" stroke-width="1"/><path d="M${x-w/2} ${y-h/2+2} h${w}" stroke="#fff4c8" stroke-width=".8" opacity=".6"/>`,
  wing:(x,y,w,h,n=4)=>{let o=`<rect x="${x}" y="${y-h/2}" width="${w}" height="${h}" fill="#26407a" stroke="#c9d3f0" stroke-width=".8"/>`;for(let i=1;i<n;i++)o+=`<line x1="${x+w*i/n}" y1="${y-h/2}" x2="${x+w*i/n}" y2="${y+h/2}" stroke="#7d94cf" stroke-width=".6"/>`;return o},
  boom:(x1,y1,x2,y2)=>`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#c9ccd2" stroke-width="1.2"/>`,
  rtg:(x,y)=>`<rect x="${x-3}" y="${y-6}" width="6" height="12" rx="2" fill="#5a5f68" stroke="#2a2d33"/>`,
  round:(x,y,r)=>{let o=`<circle cx="${x}" cy="${y}" r="${r}" fill="#26407a" stroke="#c9d3f0" stroke-width=".8"/>`;for(let i=0;i<6;i++){const a=i*Math.PI/3;o+=`<line x1="${x}" y1="${y}" x2="${(x+r*Math.cos(a)).toFixed(1)}" y2="${(y+r*Math.sin(a)).toFixed(1)}" stroke="#7d94cf" stroke-width=".6"/>`}return o},
  wheel:(x,y)=>`<circle cx="${x}" cy="${y}" r="5" fill="#2a2d33" stroke="#8a8f98" stroke-width="1"/>`
};
const LOOKS={
  voyager:()=>PART.boom(50,38,92,30)+PART.boom(50,38,14,52)+PART.rtg(18,51)+PART.bus(50,40,14,8)+PART.dish(50,30,20),
  "new-horizons":()=>PART.boom(46,42,22,50)+PART.rtg(22,50)+`<path d="M36 50 L64 50 L56 34 L44 34z" fill="#d9a441" stroke="#3a2a10"/>`+PART.dish(50,30,12),
  parker:()=>PART.wing(56,38,10,6,2)+PART.wing(34,38,10,6,2)+PART.bus(50,42,12,14,"#c9ccd2")+`<rect x="30" y="18" width="40" height="7" rx="2" fill="#f4f4f0" stroke="#3a3f48"/><rect x="30" y="18" width="40" height="2" fill="#ffd27a"/>`,
  jwst:()=>{let o=`<path d="M12 56 L50 44 L88 56 L50 64z" fill="#b98ad0" stroke="#5a3a70"/><path d="M18 56 L50 47 L82 56" stroke="#e0c8f0" fill="none"/>`;
    [[0,0],[1,0],[-1,0],[.5,-.87],[-.5,-.87],[.5,.87],[-.5,.87],[1.5,-.87],[-1.5,-.87],[1.5,.87],[-1.5,.87],[0,-1.73],[1,-1.73],[-1,-1.73],[0,1.73]].forEach(([a,b])=>{const x=50+a*8,y=26+b*8*.95;o+=`<path d="M${x-4.6} ${y} l2.3 -4 h4.6 l2.3 4 l-2.3 4 h-4.6z" fill="#e8b23c" stroke="#8a6010" stroke-width=".6"/>`});return o+PART.boom(50,26,50,44)},
  rover:(c="#e8e4dc")=>[28,46,64].map(x=>PART.wheel(x+4,54)).join("")+`<rect x="26" y="38" width="50" height="11" fill="${c}" stroke="#3a3f48"/><line x1="66" y1="38" x2="66" y2="20" stroke="#3a3f48" stroke-width="2"/><rect x="61" y="15" width="11" height="6" fill="${c}" stroke="#3a3f48"/><circle cx="70" cy="18" r="1.4" fill="#2a6ad0"/><path d="M28 42 l-8 6 l-4 -6" stroke="#3a3f48" stroke-width="1.6" fill="none"/>`+PART.rtg(30,34),
  "europa-clipper":()=>PART.wing(4,38,34,10,6)+PART.wing(62,38,34,10,6)+PART.bus(50,40,14,18,"#c9ccd2")+PART.dish(50,28,10),
  juice:()=>PART.wing(4,34,34,8,5)+PART.wing(62,34,34,8,5)+PART.wing(4,44,34,8,5)+PART.wing(62,44,34,8,5)+PART.bus(50,40,12,18)+PART.dish(50,28,9),
  lucy:()=>PART.round(22,38,17)+PART.round(78,38,17)+PART.boom(39,38,61,38)+PART.bus(50,40,12,12)+PART.dish(50,30,9),
  psyche:()=>`<g transform="rotate(30 50 38)">${PART.wing(4,38,32,9,5)+PART.wing(64,38,32,9,5)}</g>`+`<g transform="rotate(-30 50 38)">${PART.wing(4,38,32,9,5)+PART.wing(64,38,32,9,5)}</g>`+PART.bus(50,38,14,14,"#c9ccd2"),
  bepicolombo:()=>PART.wing(56,30,40,8,6)+PART.bus(50,28,14,10,"#d9a441")+PART.bus(50,40,16,12,"#c9ccd2")+PART.bus(50,52,12,10,"#9aa0a8"),
  hera:()=>PART.wing(8,38,30,9,4)+PART.wing(62,38,30,9,4)+PART.bus(50,40,14,14)+PART.dish(50,30,8)+`<rect x="80" y="18" width="5" height="5" fill="#c9ccd2"/><rect x="14" y="56" width="5" height="5" fill="#c9ccd2"/>`,
  "osiris-apex":()=>PART.wing(8,34,30,9,4)+PART.wing(62,34,30,9,4)+PART.bus(50,36,14,14)+PART.dish(50,26,8)+`<path d="M52 43 l10 14" stroke="#c9ccd2" stroke-width="1.6"/><circle cx="62" cy="58" r="2.4" fill="#c9ccd2"/>`
};
Object.assign(LOOKS,{
  orbiter:(c="#d9a441")=>PART.wing(6,38,30,9,4)+PART.wing(64,38,30,9,4)+PART.bus(50,40,14,14,c)+PART.dish(50,28,11),
  juno:()=>[0,120,240].map(r=>`<g transform="rotate(${r} 50 36)">${PART.wing(57,36,38,8,6)}</g>`).join("")+PART.bus(50,36,13,13,"#c9ccd2")+PART.dish(50,31,7),
  mro:()=>PART.wing(4,44,30,9,4)+PART.wing(66,44,30,9,4)+PART.bus(50,46,12,14,"#c9ccd2")+PART.dish(50,30,18),
  "solar-orbiter":()=>PART.wing(4,42,30,7,4)+PART.wing(66,42,30,7,4)+PART.bus(50,44,16,14,"#d9a441")+`<rect x="34" y="14" width="32" height="22" fill="#2a2a2e" stroke="#8a8f98"/><path d="M50 46 v14" stroke="#c9ccd2" stroke-width="1.4"/>`,
  soho:()=>PART.wing(6,42,28,10,4)+PART.wing(66,42,28,10,4)+PART.bus(50,34,22,14,"#e8e4dc")+PART.bus(50,48,16,12,"#d9a441"),
  hayabusa2:()=>PART.wing(8,38,30,13,3)+PART.wing(62,38,30,13,3)+PART.bus(50,40,14,16,"#d9a441")+`<rect x="43" y="26" width="14" height="4" fill="#eef0f2" stroke="#3a3f48"/><path d="M50 48 v12" stroke="#c9ccd2" stroke-width="2.4"/>`,
  sampler:()=>LOOKS.orbiter("#e0c070")+`<path d="M50 47 l6 13" stroke="#c9ccd2" stroke-width="2"/><circle cx="56" cy="60" r="2.4" fill="#c9ccd2"/>`,
  twins:()=>`<g transform="translate(-14 -10) scale(.62) translate(30 20)">${LOOKS.orbiter("#2a6ad0")}</g><g transform="translate(26 14) scale(.62) translate(30 20)">${LOOKS.orbiter("#d9a441")}</g>`,
  lander:()=>LOOKS.orbiter("#e8e4dc")+`<path d="M44 47 l-6 12 M56 47 l6 12" stroke="#c9ccd2" stroke-width="1.6"/>`,
  roman:()=>PART.wing(20,54,60,9,6)+`<rect x="38" y="12" width="24" height="38" rx="3" fill="#e8e4dc" stroke="#3a3f48"/><ellipse cx="50" cy="13" rx="12" ry="3.5" fill="#2a2d33"/>`,
  euclid:()=>`<rect x="64" y="10" width="8" height="48" fill="#26407a" stroke="#c9d3f0"/><rect x="40" y="16" width="22" height="34" rx="3" fill="#c9ccd2" stroke="#3a3f48"/><ellipse cx="51" cy="17" rx="11" ry="3" fill="#2a2d33"/>`+PART.bus(51,54,20,8,"#d9a441")
});
const PROBE_LOOK={"voyager-1":"voyager","voyager-2":"voyager",curiosity:"rover",perseverance:"rover","parker-solar-probe":"parker","mars-express":"orbiter",tgo:"orbiter",hope:"orbiter","tianwen-1":"orbiter",lro:"orbiter","mars-odyssey":"orbiter",maven:"orbiter","tianwen-2":"sampler",escapade:"twins",mmx:"lander"};
const DEST_WORLD={"The Sun":"sun","The inner planets":"mercury","Mars":"mars","Asteroids":"asteroid","Jupiter and the outer planets":"jupiter","Beyond the planets":"","Space telescopes":"","The Moon":"the moon"};
function probeSVG(p,big){
  const look=p.look||PROBE_LOOK[p.id]||p.id,f=LOOKS[look]||LOOKS.orbiter;const id="p"+(artN++),wk=p.seeWorld!=null?p.seeWorld:(p.world||DEST_WORLD[p.dest]||"");
  const craft=look==="rover"?f(p.id==="perseverance"?"#f2efe8":"#d8d0c0"):f();
  if(!big)return px(`<svg viewBox="0 0 100 70">${craft}</svg>`,40,28,"tw-thumb",1);
  const ground=look==="rover"?`<rect y="118" width="320" height="32" fill="#b8562e"/><rect y="118" width="320" height="3" fill="#d87a4a"/>`:"";
  return px(`<svg viewBox="0 0 320 150"><rect width="320" height="150" fill="${look==="rover"?"#d9a07a":"#0d1026"}"/>${look==="rover"?"":stars(320,150,46,p.id.length*13)}${wk&&look!=="rover"?worldDisc(262,40,wk==="sun"?30:24,wk,id):""}${ground}<g transform="translate(${look==="rover"?70:60} ${look==="rover"?10:4}) scale(${look==="rover"?1.9:2})">${craft}</g></svg>`,160,75,"tw-art px-fit",0,"Pixel drawing of "+p.name)}

/* ---------- station kinds (reusable by any floor) ---------- */
const shuffle=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
function ask(box,q,opts,ans,why,onDone,fx){
  box.innerHTML=`<p><b>${esc(q)}</b></p><div class="tw-opts">${opts.map((o,i)=>`<button class="tw-opt" data-i="${i}">${esc(o)}</button>`).join("")}</div><p class="tw-msg"></p>`;
  let tries=0,done=false;
  box.querySelectorAll(".tw-opt").forEach(b=>b.onclick=()=>{if(done)return;const i=+b.dataset.i,m=box.querySelector(".tw-msg");tries++;
    if(i===ans){done=true;b.classList.add("ok");m.textContent=(tries===1?"Right! ":"Yes, that's it. ")+(why||"");if(fx)m.insertAdjacentHTML("afterend",fx);onDone&&onDone(tries===1)}
    else{b.classList.add("no");m.textContent="Not quite. Try another."}});
}
/* A real photo of a real specimen, with the credit its licence asks for. */
function photoHTML(p){if(!p)return"";return `<figure class="tw-photo"><img src="${esc(p.file)}" alt="A real specimen, unnamed until you test it" loading="lazy"><figcaption>Photo: ${esc(p.author)}, <a href="${esc(p.url)}" target="_blank" rel="noopener">${esc(p.licence)}</a> (Wikimedia Commons)</figcaption></figure>`}
const KINDS={
  /* lesson units: read a few cards, then one check question. Good for the Study Alcove of any floor. */
  lessons(w,s){
    const ds=doneSet(cur);
    w.innerHTML=`<p class="tw-lbl">${esc(s.title)}</p><p class="sm">${esc(s.intro||"No timer here. Read at your own pace.")}</p>${byCourse(s.units,(u,i)=>`<button class="tw-opt" data-i="${i}">${ds["L:"+u.id]?"✦ ":""}${esc(u.title)}${u.level?` <span class="sm">· ${esc(u.level)}</span>`:""}</button>`,u=>"L:"+u.id)}`;
    w.querySelectorAll(".tw-opt").forEach(b=>b.onclick=()=>unit(w,s,s.units[+b.dataset.i]));
  },
  /* a quiz round of 5, favouring questions you have missed or not seen (simple spaced repetition) */
  quiz(w,s,crs){
    const box=T().box[cur]||(T().box[cur]={}),C=(DATA[cur].courses||[]).filter(c=>s.questions.some(q=>q.course===c.id));
    if(C.length&&crs===undefined){w.innerHTML=`<p class="tw-lbl">${esc(s.title)}</p><p class="sm">Practise one course at a time, or mix them all as review.</p><div class="tw-opts"><button class="tw-opt" data-c="">Mixed review · all courses</button>${C.map(c=>`<button class="tw-opt" data-c="${esc(c.id)}">${esc(c.id)} · ${esc(c.name)} <span class="sm">· ${s.questions.filter(q=>q.course===c.id).length} questions</span></button>`).join("")}</div>`;
      w.querySelectorAll("[data-c]").forEach(b=>b.onclick=()=>KINDS.quiz(w,s,b.dataset.c));return}
    const pool=s.questions.map((q,i)=>({q,i,b:box[i]??-1})).filter(x=>!crs||x.q.course===crs).sort((a,b)=>a.b-b.b||Math.random()-.5).slice(0,5);
    let n=0,right=0;
    const next=()=>{if(n>=pool.length){w.innerHTML=`<p class="tw-lbl">${esc(s.title)}</p><h3>${right} of ${pool.length} right</h3><p class="sm">Missed ones come back sooner next round.</p><div class="tw-chips"><button class="tw-opt" id="twAgain">Another round</button>${C.length?`<button class="tw-opt" id="twPickC">Pick a course</button>`:""}</div>`;$("#twAgain").onclick=()=>KINDS.quiz(w,s,crs);if(C.length)$("#twPickC").onclick=()=>KINDS.quiz(w,s);return}
      const {q,i}=pool[n];const order=shuffle(q.a.map((t,k)=>({t,k})));
      w.innerHTML=`<p class="tw-lbl">${esc(s.title)} · ${crs?esc(crs)+" · ":""}${n+1} of ${pool.length}${q.topic?" · "+esc(q.topic):""}</p><div id="twQ"></div>`;
      ask($("#twQ"),q.q,order.map(o=>o.t),order.findIndex(o=>o.k===q.ok),q.why,first=>{box[i]=first?(box[i]>0?box[i]+1:1):0;if(first){right++;award(cur,2,3)}else L.save();
        $("#twQ").insertAdjacentHTML("beforeend",`<button class="tw-opt" id="twNext">${n+1<pool.length?"Next question":"See my score"}</button>`);$("#twNext").onclick=()=>{n++;next()}},fact(q,s))};
    next();
  },
  /* identify: a mystery item and a clue. Guess first, then run the tests, then see if you were right. */
  identify(w,s){
    const c=s.cases[Math.floor(Math.random()*s.cases.length)],item=s.items.find(x=>x.name===c.item);
    const others=shuffle(s.items.filter(x=>x!==item)).slice(0,3),choices=shuffle([item,...others]);
    w.innerHTML=`<p class="tw-lbl">${esc(s.title)} · mystery ${esc(s.noun||"specimen")}</p><h3>${esc(c.clue)}</h3>${photoHTML(s.photos&&s.photos[item.name])}<p>Make your guess first, then test it.</p>
    <div class="tw-opts" id="twG">${choices.map(x=>`<button class="tw-opt" data-n="${esc(x.name)}">${esc(x.name)}</button>`).join("")}</div><div id="twTests"></div><div id="twLog"></div><p class="tw-msg" id="twM"></p>`;
    let guess=null;const ran=new Set();
    w.querySelectorAll("#twG .tw-opt").forEach(b=>b.onclick=()=>{if(guess)return;guess=b.dataset.n;b.classList.add("pick");
      $("#twTests").innerHTML=`<p style="margin-top:12px"><b>${esc(s.testsLabel||"Lab stations")}:</b></p><div class="tw-chips">${s.tests.map(t=>`<button class="tw-opt" data-k="${t.key}">${esc(t.label)}</button>`).join("")}</div>`;
      $("#twTests").querySelectorAll(".tw-opt").forEach(t=>t.onclick=()=>{const k=t.dataset.k;if(ran.has(k))return;ran.add(k);t.classList.add("on");
        $("#twLog").insertAdjacentHTML("beforeend",`<div class="tw-log"><b>${esc(s.tests.find(x=>x.key===k).label)}.</b> ${esc(item.props[k]||"No result.")}</div>`);
        if(ran.size===s.tests.length){const ok=guess===item.name;$("#twM").textContent=(ok?`Your guess was right: ${item.name}. `:`It's ${item.name}, not ${guess}. `)+(item.note||"");
          award(cur,ok?5:2,ok?6:2);const d=doneSet(cur);d["I:"+item.name]=1;$("#twM").insertAdjacentHTML("afterend",(item.diagram?crystalSVG(item.diagram,item.color):PICS.organ.big(item))+fact(item,s));
          $("#twM").insertAdjacentHTML("afterend",`<button class="tw-opt" id="twNext" style="margin-top:8px">Next ${esc(s.noun||"specimen")}</button>`);$("#twNext").onclick=()=>KINDS.identify(w,s)}})});
  },
  /* reference cards (a cabinet, an atlas): tap an item to see all its properties */
  cabinet(w,s){
    w.innerHTML=`<p class="tw-lbl">${esc(s.title)}</p><p class="sm">${esc(s.intro||"")}</p>${s.art==="world"?byCourse(s.items,(x,i)=>`<button class="tw-opt" data-i="${i}">${worldSVG(x)}${esc(x.name)}</button>`,null,"tw-tiles"):byCourse(s.items,(x,i)=>`<button class="tw-opt" data-i="${i}">${x.color?`<span style="display:inline-block;width:11px;height:11px;background:${x.color};transform:rotate(45deg);margin-right:8px"></span>`:""}${esc(x.name)}</button>`,null,"tw-chips")}<div id="twCab"></div>`;
    w.querySelectorAll(".tw-opt").forEach(b=>b.onclick=()=>{w.querySelectorAll(".tw-opt").forEach(c=>c.classList.toggle("on",c===b));const x=s.items[+b.dataset.i];
      $("#twCab").innerHTML=`<h3 style="margin-top:12px">${esc(x.name)}</h3>${s.art==="world"?worldSVG(x,1):""}${x.diagram?crystalSVG(x.diagram,x.color)+fact(x.diagram,x,s):""}<dl class="tw-stats">${s.fields.map(f=>`<dt>${esc(f.label)}</dt><dd>${esc(x.props[f.key]||"·")}</dd>`).join("")}</dl><p class="sm">${esc(x.note||"")}</p>${fact(x,s)}`});
  },
  /* the scientist's loop: hypothesis, readings before the clock runs out, verdict */
  mission(w,s){
    w.innerHTML=`<p class="tw-lbl">${esc(s.title)}</p><p class="sm">${esc(s.intro||"")}</p>${byCourse(s.missions,(m,i)=>`<button class="tw-opt" data-i="${i}">${doneSet(cur)["M:"+m.id]?"✦ ":""}${esc(m.target)}${m.level?` <span class="sm">· ${esc(m.level)}</span>`:""}</button>`,m=>"M:"+m.id)}`;
    w.querySelectorAll(".tw-opt").forEach(b=>b.onclick=()=>runMission(w,s,s.missions[+b.dataset.i]));
  },
  /* star map: tap the named stars; lines and names appear as you find them */
  sky(w,s){
    w.innerHTML=`<p class="tw-lbl">${esc(s.title)}</p><p class="sm">${esc(s.intro||"")}</p>${byCourse(s.sets,(c,i)=>`<button class="tw-opt" data-i="${i}">${doneSet(cur)["S:"+c.name]?"✦ ":""}${esc(c.name)} <span class="sm">· ${esc(c.when)}</span></button>`,c=>"S:"+c.name)}`;
    w.querySelectorAll(".tw-opt").forEach(b=>b.onclick=()=>runSky(w,s,s.sets[+b.dataset.i]));
  },
  /* space probes: a map of the solar system to explore. Travel to a place, meet the probes there, and see through their eyes.
     Each probe has three levels (simple, more, expert) and a "right now" note with its date and sources. */
  probes(w,s){
    const ST={"active":["working now",0],"en route":["on the way",0],"extended mission":["extended mission",1],"silent but tracked":["silent, still tracked",2],"mission ended":["mission ended",4]};
    const items=(s.items||[]).slice().sort((a,b)=>(ST[a.status]?.[1]??3)-(ST[b.status]?.[1]??3));
    const lg=au=>Math.log2(1+au*2),R=au=>au?16+15.5*lg(au):0;
    const PL=[["sun","The Sun",0,0,"sun"],["mercury","Mercury",.39,-50,"mercury"],["venus","Venus",.72,55,"venus"],["earth","Earth and its neighbours",1,-28,"earth",["earth","moon","l1","l2"]],["mars","Mars",1.52,32,"mars"],["asteroids","Asteroids",2.7,-18,"asteroid"],["jupiter","Jupiter",5.2,22,"jupiter"],["saturn","Saturn",9.5,-14,"saturn"],["uranus","Uranus",19.2,10,"uranus"],["neptune","Neptune",30.1,-8,"neptune"],["kuiper","Kuiper belt",55,8,"pluto"],["interstellar","Interstellar space",150,-4,""]]
      .map(([id,name,au,ang,world,inc])=>{const r=R(au),t=ang*Math.PI/180;return {id,name,au,world,inc:inc||[id],x:8+r*Math.cos(t),y:50+r*.55*Math.sin(t)}});
    const here=P=>items.filter(p=>P.inc.includes(p.place));
    const pal=d=>doneSet(cur)["P:"+d]?"✦ ":"";
    const chip=p=>`<button class="tw-opt" data-id="${esc(p.id)}">${probeSVG(p)}${pal(p.id)}${esc(p.name)}<span class="sm">${esc((p.enroute&&p.status!=="en route"?"on the way · ":"")+(ST[p.status]?.[0]||p.status||""))}</span></button>`;
    const mapSVG=()=>{let o=`<svg viewBox="0 0 160 100"><rect width="160" height="100" fill="#0b0e22"/>${stars(160,100,60,7)}`;
      PL.forEach(P=>{if(P.au&&P.id!=="interstellar"&&P.id!=="kuiper"&&P.id!=="asteroids")o+=`<ellipse cx="8" cy="50" rx="${R(P.au).toFixed(1)}" ry="${(R(P.au)*.55).toFixed(1)}" fill="none" stroke="#3c4a7a" stroke-width=".7"/>`});
      o+=`<ellipse cx="8" cy="50" rx="${R(2.7)}" ry="${R(2.7)*.55}" fill="none" stroke="#8a7a66" stroke-width="2.2" stroke-dasharray="1 1.4" opacity=".8"/><ellipse cx="8" cy="50" rx="${R(55)}" ry="${R(55)*.55}" fill="none" stroke="#6a7aa0" stroke-width="3" stroke-dasharray="1 2" opacity=".6"/><ellipse cx="8" cy="50" rx="${R(120)}" ry="${R(120)*.55}" fill="none" stroke="#5aa0c8" stroke-width=".8" stroke-dasharray="3 2"/>`;
      PL.forEach((P,n)=>{if(P.world&&P.id!=="asteroids"&&P.id!=="kuiper")o+=worldDisc(P.x,P.y,P.id==="sun"?7:P.id==="jupiter"?4.2:P.id==="saturn"?3.2:2.6,P.world,"m"+n+artN)});
      PL.forEach(P=>{if(here(P).some(p=>p.status!=="mission ended"))o+=`<rect x="${(P.x-1).toFixed(0)}" y="${(P.y-7).toFixed(0)}" width="2" height="2" fill="#7dffb0"/>`});
      return o+`</svg>`};
    const mapView=()=>{
      w.innerHTML=`<p class="tw-lbl">${esc(s.title)}</p><p class="sm">Probes are our eyes in space. Tap a place to travel there, then look through each probe's eyes.</p>
      <div class="tw-seg"><button class="on">Map</button><button id="twList">All probes</button></div>
      <div class="tw-map" id="twMap">${px(mapSVG(),160,100,"px-fit",0,"Pixel map of the solar system")}${PL.filter(P=>here(P).length).map(P=>`<button class="tw-pin" data-pl="${P.id}" style="left:${Math.min(94,P.x/160*100).toFixed(1)}%;top:${(P.y/100*100).toFixed(1)}%" aria-label="${esc(P.name)}"><b>${here(P).filter(p=>p.status!=="mission ended").length}</b></button>`).join("")}<span class="tw-ship" id="twShip"></span></div>
      <p class="sm" style="margin-top:4px">Distances are squeezed: each ring outward is much farther than it looks. The blue dashed ring is the edge of the Sun's bubble.</p>
      <div class="tw-chips">${PL.filter(P=>here(P).length).map(P=>`<button class="tw-opt" data-pl="${P.id}">${esc(P.name)} · ${here(P).length}</button>`).join("")}</div><div id="twPr"></div>`;
      w.querySelectorAll("[data-pl]").forEach(b=>b.onclick=()=>travel(PL.find(P=>P.id===b.dataset.pl)));
      $("#twList").onclick=listView};
    const listView=()=>{const D=s.destinations||[],heads=[...D,...new Set(items.map(p=>p.dest).filter(x=>!D.includes(x)))];
      w.innerHTML=`<p class="tw-lbl">${esc(s.title)}</p><p class="sm">${esc(s.intro||"")}</p><div class="tw-seg"><button id="twMapB">Map</button><button class="on">All probes</button></div>${heads.map(k=>{const g=items.filter(p=>p.dest===k);return g.length?`<h3 style="margin-top:12px">${esc(k)}</h3><div class="tw-tiles">${g.map(chip).join("")}</div>`:""}).join("")}<div id="twPr"></div>`;
      $("#twMapB").onclick=mapView;w.querySelectorAll("[data-id]").forEach(b=>b.onclick=()=>probe(items.find(x=>x.id===b.dataset.id)))};
    const travel=P=>{const sh=$("#twShip"),E=PL.find(x=>x.id==="earth");if(sh&&!matchMedia("(prefers-reduced-motion: reduce)").matches){sh.style.transition="none";sh.style.left=E.x/1.6+"%";sh.style.top=E.y+"%";sh.style.opacity=1;sh.offsetWidth;sh.style.transition="left .9s ease-in-out,top .9s ease-in-out";sh.style.left=P.x/1.6+"%";sh.style.top=P.y+"%";setTimeout(()=>{sh.style.opacity=0;place(P)},950)}else place(P)};
    const place=P=>{const g=here(P),act=g.filter(p=>!p.enroute&&p.status!=="mission ended"),way=g.filter(p=>p.enroute),gone=g.filter(p=>p.status==="mission ended");
      const big=P.world?worldDisc(P.id==="sun"?150:120,75,P.id==="sun"?60:P.id==="asteroids"?34:48,P.world,"pl"+artN++):"";
      const extra=P.id==="earth"?worldDisc(206,40,11,"the moon","mo"+artN++):"";
      const crafts=act.slice(0,6).map((p,n)=>{const f=LOOKS[p.look||PROBE_LOOK[p.id]||p.id]||LOOKS.orbiter,c=(PROBE_LOOK[p.id]||p.id)==="rover";const pos=[[214,70],[30,20],[236,100],[24,96],[210,10],[60,112]][n];return c?"":`<g transform="translate(${pos[0]} ${pos[1]}) scale(.6)">${f()}</g>`}).join("");
      $("#twPr").innerHTML=`<h3 style="margin-top:14px">${esc(P.name)}</h3>${px(`<svg viewBox="0 0 320 150"><rect width="320" height="150" fill="#0b0e22"/>${stars(320,150,50,P.id.length*11)}${big}${extra}${crafts}</svg>`,160,75,"tw-art px-fit",0,"Pixel view of "+P.name)}
        <p class="sm">${act.length} working here${way.length?`, ${way.length} on the way`:""}${gone.length?`, ${gone.length} recently ended`:""}. Tap a probe to see through its eyes.</p>
        ${act.length?`<div class="tw-tiles">${act.map(chip).join("")}</div>`:""}${way.length?`<p style="margin-top:8px"><b>On the way here</b></p><div class="tw-tiles">${way.map(chip).join("")}</div>`:""}${gone.length?`<p style="margin-top:8px"><b>Recently ended</b></p><div class="tw-tiles">${gone.map(chip).join("")}</div>`:""}<div id="twEye"></div>`;
      $("#twPr").querySelectorAll("[data-id]").forEach(b=>b.onclick=()=>probe(items.find(x=>x.id===b.dataset.id),"#twEye"));
      $("#twPr").scrollIntoView({behavior:"smooth",block:"start"})};
    const LV=[["simple","Simple"],["more","More"],["expert","Expert"]];
    const probe=(p,into="#twPr")=>{const box=$(into);let lv=T().probeLv||"more";
      const row=(l,v)=>v?`<dt>${esc(l)}</dt><dd>${esc(v)}</dd>`:"";const F=p.findings||[],fd=f=>`<div class="tw-log">${esc(f.text)}${fact(f,p)}</div>`;
      const now=p.now?`<div class="tw-now"><p class="tw-lbl" style="margin:0">Right now · checked ${esc(p.statusAsOf||p.now.asOf||"")}</p><p style="margin:4px 0 0">${esc(p.now.text)}</p>${fact(p.now)}</div>`:"";
      const eye=p.photo?`<figure class="tw-photo tw-photo-pr"><img src="${esc(p.photo.file)}" alt="${esc(p.photo.alt||"Picture taken by "+p.name)}" loading="lazy"><figcaption>${esc(p.photo.caption||"")} Image: ${esc(p.photo.author)}, <a href="${esc(p.photo.url)}" target="_blank" rel="noopener">${esc(p.photo.licence)}</a></figcaption></figure>`:probeSVG(p,1);
      const body=()=>lv==="simple"?`<p style="font-size:19px">${esc(p.kid||p.goal||"")}</p>${now}`
        :lv==="more"?`${now}<p style="margin-top:8px"><b>Where:</b> ${esc(p.where||"")}</p>${p.goal?`<p class="sm">${esc(p.goal)}</p>`:""}${F.length?`<p style="margin-top:10px"><b>Best finds</b></p>${F.map(fd).join("")}`:""}${p.next?`<p style="margin-top:8px"><b>What's next:</b> ${esc(p.next)}</p>`:""}`
        :`${now}<dl class="tw-stats">${row("Agency",p.agency)}${row("Launched",p.launched)}${row("Target",p.target)}${row("Status",(p.status||"")+(p.statusAsOf?" (as of "+p.statusAsOf+")":""))}${(p.expert||[]).map(([k,v])=>row(k,v)).join("")}</dl>${F.map(fd).join("")}${fact({sources:p.sources})}`;
      const draw=()=>{box.innerHTML=`<h3 style="margin-top:14px">${esc(p.name)}</h3><div class="tw-keys">${[p.agency,p.launched&&"launched "+(String(p.launched).match(/\d{4}/)||[p.launched])[0],ST[p.status]?.[0]||p.status].filter(Boolean).map(k=>`<span>${esc(k)}</span>`).join("")}</div>
        <p class="tw-lbl" style="margin-top:10px">${p.photo?"Through its eyes":"Pixel portrait"}</p>${eye}${p.sees?`<p class="sm">${esc(p.sees)}</p>`:""}
        ${(p.story||[]).length?`<div class="tw-story" id="twStory"></div>`:""}<div class="tw-seg" style="margin-top:10px">${LV.map(([k,l])=>`<button data-lv="${k}" class="${k===lv?"on":""}">${l}</button>`).join("")}</div><div>${body()}</div>`;
        box.querySelectorAll("[data-lv]").forEach(b=>b.onclick=()=>{lv=T().probeLv=b.dataset.lv;L.save();draw()});story(0)};
      /* the probe's story: short chapters, one at a time, each with a pixel picture, and a timeline to jump along */
      const story=k=>{const el=box.querySelector("#twStory"),C=p.story||[];if(!el||!C.length)return;const c=C[k];
        const pic=c.pic==="craft"?probeSVG(p):px(`<svg viewBox="0 0 60 60"><rect width="60" height="60" fill="#0b0e22"/>${stars(60,60,10,k*7+3)}${worldDisc(30,30,WORLDS[c.pic]?.ring?13:20,c.pic,"st"+artN++)}</svg>`,30,30,"tw-thumb tw-thumb-sq",0);
        el.innerHTML=`<p class="tw-lbl" style="margin:0 0 6px">${esc(p.name)}'s story · ${k+1} of ${C.length}</p>
          <div class="tw-tl">${C.map((x,i)=>`<button data-k="${i}" class="${i===k?"on":""}${i<k?" past":""}" aria-label="Chapter ${i+1}">${esc(x.y||"·")}</button>`).join("")}</div>
          <div class="tw-ch">${pic}<div><b>${esc(c.t)}</b><p>${esc(c.x)}</p></div></div>
          <div class="tw-nav"><button class="tw-opt" data-d="-1" ${k?"":"disabled"}>Back</button><button class="tw-opt" data-d="1">${k<C.length-1?"Next chapter":"Start again"}</button></div>`;
        el.querySelectorAll("[data-k]").forEach(b=>b.onclick=()=>story(+b.dataset.k));
        el.querySelectorAll("[data-d]").forEach(b=>b.onclick=()=>story((k+ +b.dataset.d+C.length)%C.length))};
      draw();box.scrollIntoView({behavior:"smooth",block:"start"});
      const d=doneSet(cur);if(!d["P:"+p.id]){d["P:"+p.id]=1;award(cur,2,2)}};
    mapView();
  },
  /* a link out to a whole interactive lesson somewhere else */
  link(w,s){w.innerHTML=`<p class="tw-lbl">${esc(s.title)}</p><p>${esc(s.text)}</p><p><a class="tw-opt" style="display:inline-block;text-decoration:none" href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.button||"Open it")}</a></p>`}
};
function unit(w,s,u){
  /* cards (each may carry a "term" {w,m} and a "pic"), then one or more check questions */
  const Q=u.checks||(u.check?[u.check]:[]),N=u.cards.length+Q.length,bar=n=>`<div class="bar" style="margin:4px 0 10px"><i style="width:${n/N*100}%"></i></div>`;
  let k=0,right=0;const show=()=>{const c=u.cards[k];
    w.innerHTML=`<p class="tw-lbl">${esc(u.title)} · ${k+1} of ${N}</p>${bar(k+1)}<h3>${esc(c.h)}</h3>${c.pic?picRef(c.pic):""}<p>${esc(c.p)}</p>${c.term?`<p class="tw-term"><b>${esc(c.term.w)}</b> ${esc(c.term.m)}</p>`:""}${fact(c,u,s)}<div class="tw-chips"><button class="tw-opt" id="twBk">${k?"Back":"Back to lessons"}</button><button class="tw-opt" id="twNx">${k+1<u.cards.length?"Next":"Check yourself"}</button></div>`;
    $("#twBk").onclick=()=>{if(k){k--;show()}else KINDS.lessons(w,s)};$("#twNx").onclick=()=>{k++;k<u.cards.length?show():check(0)}};
  const check=i=>{const q=Q[i];if(!q)return finish();const order=shuffle(q.a.map((t,n)=>({t,n})));
    w.innerHTML=`<p class="tw-lbl">${esc(u.title)} · check ${i+1} of ${Q.length}</p>${bar(u.cards.length+i+1)}<div id="twQ"></div>`;
    ask($("#twQ"),q.q,order.map(o=>o.t),order.findIndex(o=>o.n===q.ok),q.why,first=>{if(first)right++;
      $("#twQ").insertAdjacentHTML("beforeend",`<button class="tw-opt" id="twNx">${i+1<Q.length?"Next question":"Finish"}</button>`);$("#twNx").onclick=()=>check(i+1)},fact(q,u,s))};
  const finish=()=>{const d=doneSet(cur),was=d["L:"+u.id];d["L:"+u.id]=1;award(cur,was?1:4+right*2,was?1:6+right*2,was?null:"lesson learned");
    const all=KINDS.lessons&&s.units,nx=all[all.indexOf(u)+1];
    w.innerHTML=`<p class="tw-lbl">${esc(u.title)}</p><h3>Lesson done: ${right} of ${Q.length} checks right first time</h3><p class="sm">${u.cards.filter(c=>c.term).map(c=>esc(c.term.w)).join(" · ")}</p><div class="tw-chips"><button class="tw-opt" id="twBk">Back to lessons</button>${nx?`<button class="tw-opt" id="twNx">Next: ${esc(nx.title)}</button>`:""}</div>`;
    $("#twBk").onclick=()=>KINDS.lessons(w,s);if(nx)$("#twNx").onclick=()=>unit(w,s,nx)};
  show();
}
/* ---------- picture cabinets: organs and crystals as tiles, short cards ----------
   A cabinet station with "art":"organ" or "art":"crystal" shows picture tiles. Its card leads with the picture,
   shows the fields named in "chips" as short tags, and folds the full property list away. */
const OK="#3a1a1e";
const ORGANS={
  heart:`<path d="M42 22 q-2 -12 6 -14 M54 22 q2 -14 14 -12 q8 2 6 10" stroke="#7a2a3a" stroke-width="6" fill="none" stroke-linecap="round"/><path d="M50 72 C30 60 22 44 28 32 C33 22 44 22 50 30 C56 22 70 22 72 34 C75 48 66 62 50 72z" fill="#b23a48" stroke="${OK}" stroke-width="1.6"/><path d="M50 30 Q46 46 54 64" stroke="#7a1f2b" stroke-width="1.4" fill="none"/><path d="M34 38 q6 -4 10 2" stroke="#e07a86" stroke-width="2" fill="none" stroke-linecap="round"/>`,
  lungs:`<path d="M50 6 V30 M50 30 L40 40 M50 30 L60 40" stroke="#c9b8b0" stroke-width="4" fill="none" stroke-linecap="round"/><path d="M44 30 C30 26 20 44 20 62 C20 72 30 74 44 68z" fill="#e08a96" stroke="${OK}" stroke-width="1.6"/><path d="M56 30 C70 26 80 44 80 62 C80 72 70 74 56 68z" fill="#e08a96" stroke="${OK}" stroke-width="1.6"/><path d="M40 40 l-8 10 M40 40 l-4 16 M60 40 l8 10 M60 40 l4 16" stroke="#b25a68" stroke-width="1.4" fill="none"/>`,
  liver:`<path d="M14 34 C20 20 60 16 86 26 C90 30 84 38 70 44 C52 54 30 62 20 56 C12 50 10 42 14 34z" fill="#8a3a2a" stroke="${OK}" stroke-width="1.6"/><path d="M56 22 Q54 36 60 48" stroke="#5a2418" stroke-width="1.4" fill="none"/><ellipse cx="46" cy="52" rx="6" ry="4" fill="#6a9a3a" stroke="${OK}"/>`,
  stomach:`<path d="M36 6 Q38 18 44 22" stroke="#d98a7a" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M42 18 C60 10 80 22 76 44 C72 66 44 76 30 64 C22 58 30 50 40 54 C50 58 58 48 54 38 C50 30 42 30 42 18z" fill="#e3a090" stroke="${OK}" stroke-width="1.6"/><path d="M34 62 q-8 4 -6 12" stroke="#d98a7a" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M58 28 q10 8 8 20 M50 60 q10 -2 16 -10" stroke="#c07060" stroke-width="1.2" fill="none"/>`,
  kidneys:`<path d="M24 16 C12 20 12 54 24 58 C34 62 38 48 32 40 C28 34 36 26 34 20 C32 14 28 14 24 16z" fill="#a8424a" stroke="${OK}" stroke-width="1.6"/><path d="M76 16 C88 20 88 54 76 58 C66 62 62 48 68 40 C72 34 64 26 66 20 C68 14 72 14 76 16z" fill="#a8424a" stroke="${OK}" stroke-width="1.6"/><path d="M32 40 Q40 56 44 76 M68 40 Q60 56 56 76" stroke="#e8d8a0" stroke-width="2.4" fill="none"/>`,
  brain:`<path d="M18 46 C12 24 34 8 54 10 C76 10 90 26 84 44 C82 54 72 58 60 56 L56 66 L48 66 L46 56 C30 58 20 54 18 46z" fill="#e8b8c0" stroke="${OK}" stroke-width="1.6"/><path d="M60 56 C66 64 80 62 82 52" fill="#d8a0ac" stroke="${OK}" stroke-width="1.4"/><path d="M28 26 q6 6 0 12 q6 4 12 0 M44 16 q-2 8 6 10 q4 6 -2 12 M62 18 q-4 8 4 12 q6 2 4 10 M74 30 q-6 4 -2 10 M30 46 q8 -4 14 2 q6 -6 12 0" stroke="#b8808c" stroke-width="1.4" fill="none" stroke-linecap="round"/>`,
  "small intestine":`<rect x="16" y="12" width="68" height="58" rx="10" fill="#f0c8a8" stroke="${OK}" stroke-width="1.4" opacity=".35"/><path d="M22 20 H78 Q84 20 84 26 Q84 32 78 32 H22 Q16 32 16 38 Q16 44 22 44 H78 Q84 44 84 50 Q84 56 78 56 H22 Q16 56 16 62 Q16 68 22 68 H70" stroke="#e8a088" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M22 20 H78 Q84 20 84 26 Q84 32 78 32 H22 Q16 32 16 38 Q16 44 22 44 H78 Q84 44 84 50 Q84 56 78 56 H22 Q16 56 16 62 Q16 68 22 68 H70" stroke="#c87868" stroke-width="1" fill="none"/>`,
  skin:`<rect x="10" y="14" width="80" height="6" fill="#e8c4a0" stroke="${OK}"/><rect x="10" y="20" width="80" height="26" fill="#e89a9a" stroke="${OK}"/><rect x="10" y="46" width="80" height="22" fill="#f2dc8a" stroke="${OK}"/><path d="M40 4 Q42 14 40 22 L40 36" stroke="#4a3020" stroke-width="1.6" fill="none"/><ellipse cx="40" cy="38" rx="4" ry="6" fill="#d07a7a" stroke="${OK}"/><path d="M60 46 Q64 34 70 30 M22 46 Q26 36 18 28" stroke="#b02a3a" stroke-width="1.4" fill="none"/>${[18,30,52,66,80].map(x=>`<circle cx="${x}" cy="57" r="4" fill="#f8e8a8" stroke="#c8a850" stroke-width=".8"/>`).join("")}<text x="92" y="19" font-size="6" fill="currentColor" text-anchor="end" opacity=".0">.</text>`
};
const BODY_SPOT={heart:[33,46,5],lungs:[30,46,11],liver:[25,58,6],stomach:[35,58,5],kidneys:[30,65,8],brain:[30,12,8],"small intestine":[30,72,8],skin:null};
function bodyMap(key){
  const spot=BODY_SPOT[key],hl="#f5d76e";
  const fig=`<circle cx="30" cy="13" r="10"/><rect x="26" y="22" width="8" height="5"/><path d="M16 28 Q30 24 44 28 L46 82 Q30 86 14 82z"/><path d="M16 30 L8 70 L12 71 L19 40z M44 30 L52 70 L48 71 L41 40z"/><path d="M16 82 L18 124 L26 124 L29 86z M44 82 L42 124 L34 124 L31 86z"/>`;
  return `<svg viewBox="0 0 60 130" class="tw-body" aria-hidden="true"><g fill="${spot===null?hl:"#5a4a44"}" ${spot===null?'opacity=".75"':""} stroke="#2a1c16" stroke-width="1">${fig}</g>${spot?`<circle cx="${spot[0]}" cy="${spot[1]}" r="${spot[2]+3}" fill="${hl}" opacity=".3"/><circle cx="${spot[0]}" cy="${spot[1]}" r="${spot[2]}" fill="${hl}" stroke="#2a1c16" stroke-width=".8"/>`:""}</svg>`;
}
const PICS={
  organ:{thumb:x=>{const k=x.name.toLowerCase();return ORGANS[k]?`<svg viewBox="0 0 100 80" class="tw-thumb tw-thumb-l" aria-hidden="true">${ORGANS[k]}</svg>`:""},
    big:x=>{const k=x.name.toLowerCase();return ORGANS[k]?`<div class="tw-pic2">${bodyMap(k)}<svg viewBox="0 0 100 80" role="img" aria-label="Drawing of the ${esc(x.name.toLowerCase())}">${ORGANS[k]}</svg></div><p class="sm" style="text-align:center;margin:0">The gold spot shows where it sits in the body.</p>`:""}},
  crystal:{thumb:x=>x.diagram?crystalSVG(x.diagram,x.color,1):"",big:x=>x.diagram?crystalSVG(x.diagram,x.color)+fact(x.diagram,x):""}
};
function picCabinet(w,s){
  const PK=x=>PICS[x.art]||PICS[s.art],SET=x=>(s.sets&&s.sets[x.art])||s;
  w.innerHTML=`<p class="tw-lbl">${esc(s.title)}</p><p class="sm">${esc(s.intro||"")}</p>${byCourse(s.items,(x,i)=>`<button class="tw-opt" data-i="${i}">${PK(x).thumb(x)}${esc(x.name)}</button>`,null,"tw-tiles")}<div id="twCab"></div>`;
  w.querySelectorAll("[data-i]").forEach(b=>b.onclick=()=>{w.querySelectorAll("[data-i]").forEach(c=>c.classList.toggle("on",c===b));const x=s.items[+b.dataset.i];
    const st=SET(x),FL=st.fields||s.fields,ch=(st.chips||[]).map(k=>FL.find(f=>f.key===k)).filter(f=>f&&x.props[f.key]);
    $("#twCab").innerHTML=`<h3 style="margin-top:12px">${esc(x.name)}</h3>${PK(x).big(x)}${ch.length?`<div class="tw-keys">${ch.map(f=>`<span><b>${esc(f.label)}:</b> ${esc(String(x.props[f.key]).split(x.art?/[;(]/:/[:;,(]/)[0].trim())}</span>`).join("")}</div>`:""}
      <p>${esc(x.note||"")}</p><details style="margin-top:6px"><summary>All properties</summary><dl class="tw-stats">${FL.map(f=>`<dt>${esc(f.label)}</dt><dd>${esc(x.props[f.key]||"·")}</dd>`).join("")}</dl></details>${fact(x,s)}`;
    $("#twCab").scrollIntoView({behavior:"smooth",block:"start"})});
}
document.head.insertAdjacentHTML("beforeend",`<style>.tw-tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(98px,1fr));gap:8px;margin:6px 0}.tw-tiles .tw-opt{display:flex;flex-direction:column;align-items:center;gap:2px;padding:6px 4px;text-align:center;font-size:14px;line-height:1.2;min-height:0}
.tw-thumb{width:72px;height:50px;display:block;background:#0d1026;border-radius:5px;padding:2px}.tw-thumb-l{background:#f3e6cf}.tw-keys{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}.tw-keys span{background:#00000022;border-radius:12px;padding:3px 10px;font-size:14px}
.tw-pic2{display:grid;grid-template-columns:1fr 2fr;gap:8px;align-items:center;background:#f3e6cf;color:#2a1c16;border-radius:6px;padding:8px;margin:10px 0 4px}.tw-pic2 svg{width:100%;height:auto;display:block}.tw-body{max-height:170px}</style>`);
let rockN=0;
/* ---------- Gem Lab pictures: rocks, landforms, fossils and gems, all drawn in code ---------- */
function rng(s){let x=s%233280||7;return ()=>(x=(x*9301+49297)%233280)/233280}
const ROCKS={granite:{b:"#d9c6bc",sp:[["#e6a59a",40,2.2],["#1e1c1c",30,1.6],["#f6f2ee",30,2]]},basalt:{b:"#3b3b40",sp:[["#55555c",60,.8]],holes:5},
  obsidian:{b:"#121216",glass:1},pumice:{b:"#d6d1c4",holes:40},sandstone:{b:"#d6a565",bands:["#c58c4c","#e2b87a"],sp:[["#b07a40",50,.6]]},
  conglomerate:{b:"#b89a70",peb:1,sp:[["#9a7e58",40,.6]]},shale:{b:"#4a4a52",lines:16},limestone:{b:"#dcd6c4",shell:1,sp:[["#b8b0a0",30,.7]]},
  slate:{b:"#46505f",flat:1,slant:1},schist:{b:"#8a8a90",wavy:["#c8c8d0","#5a5a62"],sp:[["#a8243a",6,2.4]],shine:1},gneiss:{b:"#e2d9cc",wavy:["#3a3430","#3a3430","#8a7a6a"]},marble:{b:"#f3f1eb",veins:1}};
function rockSVG(look,W=100,H=70){
  const R=ROCKS[look]||{b:"#999"},r=rng(look.length*977+look.charCodeAt(0)),id="r"+(rockN++);
  const lump=R.flat?`M10 44 L22 28 L80 24 L92 36 L84 50 L18 54z`:`M12 46 C8 30 26 14 46 16 C64 10 88 20 90 38 C92 54 72 60 50 58 C30 60 14 58 12 46z`;
  let o=`<rect width="${W}" height="${H}" fill="${R.b}"/>`;
  (R.bands||[]).forEach((c,i)=>{for(let y=8+i*9;y<H;y+=18)o+=`<path d="M0 ${y} q50 4 100 -2" stroke="${c}" stroke-width="5" fill="none"/>`});
  (R.wavy||[]).forEach((c,i)=>{for(let y=10+i*7;y<H;y+=20)o+=`<path d="M0 ${y} q15 -6 30 0 t30 0 t30 0 t30 0" stroke="${c}" stroke-width="${R.shine?1.6:3.2}" fill="none"/>`});
  if(R.lines)for(let i=0;i<R.lines;i++)o+=`<line x1="0" x2="${W}" y1="${10+i*3.2}" y2="${12+i*3.2}" stroke="#2e2e34" stroke-width=".8"/>`;
  if(R.slant)for(let i=-8;i<20;i++)o+=`<line x1="${i*7}" y1="0" x2="${i*7+40}" y2="${H}" stroke="#36404e" stroke-width=".7"/>`;
  if(R.peb)for(let i=0;i<14;i++){const g=["#7a7a80","#c8c0b0","#8a6a50","#5a5a60","#d8d0c0"][i%5];o+=`<ellipse cx="${(r()*W).toFixed(1)}" cy="${(14+r()*44).toFixed(1)}" rx="${(3+r()*5).toFixed(1)}" ry="${(2.5+r()*3.5).toFixed(1)}" fill="${g}" stroke="#4a3a2a" stroke-width=".5"/>`}
  (R.sp||[]).forEach(([c,n,s])=>{for(let i=0;i<n;i++)o+=`<rect x="${(r()*W).toFixed(1)}" y="${(r()*H).toFixed(1)}" width="${(s*(0.6+r())).toFixed(1)}" height="${(s*(0.6+r())).toFixed(1)}" fill="${c}"/>`});
  if(R.holes)for(let i=0;i<R.holes;i++)o+=`<circle cx="${(r()*W).toFixed(1)}" cy="${(r()*H).toFixed(1)}" r="${(.6+r()*1.8).toFixed(1)}" fill="#00000055"/>`;
  if(R.shell)for(let i=0;i<7;i++){const x=10+r()*80,y=18+r()*36;o+=`<path d="M${x} ${y} a4 4 0 0 1 8 0z" fill="#f2ecdc" stroke="#a8a090" stroke-width=".6"/>`}
  if(R.veins)o+=`<path d="M8 20 q20 10 30 4 t40 14 M20 56 q16 -16 36 -10 t30 -16 M50 16 q-4 14 6 24" stroke="#9a9aa2" stroke-width="1" fill="none"/>`;
  if(R.glass)o+=`<path d="M30 26 q14 -8 30 2 M24 38 q22 -10 44 0 M36 50 q14 -6 26 0" stroke="#fff" stroke-width="1.2" fill="none" opacity=".35"/><ellipse cx="40" cy="26" rx="10" ry="4" fill="#fff" opacity=".18"/>`;
  return `<defs><clipPath id="${id}"><path d="${lump}"/></clipPath><radialGradient id="${id}g" cx=".35" cy=".3" r=".9"><stop offset=".5" stop-color="#fff" stop-opacity=".08"/><stop offset="1" stop-color="#000" stop-opacity=".4"/></radialGradient></defs><ellipse cx="50" cy="60" rx="38" ry="4" fill="#000" opacity=".25"/><g clip-path="url(#${id})">${o}</g><path d="${lump}" fill="url(#${id}g)" stroke="#1e1612" stroke-width="1.2"/>`;
}
const LANDS={
  volcano:()=>`<rect width="160" height="100" fill="#f2b880"/><rect y="78" width="160" height="22" fill="#6a8a4a"/><path d="M30 82 L70 30 L90 30 L130 82z" fill="#6a5040" stroke="#2a1c16"/><path d="M70 30 L90 30 L84 36 L76 36z" fill="#f05a28"/><path d="M76 34 l-6 22 l4 0 l-4 14" stroke="#f05a28" stroke-width="3" fill="none"/><circle cx="80" cy="18" r="9" fill="#8a8288"/><circle cx="92" cy="10" r="8" fill="#a29aa0"/><circle cx="70" cy="9" r="6" fill="#a29aa0"/>`,
  fault:()=>{let o=`<rect width="160" height="100" fill="#bfe0f0"/>`;const C=["#c8905a","#e0c088","#a86a48","#d8b070","#8a5a3a"];C.forEach((c,i)=>{o+=`<path d="M10 ${40+i*10} L78 ${40+i*10} L84 ${50+i*10} L84 ${60+i*10} L10 ${50+i*10}z" fill="${c}"/><path d="M82 ${30+i*10} L150 ${30+i*10} L150 ${40+i*10} L88 ${40+i*10}z" fill="${c}"/>`});return o+`<path d="M78 30 L92 100" stroke="#2a1c16" stroke-width="2"/><path d="M60 24 l12 0 m-4 -4 l4 4 l-4 4 M112 18 l-12 0 m4 -4 l-4 4 l4 4" stroke="#b02020" stroke-width="2" fill="none"/>`},
  fold:()=>{let o=`<rect width="160" height="100" fill="#cfe6f2"/>`;["#8a6a50","#c8a070","#a07850","#e0c898","#7a5a40"].forEach((c,i)=>{o+=`<path d="M0 ${70+i*6} Q40 ${30+i*6} 80 ${50+i*6} T160 ${60+i*6} L160 100 L0 100z" fill="${c}"/>`});return o+`<path d="M60 40 L80 14 L100 40z" fill="#f4f6fa" opacity=".9"/>`},
  canyon:()=>{let o=`<rect width="160" height="100" fill="#f6c890"/>`;["#c85a32","#e08a50","#b8482a","#d8a070","#a03a26","#6a4a4a"].forEach((c,i)=>o+=`<rect y="${30+i*11}" width="160" height="11" fill="${c}"/>`);return o+`<path d="M44 30 L70 94 L90 94 L116 30z" fill="#f6c890"/><path d="M44 30 L70 94 L90 94 L116 30" fill="none" stroke="#7a3a22" stroke-width="1.4"/><rect x="70" y="90" width="20" height="5" fill="#3a8ac8"/>`},
  uvalley:()=>`<rect width="160" height="100" fill="#cfe6f2"/><path d="M0 90 L0 30 L30 10 L50 40 Q80 96 110 40 L130 10 L160 30 L160 90z" fill="#7a7a84"/><path d="M30 10 L40 24 L22 22z M130 10 L140 24 L120 22z" fill="#fff"/><path d="M56 50 Q80 92 104 50" fill="none" stroke="#fff" stroke-width="2" stroke-dasharray="3 3"/><rect y="88" width="160" height="12" fill="#5a8a4a"/><path d="M66 78 Q80 88 94 78" fill="#dff2ff"/>`,
  dunes:()=>`<rect width="160" height="100" fill="#f8d890"/><circle cx="130" cy="20" r="10" fill="#fff2b0"/><path d="M0 70 Q40 30 70 60 Q100 40 160 64 L160 100 L0 100z" fill="#e0a85a"/><path d="M0 84 Q50 56 90 82 Q120 66 160 80 L160 100 L0 100z" fill="#c88a40"/><path d="M40 42 Q55 52 70 60" stroke="#b07430" stroke-width="1.4" fill="none"/>`,
  delta:()=>`<rect width="160" height="100" fill="#3a7ac0"/><path d="M60 0 L100 0 L130 70 Q80 90 30 70z" fill="#6aa04a"/><path d="M80 0 Q82 30 80 40 M80 40 Q60 60 44 72 M80 40 Q84 62 82 80 M80 40 Q104 58 118 72 M80 40 Q72 60 62 78" stroke="#3a7ac0" stroke-width="3" fill="none"/>`,
  cave:()=>{let o=`<rect width="160" height="100" fill="#6a5a4a"/><path d="M10 100 L10 40 Q80 0 150 40 L150 100z" fill="#1a1412"/>`;[30,50,70,95,115,132].forEach((x,i)=>{const h=10+(i*7)%16;o+=`<path d="M${x-4} ${28-((x-80)*(x-80))/600} L${x+4} ${28-((x-80)*(x-80))/600} L${x} ${28+h-((x-80)*(x-80))/600}z" fill="#d8c8a8"/>`});[40,64,104,124].forEach((x,i)=>{const h=8+(i*5)%12;o+=`<path d="M${x-5} 100 L${x+5} 100 L${x} ${100-h}z" fill="#d8c8a8"/>`});return o}
};
function landSVG(look){const f=LANDS[look];return f?f():""}
const FOSSILS={
  trilobite:`<ellipse cx="50" cy="36" rx="22" ry="28" fill="#8a7a66" stroke="#3a2e22" stroke-width="1.4"/><path d="M28 18 Q50 6 72 18" fill="#9a8a74" stroke="#3a2e22"/><path d="M42 12 L42 62 M58 12 L58 62" stroke="#3a2e22" stroke-width="1.2"/>${[22,28,34,40,46,52].map(y=>`<path d="M30 ${y} Q50 ${y+3} 70 ${y}" stroke="#3a2e22" stroke-width=".8" fill="none"/>`).join("")}<circle cx="40" cy="16" r="2" fill="#3a2e22"/><circle cx="60" cy="16" r="2" fill="#3a2e22"/>`,
  ammonite:`<circle cx="50" cy="36" r="27" fill="#b09070" stroke="#4a3626" stroke-width="1.4"/><path d="${Array.from({length:120},(_,i)=>{const t=i/119*Math.PI*5,r=2+t*1.6;return (i?"L":"M")+(50+r*Math.cos(t)).toFixed(1)+" "+(36+r*Math.sin(t)).toFixed(1)}).join(" ")}" fill="none" stroke="#4a3626" stroke-width="1.4"/>${Array.from({length:18},(_,i)=>{const a=i/18*Math.PI*2;return `<line x1="${(50+19*Math.cos(a)).toFixed(1)}" y1="${(36+19*Math.sin(a)).toFixed(1)}" x2="${(50+26*Math.cos(a)).toFixed(1)}" y2="${(36+26*Math.sin(a)).toFixed(1)}" stroke="#6a5036" stroke-width=".8"/>`}).join("")}`,
  fern:`<rect x="12" y="6" width="76" height="60" rx="6" fill="#6a6a6e"/><path d="M50 62 Q48 36 54 10" stroke="#2a2a2e" stroke-width="1.4" fill="none"/>${Array.from({length:9},(_,i)=>{const y=56-i*5.4,l=16-i*1.3;return `<path d="M${50+i*.4} ${y} q${-l*.6} -2 ${-l} -6 M${50+i*.4} ${y} q${l*.6} -2 ${l} -6" stroke="#2a2a2e" stroke-width="2.2" fill="none" stroke-linecap="round"/>`}).join("")}`,
  tooth:`<path d="M30 58 L50 8 L70 58 Q50 66 30 58z" fill="#3a3a44" stroke="#14141a" stroke-width="1.4"/><path d="M30 58 Q50 50 70 58 L72 64 Q50 70 28 64z" fill="#7a6a5a"/>${Array.from({length:10},(_,i)=>`<path d="M${31+i*2} ${56-i*4.8} l-2 1" stroke="#14141a"/><path d="M${69-i*2} ${56-i*4.8} l2 1" stroke="#14141a"/>`).join("")}<path d="M44 20 L48 50" stroke="#6a6a76" stroke-width="2"/>`,
  bone:`<path d="M24 30 a8 8 0 1 1 6 -12 L70 30 a8 8 0 1 1 10 6 a8 8 0 1 1 -6 12 L30 36 a8 8 0 1 1 -10 -6z" fill="#c8a880" stroke="#4a3626" stroke-width="1.4" transform="rotate(12 50 34)"/><path d="M34 30 L66 36" stroke="#9a7a58" stroke-width="1" transform="rotate(12 50 34)"/>`,
  amber:`<path d="M20 40 C16 18 44 8 62 12 C84 16 88 40 78 54 C66 68 28 64 20 40z" fill="#e8962a" stroke="#7a4010" stroke-width="1.4" opacity=".95"/><ellipse cx="40" cy="24" rx="12" ry="5" fill="#fff" opacity=".3"/><ellipse cx="52" cy="40" rx="7" ry="3.5" fill="#3a2010"/><circle cx="44" cy="40" r="3" fill="#3a2010"/><path d="M50 37 l-6 -8 M54 37 l6 -8 M48 43 l-4 6 M56 43 l4 6" stroke="#3a2010" stroke-width="1"/><path d="M50 36 q6 -10 14 -6 M54 36 q10 -4 12 4" stroke="#c8e0f0" fill="none" stroke-width="1" opacity=".8"/>`
};
function gemSVG(name,c){
  const k=name.toLowerCase();
  if(k==="opal")return `<ellipse cx="50" cy="36" rx="30" ry="22" fill="#cfeee8" stroke="#3a4a48" stroke-width="1.4"/>${[["#f06aa0",38,30],["#4ac8f0",58,28],["#6ae08a",48,44],["#f0d24a",64,42],["#8a6af0",36,40]].map(([f,x,y])=>`<ellipse cx="${x}" cy="${y}" rx="7" ry="4" fill="${f}" opacity=".75"/>`).join("")}<ellipse cx="40" cy="24" rx="12" ry="5" fill="#fff" opacity=".5"/>`;
  if(k==="emerald")return `<rect x="22" y="14" width="56" height="44" fill="${c}" stroke="#0a3a20" stroke-width="1.4"/><rect x="30" y="20" width="40" height="32" fill="#fff" opacity=".12" stroke="#0a3a20" stroke-width=".8"/><rect x="38" y="27" width="24" height="18" fill="#fff" opacity=".18" stroke="#0a3a20" stroke-width=".8"/><path d="M22 14 L38 27 M78 14 L62 27 M22 58 L38 45 M78 58 L62 45" stroke="#0a3a20" stroke-width=".8"/>`;
  return `<path d="M20 30 L34 16 L66 16 L80 30 L50 64z" fill="${c}" stroke="#1a1a24" stroke-width="1.4"/><path d="M20 30 L80 30 M34 16 L42 30 L50 16 L58 30 L66 16 M42 30 L50 64 L58 30 M20 30 L50 64 L80 30" stroke="#1a1a24" stroke-width=".7" fill="none" opacity=".8"/><path d="M34 16 L42 30 L20 30z" fill="#fff" opacity=".35"/><path d="M50 16 L58 30 L42 30z" fill="#fff" opacity=".2"/><path d="M58 30 L50 64 L80 30z" fill="#000" opacity=".22"/>`;
}
Object.assign(PICS,{
  rock:{thumb:x=>`<svg viewBox="0 0 100 70" class="tw-thumb tw-thumb-l" aria-hidden="true">${rockSVG(x.look)}</svg>`,big:x=>`<svg viewBox="0 0 100 70" class="tw-art" role="img" aria-label="Drawing of ${esc(x.name)}" style="background:#f3e6cf">${rockSVG(x.look)}</svg>`},
  land:{thumb:x=>`<svg viewBox="0 0 160 100" class="tw-thumb" aria-hidden="true">${landSVG(x.look)}</svg>`,big:x=>`<svg viewBox="0 0 160 100" class="tw-art" role="img" aria-label="Drawing of a ${esc(x.name.toLowerCase())}">${landSVG(x.look)}</svg>`},
  fossil:{thumb:x=>`<svg viewBox="0 0 100 70" class="tw-thumb tw-thumb-l" aria-hidden="true">${FOSSILS[x.look]||""}</svg>`,big:x=>`<svg viewBox="0 0 100 70" class="tw-art" role="img" aria-label="Drawing of ${esc(x.name)}" style="background:#f3e6cf">${FOSSILS[x.look]||""}</svg>`},
  gem:{thumb:x=>`<svg viewBox="0 0 100 70" class="tw-thumb" aria-hidden="true">${gemSVG(x.name,x.look)}</svg>`,big:x=>`<svg viewBox="0 0 100 70" class="tw-art" role="img" aria-label="Drawing of a cut ${esc(x.name.toLowerCase())}" style="background:#0d1026">${gemSVG(x.name,x.look)}</svg>`}
});
/* a lesson card may carry "pic": "rock:granite", "land:volcano", "fossil:ammonite" or "gem:ruby" */
function picRef(ref){
  const [art,key]=String(ref).split(":"),D=DATA[cur]||{};
  for(const v of Object.values(D))if(Array.isArray(v)){const x=v.find(i=>i&&i.art===art&&((i.look||"")===key||i.name?.toLowerCase()===key));if(x&&PICS[art])return PICS[art].big(x)}
  return "";
}
{const cab=KINDS.cabinet;KINDS.cabinet=(w,s)=>s.art&&PICS[s.art]?picCabinet(w,s):cab(w,s)}
let tick=null;const stopTimer=()=>{clearInterval(tick);tick=null};
function runMission(w,s,m){
  stopTimer();const total=m.time||120;let left=total,hyp=-1;const got=new Set();const nm=esc(m.short||m.target);
  const fmt=t=>`${Math.floor(t/60)}:${String(t%60).padStart(2,"0")}`;
  w.innerHTML=`<p class="tw-lbl">Telescope · ${esc(m.target)}</p>${say(`Let's study ${nm}. Here's how:<ol><li>Ask a question about the world.</li><li>Make your best guess.</li><li>Take the telescope readings to check your guess.</li><li>See if you were right, and how sure we can be.</li></ol>`)}
  <p class="tw-step">Step 1 · The question</p><h3>${esc(m.q)}</h3>
  <p class="tw-step">Step 2 · Your guess</p><div id="twSay2">${say(`What do you think? Pick your best guess. (Scientists call a guess you can test a <i>hypothesis</i>.)`)}</div>
  <div class="tw-opts" id="twH">${m.hyp.map((h,i)=>`<button class="tw-opt" data-i="${i}">${esc(h)}</button>`).join("")}</div>
  <div id="twR"></div><div id="twLog"></div><div id="twEnd"></div><p class="tw-msg" id="twM"></p>`;
  w.querySelectorAll("#twH .tw-opt").forEach(b=>b.onclick=()=>{if(hyp>=0)return;hyp=+b.dataset.i;b.classList.add("pick");
    $("#twR").innerHTML=`<p class="tw-step">Step 3 · Check with the telescope</p>${say(`Good guess. Now tap each instrument to take a reading. ${nm} will sink below the horizon soon, so we have ${fmt(total)} tonight.`)}
    <div class="tw-chips">${m.readings.map((r,i)=>`<button class="tw-opt" data-i="${i}">${esc(r.tool)}</button>`).join("")}</div>
    <div class="tw-timer">Time left tonight <b id="twTm">${fmt(total)}</b><div class="bar"><i id="twTb" style="width:100%"></i></div></div>`;
    $("#twLog").innerHTML=`<div class="tw-log"><b>Your guess.</b> ${esc(m.hyp[hyp])}.</div>`;
    $("#twR").querySelectorAll(".tw-opt").forEach(c=>c.onclick=()=>{const i=+c.dataset.i;if(got.has(i)||!tick)return;got.add(i);c.classList.add("on");
      const more=m.readings.length-got.size;
      $("#twLog").insertAdjacentHTML("beforeend",`<div class="tw-log"><b>${esc(m.readings[i].tool)}.</b> ${esc(m.readings[i].text)}${fact(m.readings[i],m,s)}</div>`);
      if(more){$("#twM").textContent=`${more} more reading${more>1?"s":""} to go.`;return}
      stopTimer();$("#twM").textContent="";const V=typeof m.verdict==="string"?{text:m.verdict}:m.verdict;
      $("#twEnd").innerHTML=`<p class="tw-step">Step 4 · Were you right?</p>${say(`${esc(m.fit?.[hyp]||"Now we have evidence to decide.")} A wrong guess is never a loss: it's data.`)}<div class="tw-log"><b>What scientists think.</b> ${esc(V.text)}${fact(V,m,s)}</div><p class="sm">Open "How sure is science?" above to see how certain we can be, and where it comes from.</p>`;
      const d=doneSet(cur),was=d["M:"+m.id];d["M:"+m.id]=1;award(cur,was?3:10,was?3:15,was?null:"mission logged");
      if(m.check){$("#twEnd").insertAdjacentHTML("beforeend",`<div id="twQ" style="margin-top:12px"></div>`);ask($("#twQ"),m.check.q,m.check.a,m.check.ok,m.check.why,f=>{if(f)award(cur,2,3)},fact(m.check,V,m,s))}
      $("#twEnd").insertAdjacentHTML("beforeend",`<p style="margin-top:10px"><button class="tw-opt" id="twMore">Back to the missions</button></p>`);$("#twMore").onclick=()=>KINDS.mission(w,s)});
    tick=setInterval(()=>{left--;$("#twTm").textContent=fmt(left);$("#twTb").style.width=left/total*100+"%";
      if(left<=0){stopTimer();$("#twM").innerHTML="";$("#twEnd").innerHTML=say(`${nm} has gone below the horizon for tonight. Your readings stay in the log.`);const b=document.createElement("button");b.className="tw-opt";b.textContent="Try again tomorrow night";b.onclick=()=>runMission(w,s,m);$("#twEnd").append(b)}},1000)});
}
function runSky(w,s,c){
  seed=c.name.length*31;let bg="";for(let i=0;i<46;i++)bg+=`<circle cx="${(rnd()*120).toFixed(1)}" cy="${(rnd()*100).toFixed(1)}" r="${(rnd()*.6+.25).toFixed(2)}" fill="#c9d3f0" opacity=".55"/>`;
  const st=c.stars;let k=0;
  w.innerHTML=`<p class="tw-lbl">Star map · ${esc(c.name)}</p><p class="sm">${esc(c.about)}</p>
  <svg viewBox="0 0 120 100" class="tw-sky">${bg}<g id="twLn"></g>${st.map((x,i)=>`<circle cx="${x[0]}" cy="${x[1]}" r="${x[3]||1.6}" fill="${x[4]||"#f4f6ff"}"/><circle class="tw-star" data-i="${i}" cx="${x[0]}" cy="${x[1]}" r="7" fill="transparent"/>`).join("")}<g id="twNm"></g></svg>
  <p id="twAsk" style="margin-top:8px"></p><p class="tw-msg" id="twM"></p>`;
  const name=i=>`<text x="${st[i][0]}" y="${st[i][1]-3.5}" font-size="4" fill="#f5d76e" text-anchor="middle" font-family="Cinzel">${esc(st[i][2])}</text>`;
  const ask=()=>{if(k>=c.tasks.length){$("#twLn").innerHTML=c.lines.map(([a,b])=>`<line x1="${st[a][0]}" y1="${st[a][1]}" x2="${st[b][0]}" y2="${st[b][1]}" stroke="#f5d76e" stroke-width=".5" opacity=".8"/>`).join("");
      $("#twNm").innerHTML=st.map((x,i)=>x[2]?name(i):"").join("");$("#twAsk").innerHTML=`<b>${esc(c.name)} found.</b> ${esc(c.done)}`;
      const d=doneSet(cur),was=d["S:"+c.name];d["S:"+c.name]=1;award(cur,was?2:8,was?2:10,was?null:"constellation learned");return}
    $("#twAsk").innerHTML=`<b>Find ${esc(c.tasks[k].find)}.</b> ${esc(c.tasks[k].hint)}`};
  w.querySelectorAll(".tw-star").forEach(e=>e.onclick=()=>{if(k>=c.tasks.length)return;const i=+e.dataset.i,t=c.tasks[k];
    if(i===t.star){$("#twNm").insertAdjacentHTML("beforeend",name(i));$("#twM").innerHTML=esc(t.why||"")+fact(t,c,s);k++;ask()}
    else $("#twM").textContent=st[i][2]?`That's ${st[i][2]}. Keep looking.`:"Not that one. Keep looking."});
  ask();
}

/* ---------- navigation: #tower, #<floor id>, anything else is the scriptorium ---------- */
function go(id){if(id==="scriptorium"){T().last="scriptorium";location.hash="scriptorium";return}location.hash=id}
function route(){
  const h=decodeURIComponent(location.hash.slice(1));stopTimer();
  if(h==="tower"){cur="tower";root.hidden=false;renderTower();document.title="The Study Tower";return}
  if(DATA[h]){cur=h;T().last=h;root.hidden=false;renderFloor(h);document.title=DATA[h].name;return}
  cur=null;root.hidden=true;document.title="The Lantern Scriptorium";
}
addEventListener("hashchange",route);

/* stairs button in the scriptorium's top bar */
const hb=$(".hud-btns");if(hb){const b=document.createElement("button");b.className="hbtn";b.id="btnTower";b.title="Climb the tower stairs to other floors";
  b.innerHTML=`<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 14h4v-3h3V8h3V5h2V3h-4v3H7v3H4v3H2z" fill="currentColor"/></svg><span class="lbl">Tower</span>`;b.onclick=()=>go("tower");hb.prepend(b)}

(async function boot(){
  try{FLOORS=await (await fetch("floors/floors.json")).json()}catch(e){console.warn("tower: no floor list",e);return}
  await Promise.all(FLOORS.filter(f=>f.file&&!f.planned).map(async f=>{try{const d=await (await fetch(f.file)).json();for(const st of d.stations){if(typeof st.items==="string"&&st.items[0]==="@")st.items=d[st.items.slice(1)]||[];else if(Array.isArray(st.items)&&typeof st.items[0]==="string")st.items=st.items.flatMap(k=>d[k.replace(/^@/,"")]||[]);if(st.itemsFile){try{const x=await (await fetch(st.itemsFile)).json();st.items=Array.isArray(x)?x:(x.probes||x.items||[])}catch(e){st.items=st.items||[]}}}DATA[f.id]=d}catch(e){console.warn("tower: floor failed",f.id,e)}}));
  let first=false;try{first=sessionStorage.getItem("tower-seen")!=="1";sessionStorage.setItem("tower-seen","1")}catch{}
  if(!location.hash&&first)history.replaceState(null,"","#tower");
  route();
})();
})();
