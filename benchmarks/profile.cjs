const fs=require('fs'),path=require('path'),assert=require('assert'),{pathToFileURL}=require('url')
const {chromium}=require('playwright-core')
let browser
;(async()=>{
// Usage: node profile.cjs /path/to/Engine/CUEFORM.html before
// Or pass a running CUEFORM loopback URL to test external demo assets.
const source=process.argv[2],file=process.argv[3]||'after'
if(!source||!['before','after'].includes(file)) throw Error('Pass CUEFORM.html or local URL followed by before or after')
const url=/^http:\/\/127\.0\.0\.1:[0-9]+\//.test(source)?source:pathToFileURL(path.resolve(source)).href
browser=await chromium.launch({channel:'chrome',args:['--mute-audio','--disable-background-timer-throttling','--autoplay-policy=no-user-gesture-required']})
const p=await browser.newPage({viewport:{width:1440,height:810},deviceScaleFactor:1})
let out={},errors=[]
p.on('pageerror',e=>{errors.push(e.message);console.log('ERROR',e.message)})
await p.addInitScript(()=>{const raf=window.requestAnimationFrame.bind(window);window.requestAnimationFrame=f=>f.name==='frame'?0:raf(f)})
const ev=(f,x)=>p.evaluate(f,x)
await p.goto(url)
await p.waitForFunction(()=>ready&&step===0,null,{timeout:100000})

await ev(()=>{$('skip').click();all('nav button')[0].click();setEdit(false);choose(4);frame()})
const cdp=await p.context().newCDPSession(p)
await cdp.send('Profiler.enable');await cdp.send('Profiler.setSamplingInterval',{interval:500});await cdp.send('Profiler.start')
let results=await ev(()=>{
 const now0=performance.now()
 function idleStudio(){for(let i=0;i<200;i++)frame()}
 function redraw(){for(let i=0;i<36;i++)drawWaves()}
 function switching(){for(let i=0;i<20;i++)ab(i%2===0)}
 function sliders(){const slider=$('inspector').querySelector('[data-param=vol]');for(let i=0;i<300;i++){slider.value=i%120;slider.oninput()}}
 function transport(){run();for(let i=0;i<300;i++)frame();halt()}
 function waterfall(){
   all('nav button')[1].click();size()
   historyRows=Array.from({length:80},(_,i)=>({v:bins.map((_,j)=>128+100*Math.sin(j/11+i/16)),t:i*.04}))
   for(let i=0;i<130;i++){c.clearRect(0,0,W,H);spectrum(1)}
 }
 function idleSpectrum(){for(let i=0;i<40;i++)frame()}
 const time={}
 for(let f of [idleStudio,redraw,switching,sliders,transport,waterfall,idleSpectrum]){let t=performance.now();f();time[f.name]=performance.now()-t}
 time.total=performance.now()-now0
 return time
})
let {profile}=await cdp.send('Profiler.stop')
await cdp.detach()
const slim=profile.nodes.map(({id,callFrame,children})=>({id,name:callFrame.functionName||'(anonymous)',children}))
fs.writeFileSync(file+'-samples.json',JSON.stringify({results,samples:profile.samples,timeDeltas:profile.timeDeltas,nodes:slim}))
console.log(file,results,errors);assert.equal(errors.length,0)
})().catch(e=>{console.error(e);process.exitCode=1}).finally(async()=>{await browser?.close()})

