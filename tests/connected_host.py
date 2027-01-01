"""Only launch provider fixtures. Keep them outside the distribution folder."""
import os
import sys
import tempfile
from pathlib import Path

root = Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root / 'Engine'))
import qstudio as q

with tempfile.TemporaryDirectory() as d:
    fixtures = Path(d)
    source = Path(__file__).with_name('provider_fixture.py').read_bytes()
    (fixtures/'python3').symlink_to(sys.executable)
    for tool in ('claude','codex'):
        file = fixtures/tool
        file.write_bytes(b'#!/usr/bin/env python3\n'+source)
        file.chmod(0o700)
    os.environ['PATH'] = str(fixtures)
    q.cache = fixtures/'cache'
    with q.StudioServer(('127.0.0.1',0),q.Handler) as s:
        s.addr = '127.0.0.1:'+str(s.server_port)
        print('http://'+s.addr+'/',flush=True)
        s.serve_forever()
