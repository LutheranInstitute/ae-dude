import json, re
S=json.load(open('strokes.json'))
fig=[s for s in S if s['g']=='figure']
face=[s for s in fig if 760<=s['cy']<1060 and s['cx']<560]
hair=[s for s in fig if s['cy']<760 or (s['cx']>=560 and s['cy']<1060)]
rest=[s for s in fig if s not in face and s not in hair]
groups=[('frame',[s for s in S if s['g']=='frame']),('ae',[s for s in S if s['g']=='ae']),('face',face),('hair',hair),('hoodie',rest)]
gx=''.join(f'<g class="tube" id="g-{n}">'+''.join(f'<path d="{s["d"]}"/>' for s in st)+'</g>' for n,st in groups)
pulse=open('ae-logo-picasso.svg').read(); pd=re.search(r'id="one-line" d="([^"]+)"',pulse).group(1)
html=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>æ — neon live intelligence</title>
<style>
html,body{{margin:0;height:100%;background:#06070d;overflow:hidden}}
body{{display:grid;place-items:center;
background:
 repeating-linear-gradient(0deg,#04050a 0 4px,transparent 4px 46px),
 repeating-linear-gradient(90deg,#04050a 0 6px,transparent 6px 120px),
 radial-gradient(ellipse at 50% 45%,#0b1640 0%,#080a18 45%,#05060c 80%);}}
svg{{height:94vh;max-width:96vw;overflow:visible}}
.tube{{fill:none;stroke-linecap:round;stroke-linejoin:round;opacity:0;transition:none}}
.glow3{{stroke:#1446ff;stroke-width:34;filter:url(#b3);opacity:.55}}
.glow2{{stroke:#1e6bff;stroke-width:20;filter:url(#b2);opacity:.8}}
.body{{stroke:#38c8ff;stroke-width:13}}
.core{{stroke:#d9f6ff;stroke-width:4.5}}
#pulse{{fill:none;stroke:#f2fcff;stroke-width:7;stroke-linecap:round;filter:url(#b1);opacity:0}}
@media (prefers-reduced-motion:reduce){{.tube{{opacity:1!important}}#pulse{{display:none}}}}
</style></head><body>
<svg viewBox="0 0 1080 1460" role="img" aria-label="æ neon logo">
<defs>
<filter id="b1" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3"/></filter>
<filter id="b2" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="10"/></filter>
<filter id="b3" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="34"/></filter>
<g id="src">{gx}</g>
</defs>
<g id="layers"></g>
<path id="pulse" d="{pd}"/>
</svg>
<script>
(()=>{{
const NS='http://www.w3.org/2000/svg', L=document.getElementById('layers');
const names=['frame','ae','face','hair','hoodie'], starts=[0.3,0.9,1.4,1.65,1.9], T0=2.5, LOOP=5.5;
const G={{}};
for(const cls of ['glow3','glow2','body','core']) for(const n of names){{
  const g=document.getElementById('g-'+n).cloneNode(true); g.removeAttribute('id'); g.classList.add(cls);
  g.dataset.n=n; L.appendChild(g); (G[n]=G[n]||[]).push([g,cls]);
}}
const base={{glow3:.55,glow2:.8,body:1,core:1}};
function ign(d){{ if(d<0)return 0; const p=[[0,.05,.75],[.05,.12,.04],[.12,.16,.95],[.16,.25,.12]];
  for(const [a,b,v] of p) if(d>=a&&d<b) return v; return d<.6?.55+.45*(d-.25)/.35:1; }}
function steady(t,g){{ const ph=((t-T0)%LOOP+LOOP)%LOOP; let b=.93+.07*Math.sin(2*Math.PI*ph/(LOOP/2)+g*.9);
  for(const [gg,c,amp] of [[3,1.7,.35],[2,3.9,.25],[0,4.6,.15]]) if(g===gg&&Math.abs(ph-c)<.12) b*=1-amp*(.5+.5*Math.cos(ph*90)); return b; }}
const pulse=document.getElementById('pulse'), PL=pulse.getTotalLength(), seg=Math.min(140,PL*0.01);
pulse.style.strokeDasharray=seg+' '+PL;
let t0=performance.now();
function frame(now){{
  const t=(now-t0)/1000;
  names.forEach((n,g)=>{{ const I=ign(t-starts[g])*(t>=T0?steady(t,g):1); for(const [el,cls] of G[n]) el.style.opacity=(I*base[cls]).toFixed(3); }});
  if(t>=T0){{ const u=((t-T0)%LOOP)/LOOP; pulse.style.strokeDashoffset=(-u*PL).toFixed(1); pulse.style.opacity=Math.min(1,(t-T0)/.4)*.9; }}
  requestAnimationFrame(frame);
}}
requestAnimationFrame(frame);
document.addEventListener('click',()=>{{t0=performance.now();pulse.style.opacity=0}}); // click to re-ignite
}})();
</script></body></html>'''
open('ae-logo-neon-live.html','w').write(html)
print(len(html))
