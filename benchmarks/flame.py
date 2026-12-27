from pathlib import Path
import json,html
from collections import Counter
cases={'idleStudio':'Paused Studio','redraw':'Redraw','switching':'A/B','sliders':'Sliders','transport':'Transport','waterfall':'Waterfall','idleSpectrum':'Paused FFT'}
raw=[json.loads(Path(i+'-samples.json').read_text()) for i in ['before','after']]
W=1320;F=1232
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="930" viewBox="0 0 {W} 930" role="img" aria-labelledby="tit desc">','<title id="tit">CUEFORM browser CPU flame graphs before and after optimization</title><desc id="desc">Frame width represents sampled stack time within one run. Each row of the legend compares wall clock timings in milliseconds. Use a standalone browser for tooltips.</desc>','<rect width="100%" height="100%" fill="#10111d"/>']
def label(x,y,t,col='#edeff7',size=14,w=400):
 svg.append(f'<text x="{x:.2f}" y="{y}" font-family="Segoe UI,Arial,sans-serif" fill="{col}" font-size="{size}" font-weight="{w}">{html.escape(t)}</text>')
label(44,52,'CUEFORM   /   Browser CPU flame graphs',size=31,w=700)
label(44,82,'Each graph fills its own width. Hover over individual frames for inclusive sample time. The table gives absolute wall times.',size=16,col='#c5bddf')
for index,entry in enumerate(raw):
 ns={obj['id']:obj for obj in entry['nodes']}
 parents={ch:k for k,o in ns.items() for ch in o.get('children',[])}
 dt=Counter()
 for sample,delta in zip(entry['samples'],entry['timeDeltas']):
  while sample:
   dt[sample]+=delta/1000;sample=parents.get(sample)
 roots={o['name']:i for i,o in ns.items() if o['name'] in cases}
 dur=sum(dt[i] for i in roots.values())
 epoch=360+index*275
 label(44,epoch-222,('Before' if not index else 'After')+f'    /    {entry["results"]["total"]:,.1f} ms elapsed',size=19,w=600)
 label(927,epoch-222,f'{dur:,.1f} ms in named sample stacks',size=14,col='#c5bddf')
 def draw(i,x,depth,column):
  w=F*dt[i]/dur
  if w<.85 or depth>=8:return w
  row=epoch-26*(depth+1)
  col=['#f5bc65','#69d9d4','#a9a2ff','#f092a4','#67b9ee','#f69e60','#c0d474'][column]
  name=ns[i]['name'];name=cases.get(name,name)
  svg.append(f'<g><title>{html.escape(name)} | {dt[i]:.2f} ms sampled | {dt[i]/dur:.1%}</title><rect x="{x:.2f}" y="{row}" width="{w-.7:.2f}" height="25" fill="{col}" opacity="{1-depth*.055:.2f}" rx="2"/>')
  if w>27:
   n=int((w-10)/8.3)
   label(x+5,row+17,name if len(name)<=n else name[:n-1]+'…','#10111d',13,600)
  svg.append('</g>')
  for child in ns[i].get('children',[]):x+=draw(child,x,depth+1,column)
  return w
 x=44
 for c,k in enumerate(cases):
  if k in roots:x+=draw(roots[k],x,0,c)
for j,k in enumerate(cases):
 x=146+j*161
 label(x,699,cases[k],size=16,w=600)
 for i in range(2):label(x,728+i*30,f"{raw[i]['results'][k]:,.1f} ms",size=15)
for i,n in enumerate(['Before','After']):label(44,728+i*30,n,'#c5bddf',15)
label(44,804,'Chrome DevTools profiler  /  500 µs target sampling interval  /  1440 × 810  /  single local run per revision',size=15,w=600)
for j,t in enumerate(['200 idle Studio updates, 36 unchanged waveform redraws, 20 A/B switches, 300 channel slider inputs, 300 transport updates,','130 synthetic 80-row Spectrum draws and 40 idle Spectrum updates. Synchronous JS workload with animation scheduling held.','Excluded from this test: model wait time, startup, GPU presentation, audio export and separation. No inference about total app speed.']):
 label(44,840+j*25,t,'#c5bddf',15)
svg.append('</svg>')
Path('browser-flame.svg').write_text('\n'.join(svg),encoding='utf-8')
import xml.etree.ElementTree as ET
ET.parse('browser-flame.svg')

