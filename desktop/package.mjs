import {packager} from '@electron/packager'
import {execFileSync} from 'node:child_process'
import {fileURLToPath} from 'node:url'
import fs from 'node:fs'
import path from 'node:path'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const mac=process.platform==='darwin', personal=process.argv.includes('--private-demo')
if(personal && mac)throw Error('Private demo available on local Windows build only')
const root=path.resolve('build/shell')
const assets=path.resolve('../Engine')
const out=path.resolve('out')
const work=path.resolve('build/studio-engine')
const profile=personal?'Personal':'Desktop'
const meta=JSON.parse(fs.readFileSync('package.json','utf8'))
delete meta.devDependencies
meta.author='Daniel Kilgore'
meta.personal=personal
fs.mkdirSync(root,{recursive:true})
fs.writeFileSync(path.join(root,'package.json'),JSON.stringify(meta))
for(const file of ['main.cjs','smoke.cjs'])fs.copyFileSync(file,path.join(root,file))
fs.copyFileSync(path.join(assets,'CUEFORM.png'),path.join(root,'CUEFORM.png'))
const html=fs.readFileSync(path.join(assets,'CUEFORM.html'),'utf8')
const style=html.slice(html.indexOf('#splash{'),html.indexOf(' [hidden]{display:none!important}'))
const word=html.match(/<svg id="word"[^]*?<\/svg>/)[0]
const opening=html.slice(html.indexOf('<div id="splash">'),html.indexOf('<header>')).replace(/<svg class="meter"[^]*?<\/svg>/,'').replace(/<div class="status">.*?<\/div>/,'')
fs.writeFileSync(path.join(root,'opening.html'),'<!DOCTYPE html><meta charset="utf-8"><style>'+style+'</style>'+opening+'<div style="position:absolute;visibility:hidden">'+word+'</div>')
const [folder]=await packager({
  dir:root,out:path.resolve('build/packages'),name:'CUEFORM',electronVersion:'45.8.2',
  platform:process.platform,arch:process.arch,overwrite:true,prune:false,asar:true,
  download:process.env.ELECTRON_CACHE?{cacheRoot:process.env.ELECTRON_CACHE}:{},
  appBundleId:'com.daniellawrencekilgore.cueform',appVersion:meta.version,
  icon:path.join(assets,'CUEFORM.'+(mac?'icns':'ico')),extraResource:mac?[]:[work],
  extendInfo:{NSMicrophoneUsageDescription:'Record audio for your mix when you choose Record microphone.'},
  osxSign:false
})
const platform=mac?'Mac-'+process.arch:'Windows-'+process.arch
const dest=path.join(out,'CUEFORM-'+profile+'-'+platform)
if(fs.existsSync(dest))throw Error('Output already exists. Move the previous build before packaging: '+dest)
fs.mkdirSync(dest,{recursive:true})
if(mac){
  const app=path.join(dest,'CUEFORM.app')
  fs.renameSync(path.join(folder,'CUEFORM.app'),app)
  // Preserve the framework's relative symlinks when relocating the frozen engine.
  execFileSync('/usr/bin/ditto',[work,path.join(app,'Contents/Resources/studio-engine')])
  execFileSync('python3',['-c',[
    'from pathlib import Path',
    'import sys',
    'root=Path(sys.argv[1]).resolve()',
    'for link in root.rglob("*"):',
    '    if link.is_symlink() and (link.readlink().is_absolute() or not link.resolve(strict=True).is_relative_to(root)):',
    '        raise ValueError(f"Outside app: {link} -> {link.readlink()}")'
  ].join('\n'),app],{stdio:'inherit'})
  for(const name of ['LICENSE','LICENSES.chromium.html']){
    if(fs.existsSync(path.join(folder,name)))fs.copyFileSync(path.join(folder,name),path.join(app,'Contents/Resources',name))
  }
  execFileSync('codesign',['--force','--deep','--sign','-',app],{stdio:'inherit'})
  execFileSync('codesign',['--verify','--deep','--strict',app],{stdio:'inherit'})
}else{
  const csc=path.join(process.env.SystemRoot,'Microsoft.NET','Framework64','v4.0.30319','csc.exe')
  execFileSync(csc,['/nologo','/target:winexe','/optimize+','/reference:System.Windows.Forms.dll',
    '/win32icon:'+path.join(assets,'CUEFORM.ico'),'/out:'+path.join(dest,'CUEFORM.exe'),'Launcher.cs'],{stdio:'inherit'})
  fs.renameSync(folder,path.join(dest,'App'))
}
console.log(dest)

