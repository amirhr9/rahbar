#!/usr/bin/env python3
"""Repeatable behavior/failure tests using isolated temporary projects."""
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest

SCRIPT = Path(__file__).with_name('leader.py')
spec = importlib.util.spec_from_file_location('rahbar_cli', SCRIPT)
leader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(leader)


class BehaviorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='rahbar-check-')
        self.project = Path(self.temp.name)
        self.run = self.project/'.planning/leader/main'
        self.cli('init', '--project', str(self.project), '--goal', 'Verify a fixture',
                 '--profile', 'quick', '--detail', 'full')

    def tearDown(self):
        if os.name == 'nt':
            for root, _, files in os.walk(self.project):
                for name in files:
                    p = Path(root) / name
                    try:
                        p.chmod(0o666)
                    except OSError:
                        pass
        self.temp.cleanup()

    def cli(self, *args, ok=True):
        result = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True,
                                text=True, timeout=30)
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            return json.loads(result.stdout)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        return result

    def call(self, command, *args, **kwargs):
        return self.cli(command, '--run', str(self.run), *args, **kwargs)

    def task(self, key='work', skill='agent-skills', more=()):
        return self.call('task', '--id', key, '--skill', skill, '--goal', 'Fixture task',
                         '--criterion', 'behavior checked', *more)

    def source_evidence(self, key='work'):
        source = self.project/(key+'.txt')
        source.write_text('A verified source observation.\n', encoding='utf-8')
        ev = self.call('evidence', '--task', key, '--file', str(source), '--repro', 'Read fixture source')
        return source, ev['id']

    def verify(self, key, eid):
        results = self.project/(key+'-results.json')
        results.write_text(json.dumps({'criteria':[{'name':'behavior checked','passed':True,
                            'evidence':[eid],'rationale':'Fixture observation matches expected content.'}]}))
        return self.call('verify', '--task', key, '--results', str(results))

    def test_full_detail_never_enables_compression(self):
        route = self.call('route', '--external', '--compress', '--bounded')
        self.assertEqual(route['choices']['headroom']['mode'], 'excluded')
        self.assertEqual(route['choices']['ponytail']['mode'], 'active')
        self.assertEqual(route['detail'], 'full')

    def test_lossless_standard_still_blocks_compression(self):
        st = leader.read_json(self.run/'state.json'); st['detail']='standard'
        leader.atomic(self.run/'state.json',st)
        route = self.call('route','--external','--compress','--lossless')
        self.assertEqual(route['choices']['headroom']['mode'],'excluded')

    def test_standard_external_compression_is_conditional(self):
        st = leader.read_json(self.run/'state.json'); st['detail']='standard'
        leader.atomic(self.run/'state.json',st)
        route = self.call('route','--external','--compress')
        self.assertEqual(route['choices']['headroom']['mode'],'active')

    def test_reverse_and_explain_omit_minimal_style(self):
        for profile in ('reverse','explain'):
            st = leader.read_json(self.run/'state.json'); st['profile']=profile
            leader.atomic(self.run/'state.json',st)
            route = self.call('route','--bounded')
            self.assertEqual(route['choices']['ponytail']['mode'],'excluded')

    def test_explicit_exclusion_prevents_task_creation(self):
        self.call('route','--exclude','agent-skills')
        self.call('task','--id','work','--skill','agent-skills','--goal','Task',
                  '--criterion','checked',ok=False)

    def test_no_task_run_is_not_complete(self):
        self.assertEqual(self.call('status')['status'],'pending')

    def test_unknown_and_cyclic_dependencies_rejected(self):
        self.call('task','--id','work','--skill','agent-skills','--goal','Task',
                  '--criterion','checked','--depends','work',ok=False)
        self.call('task','--id','work','--skill','agent-skills','--goal','Task',
                  '--criterion','checked','--depends','unknown',ok=False)

    def test_success_process_is_not_task_verification(self):
        self.task()
        result=self.call('run','--task','work','--',sys.executable,'-c','print("OK")')
        self.assertEqual(result['status'],'awaiting_verification')
        self.assertNotEqual(self.call('status')['status'],'complete')

    def test_failed_process_cannot_verify_as_passed(self):
        self.task()
        result=self.call('run','--task','work','--',sys.executable,'-c','raise SystemExit(3)',ok=False)
        eid=json.loads(result.stdout)['evidence'][0]
        results=self.project/'result.json'
        results.write_text(json.dumps({'criteria':[{'name':'behavior checked','passed':True,
             'evidence':[eid],'rationale':'incorrect success assertion'}]}))
        self.call('verify','--task','work','--results',str(results),ok=False)

    def test_missing_criterion_or_evidence_rejected(self):
        self.task(); results=self.project/'result.json'
        for value in ({'criteria':[]},{'criteria':[{'name':'behavior checked','passed':True,
                         'evidence':[],'rationale':'No observation'}]}):
            results.write_text(json.dumps(value))
            self.call('verify','--task','work','--results',str(results),ok=False)

    def test_changed_output_invalidates_verified_and_dependents(self):
        self.task('first'); source,eid=self.source_evidence('first'); self.verify('first',eid)
        self.task('second',more=('--depends','first'))
        _,eid2=self.source_evidence('second'); self.verify('second',eid2)
        self.assertEqual(self.call('status')['status'],'complete')
        source.write_text('Updated after testing.\n', encoding='utf-8')
        self.assertEqual(self.call('status')['status'],'invalidated')
        resumed=self.call('resume')
        self.assertEqual(resumed['invalidated'],['first','second'])

    def test_tampered_snapshot_rejected(self):
        self.task(); _,eid=self.source_evidence()
        state=leader.read_json(self.run/'state.json')
        Path(state['evidence'][eid]['path']).chmod(0o644)
        Path(state['evidence'][eid]['path']).write_text('tampered', encoding='utf-8')
        self.assertEqual(self.call('status')['status'],'invalidated')

    def test_changed_immutable_input_blocks_execution(self):
        src=self.project/'input.bin'; src.write_bytes(b'original')
        self.task(more=('--input',str(src)))
        src.write_bytes(b'changed')
        self.call('run','--task','work','--',sys.executable,'-c','print("bad")',ok=False)

    def test_declared_output_needs_revision_evidence(self):
        output=self.project/'output.txt'; output.write_text('not captured', encoding='utf-8')
        self.task(more=('--output',str(output)))
        _,eid=self.source_evidence()
        results=self.project/'result.json'
        results.write_text(json.dumps({'criteria':[{'name':'behavior checked','passed':True,
                         'evidence':[eid],'rationale':'Other source only'}]}))
        self.call('verify','--task','work','--results',str(results),ok=False)

    def test_timeout_is_recorded_and_process_killed(self):
        self.task(more=('--timeout','1'))
        result=self.call('run','--task','work','--',sys.executable,'-c','import time;time.sleep(10)',ok=False)
        attempt=json.loads(result.stdout)['attempt']
        self.assertEqual(attempt['exit_code'],124)
        self.assertTrue(attempt['timeout'])
        # PIDs/proc metadata may be namespaced or immediately reused by the host.
        # The waited child's OS exit status is direct evidence of termination.
        if os.name == 'posix':
            self.assertEqual(attempt['process_exit_code'],-signal.SIGKILL)
        else:
            self.assertNotEqual(attempt['process_exit_code'],0)

    def test_attempt_budget_enforced(self):
        self.task(more=('--max-attempts','1'))
        self.call('run','--task','work','--',sys.executable,'-c','print("OK")')
        self.call('run','--task','work','--',sys.executable,'-c','print("again")',ok=False)

    def test_live_lock_prevents_resume_and_interruption_recovers(self):
        self.task()
        proc=subprocess.Popen([sys.executable,str(SCRIPT),'run','--run',str(self.run),
                  '--task','work','--',sys.executable,'-c','import time;time.sleep(20)'],
                  stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        try:
            deadline=time.monotonic()+5
            while time.monotonic()<deadline:
                st=leader.read_json(self.run/'state.json')
                if st['tasks']['work']['attempts'] and st['tasks']['work']['attempts'][-1].get('pid'):
                    break
                time.sleep(.02)
            self.assertIn('pid',st['tasks']['work']['attempts'][-1])
            self.call('resume',ok=False)
            if os.name == 'nt':
                subprocess.run(['taskkill', '/F', '/T', '/PID', str(proc.pid)], capture_output=True)
            else:
                proc.kill()
            proc.communicate(timeout=5)
            result=self.call('resume')
            self.assertEqual(result['recovered'],['work'])
            self.assertEqual(result['status'],'failed')
            self.assertEqual(leader.read_json(self.run/'state.json')['tasks']['work']['status'],'interrupted')
        finally:
            if proc.poll() is None:
                if os.name == 'nt':
                    subprocess.run(['taskkill', '/F', '/T', '/PID', str(proc.pid)], capture_output=True)
                else:
                    proc.kill()
                proc.communicate(timeout=5)

    def test_core_continues_without_optional_runtime(self):
        self.task()
        result=self.call('run','--task','work','--',sys.executable,'-c','print("core works")')
        self.assertEqual(result['attempt']['exit_code'],0)
        state=leader.read_json(self.run/'state.json')
        for key in ('graphify','claude-mem','headroom','omniroute'):
            self.assertNotEqual(state['route']['choices'][key]['mode'],'active')

    def test_extension_contract_execution_and_path_restriction(self):
        ext=self.project/'extension'; ext.mkdir()
        (ext/'SKILL.md').write_text('---\nname: fixture-specialist\ndescription: Local data inspection.\n---\n', encoding='utf-8')
        (ext/'tool.py').write_text('import sys,json\nprint(json.dumps({"operation":sys.argv[1],"observed":42}))\n')
        manifest=self.project/'extension.json'
        value={'name':'fixture-specialist','skill_dir':str(ext),'entry':'../outside.py',
               'role':'inspect local fixture','capabilities':['inspect']}
        (self.project/'outside.py').write_text('print("out of scope")')
        manifest.write_text(json.dumps(value))
        self.call('register','--manifest',str(manifest),ok=False)
        value['entry']='tool.py'; manifest.write_text(json.dumps(value))
        registered=self.call('register','--manifest',str(manifest))
        self.assertEqual(registered['integration'],'untested')
        self.call('route','--include','fixture-specialist')
        self.task('ext','fixture-specialist')
        result=self.call('adapter','--task','ext','--op','inspect')
        self.assertEqual(result['attempt']['exit_code'],0)
        self.assertIn('42',Path(result['attempt']['stdout']).read_text(encoding='utf-8'))
        self.call('adapter','--task','ext','--op','unknown',ok=False)

    def test_existing_planning_preserved_and_init_no_overwrite(self):
        planning=self.project/'.planning/STATE.md'; planning.write_text('Existing GSD state', encoding='utf-8')
        self.call('route','--bounded')
        self.assertEqual(planning.read_text(encoding='utf-8'),'Existing GSD state')
        self.cli('init','--project',str(self.project),'--goal','Overwrite','--profile','quick',ok=False)

    def test_blocked_device_criterion_stays_visible(self):
        self.task('device')
        self.call('blocked','--task','device','--reason','No Android device available')
        report=self.call('report')
        self.assertEqual(report['status'],'blocked')
        self.assertIn('No Android device available',Path(report['report_markdown']).read_text(encoding='utf-8'))

    def test_readonly_doctor_and_installed_discovery(self):
        result=self.cli('doctor')
        self.assertTrue(result['read_only'])
        self.assertTrue(result['skills']['gsd-core']['installed'])

    def test_no_shell_interpolation(self):
        self.task()
        marker=self.project/'should-not-exist'
        result=self.call('run','--task','work','--',sys.executable,'-c','import sys;print(sys.argv[1])',
                         '$(touch '+str(marker)+')')
        self.assertFalse(marker.exists())
        self.assertIn('$(touch',Path(result['attempt']['stdout']).read_text(encoding='utf-8'))

    def test_orphan_snapshot_never_overwritten(self):
        self.task()
        orphan=self.run/'evidence/E-0001.txt'; orphan.parent.mkdir()
        orphan.write_text('Original uncheckpointed observation.', encoding='utf-8'); orphan.chmod(0o444)
        _,eid=self.source_evidence()
        self.assertEqual(eid,'E-0002')
        self.assertEqual(orphan.read_text(encoding='utf-8'),'Original uncheckpointed observation.')
        self.assertEqual(self.call('resume')['uncheckpointed_evidence'],[str(orphan)])

    def test_orphan_attempt_directory_never_overwritten(self):
        self.task()
        orphan=self.run/'logs/work/1'; orphan.mkdir(parents=True)
        (orphan/'stdout.txt').write_text('Original interrupted log.', encoding='utf-8')
        result=self.call('run','--task','work','--',sys.executable,'-c','print("new attempt")')
        self.assertEqual(result['attempt']['id'],2)
        self.assertEqual((orphan/'stdout.txt').read_text(encoding='utf-8'),'Original interrupted log.')
        self.assertEqual(self.call('status')['uncheckpointed_logs'],[str(orphan)])

    def test_expected_negative_reproduction_can_be_verified(self):
        self.task(more=('--expected-exit','behavior checked=1'))
        result=self.call('run','--task','work','--',sys.executable,'-c','raise SystemExit(1)',ok=False)
        eid=json.loads(result.stdout)['evidence'][0]
        self.assertEqual(self.verify('work',eid)['status'],'verified')

    def test_supersession_preserves_criteria_and_history(self):
        self.task('old'); source,eid=self.source_evidence('old')
        self.call('blocked','--task','old','--reason','A previous approach failed')
        self.task('new'); _,eid2=self.source_evidence('new'); self.verify('new',eid2)
        self.call('supersede','--task','old','--by','new','--reason','Same requirement met by corrected approach')
        source.write_text('Old revision changed intentionally', encoding='utf-8')
        self.assertEqual(self.call('status')['status'],'complete')
        self.assertEqual(self.call('status')['state']['tasks']['old']['status'],'superseded')

    def test_supersession_cannot_drop_requirements_or_create_cycle(self):
        self.task('old')
        self.call('task','--id','new','--skill','agent-skills','--goal','Too weak',
                  '--criterion','other criterion')
        self.call('supersede','--task','old','--by','new','--reason','Skip requirement',ok=False)
        self.task('cycle',more=('--depends','old'))
        self.call('supersede','--task','old','--by','cycle','--reason','Create loop',ok=False)

    def test_host_reference_contract_and_freshness(self):
        guide=self.project/'host-guide.md'; guide.write_text('Use host tools for local inspection.', encoding='utf-8')
        manifest=self.project/'host.json'
        manifest.write_text(json.dumps({'name':'host-specialist','kind':'host','package':'skill://fixture/host',
                         'guide_file':str(guide),'role':'host inspection','capabilities':['inspect']}))
        self.call('register','--manifest',str(manifest))
        self.call('route','--include','host-specialist')
        result=subprocess.run([sys.executable,str(SCRIPT),'guide','--run',str(self.run),
                               '--skill','host-specialist'],capture_output=True,text=True)
        self.assertEqual(result.returncode,0); self.assertIn('Use host tools',result.stdout)
        self.task('host','host-specialist')
        self.call('adapter','--task','host','--op','inspect',ok=False)
        guide.write_text('Changed without inspection', encoding='utf-8')
        self.call('adapter','--task','host','--op','inspect',ok=False)

    def test_resume_never_signals_an_unowned_pid(self):
        self.task()
        state=leader.read_json(self.run/'state.json')
        state['tasks']['work']['status']='running'
        state['tasks']['work']['attempts']=[{'id':1,'status':'running','pid':os.getpid(),
                'ownership_marker':'not-my-process','process_identity':leader.start_identity(os.getpid()),
                'stdout':str(self.run/'logs/work/1/stdout.txt'),'stderr':str(self.run/'logs/work/1/stderr.txt')}]
        leader.atomic(self.run/'state.json',state)
        self.assertEqual(self.call('resume')['recovered'],['work'])
        self.assertTrue(leader.read_json(self.run/'state.json')['tasks']['work']['attempts'][0]['cleanup_unverified'])


    def test_mobile_profile_routes_mobile_orchestrator(self):
        with tempfile.TemporaryDirectory(prefix='rahbar-mobile-') as tmp:
            proj = Path(tmp)
            run_dir = proj / '.planning/leader/main'
            init = self.cli('init', '--project', str(proj), '--goal', 'Build Persian Android app',
                            '--profile', 'mobile', '--detail', 'full')
            self.assertEqual(init['route']['choices']['mobile-app-orchestrator']['mode'], 'active')
            self.assertEqual(init['route']['choices']['gsd-core']['mode'], 'active')
            self.assertEqual(init['route']['choices']['agent-skills']['mode'], 'active')
            self.assertEqual(init['route']['choices']['reverse-orchestrator']['mode'], 'standby')
            self.cli('task', '--run', str(run_dir), '--id', 'mob', '--skill', 'mobile-app-orchestrator',
                     '--goal', 'Detect and route mobile app', '--criterion', 'case initialized')
            # Reject invalid case metadata
            bad_case = proj / 'bad-case'
            bad_case.mkdir()
            (bad_case / 'state.json').write_text(json.dumps({'schema_version': 1, 'orchestrator': 'wrong'}), encoding='utf-8')
            self.cli('attach-case', '--run', str(run_dir), '--task', 'mob', '--case', str(bad_case), ok=False)


if __name__ == '__main__':
    unittest.main(verbosity=2)
