"""Offline acceptance tests. All payloads and credentials are synthetic."""
import base64
import importlib.util
import json
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch, MagicMock
import zlib

folder = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('sun', folder/'sunburst-image'/'scripts'/'sunburst.py')
sun = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sun)


def chunk(tag, data):
    return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag+data))


IM = sun.PNG + chunk(b'IHDR', struct.pack('>IIBBBBB', 2, 1, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(bytes(7))) + chunk(b'IEND', b'')
ENC = base64.b64encode(IM).decode()


class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=folder)
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        (self.root/'甲.png').write_bytes(IM)
        (self.root/'乙.png').write_bytes(IM)

    def job(self, **kw):
        return sun.normalize(dict(prompt='墨色风筝', **kw), self.root)

    def example(self, payload, **job):
        report = {'files': [], 'submitted': False}
        with patch.object(sun, 'credential', return_value='fake-credential-1'), patch.object(sun, 'tls_context', return_value=None), patch.object(sun, 'post', return_value=payload) as send:
            sun.execute(self.job(**job), True, report)
            self.assertEqual(send.call_count, 1)
        return report

    def test_single(self):
        t, b = sun.build(sun.normalize(sun.TEST, self.root))
        self.assertEqual(t, 'application/json')
        obj = json.loads(b)
        self.assertEqual(obj['model'], 'gpt-image-2.6-sunburst')
        self.assertEqual(obj['n'], 1)
        self.assertNotIn('messages', obj)
        self.assertNotIn('images', obj)

    def test_batch_and_no_overwrite(self):
        obj = {'model': sun.MODEL, 'data': [{'b64_json': ENC}]*2}
        a = self.example(obj, n=2)
        b = self.example(obj, n=2)
        self.assertEqual(a['model_status'], 'gateway_reports_requested_id')
        self.assertEqual(len(set(i['path'] for i in a['files']+b['files'])), 4)
        self.assertTrue(all(Path(i['path']).read_bytes() == IM for i in a['files']+b['files']))

    def test_single_and_multi_edit(self):
        t, b = sun.build(self.job(images=['甲.png']))
        self.assertIn('multipart/form-data', t)
        self.assertIn(b'name="image";', b)
        self.assertIn(b'Content-Type: image/png', b)
        self.assertIn(sun.MODEL.encode(), b)
        t, b = sun.build(self.job(images=['乙.png','甲.png'], n=3))
        self.assertEqual(b.count(b'name="image[]";'), 2)
        self.assertNotIn('甲'.encode(), b)
        self.assertIn(b'name="n"\r\n\r\n3', b)

    def test_continuation(self):
        job = dict(mode='continue', images=['甲.png'])
        data = json.loads(sun.build(self.job(**job))[1])
        self.assertFalse(data['store'])
        self.assertEqual(data['tools'][0]['model'], sun.MODEL)
        self.assertTrue(data['input'][0]['content'][1]['image_url'].endswith(ENC))
        rpt = self.example({'model':'gpt-5.5', 'output':[{'type':'image_generation_call','result':ENC}]}, **job)
        self.assertEqual(rpt['model_status'], 'unconfirmed')
        self.assertEqual(rpt['files'][0]['size'], '2x1')

    def test_missing_model_is_not_proof(self):
        r = self.example({'data':[{'b64_json':ENC}]})
        self.assertEqual(r['model_status'], 'unconfirmed')
        self.assertIn('unverified', r['files'][0]['path'])

    def test_two_ids_have_distinct_sources(self):
        # Synthetic placement of two conflicting labels, not a reconstruction of the live response.
        p = {'model':sun.MODEL, 'data':[{'model':'gpt-image-2-codex','b64_json':ENC}]}
        report = {'mode':'generate','n':1}
        list(sun.decode(p, report))
        self.assertEqual(report['model_status'],'mismatch')
        self.assertEqual(report['model_fields'],{'body.model':sun.MODEL,'data[0].model':'gpt-image-2-codex'})
        p['model'] = 'gpt-image-2-codex'
        p['data'][0]['model'] = sun.MODEL
        report = {'mode':'generate','n':1}
        list(sun.decode(p, report))
        self.assertEqual(report['model_status'],'mismatch')
        self.assertEqual(report['model_fields']['body.model'], 'gpt-image-2-codex')

    def test_size_difference_and_safe_sidecar(self):
        obj = {'data':[{'b64_json': ENC, 'model':sun.MODEL, 'revised_prompt':'should-not-persist'}]}
        rpt = self.example(obj)
        self.assertEqual(rpt['size_matches'], False)
        raw = Path(rpt['receipt']).read_text(encoding='utf-8')
        self.assertNotIn('should-not-persist',raw)
        self.assertNotIn(ENC, raw)
        self.assertNotIn('fake-credential',raw)
        self.assertNotIn('墨色风筝',raw)
        self.assertEqual(json.loads(raw)['model_fields']['data[0].model'],sun.MODEL)

    def test_mismatch_is_quarantined(self):
        with self.assertRaisesRegex(sun.Stop, 'explicit_model_mismatch'):
            self.example({'model':sun.MODEL,'data':[{'model':'gpt-image-2', 'b64_json':ENC}]})
        self.assertEqual(len(list(self.root.glob('generated-images/sunburst/model-mismatch/*.png'))), 1)

    def test_bad_jobs_do_not_send(self):
        for params in [dict(n=0),dict(n=11),dict(n=True),dict(mode='continue'),dict(images=['甲.png'],mode='generate'),dict(images=['甲.png'],mode='continue',n=2),dict(out='../other'),dict(out='.workbuddy'),dict(name='../../evil'),dict(images=['https://example.invalid/x.png']),dict(size='512x512'),dict(model='gpt-image-2'),dict(url='https://example.invalid')]:
            with self.subTest(job=params), self.assertRaises(sun.Stop):
                self.job(**params)

    def test_corrupt_png(self):
        for b in [b'x', IM[:-4], IM[:36]+b'x'+IM[37:], IM+b'junk']:
            with self.assertRaises(sun.Stop):
                sun.check_png(b)

    def test_partial(self):
        with self.assertRaisesRegex(sun.Stop, 'partial_batch'):
            self.example({'data':[{'b64_json':ENC}]}, n=2)

    def test_credential_binding(self):
        fake = dict(url=sun.BASE, id=sun.MODEL, apiKey='fake-credential-2')
        for arr in [[fake, fake], [dict(fake, url=sun.BASE+'.invalid')], [dict(fake,id='gpt-image-2')], []]:
            with patch.object(Path,'read_text', return_value=json.dumps(arr)), self.assertRaises(sun.Stop):
                sun.credential()

    def test_no_redirect_or_replay(self):
        for status, reason in [(307, 'redirect_refused'),(400, 'model_rejected'),(403,'model_rejected')]:
            conn = MagicMock()
            res = conn.getresponse.return_value
            res.status = status
            res.getheader.return_value = None
            res.read.return_value = b'{"error":{"message":"unsupported model private_detail"}}'
            with patch.object(sun.http.client, 'HTTPSConnection', return_value=conn) as https, self.assertRaisesRegex(sun.Stop, reason):
                sun.post(self.job(), 'application/json', b'{}', 'fake-only', None, {})
            self.assertEqual(https.call_count, 1)
            self.assertEqual(conn.request.call_count, 1)
            self.assertEqual(conn.request.call_args.args, ('POST', '/api/v1/images/generations'))
            conn.close.assert_called_once()

    def test_dry_run(self):
        with patch.object(sun, 'credential', return_value='fake-credential-3'), patch.object(sun,'tls_context'), patch.object(sun,'post') as send:
            report = {}
            sun.execute(self.job(), False, report)
            self.assertEqual(report['status'],'dry_run')
            send.assert_not_called()
            self.assertNotIn('fake-credential', json.dumps(report))


if __name__ == '__main__':
    unittest.main(verbosity=2)
