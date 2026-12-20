"""Local simulations only. No actual Codex worker, scheduler or project access."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from policy import DIMINISHED, decision


def redirected_directory(link, target):
    if sys.platform == "win32":
        subprocess.run(["cmd", "/d", "/c", "mklink", "/J", str(link), str(target)], check=True)
    else:
        link.symlink_to(target, target_is_directory=True)


class Controls(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root = Path(td.name).resolve() / "controller"
        self.root.mkdir()
        for name in ("control.py", "policy.py", "overnight.py", "EXECUTION.json", "DEBUG.md"):
            shutil.copyfile(Path(__file__).with_name(name), self.root / name)
        self.state = self.root / "OPTIMIZATION_STATE.json"
        self.save(dict(active_run=None))
        self.paths = [str(self.root.parent / d) for d in ("one target", "two")]
        for path in self.paths:
            Path(path).mkdir()
        self.args = ["--target", self.paths[1], "--target", self.paths[0]]
        self.reply = dict(status=DIMINISHED, summary="Review complete", next_action="", blockers=[])

    def cmd(self, *args, ok=True):
        p = subprocess.run([sys.executable, "-B", "control.py", *args],
                           cwd=self.root, capture_output=True, text=True)
        self.assertEqual(p.returncode == 0, ok, p.stderr)
        return p.stdout.strip()

    def save(self, state):
        self.state.write_text(json.dumps(state))

    def active(self, mode="standard", *extra):
        self.key = self.cmd("prepare", mode, *self.args, *extra)
        self.job = self.root / ".runs" / self.key
        (self.job / "REPORT.md").write_text("Before and after, remaining opportunities and gates")
        (self.job / "cases").write_text("Matched cases")
        s = json.loads(self.state.read_text())
        for row in s["builds"].values():
            proof = dict(gates_passed=True, regressions=0, mandatory_met=True, evidence="cases")
            row.update(**proof, run_id=self.key, inventory_complete=True, status="verified",
                       goals_met=True, areas={"code":dict(proof,status="complete"),
                                               "docs":dict(proof,status="complete")})
        self.first, self.second = s["builds"].values()
        self.first["goals_met"] = False
        self.area = self.first["areas"]["code"]
        self.area.update(status=DIMINISHED, review=dict(meaningful_work_remaining=False,
            comparison="median 3 to 3", best_verified="revision 1", remaining="no defects",
            rationale="cost exceeds gain", approaches=[
                dict(approach=a, result="no gain", evidence="cases") for a in ("cache","index","batch")]))
        self.s = s
        self.save(s)
        (self.job / "reply.json").write_text(json.dumps(self.reply))

    def test_standard_resolves_all_areas_and_isolates_history(self):
        self.active()
        self.cmd("prepare","standard",*self.args,ok=False)
        self.first["areas"]["docs"]["status"]="in_progress"
        self.save(self.s)
        self.cmd("checkpoint",self.key)
        self.cmd("finish",self.key,ok=False)
        docs=self.first["areas"].pop("docs")
        self.save(self.s)
        self.cmd("finish",self.key,ok=False)
        self.first["areas"]["docs"]=dict(docs,status="complete")
        self.save(self.s)
        self.assertEqual(self.cmd("finish",self.key),DIMINISHED)
        self.assertEqual(json.loads(self.state.read_text())["last_run"]["phase"],DIMINISHED)
        self.assertFalse((self.root/".100x-writer").exists())
        key=self.cmd("prepare","standard","--target",self.paths[1])
        self.assertIsNone(json.loads(self.state.read_text())["prior_run"])
        (self.root/".runs"/key/"STOP").touch()
        self.assertEqual(self.cmd("finish",key),"cancelled")
        self.cmd("prepare","standard",*self.args)
        self.assertEqual(json.loads(self.state.read_text())["prior_run"],self.key)

    def test_gate_failures(self):
        self.active()
        for obj,field,value in [(self.second,"inventory_complete",False),(self.second,"regressions",1),
              (self.second,"mandatory_met",False),(self.second,"run_id","stale"),
              (self.area,"gates_passed",False),(self.area,"evidence","../escape"),
              (self.area["review"],"meaningful_work_remaining",True),
              (self.s["active_run"],"mandatory_100x",True),(self.s["debug"],"open_ids",["issue"]),
              (self.second["areas"]["docs"],"status","pending"),(self.first,"areas",{})]:
            old=obj[field]
            obj[field]=value
            self.assertEqual(decision(self.reply,self.s,self.job),"continue",field)
            obj[field]=old
        review=self.area["review"]
        review["approaches"].pop()
        self.assertEqual(decision(self.reply,self.s,self.job),"continue")
        review["why_fewer"]="No third viable approach after audit"
        self.assertEqual(decision(self.reply,self.s,self.job),DIMINISHED)
        (self.job/"cases").unlink()
        if sys.platform == "win32":
            redirected_directory(self.job / "redirect", self.root)
            self.area["evidence"] = "redirect/" + self.state.name
            (self.job / "cases").write_text("Matched cases")
        else:
            (self.job / "cases").symlink_to(self.state)
        self.assertEqual(decision(self.reply,self.s,self.job),"continue")

    def test_complete_and_blocked(self):
        self.active()
        self.first["goals_met"]=True
        self.reply["status"]="complete"
        self.assertEqual(decision(self.reply,self.s,self.job),"complete")
        self.second.update(status="blocked")
        self.second["areas"]["code"].update(status="blocked",reason="no runtime",alternatives_tried=["local"])
        self.s["blockers"]=self.reply["blockers"]=["no runtime"]
        self.reply["status"]="blocked"
        self.assertEqual(decision(self.reply,self.s,self.job),"blocked")
        self.second["areas"]["docs"]["status"]="in_progress"
        self.assertEqual(decision(self.reply,self.s,self.job),"continue")

    def test_scope(self):
        for paths in [[],["."],[str(self.root)],[str(self.root.parent)],self.paths*2,
                      [str(self.root.parent/"absent")]]:
            self.cmd("prepare","standard",*(s for path in paths for s in ("--target",path)),ok=False)
        file=self.root.parent/"notes.txt"
        file.touch()
        self.cmd("prepare","standard","--target",str(file))
        self.assertEqual(json.loads(self.state.read_text())["active_run"]["targets"],[str(file)])

    def test_recovery_and_parked_area_reopening(self):
        import overnight as o
        self.active()
        self.cmd("checkpoint",self.key)
        run=self.s["active_run"]
        self.state.write_text("{")
        restored=o.recover(self.job, run, self.state, self.root/".100x-writer"/"owner")
        area=restored["builds"][self.paths[0]]["areas"]["code"]
        self.assertEqual(area["status"],DIMINISHED)
        area["status"]="in_progress"
        self.assertEqual(decision(self.reply,restored,self.job),"continue")
        restored["active_run"]["targets"]=self.paths[:1]
        self.save(restored)
        self.cmd("finish",self.key,ok=False)

    def test_worker_directory_grants(self):
        from unittest.mock import patch
        import overnight as o
        self.active()
        run=self.s["active_run"]
        run.update(deadline_epoch=9999999999)
        with patch.object(o,"ROOT",self.root), patch.object(o,"STATE",self.state), patch.object(o.subprocess,"Popen") as mock:
            mock.return_value.poll.return_value=1
            mock.return_value.returncode=1
            with (self.job/"lock").open("a") as lock:
                o.worker(self.job,run,1,lock,lambda:False)
            args=mock.call_args.args[0]
            self.assertEqual([args[i+1] for i,v in enumerate(args) if v=="--add-dir"],self.paths+[str(self.root)])
            self.assertIn("--approve-for-me",args)
            self.assertIn(DIMINISHED,o.SCHEMA["properties"]["status"]["enum"])

    def test_unsupported_host_rejects_overnight_before_writing(self):
        from unittest.mock import patch
        import control
        with patch.object(sys, "platform", "win32"), self.assertRaisesRegex(ValueError, "requires Linux"):
            control._run_spec(type("Args", (), dict(target=self.paths, mode="overnight",
                             objective="test", mandatory_100x=False))())
        self.assertIsNone(json.loads(self.state.read_text())["active_run"])

    @unittest.skipUnless(sys.platform == "linux", "Linux process groups and advisory locks")
    def test_overnight_driver(self):
        from datetime import datetime, timezone
        stamp=datetime.now(timezone.utc).isoformat()
        self.active("overnight","--requested-at",stamp,"--timezone","UTC")
        expected=self.s["active_run"]["deadline_epoch"]
        code="""
import overnight as o
from unittest.mock import patch
import sys
o.CLI=o.Path(sys.executable)
def trial(job,run,seq,lock,stop):
    assert seq<=2
    state=o.read(o.STATE)
    row=next(iter(state['builds'].values()))
    row['areas']['docs']['status']='pending' if seq==1 else 'complete'
    o.save(o.STATE,state)
    return o.read(job/'reply.json')
with patch.object(o,'worker',trial),patch.object(o.time,'monotonic',side_effect=[0,1000]):
    o.supervise(sys.argv[1])
"""
        subprocess.run([sys.executable,"-B","-c",code,self.key],cwd=self.root,check=True,timeout=5)
        last=json.loads(self.state.read_text())["last_run"]
        self.assertEqual((last["phase"],last["attempts"],last["deadline_epoch"]),(DIMINISHED,2,expected))
        self.assertFalse((self.root/".100x-writer").exists())

    def test_frozen_scope_and_deadline(self):
        from policy import check_scope
        import overnight as o
        self.active()
        run=self.s["active_run"]
        Path(self.paths[0]).rename(self.root.parent/"moved")
        redirected_directory(Path(self.paths[0]), self.root.parent / "moved")
        with self.assertRaises(ValueError):
            check_scope(run,self.root)
        run.update(mode="overnight",phase="prepared",requested_at="2026-03-07T17:00:00-06:00",timezone="America/Chicago")
        end=run["deadline_epoch"]=o.deadline(run)
        self.assertEqual(o.validate(run,self.key,end-1),end)
        with self.assertRaises(ValueError):
            o.validate(run,self.key,end)
        run["deadline_epoch"]+=86400
        with self.assertRaises(ValueError):
            o.validate(run,self.key,end-1)


if __name__ == "__main__":
    unittest.main()
