// Fixed offline smoke test. No input scripts, remote debugging or paid calls.
const fs=require('node:fs'),path=require('node:path')
module.exports=async function check(page,origin,complete,home){
  const res=await fetch(origin+'/cueform-ready')
  console.log("Private local service check",res.status)
  if(res.status!==403)throw Error('Audio service accessible outside desktop')
  const run=fn=>page.executeJavaScript('('+fn.toString()+')()',true)
  const wait=async fn=>{
    for(let i=0;i<500;i++){
      if(await fn())return
      await new Promise(resolve=>setTimeout(resolve,150))
    }
    throw Error('Timed out: '+String(fn).slice(0,170))
  }
  await wait(()=>run(()=>typeof ready!=='undefined'&&ready&&step===0))
  await run(()=>{
    if(!science||names.length!==7||typeof require!=='undefined')throw Error('Invalid desktop environment')
    $('skip').click()
    $('connection').click()
    const legal=$('legal')
    legal.querySelector('summary').click()
    legal.querySelector(':scope > details > summary').click()
    if(!$('libraryHelp').open||!legal.open||!legal.innerText.includes('CUEFORM Software License v1.0')||
       !legal.innerText.includes('9. Duration and contact')||legal.querySelector('input,form,button'))
      throw Error('License display')
    $('libraryHelp').close()
    $('play').click()
  })
  console.log("Ready, testing playback")
  await wait(()=>run(()=>playing&&ctx.state==='running'&&now()>.05))
  await run(async()=>{
    $('play').click()
    for(const n of [1,2,0]){switchLook(n);await lookTransition?.finished;if(skin!==n)throw Error('Theme')}
    prefs.model='local'
    const b=ctx.createBuffer(2,44100*2,44100)
    for(let c=0;c<2;c++){
      const d=b.getChannelData(c)
      for(let i=0;i<d.length;i++)d[i]=.2*Math.sin(i/61)+.13*Math.sin(i/(6+c))
    }
    const f=new File([wav(b)],'Test.wav',{type:'audio/wav'})
    await selectSource(f)
    if(!pending||busy||custom)throw Error('Import unexpectedly analyzed')
    await openSelection()
    if(!custom||busy)throw Error('Local analysis failed')
    restoreSong(false)
    await selectSource(f)
    if($('again').textContent!=='Show layers')throw Error('No cache')
    await openSelection()
    if(!mixPlan.restored)throw Error('Restore failed')
    $('exportBtn').click();$('mix').click()
  })
  console.log("Checking WAV export")
  await wait(complete)
  const data=fs.readFileSync(path.join(home,'test.wav'))
  if(data.length!==352844||data.toString('ascii',0,4)!=='RIFF')throw Error('Invalid WAV')
}

