"""Offline server and integration checks. No external traffic or provider usage."""
import http.client
import json
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch
from uuid import uuid4

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'Engine'))
import qstudio as q


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.old_root, cls.old_cache = q.ROOT, q.cache
        q.ROOT = Path(cls.tmp.name).resolve()
        q.cache = q.ROOT / 'cache'
        (q.ROOT / 'CUEFORM.html').write_bytes(b'<body data-skin="0">')
        (q.ROOT / 'CUEFORM.png').write_bytes((ROOT / 'Engine/CUEFORM.png').read_bytes())
        (q.ROOT / 'demo').mkdir()
        (q.ROOT / 'demo/part0.flac').write_bytes(b'fLaC' + bytes(200000))
        cls.server = q.StudioServer(('127.0.0.1', 0), q.Handler)
        cls.server.addr = '127.0.0.1:' + str(cls.server.server_port)
        cls.server.last = 0
        cls.worker = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.worker.start()

    def test_loopback_starts_without_reverse_dns(self):
        with patch("socket.getfqdn", side_effect=AssertionError("unexpected reverse DNS")):
            with q.StudioServer(("127.0.0.1", 0), q.Handler) as server:
                self.assertEqual(server.server_name, "127.0.0.1")
                self.assertGreater(server.server_port, 0)
                self.assertEqual(server.server_port, server.socket.getsockname()[1])

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.worker.join()
        q.ROOT, q.cache = cls.old_root, cls.old_cache
        cls.tmp.cleanup()

    def setUp(self):
        self.headers = {'X-Source-Hash': uuid4().hex * 2, 'X-Model': 'opus',
                        'X-Effort': 'high', 'X-Job': str(uuid4()), 'X-Review': 'no',
                        'Origin': 'http://' + self.server.addr,
                        'Content-Type': 'application/octet-stream'}

    def request(self, route, data=None, extra=None):
        path = route if route.startswith('/') else '/' + q.key + '/' + route
        c = http.client.HTTPConnection('127.0.0.1', self.server.server_port, timeout=10)
        try:
            headers = dict(self.headers, **(extra or {}))
            c.request('GET' if data is None else 'POST', path, data, headers)
            r = c.getresponse()
            return r.status, r.read(), dict(r.getheaders())
        finally:
            c.close()

    def test_browser_icon(self):
        for route in ('CUEFORM.png','/favicon.ico'):
            status, data, info = self.request(route)
            self.assertEqual(status, 200)
            self.assertEqual(info['Content-Type'], 'image/png')
            self.assertTrue(data.startswith(b'\x89PNG'))

    def test_ready_page_and_assets(self):
        status, _, info = self.request('/cueform-ready')
        self.assertEqual(status, 204)
        self.assertEqual(info['X-Cueform-Build'], q.build)
        self.assertEqual(self.request('/')[2]['Location'], '/' + q.key + '/')
        self.assertIn(b'data-science="yes"', self.request('')[1])
        status, data, info = self.request('demo/part0.flac')
        self.assertEqual(status, 200)
        self.assertEqual(data, (q.ROOT / 'demo/part0.flac').read_bytes())
        self.assertEqual(info['Content-Type'], 'audio/flac')
        for bad in ('demo/part8.flac', 'demo/../advisor.py', '/demo/part0.flac',
                    'demo/%2E%2E/part0.flac', 'demo/part1.flac'):
            self.assertEqual(self.request(bad)[0], 404)

    def test_request_validation_and_consent(self):
        body = bytes(44100 * 8)
        self.assertEqual(self.request('saved', b'', {'Origin': 'null'})[0], 403)
        self.assertEqual(self.request('saved', b'', {'Host': 'example.invalid'})[0], 403)
        self.assertEqual(self.request('engineer', b'too short')[0], 413)
        self.assertEqual(self.request('engineer', body, {'X-Model': 'astra'})[0], 400)
        self.assertEqual(self.request('engineer', body, {'X-Fallback': 'yes'})[0], 400)
        with q.lock:
            self.assertEqual(self.request('engineer', body)[0], 409)
        self.assertEqual(self.request('engineer', body, {'X-Model': 'invalid'})[0], 400)
        self.assertEqual(self.request('engineer', body, {'X-Effort': 'max'})[0], 400)
        self.assertEqual(self.request('engineer', np.full(9000, np.nan, '<f4').tobytes())[0], 400)

    def test_fallback_is_cached_as_actual_provider(self):
        data = np.zeros((2, 4410), dtype='<f4')
        meta = dict(names=['Test'], model='astra', effort='medium', fallback=True)
        with patch.object(q, 'process', return_value=(meta, iter(data))):
            self.assertEqual(self.request('engineer', data.tobytes())[0], 200)
        info = json.loads(self.request('saved', b'')[1])
        self.assertTrue(info['cacheKey'].endswith('/astra/medium/false'))
        self.assertEqual(self.request('restore', b'')[1], b'null')
        actual = {'X-Model': 'astra', 'X-Effort': 'medium'}
        self.assertNotEqual(self.request('restore', b'', actual)[1], b'null')

    def test_roundtrip_exact_cache_and_cancel(self):
        data = np.linspace(-.8, .8, 2 * 280000, dtype='<f4').reshape(2, -1)
        def local(x, req, event):
            np.testing.assert_array_equal(x.T, data)
            return {'names': ['Left and right'], 'model': 'opus'}, iter(x.T)
        with patch.object(q, 'process', local):
            status, body, _ = self.request('engineer', data.tobytes())
        self.assertEqual(status, 200)
        size = int.from_bytes(body[:4], 'little')
        meta = json.loads(body[4:4+size])
        self.assertTrue(meta['stored'])
        self.assertEqual(body[4+size:], data.tobytes())
        saved = self.request('restore', b'')[1]
        self.assertEqual(saved[4+int.from_bytes(saved[:4], 'little'):], data.tobytes())
        other = {'X-Effort': 'low'}
        self.assertEqual(self.request('restore', b'', other)[1], b'null')
        self.assertEqual(json.loads(self.request('saved', b'', other)[1])['labels'], meta['names'])
        cancel = threading.Event()
        cancel.set()
        with self.assertRaises(InterruptedError):
            q.save_result(q.cache_key(self.headers), meta, data, data.nbytes, cancel)
        self.assertEqual(self.request('restore', b'')[1], saved)
        self.assertFalse(list(q.cache.glob('*.tmp')))
        (q.cache / q.cache_key(self.headers)).write_bytes(b'CFA1')
        self.assertEqual(self.request('saved', b'')[1], b'null')

    def test_duplicate_merge_and_short_trial(self):
        t = np.arange(44100) / 44100
        x = np.repeat((.1 * np.sin(t * 550))[:, None], 2, axis=1).astype('f')
        keep, _ = q.merge(x, np.stack((x*.5, x*.5, x*0)), lambda: None)
        self.assertEqual(keep, [0])
        preset = dict(kind='mixed', variables=[], layers=[['One', '1']], rationale='test')
        result = dict(model='opus', modelId='test-id', effort='high', program=preset, fallback=False)
        opts = dict(model='opus', effort='high', refine=False, video=False)
        with patch.object(q.dsp, 'design', return_value=result), \
             patch.object(q.dsp, 'render', wraps=q.dsp.render) as render:
            meta, out = q.process(x, opts, threading.Event())
            self.assertEqual(render.call_count, 1)
        self.assertEqual(meta['modelId'], 'test-id')
        np.testing.assert_allclose(np.stack(list(out)).T, x, atol=1e-5)

    def test_cancel_only_matching_job(self):
        job = self.headers['X-Job']
        ev = threading.Event()
        with patch.object(q, 'active', (job, ev)):
            self.request('cancel', b'', {'X-Job': str(uuid4())})
            self.assertFalse(ev.is_set())
            self.assertEqual(self.request('cancel', b'')[0], 200)
            self.assertTrue(ev.is_set())


if __name__ == '__main__':
    unittest.main()

