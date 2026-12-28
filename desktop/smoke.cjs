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
    if(useDirectoryHandles||!$('dirPick').webkitdirectory)throw Error('Desktop folder picker missing')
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
  })
  // Two real files in a disposable folder. Intercept only the OS chooser on
  // unattended runners. Native QA can opt into the actual system dialog.
  const dir=path.join(home,'Folder test')
  fs.mkdirSync(dir)
  for(const name of ['A.wav','B.wav']){
    const pcm=Buffer.alloc(352844)
    pcm.write('RIFF');pcm.writeUInt32LE(pcm.length-8,4);pcm.write('WAVEfmt ',8)
    pcm.writeUInt32LE(16,16);pcm.writeUInt16LE(1,20);pcm.writeUInt16LE(2,22)
    pcm.writeUInt32LE(44100,24);pcm.writeUInt32LE(176400,28)
    pcm.writeUInt16LE(4,32);pcm.writeUInt16LE(16,34)
    pcm.write('data',36);pcm.writeUInt32LE(pcm.length-44,40)
    for(let i=0;i<88200;i++)for(let c=0;c<2;c++){
      pcm.writeInt16LE(Math.round(6000*Math.sin(i/(name==='A.wav'?61:45))+4000*Math.sin(i/(6+c))),44+4*i+2*c)
    }
    fs.writeFileSync(path.join(dir,name),pcm)
  }
  fs.writeFileSync(path.join(dir,'ignore.txt'),'')
  const native=process.env.CUEFORM_TEST_NATIVE_DIALOG==='1'
  const picker=page.debugger
  let chosen=null
  const onMessage=(_,method,params)=>{if(method==='Page.fileChooserOpened')chosen=params}
  if(!native){
    picker.attach('1.3')
    picker.on('message',onMessage)
    await picker.sendCommand('Page.enable')
    await picker.sendCommand('Page.setInterceptFileChooserDialog',{enabled:true})
  }else console.log('Native folder:',dir)
  try{
    for(const refresh of [false,true]){
      chosen=null
      await run(refresh?()=>$('scan').click():()=>$('connect').click())
      if(!native){
        await wait(()=>!!chosen)
        await picker.sendCommand('DOM.setFileInputFiles',{backendNodeId:chosen.backendNodeId,files:[dir]})
      }
      await wait(()=>run(refresh?()=>filesInFolder.length===3:()=>filesInFolder.length===2))
      if(!await run(()=>$('songs').querySelectorAll('optgroup').length===1&&
        $('songs').querySelector('optgroup').label==='Folder test · '+filesInFolder.length&&
        [...$('songs').querySelectorAll('optgroup option')].map(o=>o.text).join(',')===
          (filesInFolder.length===2?'A.wav,B.wav':'A.wav,B.wav,C.wav')&&
        !pending&&!busy&&!custom))throw Error('Incorrect folder entries')
      if(!refresh){
        fs.copyFileSync(path.join(dir,'A.wav'),path.join(dir,'C.wav'))
      }
    }
  }finally{
    if(!native){picker.removeListener('message',onMessage);picker.detach()}
  }
  console.log('Folder selection and refresh passed')
  await run(async()=>{
    prefs.model='local'
    for(const [index,name,saved] of [[0,'A.wav',false],[1,'B.wav',false],[0,'A.wav',true]]){
      if(saved){prefs.model='opus';prefs.opus='high'}
      $('songs').value='f'+index
      await $('songs').onchange({target:$('songs')})
      if(pending?.file.name!==name||busy||$('again').disabled||
          $('again').textContent!==(saved?'Show layers':'Analyze'))throw Error('Unexpected action for '+name)
      await $('again').onclick()
      if(!custom||busy||pending||sourceName!==name||mixPlan.restored!==saved)throw Error('Failed to open '+name)
    }
    $('exportBtn').click();$('mix').click()
  })
  console.log('A/B/A Show layers passed')
  console.log("Checking WAV export")
  await wait(complete)
  const data=fs.readFileSync(path.join(home,'test.wav'))
  if(data.length!==352844||data.toString('ascii',0,4)!=='RIFF')throw Error('Invalid WAV')
}

