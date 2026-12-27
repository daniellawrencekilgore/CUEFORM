"""Isolated test host. Never authorize a paid provider in browser tests."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1])/'Engine'))
import qstudio as q

class Offline(q.Handler):
    def log_message(self,*args):pass
    def do_POST(self):
        if self.path.endswith('/engineer'):return self.send_error(403)
        super().do_POST()
with q.ThreadingHTTPServer(('127.0.0.1',0),Offline) as server:
    server.addr='127.0.0.1:'+str(server.server_port)
    print('http://'+server.addr+'/',flush=True)
    server.serve_forever()

