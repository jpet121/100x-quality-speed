import json
from pathlib import Path
import sys
import tempfile
import unittest

import measurement as m
import verify


class Trials(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        source = self.root/'source'
        contract = self.root/'contract'
        source.write_bytes(b'hello')
        contract.write_text(json.dumps(dict(tests={'case':'pass'},output=['hello'])))
        code = """import sys,json
print(json.dumps(dict(tests={'case':'pass'},output=[sys.stdin.read()])))
print(json.dumps(['case','pass']),file=sys.stderr)
"""
        build = dict(argv=[sys.executable,'-B','-c',code],language='python',review_passed=True,
                     capabilities=dict.fromkeys(m.CAPABILITIES,True),burden=[1,0,1],
                     rubric=dict.fromkeys(m.RUBRIC,'see test receipt'))
        self.plan = dict(scope='single-process', max_ns=5000000000, max_bytes=500000000,
                         runs=2, tolerance_pct=5, timeout_s=10,input=str(source),contract=str(contract),
                         contract_sha256=m.digest(contract),input_sha256=m.digest(source),
                         builds=dict(original=build,alternative=build|dict(burden=[2,1,2])))

        for name,item in self.plan['builds'].items():
            path=self.root/(name+'.py')
            path.write_text(code+'# '+name)
            item.update(artifact=str(path),build_sha256=m.digest(path),argv=[sys.executable,'-B',str(path)])

    def test_direct_python_child(self):
        import os
        import measurement
        out = self.root/'identity.json'
        code = 'import json,os,sys;print(json.dumps([os.getppid(),sys.prefix,sys.executable]))'
        measurement.capture([sys.executable,'-B','-c',code], Path(__file__), out, self.root/'stderr', 10)
        self.assertEqual(json.loads(out.read_text()), [os.getpid(),sys.prefix,sys.executable])

    def test_matched(self):
        result=m.benchmark(self.plan,verify)
        self.assertEqual(result['recommendation'],'original')
        for stats in result['builds'].values():
            self.assertEqual(len(stats['samples']),2)
            self.assertGreater(stats['peak_bytes'],0)

    def test_scope_and_integrity(self):
        for change in (dict(scope='tree'),dict(runs=1),dict(input_sha256='bad')):
            with self.assertRaises(ValueError):
                m.benchmark(self.plan|change,verify)
        self.plan['builds']['alternative']['language']='rust'
        with self.assertRaises(ValueError):
            m.validate(self.plan)

    def test_memory_is_per_child(self):
        peaks=[]
        for n in (64000000,1):
            cmd=[sys.executable,'-B','-c',f'buf=bytearray({n})']
            result=m.capture(cmd,Path(self.plan['input']),self.root/str(n),self.root/f'e{n}',10)
            peaks.append(result['peak_bytes'])
        self.assertGreater(peaks[0],peaks[1]+20000000)

    def test_speed_cannot_override_limit(self):
        samples=[dict(ns=1,peak_bytes=500000001)]*2
        self.assertFalse(m.summarize(self.plan,'original',samples)['eligible'])

    def test_ignored_argument(self):
        item=self.plan['builds']['original']
        item['argv']=[sys.executable,'-c','pass',item['artifact']]
        with self.assertRaisesRegex(ValueError,'Unverified executable'):
            m.benchmark(self.plan,verify)

    def test_failed_child_is_not_a_sample(self):
        command=[sys.executable,'-B','-c','raise SystemExit(2)']
        with self.assertRaisesRegex(ValueError,'Failed or unmeasured'):
            m.capture(command,Path(self.plan['input']),self.root/'failed',self.root/'log',10)
