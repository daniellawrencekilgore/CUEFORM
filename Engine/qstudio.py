from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import json,os,sys,threading,webbrowser,time,re,secrets,subprocess
ROOT=Path(__file__).resolve().parent
key=secrets.token_urlsafe(24)
lock=threading.Lock()
status=('Ready',None,0,False)
active=None
from functools import lru_cache
import hashlib,importlib.util

def installation():
    # A launcher must never reconnect to an older checkout on the same PC.
    h=hashlib.sha256(os.fsencode(ROOT))
    files=('CUEFORM.html','CUEFORM.png') if getattr(sys,'frozen',False) else ('CUEFORM.html','qstudio.py','spectral.py','advisor.py')
    for file in files:
        st=(ROOT/file).stat()
        h.update(f'{st.st_size}:{st.st_mtime_ns}'.encode())
    return h.hexdigest()[:20]

build=installation()
dsp=None
_has_science=all(importlib.util.find_spec(name) for name in ('numpy','scipy'))
_loading=threading.Lock()

def load_science():
    global dsp,np,advisor,_has_science
    with _loading:
        if _has_science and dsp is None:
            try:
                import numpy as np
                import advisor
                import spectral as engine
                dsp=engine
            except (ImportError,OSError):
                _has_science=False
    return dsp is not None

# Library and test callers expect the engine modules to be available on import.
# The launcher can initialize them in parallel with the browser.
if __name__!='__main__':load_science()

@lru_cache(maxsize=1)
def _page(path,stamp,science):
    data=path.read_bytes()
    return data.replace(b'<body data-skin=',b'<body data-science="yes" data-skin=',1) if science else data

def page():
    path=ROOT/'CUEFORM.html'
    return _page(path,path.stat().st_mtime_ns,_has_science)

# Accumulate just one window at a time. Sample positions must match
# the former five-second-stride search, including tie order.
def loudest(x,n):
    if n==len(x):return 0
    hop=5*44100
    starts=range(0,len(x)-n+1,hop)
    energies=np.array([np.sum(x[s:s+hop:8]**2,dtype=np.float64)
                       for s in range(0,starts[-1]+n,hop)])
    return int(np.argmax(np.convolve(energies,np.ones(n//hop),'valid')))*hop

def merge(x,y,check):
    # Compute the downsampled Gram matrix once. Rebuild only one row
    # when layers coalesce, preserving the original threshold and order.
    levels=np.einsum('ijk,ijk->i',y,y,dtype=np.float64)/(2*len(x))
    keep=[]
    sample=np.ascontiguousarray(y[:,::8]).reshape(len(y),-1)
    gram=sample@sample.T
    for i in np.argsort(-levels):
        check()
        dest=next((j for j in keep if gram[i,j]>.985*np.sqrt(gram[i,i]*gram[j,j])),None)
        if keep and levels[i]<levels.max()*1e-5:dest=keep[0]
        if dest is None:keep.append(int(i))
        else:
            y[dest]+=y[i]
            sample[dest]+=sample[i]
            gram[dest]=gram[:,dest]=np.einsum('ij,j->i',sample,sample[dest])
    del sample
    keep.sort()
    total=0.
    for start in range(0,len(x),131072):
        check()
        stop=start+131072
        residual=x[start:stop].copy()
        for i in keep:residual-=y[i,start:stop]
        if not np.isfinite(residual).all() or np.max(abs(residual))>.0001:raise ValueError('Reconstruction failed')
        total+=np.sum(residual**2,dtype=np.float64)
    return keep,dsp.db(total/x.size)

def process(x,req,event):
    global status
    def check():
        if event.is_set():raise InterruptedError()
    reviewing=False
    def stage(s,until=None):
        global status
        check()
        status=(s,until,time.monotonic(),reviewing)
    advisor.cancelled=event
    stage('Measuring the stereo spectrum and timing…')
    m=dsp.study(x,check)
    if m['rms']<-85:raise ValueError('No active signal')
    m['media']='video soundtrack' if req['video'] else 'audio'
    stage('Matching repeated backing, lead pitch and drum transients…')
    song=dsp.context(x,check)
    m.update(dsp.describe_context(song))
    req=dict(req,progress=stage)
    if req['model']=='astra' or req.get('fallback'):
        req['clips']=[dsp.attachment(x)]
    stage('Preparing analysis · '+req['effort'])
    raw=dsp.design(m,req)
    # Select a high-energy passage without changing the source.
    n=min(len(x),25*44100)
    start=loudest(x,n)
    initial=raw
    review_ticket=''
    examples=[]
    # Reuse the full-song context for trials so elapsed time and recurring
    # accompaniment correspond to the same part in trial and final output.
    start=start//dsp.H*dsp.H
    section=x[start:start+n]
    sample={k:a[start//dsp.H:] for k,a in song.items()}
    def trial(result):
        stage('Testing the program on a busy passage…')
        y=dsp.render(section,result['program'],check,song=sample,offset=start)
        if req['refine'] and result is initial and raw.get('ticket') and len(y)>1:
            target=next((k for k,(label,_) in enumerate(result['program']['layers']) if re.search('vocal|voice|singer|speech|dialog',label,re.I)),int(np.argmax(np.mean(y*y,axis=(1,2)))))
            examples.extend([dsp.attachment(y[target]),dsp.attachment(section-y[target])])
            examples.append(result['program']['layers'][target][0])
        stats=dsp.evaluate(section,y)
        return stats,y if n==len(x) else None
    # Without review the first-pass program is final. Measure the same loud
    # window in the actual result instead of rendering a redundant 25s preview.
    stats,preview=trial(raw) if req['refine'] else (None,None)
    def overlap(s):return float(np.max(np.abs(s['correlation'])))
    revision='One pass'
    if req['refine'] and len(stats['outputs'])>1:
        reviewing=True
        stage('Reviewing measured overlap and revising the program…')
        try:
            again={**req,'model':raw['model'],'effort':raw['effort'],'fallback':False}
            previous=dict(program=raw['program'],passage=stats)
            if examples:
                stage('Astra · reviewing audio from the first pass…')
                again['clips']=req['clips']+examples[:2]
                previous['audio_review']=f'Listen to the first attachment (whole mix), second ({examples[2]} solo) and third (remaining layers) for a sample starting at {start/44100:.2f} seconds. Identify leakage, lost detail and artifacts. Correct them without inventing parts. Include brief observations in heard.'
            revised=dsp.design(m,again,previous)
            review_ticket=revised.get('ticket','')
            test,second=trial(revised)
            if len(test['outputs'])>1 and overlap(test)<overlap(stats) and min(v['rms'] for v in test['outputs'])>m['rms']-48:
                revised['fallback']=raw['fallback'];raw=revised;stats=test;preview=second;revision='Revision retained for lower measured overlap'
            else:revision='First pass retained after review'
        except InterruptedError:raise
        except Exception:revision='Review failed · first pass retained'
    second=None
    reviewing=False
    stage('Rendering the full signal…')
    code=raw['program']
    y=preview if preview is not None else dsp.render(x,code,check,lambda v:stage('Rendering stereo layers · '+str(v)+'%'),song)
    check()
    if stats is None:
        stats=dsp.evaluate(section,y[:,start:start+n])
    # Merge negligible or almost identical outputs without losing their samples.
    keep,error=merge(x,y,check)
    names=[v[0] for v in code['layers']]
    meta=dict(model=raw['model'],modelId=raw.get('modelId',''),effort=raw['effort'],fallback=raw['fallback'],kind=code['kind'],names=[names[i] for i in keep],revision=revision,reason=str(code.get('rationale',''))[:650],overlap=round(overlap(stats),3),error=error,start=start/44100)
    meta.update(ticket=initial.get('ticket',''),reviewTicket=review_ticket,heard=str(code.get('heard',''))[:650],audioSeconds=round(len(x)/44100,2) if initial.get('ticket') else 0)
    meta['run']=secrets.token_hex(4)
    meta['time']=time.strftime('%Y-%m-%d %H:%M:%S')
    meta['formula']='\n'.join(k+' = '+v for k,v in code['variables']+code['layers'])
    return meta,(y[i,:,c] for i in keep for c in range(2))


# Versioned stereo results stay local to this installation. Cancelled
# writes never replace a complete analysis.
cache=ROOT.parent/'Saved analyses'
cache_name=re.compile(r'[0-9a-f]{64}-(astra|opus|sonnet|fable)-(low|medium|high|xhigh|max)-[01]\.cfa')
def cache_key(headers):
    digest=headers.get('X-Source-Hash','')
    name='-'.join((digest,headers.get('X-Model',''),headers.get('X-Effort',''),str(int(headers.get('X-Review')=='yes'))))+'.cfa'
    return name if cache_name.fullmatch(name) else None

def saved_result(headers,exact=False):
    digest=headers.get('X-Source-Hash','')
    if not re.fullmatch('[a-f0-9]{64}',digest) or not cache.is_dir():return None
    target=cache_key(headers)
    candidates=[]
    for f in cache.glob(digest+'-*.cfa'):
        if (exact and f.name!=target) or not cache_name.fullmatch(f.name) or f.is_symlink():continue
        try:candidates.append((f.name==target,f.stat().st_mtime_ns,f))
        except OSError:continue
    for _,_,path in sorted(candidates,reverse=True):
        try:
            with path.open('rb') as f:
                if f.read(4)!=b'CFA1':continue
                size=int.from_bytes(f.read(4),'little')
                if not 0<size<=65536:continue
                meta=json.loads(f.read(size))
                expected,flag=path.stem.rsplit('-',1)
                if meta['cacheKey']!='listen4/'+expected.replace('-','/')+'/'+str(flag=='1').lower():continue
                if not isinstance(meta.get('stamp'),(int,float)):continue
                if type(meta['length'])!=int or not 4410<=meta['length']<=300*44100:continue
                if not isinstance(meta['names'],list) or not 1<=len(meta['names'])<=24:continue
                if any(not isinstance(n,str) or not re.fullmatch('[A-Za-z0-9 -]{1,24}',n) for n in meta['names']):continue
                if meta['length']*8*len(meta['names'])+8+size!=os.fstat(f.fileno()).st_size:continue
                return path,meta,size
        except (ValueError,KeyError,OSError,TypeError,IndexError):continue
    return None

def write_channel(stream,a,event):
    # The array is usually a strided channel view. Pack a bounded slice,
    # then write the native buffer directly with no extra bytes copy.
    for start in range(0,len(a),262144):
        if event.is_set():raise InterruptedError()
        block=np.ascontiguousarray(a[start:start+262144],dtype='<f4')
        stream.write(memoryview(block).cast('B'))
    return 4*len(a)

def save_result(name,info,body,n,event):
    if not name or not cache_name.fullmatch(name) or not info.get('names') or n!=8*info.get('length',0)*len(info['names']):return False
    if not 35280<=n<=300*44100*8*len(info['names']):return False
    cache.mkdir(exist_ok=True)
    import shutil
    if shutil.disk_usage(cache).free < n+256*1024**2:raise OSError('Insufficient disk space')
    raw=json.dumps(info,ensure_ascii=False).encode()
    if len(raw)>65536:return False
    tmp=cache/(secrets.token_hex(16)+'.tmp')
    try:
        with tmp.open('xb') as f:
            f.write(b'CFA1'+len(raw).to_bytes(4,'little')+raw)
            left=n
            for a in body:
                if event.is_set():raise InterruptedError()
                left-=write_channel(f,a,event)
            if left:raise OSError('Incomplete save')
        if event.is_set():raise InterruptedError()
        tmp.replace(cache/name)
        return True
    finally:
        if tmp.exists():tmp.unlink()


class Handler(BaseHTTPRequestHandler):
    def parse_request(self):
        if not super().parse_request():return False
        # The packaged studio is private to the window that started it.
        secret=getattr(self.server,'desktop_secret',None)
        if secret and self.headers.get('X-Cueform-Window')!=secret:
            self.send_error(403)
            return False
        return True
    def log_message(self,*a): pass
    def send_error(self,code,message=None,explain=None):
        # If Windows aborts a socket with an upload in flight, Chrome can
        # lose the error status (notably 409 Busy). Send the response FIN
        # first and discard pending input within a short, bounded window.
        super().send_error(code,message,explain)
        if self.command!='POST':return
        import socket
        try:
            self.connection.shutdown(socket.SHUT_WR)
            self.connection.settimeout(.1)
            until=time.monotonic()+.5
            while time.monotonic()<until and self.rfile.read1(65536):
                pass
        except OSError:pass
    def headers_for(self,mime,n):
        self.send_response(200)
        for k,v in [('Content-Type',mime),('Content-Length',str(n)),('Cache-Control','no-store'),('Referrer-Policy','no-referrer'),('X-Content-Type-Options','nosniff')]:
            self.send_header(k,v)
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Cross-Origin-Resource-Policy','same-origin')
        self.end_headers()
    def send(self,b,mime):
        self.headers_for(mime,len(b));self.wfile.write(b)
    def do_GET(self):
        if self.headers.get('Host')!=self.server.addr:return self.send_error(403)
        if self.path in ('/favicon.ico','/'+key+'/CUEFORM.png'):
            icon=ROOT/'CUEFORM.png'
            if not icon.is_file() or icon.is_symlink():return self.send_error(404)
            return self.send(icon.read_bytes(),'image/png')
        if self.path=='/cueform-ready':
            self.send_response(204)
            self.send_header('X-Cueform','cueform-listen-v4.2')
            self.send_header('X-Cueform-Build',build)
            self.end_headers()
            return
        self.server.last=time.monotonic()
        if self.path=='/'+key+'/':
            return self.send(page(),'text/html; charset=utf-8')
        if re.fullmatch('/'+key+r'/demo/part(?:[0-7]\.flac|7\.mp3)',self.path):
            folder=ROOT/'demo'
            asset=folder/self.path.rsplit('/',1)[1]
            if asset.is_symlink() or folder.resolve()!=folder or not asset.is_file():
                return self.send_error(404)
            try:
                with asset.open('rb') as src:
                    self.headers_for('audio/mpeg' if asset.suffix=='.mp3' else 'audio/flac',os.fstat(src.fileno()).st_size)
                    self.connection.sendfile(src)
            except (BrokenPipeError,ConnectionResetError):pass
            return
        if self.path=='/'+key+'/status':
            task=active
            if not task or self.headers.get('X-Job')!=task[0]:return self.send(b'null','application/json')
            title,until,last,review=status
            now=time.monotonic()
            data=dict(stage=title,review=review,remaining=max(0,round(until-now)) if until else None,age=int(max(0,now-last)))
            return self.send(json.dumps(data).encode(),'application/json')
        if re.fullmatch(r'/(?:[A-Za-z0-9_-]{32}/)?',self.path) and self.headers.get('Sec-Fetch-Dest','document')=='document':
            self.send_response(302)
            self.send_header('Location','/'+key+'/')
            self.send_header('Cache-Control','no-store')
            self.send_header('Referrer-Policy','no-referrer')
            self.end_headers()
            return
        self.send_error(404)
    def do_POST(self):
        global status,active
        if self.headers.get('Host')!=self.server.addr or self.headers.get('Origin')!='http://'+self.server.addr or self.headers.get('Content-Type')!='application/octet-stream':return self.send_error(403)
        jid=self.headers.get('X-Job','')
        if not re.fullmatch('[a-f0-9-]{36}',jid):return self.send_error(400)
        if self.path=='/'+key+'/cancel':
            task=active
            if task and task[0]==jid:task[1].set()
            return self.send(b'','text/plain')
        if self.path=='/'+key+'/forget':
            if not lock.acquire(False):return self.send_error(409)
            try:
                if cache.is_dir():
                    for path in cache.glob('*.cfa'):
                        if cache_name.fullmatch(path.name) and not path.is_symlink():path.unlink(missing_ok=True)
            except OSError:return self.send_error(409)
            finally:lock.release()
            return self.send(b'','text/plain')
        if self.path in ('/'+key+'/saved','/'+key+'/restore'):
            record=saved_result(self.headers,exact=self.path.endswith('/restore'))
            if not record:return self.send(b'null','application/json')
            path,meta,size=record
            if self.path.endswith('/saved'):return self.send(json.dumps(dict(cacheKey=meta['cacheKey'],stamp=meta['stamp'],labels=meta['names'],length=meta['length'])).encode(),'application/json')
            try:src=path.open('rb')
            except OSError:return self.send_error(409)
            with src:
                if src.read(4)!=b'CFA1' or int.from_bytes(src.read(4),'little')!=size:return self.send_error(409)
                if json.loads(src.read(size))!=meta:return self.send_error(409)
                self.headers_for('application/octet-stream',os.fstat(src.fileno()).st_size-4)
                try:self.connection.sendfile(src,offset=4)
                except (BrokenPipeError,ConnectionResetError):pass
            return
        if self.path!='/'+key+'/engineer' or not load_science():return self.send_error(403)
        # Reject invalid headers before reserving the single analysis slot.
        try:n=int(self.headers.get('Content-Length',0))
        except ValueError:return self.send_error(400)
        if n<35280 or n>300*44100*8 or n%8:return self.send_error(413)
        req=dict(model=self.headers.get('X-Model'),effort=self.headers.get('X-Effort'),fallback=self.headers.get('X-Fallback')=='yes',refine=self.headers.get('X-Review')=='yes',video=self.headers.get('X-Video')=='yes')
        if req['model'] not in advisor.MODELS or req['effort'] not in (['low','medium','high','xhigh','max'] if req['model']=='astra' else ['low','medium','high']):return self.send_error(400)
        if (req['model']=='astra' or req['fallback']) and self.headers.get('X-Attach-Audio')!='yes':return self.send_error(400)
        if not lock.acquire(False):return self.send_error(409)
        event=threading.Event()
        status=('Reading the recording…',None,time.monotonic(),False)
        active=jid,event
        sent=False
        try:
            self.connection.settimeout(120)
            x=np.empty(n//4,dtype='<f4')
            view=memoryview(x).cast('B')
            for start in range(0,n,1024*1024):
                if event.is_set():raise InterruptedError()
                block=view[start:start+1024*1024]
                if self.rfile.readinto(block)!=len(block):return self.send_error(400)
                samples=x[start//4:(start+len(block))//4]
                if not np.isfinite(samples).all() or samples.max()>32 or samples.min()<-32:return self.send_error(400)
            x=x.reshape(2,-1).T
            began=time.monotonic()
            meta,channels=process(x,req,event)
            name=cache_key(self.headers)
            if name and meta.get('fallback'):
                # Cache under the provider that actually produced the layers.
                name=cache_key({'X-Source-Hash':self.headers.get('X-Source-Hash'),
                                'X-Model':meta['model'],'X-Effort':meta['effort'],
                                'X-Review':self.headers.get('X-Review')})
            if name:
                import itertools
                status=('Saving layers on this computer…',None,time.monotonic(),False)
                meta.update(cacheKey='listen4/'+name[:-4].replace('-','/').rsplit('/',1)[0]+'/'+str(req['refine']).lower(),stamp=int(time.time()*1000),length=len(x),elapsed=round(time.monotonic()-began,2),stored=True)
                stream,channels=itertools.tee(channels)
                try:meta['stored']=save_result(name,meta,stream,n*len(meta['names']),event)
                except InterruptedError:raise
                except OSError:meta['stored']=False
            head=json.dumps(meta).encode()
            status=('Loading the finished layers…',None,time.monotonic(),False)
            self.headers_for('application/octet-stream',4+len(head)+len(meta['names'])*n)
            sent=True
            self.wfile.write(len(head).to_bytes(4,'little')+head)
            for a in channels:
                if event.is_set():break
                write_channel(self.wfile,a,event)
        except (BrokenPipeError,ConnectionResetError,InterruptedError):pass
        except Exception as exc:
            reason='Program rejected or invalid response'
            if isinstance(exc,RuntimeError):reason=str(exc)[:100]
            if isinstance(exc,subprocess.TimeoutExpired):reason='CLI timed out'
            if isinstance(exc,MemoryError):reason='Insufficient memory · try a shorter clip'
            if not sent:self.send(json.dumps(dict(error=reason)).encode(),'application/json')
        finally:active=None;status=('Ready',None,0,False);lock.release()


def notify(message):
    if os.name=='nt':
        import ctypes
        ctypes.windll.user32.MessageBoxW(None,message,'CUEFORM',16)
    else:print(message)
def open_ui(url):
    if sys.platform == 'darwin':
        print('Local studio is running. Leave Terminal open.',flush=True)
        for folder in (Path('/Applications'),Path.home()/'Applications'):
            chrome=folder/'Google Chrome.app'
            if chrome.is_dir():
                if subprocess.run(['/usr/bin/open','-a',str(chrome),url]).returncode==0:return
    if not webbrowser.open(url):notify('Open this address in Chrome: '+url)
class StudioServer(ThreadingHTTPServer):
    allow_reuse_address=False
    def server_bind(self):
        import socket
        if hasattr(socket,'SO_EXCLUSIVEADDRUSE'):
            self.socket.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
        # HTTPServer resolves its own address with getfqdn, which can stall
        # macOS startup offline. Both launchers use numeric loopback only.
        from socketserver import TCPServer
        TCPServer.server_bind(self)
        self.server_name,self.server_port=self.server_address[:2]

def main():
    import http.client
    for port in range(18851,18861):
        try:
            listener=StudioServer(('127.0.0.1',port),Handler)
            break
        except OSError:
            conn=http.client.HTTPConnection('127.0.0.1',port,timeout=2)
            try:
                conn.request('GET','/cueform-ready')
                reply=conn.getresponse()
                if reply.status==204 and reply.getheader('X-Cueform')=='cueform-listen-v4.2' and reply.getheader('X-Cueform-Build')==build:
                    open_ui('http://127.0.0.1:'+str(port)+'/')
                    return
            except (OSError,http.client.HTTPException):pass
            finally:conn.close()
    else:raise OSError('No free local port')
    with listener as server:
        server.last=time.monotonic()
        def idle():
            while True:
                time.sleep(10)
                if time.monotonic()-server.last>600 and not lock.locked():
                    server.shutdown()
                    return
        threading.Thread(target=idle,daemon=True).start()
        server.addr='127.0.0.1:'+str(server.server_port)
        url='http://'+server.addr+'/'+key+'/'
        threading.Thread(target=load_science,daemon=True).start()
        threading.Thread(target=open_ui,args=(url,),daemon=True).start()
        try:server.serve_forever()
        except KeyboardInterrupt:pass

def desktop():
    global cache
    config=json.loads(sys.stdin.buffer.readline(16384))
    if config.get('check'):
        import faulthandler
        faulthandler.dump_traceback_later(20)
    secret=config['secret']
    if not re.fullmatch('[a-f0-9]{64}',secret):raise ValueError('Bad launch ticket')
    home=Path(config['home'])
    home.mkdir(exist_ok=True,parents=True)
    cache=home/'Saved analyses'
    # Prefer the same origin after restart to preserve the browser database.
    for port in range(18871,18891):
        try:
            server=StudioServer(('127.0.0.1',port),Handler)
            break
        except OSError:pass
    else:raise OSError('No local port available')
    with server:
        server.desktop_secret=secret
        server.addr='127.0.0.1:'+str(port)
        server.last=time.monotonic()
        def watch():
            # EOF also closes the engine if the parent crashes.
            os.read(sys.stdin.fileno(),1)
            if active:active[1].set()
            server.shutdown()
        print(json.dumps({'port':port,'key':key}),flush=True)
        def prepare():
            if not load_science():
                print('ENGINE_FAILED',flush=True)
                server.shutdown()
                return
            if config.get('check'):faulthandler.cancel_dump_traceback_later()
            print('ENGINE_READY',flush=True)
            watch()
        threading.Thread(target=prepare,daemon=True).start()
        server.serve_forever(poll_interval=.15)
        if lock.acquire(timeout=3):lock.release()

if __name__=='__main__':
    if getattr(sys,'frozen',False):
        desktop()
        sys.exit(0)
    try:main()
    except Exception as exc:notify('Could not start the local studio. Check Python, extracted files and local port access. '+type(exc).__name__)
