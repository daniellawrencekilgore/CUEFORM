"""Deterministic local smoke benchmark. No provider, network or music file required."""
from pathlib import Path
import sys,threading,time
import numpy as np
sys.path.insert(0,str(Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parents[1])/'Engine'))
import qstudio as q
code=dict(kind='mixed',variables=[],rationale='test fixture',layers=[['Lower','gauss(f,350,240)+.001'],['Middle','gauss(f,1200,840)+.001'],['Upper','gauss(f,7200,5200)+.001']])
def design(*args):
    return dict(model='opus',effort='medium',program=code,fallback=False,ticket='')
q.dsp.design=design
req=dict(model='opus',effort='medium',video=False,fallback=False,refine=False)
x=np.random.default_rng(42).standard_normal((44100*33,2),dtype=np.float32)*.08
x[:5*44100]*=.2
calls=[]
delegate=q.dsp.render
def count(a,*args,**kwargs):
    calls.append(round(len(a)/44100,3))
    return delegate(a,*args,**kwargs)
q.dsp.render=count
t=time.perf_counter()
meta,result=q.process(x,req,threading.Event())
layers=np.array(list(result)).reshape(-1,2,len(x))
error=np.max(abs(x-layers.sum(0).T))
print('s',round(time.perf_counter()-t,3),'renders',calls,'layers',len(layers),'error',error)
assert len(layers)==3 and error<.0001

