// Default: test both CLI protocols with isolated fixtures and no account.
// Live use requires explicit opt-in and a fresh, running browser installation.
const {chromium}=require(process.env.CUEFORM_PLAYWRIGHT||'playwright-core')
const assert=require('node:assert/strict')
const path=require('node:path')
const {spawn}=require('node:child_process')
const live=process.argv[2]==='--live'
const target=process.argv[3]
let browser,server
;(async()=>{
 let url
 if(live){
   assert(process.env.CUEFORM_TEST_PROVIDERS==='synthetic-audio-only')
   assert(/^1885[1-9]$|^18860$/.test(target))
   url='http://127.0.0.1:'+target+'/'
 }else{
   assert.equal(process.argv[2],'--fixtures')
   server=spawn(path.resolve(target,'Runtime/bin/python'),['-B',path.join(__dirname,'connected_host.py'),path.resolve(target)],{stdio:['ignore','pipe','inherit']})
   url=await new Promise((ok,no)=>{server.stdout.once('data',d=>ok(String(d).trim()));server.once('exit',()=>no(Error('server stopped')))})
 }
 browser=await chromium.launch({channel:'chrome',args:['--mute-audio','--enable-unsafe-swiftshader']})
 for(const [model,id,hz] of [['astra','gpt-6.3-astra',920],['opus','claude-opus-5-6',1150]]){
   const p=await browser.newPage({viewport:{width:1440,height:960}})
   const click=k=>p.click('#'+k)
   const wait=f=>p.waitForFunction(f,null,{timeout:65000})
   const errors=[]
   p.on('pageerror',e=>errors.push(e.message))
   p.on('dialog',async d=>{
     if(model==='astra'&&d.message().includes('Allow CUEFORM to send recordings'))return d.accept()
     errors.push(d.message().slice(0,125));await d.dismiss()
   })
   let calls=0
   p.on('request',r=>{if(r.url().endsWith('/engineer'))calls++})
   await p.goto(url);await wait(()=>ready&&step===0);await click('skip')
   assert(await p.evaluate(()=>localEngine&&science))
   await click('modelBtn');await click('modelDisplay')
   await p.locator('#pickModel input[value='+model+']').click()
   await p.locator('#effortGroup input[value=medium]').click()
   await p.locator('#review').uncheck()
   await p.locator('#allowFallback').uncheck()
   await click('saveModel')
   const encoded=await p.evaluate(f=>{
     const b=ctx.createBuffer(2,44100*4,44100)
     for(let c=0;c<2;c++){
       const a=b.getChannelData(c)
       for(let i=0;i<a.length;i++){
         const t=i/44100
         a[i]=.24*Math.sin(2*Math.PI*110*t)+.19*(c?.21:1)*Math.sin(2*Math.PI*f*t)*Math.exp(-7*(t%.5))
       }
     }
     return Array.from(new Uint8Array(wav(b)))
   },hz)
   await click('source');await p.setInputFiles('#file',{name:'Calibration-'+model+'.wav',mimeType:'audio/wav',buffer:Buffer.from(encoded)})
   await wait(()=>pending&&!pending.reading)
   assert.equal(await p.locator('#again').innerText(),'Analyze')
   assert.equal(calls,0)
   const res=p.waitForResponse(r=>r.url().endsWith('/engineer'),{timeout:410000})
   const start=Date.now()
   await click('again')
   const response=await res
   assert.equal(response.status(),200)
   const data=await response.body()
   if(response.headers()['content-type'].includes('json'))throw Error(JSON.parse(data).error)
   const m=JSON.parse(data.subarray(4,4+data.readUInt32LE(0)))
   assert.equal(m.modelId,id);assert.equal(m.effort,'medium');assert(!m.fallback&&m.stored)
   assert(m.names.length>=2)
   assert.equal(!!m.ticket,model==='astra')
   assert.equal(m.audioSeconds,model==='astra'?4:0)
   await wait(()=>custom&&!busy&&!pending)
   console.log(live?'LIVE':'FIXTURE',id,m.effort,m.names.length,'layers',((Date.now()-start)/1000).toFixed(2),'seconds')
   await p.selectOption('#songs','short');await wait(()=>!custom)
   await p.selectOption('#songs','recent');await wait(()=>pending&&!pending.reading)
   assert.equal(await p.locator('#again').innerText(),'Show layers')
   await click('again');await wait(()=>custom&&!busy&&mixPlan.restored)
   assert.equal(calls,1);assert.deepEqual(errors,[])
   console.log(model,'Show layers passed, one request total')
   await p.close()
 }
})().catch(e=>{console.error(e.message.slice(0,375));process.exitCode=1}).finally(async()=>{server?.kill();await browser?.close()})
