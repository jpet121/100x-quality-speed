"""Alternate single-process workloads and retain per-child evidence."""
import ctypes
import hashlib
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time

RUBRIC = ('reliability', 'recovery', 'distribution', 'maintainability', 'security', 'coverage')
CAPABILITIES = ('build','test','analysis','dependencies','security','package','install','maintain')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def windows_peak(child):
    from ctypes import wintypes as w
    class Counters(ctypes.Structure):
        _fields_ = [('cb', w.DWORD), ('faults', w.DWORD), ('peak', ctypes.c_size_t),
                    ('other', ctypes.c_size_t * 7)]
    data = Counters()
    data.cb = ctypes.sizeof(data)
    read = ctypes.WinDLL('psapi', use_last_error=True).GetProcessMemoryInfo
    read.argtypes = [w.HANDLE, ctypes.POINTER(Counters), w.DWORD]
    read.restype = w.BOOL
    if not read(int(child._handle), ctypes.byref(data), data.cb):
        raise ctypes.WinError(ctypes.get_last_error())
    return data.peak


def linux_peak(child, deadline):
    while True:
        pid, status, usage = os.wait4(child.pid, os.WNOHANG)
        if pid:
            child.returncode = os.waitstatus_to_exitcode(status)
            return usage.ru_maxrss * 1024
        if time.monotonic() >= deadline:
            raise ValueError('Workload timeout')
        time.sleep(0.0005)


def wait_peak(child, timeout):
    if sys.platform == 'linux':
        return linux_peak(child, time.monotonic() + timeout)
    require(sys.platform == 'win32', 'Unverified peak memory on this platform')
    child.wait(timeout=timeout)
    return windows_peak(child)


def launch_options(program):
    # A Windows venv redirector would give us its own small working set.
    if sys.platform != 'win32':
        return {}
    import shutil
    path = Path(shutil.which(program) or program)
    if path == Path(sys.executable) and sys.prefix != sys.base_prefix:
        base = getattr(sys, '_base_executable', None)
        require(base and Path(base) != path, 'Unverified Windows venv interpreter')
        return dict(executable=base, env=dict(os.environ, __PYVENV_LAUNCHER__=sys.executable))
    if path.name.lower() in ('python.exe', 'pythonw.exe') and (path.parent.parent/'pyvenv.cfg').is_file():
        raise ValueError('Run measurement from the same Windows Python environment')
    return {}


def capture(argv, source, output, events, timeout, cwd=None):
    require(isinstance(argv, list) and argv and all(type(x) is str for x in argv), 'Expected argv')
    with source.open('rb') as inp, output.open('xb') as out, events.open('xb') as log:
        start = time.perf_counter_ns()
        with subprocess.Popen(argv, cwd=cwd, stdin=inp, stdout=out, stderr=log,
                              **launch_options(argv[0])) as child:
            try:
                peak = wait_peak(child, timeout)
                elapsed = time.perf_counter_ns() - start
            except BaseException:
                child.kill()
                raise
            require(child.returncode == 0 and peak > 0 and elapsed > 0, 'Failed or unmeasured workload')
    return dict(ns=elapsed, peak_bytes=peak)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def positive(number):
    return type(number) is int and number > 0


def validate(plan):
    require(plan['scope']=='single-process', 'Unverified memory scope')
    require(positive(plan['runs']) and 2 <= plan['runs'] <= 100, 'Expected 2–100 trials')
    for key in ('timeout_s', 'max_ns', 'max_bytes'):
        require(positive(plan[key]), key)
    require(type(plan['tolerance_pct']) is int and 0 <= plan['tolerance_pct'] <= 100, 'Tolerance')
    builds = plan['builds']
    identities = [b['build_sha256'] for b in builds.values()]
    require(len(set(identities))==len(identities), 'Duplicate build')
    require('original' in builds and len(builds) >= 2, 'Include the original and a candidate')
    for build in builds.values():
        assess(build, builds['original']['language'])


def description(value):
    return isinstance(value,str) and value.strip()


def assess(build, language):
    if build['language'] != language:
        reason = build.get('reason','')
        require(description(reason), 'Justify language change')
    for key in CAPABILITIES:
        require(build['capabilities'][key] is True, 'Unverified language capability: '+key)
    for key in RUBRIC:
        require(description(build['rubric'][key]), key)
    require(len(build['burden'])==3, 'Burden')
    for n in build['burden']:
        require(type(n) is int and n>=0, 'Burden')


def trial(plan, build, folder, checker):
    source, contract = Path(plan['input']), Path(plan['contract'])
    hashes = [plan['input_sha256'], plan['contract_sha256']]
    require([digest(source), digest(contract)] == hashes, 'Changed workload')
    artifact=Path(build['artifact'])
    argv=build['argv']
    script = Path(argv[0]).resolve()==Path(sys.executable).resolve() and (
        argv[1:2]==[str(artifact)] or argv[1:3]==['-B',str(artifact)])
    require(artifact.is_absolute() and (argv[0]==str(artifact) or script), 'Unverified executable')
    require(digest(artifact)==build['build_sha256'], 'Build identity')
    out, events = folder/'output.json', folder/'events.jsonl'
    sample = capture(build['argv'], source, out, events, plan['timeout_s'])
    require([digest(source), digest(contract)] == hashes, 'Changed workload')
    require(digest(artifact)==build['build_sha256'], 'Build changed')
    expected = checker.load(contract)
    observed = checker.load(out)
    checker.verify(expected, observed)
    checker.check_events(events, expected['tests'])
    return dict(sample, observation=out.read_text(encoding="utf8"), events=events.read_text(encoding="utf8"),
                build_sha256=digest(artifact), output_sha256=digest(out), events_sha256=digest(events))


def summarize(plan, name, samples):
    median = statistics.median(s['ns'] for s in samples)
    peak = max(s['peak_bytes'] for s in samples)
    eligible = median * 100 <= plan['max_ns'] * (100 + plan['tolerance_pct'])
    build = plan['builds'][name]
    return dict(samples=samples, median_ns=median, peak_bytes=peak, burden=build['burden'],
                eligible=eligible and peak <= plan['max_bytes'] and build['review_passed'] is True)


def simplest(results):
    eligible = [name for name,row in results.items() if row['eligible']]
    return min(eligible,key=lambda k:(sum(results[k]['burden']),k!='original'),default=None)


def benchmark(plan, checker):
    validate(plan)
    samples = {name: [] for name in plan['builds']}
    for index in range(plan['runs']):
        for name in (reversed(samples) if index % 2 else samples):
            with tempfile.TemporaryDirectory() as tmp:
                samples[name].append(trial(plan, plan['builds'][name], Path(tmp), checker))
    results = {k:summarize(plan,k,v) for k,v in samples.items()}
    choice = simplest(results)
    metric = 'peak working set bytes' if sys.platform=='win32' else 'ru_maxrss KiB × 1024'
    return dict(input_sha256=plan["input_sha256"], contract_sha256=plan["contract_sha256"],
                platform=sys.platform, scope='single process only, '+metric, builds=results,
                recommendation=choice, verified=choice is not None)
