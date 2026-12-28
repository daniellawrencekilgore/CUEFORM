'use strict'
const {app, BrowserWindow, Menu, dialog, shell, session, systemPreferences} = require('electron')
const {spawn} = require('node:child_process')
const {randomBytes} = require('node:crypto')
const {createInterface} = require('node:readline')
const fs = require('node:fs')
const os = require('node:os')
const path = require('node:path')
const mac = process.platform === 'darwin'
const smoke = process.argv.includes('--cueform-smoke')
const personal = require('./package.json').personal === true
const resources = process.resourcesPath
const studio = path.join(resources, 'studio-engine')
let win, child, closing = false, origin = '', launchTimer
let downloads = 0, engineReady = false, calls = 0
const home = smoke ? fs.mkdtempSync(path.join(os.tmpdir(),'cueform-smoke-')) :
  personal ? path.resolve(resources,'../../..') : path.join(app.getPath('appData'),'CUEFORM')
const profile = path.join(home,'Profile')
fs.mkdirSync(profile,{recursive:true})
app.setPath('userData',profile)
app.setPath('sessionData',profile)
if (smoke) {
  app.commandLine.appendSwitch('mute-audio')
  app.commandLine.appendSwitch('enable-unsafe-swiftshader')
}
if (process.platform === 'win32') app.setAppUserModelId('com.daniellawrencekilgore.cueform')
if (!app.requestSingleInstanceLock()) app.exit(0)
else {
  app.on('second-instance',()=>{
    if(win && !win.isDestroyed()){if(win.isMinimized()) win.restore(); win.show(); win.focus()}
  })
  app.on('window-all-closed',()=>app.quit())
  app.on('before-quit',()=>stop())
  app.whenReady().then(start).catch(fail)
}
function stop(){
  if(closing)return
  closing=true
  clearTimeout(launchTimer)
  if(child && child.exitCode===null) child.stdin.end()
}
function fail(err){
  if(closing)return
  stop()
  const msg=String(err?.message||err).slice(0,480)
  if(smoke)console.error('CUEFORM CHECK FAILED',msg)
  else dialog.showErrorBox('CUEFORM could not open',msg+'\nPlease reopen the complete extracted application.')
  app.exit(1)
}
function secureWindow(contents,secret) {
  const ses=session.defaultSession
  const allowed=url=>origin && url.startsWith(origin+'/')
  ses.webRequest.onBeforeSendHeaders({urls:['http://127.0.0.1/*']},(req,done)=>{
    if(!allowed(req.url))return done({cancel:true})
    if(req.url.endsWith('/engineer')){
      calls++
      if(smoke)return done({cancel:true})
    }
    req.requestHeaders['X-Cueform-Window']=secret
    done({requestHeaders:req.requestHeaders})
  })
  contents.on('will-navigate',(e,url)=>{if(!allowed(url)) e.preventDefault()})
  contents.on('will-attach-webview',e=>e.preventDefault())
  contents.setWindowOpenHandler(({url})=>{
    const u=new URL(url)
    if(u.protocol==='https:' && /(^|\.)(youtube\.com|youtu\.be|youtube-nocookie\.com)$/i.test(u.hostname))
      shell.openExternal(u.href).catch(()=>{})
    return {action:'deny'}
  })
  ses.setPermissionCheckHandler((wc,p,url)=>wc===contents && allowed(url) && p==='media')
  ses.setPermissionRequestHandler(async(wc,p,reply,details)=>{
    if(wc!==contents || !allowed(wc.getURL()) || p!=='media' || smoke ||
       !details.mediaTypes?.every(type=>type==='audio')) return reply(false)
    try{
      const answer=await dialog.showMessageBox(win,{message:'Use your microphone to record audio?',buttons:['Cancel','Record'],cancelId:0,defaultId:0})
      reply(answer.response===1 && (!mac || await systemPreferences.askForMediaAccess('microphone')))
    }catch{reply(false)}
  })
  ses.on('will-download',(event,item)=>{
    if(!item.getURL().startsWith('blob:'+origin+'/')){event.preventDefault();return}
    if(smoke)item.setSavePath(path.join(home,'test.wav'))
    else item.setSaveDialogOptions({title:'Export from CUEFORM',defaultPath:path.join(app.getPath('downloads'),path.basename(item.getFilename()))})
    item.once('done',(_,state)=>{
      if(state==='completed')downloads++
      if(state==='interrupted' && !smoke) dialog.showErrorBox('Export interrupted','Choose another location and retry.')
    })
  })
}
async function start(){
  if(mac)Menu.setApplicationMenu(Menu.buildFromTemplate([{role:'appMenu'},{role:'editMenu'},{role:'viewMenu'},{role:'windowMenu'}]))
  else Menu.setApplicationMenu(null)
  win=new BrowserWindow({title:'CUEFORM',width:1440,height:940,minWidth:840,minHeight:600,
    show:!smoke,backgroundColor:'#090910',icon:path.join(__dirname,'CUEFORM.png'),
    webPreferences:{sandbox:true,contextIsolation:true,nodeIntegration:false,backgroundThrottling:!smoke}})
  const page=win.webContents
  const secret=randomBytes(32).toString('hex')
  secureWindow(page,secret)
  page.on('render-process-gone',()=>fail('The studio window closed unexpectedly.'))
  page.on('page-title-updated',e=>e.preventDefault())
  if(smoke)page.on('console-message',details=>{if(details.level==='error')console.error('UI error: '+details.message.slice(0,200))})
  const intro=win.loadFile(path.join(__dirname,'opening.html')).catch(fail)
  const env={...process.env}
  if(mac)env.PATH=[env.PATH,path.join(os.homedir(),'.local/bin'),'/opt/homebrew/bin','/usr/local/bin'].join(':')
  const exe=path.join(studio,'studio-engine'+(mac?'':'.exe'))
  child=spawn(exe,[],{cwd:home,env,windowsHide:true,stdio:['pipe','pipe','pipe']})
  child.on('error',fail)
  child.stdin.on('error',fail)
  child.on('exit',code=>fail('The bundled audio engine stopped ('+code+').'))
  child.stderr.on('data',data=>{if(smoke)process.stderr.write(data)})
  launchTimer=setTimeout(()=>fail('The audio engine did not finish starting.'),smoke?150000:90000)
  const lines=createInterface({input:child.stdout})
  lines.on('line',line=>{
    if(smoke)console.log(line.startsWith('{')?'Studio listening':line)
    if(line==='ENGINE_FAILED')return fail('Audio libraries could not load.')
    if(line==='ENGINE_READY'){
      engineReady=true
      if(!smoke)clearTimeout(launchTimer)
      return
    }
    if(origin)return
    try {
      const {port,key}=JSON.parse(line)
      if(!Number.isInteger(port)||port<18871||port>18890||!/^[A-Za-z0-9_-]{32}$/.test(key))throw Error('Invalid startup response.')
      origin='http://127.0.0.1:'+port
      intro.then(()=>win.loadURL(origin+'/'+key+'/')).then(async()=>{
        if(!smoke)return
        console.log("Studio loaded");const check=require('./smoke.cjs')
        await check(page,origin,()=>engineReady&&downloads===1&&calls===0,home)
        console.log('CUEFORM DESKTOP PASS')
        stop()
        app.exit(0)
      }).catch(fail)
    } catch(e){fail(e)}
  })
  child.stdin.write(JSON.stringify({secret,home,check:smoke})+'\n')
}

