#!/usr/bin/env python3
"""Task-scoped leader: routing, installed adapters, bounded execution and evidence."""
import argparse
import contextlib
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import uuid

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = json.loads((ROOT / 'references/capabilities.json').read_text(encoding='utf-8'))
NAME_RE = re.compile(r'^[a-z0-9][a-z0-9-]{0,63}$')
TERMINAL = {'verified', 'failed', 'blocked', 'interrupted', 'invalidated'}


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def fail(message):
    raise ValueError(message)


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def atomic(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix='.' + path.name, dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write('\n')
            f.flush()
            os.fsync(f.fileno())
        os.replace(name, path)
    finally:
        if Path(name).exists():
            Path(name).unlink()


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def name(value):
    if not NAME_RE.fullmatch(value):
        fail('Use a lowercase name with letters, digits or hyphens (max 64).')
    return value


def front_name(path):
    try:
        text = path.read_text(encoding='utf-8')
        if not text.startswith('---\n'):
            return None
        match = re.search(r'^name:\s*([a-z0-9-]+)\s*$', text.split('---', 2)[1], re.M)
        return match.group(1) if match else None
    except (OSError, UnicodeError, IndexError):
        return None


def inventory():
    roots = [Path.home() / '.gemini/config/skills', Path.home() / '.agents/skills', Path.home() / '.codex/skills/remote-skills', Path.home() / '.codex/skills']
    if os.environ.get('RAHBAR_SKILLS_ROOT'):
        roots = [Path(os.environ['RAHBAR_SKILLS_ROOT'])]
    found = {}
    for base in roots:
        if not base.is_dir():
            continue
        for p in base.rglob('SKILL.md'):
            key = front_name(p)
            if key:
                found.setdefault(key, set()).add(str(p.parent.resolve()))
    return {key: sorted(paths) for key, paths in found.items()}


def resolve(key, state=None, inv=None):
    if state and key in state.get('extensions', {}):
        item = dict(state['extensions'][key])
        if item.get('kind') == 'host':
            guide = Path(item['guide_file']).resolve()
            if not guide.is_file() or digest(guide) != item['instructions_sha256']:
                fail('Registered host instructions changed; inspect and register a new identity.')
            return {**item, 'name': key}
        directory = Path(item['skill_dir']).resolve()
        if front_name(directory / 'SKILL.md') != key:
            fail('Extension instructions changed identity: ' + key)
    else:
        if key not in REGISTRY['skills']:
            fail('Unknown specialist; inspect and register its manifest first: ' + key)
        paths = (inv if inv is not None else inventory()).get(key, [])
        if len(paths) != 1:
            fail('Missing or ambiguous installation: ' + key)
        item = dict(REGISTRY['skills'][key])
        directory = Path(paths[0])
    entry = (directory / item['entry']).resolve()
    if not entry.is_relative_to(directory) or not entry.is_file():
        fail('Missing or out-of-scope adapter: ' + key)
    return {**item, 'name': key, 'skill_dir': str(directory), 'entry_path': str(entry)}


def doctor():
    inv = inventory()
    result = {}
    cache = Path.home() / '.cache/independent-skills'
    for key, spec in REGISTRY['skills'].items():
        try:
            item = resolve(key, inv=inv)
            item['installed'] = True
            item['adapter_ready'] = True
            if spec['kind'] == 'runtime':
                exe = cache / key / ('venv/Scripts' if os.name == 'nt' else 'venv/bin') / (key + ('.exe' if os.name == 'nt' else ''))
                item['runtime_probe'] = {'path': str(exe), 'present': exe.is_file()}
            elif key == 'gsd-core':
                item['runtime_probe'] = {'node_present': bool(shutil.which('node')),
                                         'cache_present': (Path.home()/'.cache/gsd-work').is_dir()}
            elif key == 'claude-mem':
                item['runtime_probe'] = {'cli_present': (cache/key/('npm/node_modules/.bin/claude-mem.cmd' if os.name == 'nt' else 'npm/node_modules/.bin/claude-mem')).exists()}
            else:
                item['runtime_probe'] = {'status': 'not_started_or_tested_by_this_readonly_check'}
            item['integration'] = 'see verification.json; task success requires fresh evidence'
        except ValueError as exc:
            item = {'installed': False, 'adapter_ready': False, 'reason': str(exc)}
        result[key] = item
    return {'schema': 1, 'read_only': True, 'version': REGISTRY['version'], 'skills': result,
            'limitations': ['No workers, gateways, models or devices started.',
                            'Adapter availability is not live capability verification.']}


def project_path(value):
    p = Path(value).expanduser().resolve()
    if not p.is_dir():
        fail('Project directory must exist.')
    installed = Path.home() / '.gemini/config/skills'
    if p.is_relative_to(installed) or p == installed.parent:
        fail('Use a project directory outside installed skills.')
    return p


@contextlib.contextmanager
def locked(project):
    directory = project / '.planning/leader'
    if not directory.resolve().is_relative_to(project):
        fail('Planning ledger must remain inside its project.')
    directory.mkdir(parents=True, exist_ok=True)
    lock_path = directory / '.lock'
    if os.name == 'nt':
        import msvcrt
        with lock_path.open('a+b') as f:
            if f.tell() == 0:
                f.write(b'\n')
                f.flush()
            f.seek(0)
            try:
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError:
                fail('Another leader operation owns the project lock; retry after it completes.')
            try:
                yield
            finally:
                f.seek(0)
                try:
                    msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
                except OSError:
                    pass
    else:
        import fcntl
        with lock_path.open('a', encoding='utf-8') as f:
            try:
                fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                fail('Another leader operation owns the project lock; retry after it completes.')
            yield


def load(run):
    run = Path(run).expanduser().resolve()
    state = read_json(run / 'state.json')
    project = project_path(state['project'])
    if run != project / '.planning/leader' / name(state['name']):
        fail('Run does not match its project identity.')
    return run, state, project


def save(run, state, event, **payload):
    state['updated_at'] = now()
    state['events'].append({'at': state['updated_at'], 'event': event, **payload})
    atomic(run / 'state.json', state)


def frozen_inputs(files):
    values = []
    for raw in files:
        path = Path(raw).expanduser().resolve()
        if not path.is_file():
            fail('Input file missing: ' + str(path))
        values.append({'path': str(path), 'sha256': digest(path)})
    return values


def input_errors(items):
    return [item['path'] for item in items
            if not Path(item['path']).is_file() or digest(item['path']) != item['sha256']]


def evidence_errors(state, task=None):
    errors = []
    for key, ev in state['evidence'].items():
        if task and ev['task'] != task:
            continue
        path, original = Path(ev['path']), Path(ev['original_path'])
        if not path.is_file() or digest(path) != ev['sha256']:
            errors.append({'evidence': key, 'reason': 'snapshot changed or missing'})
        elif state['tasks'][ev['task']]['status'] != 'superseded' and (not original.is_file() or digest(original) != ev['sha256']):
            errors.append({'evidence': key, 'reason': 'recorded source changed or missing'})
    return errors


def diagnose(state):
    errors = input_errors(state['inputs'])
    for t in state['tasks'].values():
        if t['status']!='superseded':
            errors += input_errors(t['inputs'])
    return {'input_errors': errors, 'evidence_errors': evidence_errors(state)}


def decision(state, attrs):
    active = {'gsd-core'}
    reasons = {'gsd-core': 'Project planning/progress authority; choose quick or full workflow.'}
    profile = state['profile']
    if profile in ('quick', 'software'):
        active.add('agent-skills')
        reasons['agent-skills'] = 'Select one relevant engineering method.'
    if profile == 'reverse':
        active.add('reverse-orchestrator')
        reasons['reverse-orchestrator'] = 'Requested specialist reverse workflow under leader.'
    if profile == 'mobile':
        active.add('mobile-app-orchestrator')
        active.add('agent-skills')
        reasons['mobile-app-orchestrator'] = 'Requested specialist mobile app workflow (اپ‌ساز) under leader.'
        reasons['agent-skills'] = 'Select relevant engineering method alongside mobile-app-orchestrator.'
    if profile == 'quick' or (profile == 'software' and attrs['bounded']):
        active.add('ponytail')
        reasons['ponytail'] = 'Bounded complete implementation; preserve requested explanation depth.'
    for flag, key in [('map', 'graphify'), ('milestone', 'task-observer'),
                      ('memory', 'claude-mem'), ('external', 'omniroute')]:
        if attrs[flag]:
            active.add(key)
            reasons[key] = 'Concrete task need: ' + flag
    precision = state['detail'] == 'full' or attrs['lossless']
    if attrs['external'] and attrs['compress'] and not precision:
        active.add('headroom')
        reasons['headroom'] = 'Requested external input compression; retain originals and verify semantics.'
    if attrs.get('include'):
        for key in attrs['include']:
            if key not in state.get('extensions', {}):
                fail('Only registered extensions can be included: ' + key)
            active.add(key)
            reasons[key] = 'Explicitly selected registered reference.'
    choices = {}
    for key in list(REGISTRY['skills']) + list(state.get('extensions', {})):
        if key in attrs['exclude']:
            mode, reason = 'excluded', 'Explicit user exclusion.'
        elif key == 'headroom' and precision:
            mode, reason = 'excluded', 'Full detail or exact input protection prevents compression.'
        elif key == 'ponytail' and profile in ('reverse', 'explain'):
            mode, reason = 'excluded', 'Deep analysis/explanation is not a minimal implementation task.'
        elif key in active:
            mode, reason = 'active', reasons[key]
        else:
            mode, reason = 'standby', 'No current task need; do not load or start automatically.'
        choices[key] = {'mode': mode, 'reason': reason}
    return {'at': now(), 'profile': profile, 'detail': state['detail'], 'attributes': attrs,
            'choices': choices}


def selected(state, key):
    choice = state.get('route', {}).get('choices', {}).get(key, {})
    if choice.get('mode') != 'active':
        fail('Specialist is not active in this run: ' + key + '. Reroute explicitly if needed.')


def get_task(state, key):
    if key not in state['tasks']:
        fail('Unknown task: ' + key)
    return state['tasks'][key]


def ready(state, task):
    changed = input_errors(state['inputs']) + input_errors(task['inputs'])
    if changed:
        fail('Immutable inputs changed: ' + ', '.join(changed))
    if evidence_errors(state, task['id']):
        fail('Task evidence/source changed; explicitly replan before proceeding.')
    for dep in task['dependencies']:
        if state['tasks'][dep]['status'] != 'verified' or evidence_errors(state, dep):
            fail('Unmet or stale dependency: ' + dep)
    selected(state, task['skill'])
    if task['status'] in ('verified','superseded'):
        fail('Task already closed; create a new task for changed work.')


def capture(run, state, task, file, repro, execution=None):
    file = Path(file).expanduser().resolve()
    project = Path(state['project'])
    if not file.is_file() or not file.is_relative_to(project):
        fail('Evidence must be an existing project-local file.')
    # Never reuse IDs left on disk by a process interrupted before checkpointing.
    directory = run / 'evidence'
    directory.mkdir(exist_ok=True)
    ids = list(state['evidence']) + [p.stem for p in directory.glob('E-*')]
    numbers = [int(k[2:]) for k in ids if re.fullmatch(r'E-\d+', k)]
    key = 'E-' + str(max(numbers, default=0) + 1).zfill(4)
    target = run / 'evidence' / (key + file.suffix)
    before = digest(file)
    with file.open('rb') as source, target.open('xb') as dest:
        shutil.copyfileobj(source, dest)
    if digest(target) != before or digest(file) != before:
        target.unlink()
        fail('Evidence changed while being snapshotted.')
    target.chmod(0o444)
    ev = {'id': key, 'task': task['id'], 'path': str(target), 'original_path': str(file),
          'sha256': before, 'repro': repro, 'at': now()}
    if execution is not None:
        ev['execution'] = execution
    state['evidence'][key] = ev
    task['evidence'].append(key)
    return key


def start_identity(pid):
    try:
        return Path('/proc', str(pid), 'stat').read_text(encoding='utf-8').rsplit(')', 1)[1].split()[19]
    except (OSError, IndexError):
        return None


def owned_process(pid, attempt):
    """Require process-group ownership plus an attempt-specific marker, not PID alone."""
    marker=attempt.get('ownership_marker')
    if not marker:
        return False
    try:
        token=b'RAHBAR_OWNED_ATTEMPT='+marker.encode()
        env=Path('/proc',str(pid),'environ').read_bytes().split(b'\x00')
        return token in env and os.getpgid(pid)==pid
    except (OSError,ValueError):
        return False


def run_command(run, state, task, argv):
    ready(state, task)
    if not argv or not all(isinstance(x, str) and '\x00' not in x for x in argv):
        fail('Supply a nonempty structured command argument array.')
    existing = run / 'logs' / task['id']
    log_ids = [int(p.name) for p in existing.glob('*') if p.is_dir() and p.name.isdigit()]
    ids = [a['id'] for a in task['attempts']] + log_ids
    if len(set(ids)) >= task['max_attempts']:
        fail('Attempt budget reached; record blocker or create a revised task.')
    task['status'] = 'running'
    attempt = {'id': max(ids, default=0) + 1, 'argv': argv, 'started_at': now(), 'status': 'running'}
    attempt['ownership_marker']=uuid.uuid4().hex
    directory = run / 'logs' / task['id'] / str(attempt['id'])
    directory.mkdir(parents=True, exist_ok=False)
    out, err = directory / 'stdout.txt', directory / 'stderr.txt'
    attempt.update(stdout=str(out), stderr=str(err))
    task['attempts'].append(attempt)
    save(run, state, 'attempt-started', task=task['id'], attempt=attempt['id'])
    proc = None
    try:
        with out.open('wb') as stdout, err.open('wb') as stderr:
            environment=dict(os.environ)
            environment['RAHBAR_OWNED_ATTEMPT']=attempt['ownership_marker']
            proc = subprocess.Popen(argv, cwd=state['project'], stdout=stdout, stderr=stderr,
                                    start_new_session=(os.name == 'posix'),env=environment)
            attempt.update(pid=proc.pid, process_identity=start_identity(proc.pid))
            save(run, state, 'process-started', task=task['id'], attempt=attempt['id'])
            try:
                rc = proc.wait(timeout=task['timeout'])
            except subprocess.TimeoutExpired:
                (os.killpg(proc.pid, signal.SIGKILL) if os.name == 'posix' else proc.kill())
                proc.wait()
                rc = 124
                attempt['timeout'] = True
        attempt.update(exit_code=rc, process_exit_code=proc.returncode, finished_at=now(), status='succeeded' if rc == 0 else 'failed')
        task['status'] = 'awaiting_verification' if rc == 0 else 'failed'
    except (OSError, KeyboardInterrupt) as exc:
        if proc and proc.poll() is None:
            (os.killpg(proc.pid, signal.SIGKILL) if os.name == 'posix' else proc.kill())
            proc.wait()
        attempt.update(exit_code=130 if isinstance(exc, KeyboardInterrupt) else 127,
                       finished_at=now(), status='interrupted' if isinstance(exc, KeyboardInterrupt) else 'failed',
                       error=str(exc))
        task['status'] = attempt['status']
    for file in (out, err):
        if file.exists():
            capture(run, state, task, file, 'Structured command attempt ' + str(attempt['id']),
                    {'attempt': attempt['id'], 'exit_code': attempt['exit_code']})
    save(run, state, 'attempt-finished', task=task['id'], attempt=attempt['id'], status=task['status'])
    return {'task': task['id'], 'attempt': attempt, 'evidence': task['evidence'][-2:],
            'status': task['status']}


def adapter_argv(state, task, op, args):
    key = task['skill']
    selected(state, key)
    item = resolve(key, state)
    if item.get('kind') == 'host':
        fail('Use the host tools declared in the registered instructions, then capture their project evidence; no local entrypoint.')
    command = [sys.executable, item['entry_path']]
    project = state['project']
    if key in state.get('extensions', {}):
        if op not in item['capabilities']:
            fail('Operation not declared by extension manifest.')
        return command + [op] + args
    if op == 'prepare':
        return command + ['doctor']
    if key == 'gsd-core':
        if op in ('workflow', 'agent') and len(args) == 1:
            return command + [op] + args
        if op == 'init':
            if args:
                if len(args) != 2 or args[0] != '--workflow' or args[1] not in ('quick','new-project','resume-work','progress','onboard'):
                    fail('GSD init accepts --workflow quick/new-project/resume-work/progress/onboard.')
                workflow=args[1]
            else:
                workflow = 'quick' if state['profile']=='quick' else ('resume-work' if (Path(project)/'.planning/STATE.md').exists() else 'new-project')
            tail = [state['goal']] if workflow=='quick' else []
            return command + ['tools', '--cwd', project, '--', 'init', workflow] + tail
        if op == 'state' and not args:
            return command + ['tools', '--cwd', project, '--', 'state', 'load']
    elif key in ('agent-skills', 'ponytail', 'task-observer', 'claude-mem'):
        if op == 'list' and not args:
            return command + ['list']
        if op == 'read' and len(args) == 1:
            return command + ['read'] + args
        if key == 'claude-mem' and op == 'worker-status' and not args:
            return command + ['worker', '--', 'status']
    elif key == 'graphify':
        if op == 'extract' and not args:
            return command + ['run', '--', 'extract', project, '--code-only', '--no-cluster', '--max-workers', '1']
        if op == 'cluster' and not args:
            return command + ['run', '--', 'cluster-only', project, '--no-label']
        if op == 'mcp':
            return command + ['mcp-call', '--graph', str(Path(project)/'graphify-out/graph.json')] + args
    elif key == 'headroom' and op == 'help' and not args:
        return command + ['run', '--', '--help']
    elif key == 'omniroute' and op == 'health':
        if args and (len(args) != 2 or args[0] != '--port' or not args[1].isdigit()):
            fail('Health only accepts --port NUMBER.')
        return command + ['health'] + args
    elif key == 'reverse-orchestrator':
        if op == 'doctor' and not args:
            return command + ['doctor']
        if op == 'init':
            # Let the specialist parse supported sample/url/goal/name options, but never another project.
            if any(x in ('--project', '--case') or x.startswith(('--project=', '--case=')) for x in args):
                fail('Leader supplies the project and case identity.')
            return command + ['init', '--project', project] + args
        if op in ('route', 'triage', 'guide', 'status', 'next', 'verify', 'report', 'review') and not args:
            if not task.get('case'):
                fail('Attach the specialist case first.')
            return command + [op, '--case', task['case']]
    elif key == 'mobile-app-orchestrator':
        if op == 'doctor' and not args:
            return command + ['doctor']
        if op == 'detect' and not args:
            return command + ['detect', '--project', project]
        if op == 'catalog-search':
            return command + ['catalog-search'] + args
        if op == 'init':
            if any(x in ('--project', '--case') or x.startswith(('--project=', '--case=')) for x in args):
                fail('Leader supplies the project and case identity.')
            return command + ['init', '--project', project] + args
        if op in ('status', 'next', 'verify', 'report') and not args:
            if not task.get('case'):
                fail('Attach the specialist case first.')
            return command + [op, '--case', task['case']]
        if op == 'route':
            if not task.get('case'):
                fail('Attach the specialist case first.')
            return command + ['route', '--case', task['case']] + args
        if op == 'guide':
            if not task.get('case'):
                fail('Attach the specialist case first.')
            return command + ['guide', '--case', task['case']] + args
    fail('Unsupported operation/arguments for ' + key + ': ' + op)


def effective(state):
    diag = diagnose(state)
    tasks = {k:t for k,t in state['tasks'].items() if t['status']!='superseded'}
    if diag['input_errors'] or diag['evidence_errors'] or any(t['status']=='invalidated' for t in tasks.values()):
        overall = 'invalidated'
    elif tasks and all(t['status']=='verified' for t in tasks.values()):
        overall = 'complete'
    elif any(t['status']=='blocked' for t in tasks.values()):
        overall = 'partial' if any(t['status']=='verified' for t in tasks.values()) else 'blocked'
    elif any(t['status'] in ('failed', 'interrupted') for t in tasks.values()):
        overall = 'partial' if any(t['status']=='verified' for t in tasks.values()) else 'failed'
    else:
        overall = 'in_progress' if tasks else 'pending'
    next_tasks = [t['id'] for t in tasks.values() if t['status'] not in ('verified', 'blocked', 'invalidated')
                  and all(state['tasks'][d]['status']=='verified' for d in t['dependencies'])]
    return {'status': overall, **diag, 'next_tasks': next_tasks}


def orphan_artifacts(run, state):
    known_evidence = {Path(ev['path']).resolve() for ev in state['evidence'].values()}
    evidence = [str(p) for p in (run/'evidence').glob('*') if p.resolve() not in known_evidence]
    known_logs = {Path(a['stdout']).parent.resolve() for t in state['tasks'].values()
                  for a in t['attempts']}
    logs = [str(p) for p in (run/'logs').glob('*/*') if p.is_dir() and p.resolve() not in known_logs]
    return {'uncheckpointed_evidence': sorted(evidence), 'uncheckpointed_logs': sorted(logs)}


def verify_task(run, state, task, results):
    ready(state, task)
    checks = results.get('criteria', [])
    names = [c.get('name') for c in checks]
    if len(names) != len(set(names)) or set(names) != set(task['criteria']):
        fail('Every declared criterion must have exactly one result; no extra criteria.')
    for check in checks:
        if check.get('passed') is not True or not check.get('rationale', '').strip():
            fail('Unmet criterion or missing rationale: ' + str(check.get('name')))
        ids = check.get('evidence', [])
        if not ids:
            fail('Criterion needs current evidence IDs.')
        for key in ids:
            ev = state['evidence'].get(key)
            if not ev or ev['task'] != task['id']:
                fail('Criterion references unknown or another task evidence: ' + str(key))
            expected=task.get('expected_exit',{}).get(check['name'],0)
            if 'execution' in ev and ev['execution']['exit_code'] != expected:
                fail('Execution exit does not match the declared criterion expectation: ' + key)
    for output in task['outputs']:
        if not Path(output).is_file():
            fail('Declared output missing: ' + output)
        if not any(ev['task'] == task['id'] and ev['original_path'] == output
                   for ev in state['evidence'].values()):
            fail('Declared output needs captured revision evidence: ' + output)
    task.update(status='verified', verification={'at': now(), 'criteria': checks,
                'scope': 'structure/provenance checked; leader assesses semantic correctness'})
    task.pop('blocker',None)
    save(run, state, 'task-verified', task=task['id'])
    return task


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)
    sub.add_parser('doctor')
    init = sub.add_parser('init')
    init.add_argument('--project', required=True)
    init.add_argument('--name', default='main')
    init.add_argument('--goal', required=True)
    init.add_argument('--profile', choices=['quick', 'software', 'reverse', 'mobile', 'explain'], required=True)
    init.add_argument('--detail', choices=['standard', 'full'], default='full')
    init.add_argument('--input', action='append', default=[])
    for verb in ['route', 'task', 'guide', 'adapter', 'run', 'evidence', 'attach-case',
                 'verify', 'blocked', 'resume', 'status', 'report', 'register', 'supersede']:
        cmd = sub.add_parser(verb)
        cmd.add_argument('--run', required=True)
        if verb == 'route':
            for flag in ['bounded', 'map', 'milestone', 'memory', 'external', 'compress', 'lossless']:
                cmd.add_argument('--' + flag, action='store_true')
            cmd.add_argument('--exclude', action='append', default=[])
            cmd.add_argument('--include', action='append', default=[])
        elif verb == 'task':
            for key in ['id', 'skill', 'goal']:
                cmd.add_argument('--' + key, required=True)
            for key in ['criterion', 'depends', 'input', 'output']:
                cmd.add_argument('--' + key, action='append', default=[])
            cmd.add_argument('--timeout', type=int, default=300)
            cmd.add_argument('--max-attempts', type=int, default=20)
            cmd.add_argument('--expected-exit', action='append', default=[], help='CRITERION=CODE for an explicitly expected negative test')
        elif verb == 'guide':
            cmd.add_argument('--skill', required=True)
        elif verb in ['adapter', 'run', 'evidence', 'attach-case', 'verify', 'blocked']:
            cmd.add_argument('--task', required=True)
            if verb == 'adapter':
                cmd.add_argument('--op', required=True)
                cmd.add_argument('args', nargs=argparse.REMAINDER)
            elif verb == 'run':
                cmd.add_argument('args', nargs=argparse.REMAINDER)
            elif verb == 'evidence':
                cmd.add_argument('--file', required=True)
                cmd.add_argument('--repro', required=True)
            elif verb == 'attach-case':
                cmd.add_argument('--case', required=True)
            elif verb == 'verify':
                cmd.add_argument('--results', required=True)
            else:
                cmd.add_argument('--reason', required=True)
        elif verb == 'register':
            cmd.add_argument('--manifest', required=True)
        elif verb == 'supersede':
            cmd.add_argument('--task',required=True)
            cmd.add_argument('--by',required=True)
            cmd.add_argument('--reason',required=True)
    return p


def main():
    args = parser().parse_args()
    verb = args.command
    if verb == 'doctor':
        return doctor()
    if verb == 'init':
        project = project_path(args.project)
        key = name(args.name)
        if not args.goal.strip():
            fail('Goal cannot be empty.')
        with locked(project):
            run = project / '.planning/leader' / key
            if run.exists():
                fail('Run already exists; resume it instead.')
            inputs = frozen_inputs(args.input)
            state = {'schema': 1, 'version': REGISTRY['version'], 'name': key, 'project': str(project),
                     'goal': args.goal, 'profile': args.profile, 'detail': args.detail, 'inputs': inputs,
                     'created_at': now(), 'tasks': {}, 'evidence': {}, 'extensions': {}, 'events': []}
            defaults = {k: False for k in ['bounded','map','milestone','memory','external','compress','lossless']}
            defaults.update(exclude=[], include=[])
            state['route'] = decision(state, defaults)
            save(run, state, 'run-created')
            return {'run': str(run), 'route': state['route']}
    run, state, project = load(args.run)
    if verb == 'status':
        return {'run': str(run), **effective(state), **orphan_artifacts(run,state), 'state': state}
    if verb == 'guide':
        selected(state, args.skill)
        item = resolve(args.skill, state)
        if item.get('kind')=='host':
            return 'Host skill package: '+item['package']+'\n\n'+Path(item['guide_file']).read_text(encoding='utf-8')
        return (Path(item['skill_dir'])/'SKILL.md').read_text(encoding='utf-8')
    with locked(project):
        # Reload after obtaining the lock; another writer may have completed meanwhile.
        run, state, project = load(args.run)
        if verb == 'route':
            attrs = {key: getattr(args, key) for key in ['bounded','map','milestone','memory','external','compress','lossless','exclude','include']}
            if set(attrs['exclude']) - (set(REGISTRY['skills']) | set(state['extensions'])):
                fail('Unknown exclusion name.')
            state['route'] = decision(state, attrs)
            save(run, state, 'route-selected', choices=state['route']['choices'])
            return state['route']
        if verb == 'task':
            key = name(args.id)
            if key in state['tasks']:
                fail('Task exists; use a new ID for revised contracts.')
            selected(state, args.skill)
            if not args.goal.strip() or not args.criterion or any(not c.strip() for c in args.criterion):
                fail('Task needs a goal and nonempty acceptance criteria.')
            if len(args.criterion) != len(set(args.criterion)):
                fail('Duplicate criteria.')
            expected={}
            for declaration in args.expected_exit:
                criterion,sep,code=declaration.rpartition('=')
                if not sep or criterion not in args.criterion or not code.isdigit() or not 0 <= int(code) <= 255:
                    fail('Expected exit must be DECLARED_CRITERION=CODE (0..255).')
                if criterion in expected:
                    fail('Duplicate exit expectation.')
                expected[criterion]=int(code)
            if key in args.depends or any(d not in state['tasks'] for d in args.depends):
                fail('Unknown/cyclic dependency; declare tasks in dependency order.')
            if not 1 <= args.timeout <= 3600 or not 1 <= args.max_attempts <= 100:
                fail('Timeout 1..3600 and attempts 1..100 are required.')
            outputs = []
            for raw in args.output:
                path = Path(raw).expanduser().resolve()
                if not path.is_relative_to(project):
                    fail('Outputs must be inside the project.')
                outputs.append(str(path))
            task = {'id': key, 'skill': args.skill, 'goal': args.goal, 'detail': state['detail'],
                    'criteria': args.criterion, 'dependencies': args.depends, 'inputs': frozen_inputs(args.input),
                    'outputs': outputs, 'timeout': args.timeout, 'max_attempts': args.max_attempts,
                    'attempts': [], 'evidence': [], 'status': 'pending', 'expected_exit':expected, 'created_at': now()}
            state['tasks'][key] = task
            save(run, state, 'task-created', task=key)
            return task
        if verb in ('adapter', 'run'):
            task = get_task(state, args.task)
            argv = args.args[1:] if args.args[:1] == ['--'] else args.args
            if verb == 'adapter':
                argv = adapter_argv(state, task, args.op, argv)
            result = run_command(run, state, task, argv)
            if verb=='adapter' and result['attempt']['exit_code']==0 and task['skill'] in state['extensions']:
                state['extensions'][task['skill']]['integration'] = 'execution-tested; semantic acceptance pending'
                save(run, state, 'extension-executed', skill=task['skill'])
            return result
        if verb == 'evidence':
            task = get_task(state, args.task)
            ready(state, task)
            if not args.repro.strip():
                fail('Evidence needs reproduction/source context.')
            key = capture(run, state, task, args.file, args.repro)
            task['status'] = 'awaiting_verification'
            save(run, state, 'evidence-registered', task=task['id'], evidence=key)
            return state['evidence'][key]
        if verb == 'attach-case':
            task = get_task(state, args.task)
            ready(state, task)
            case = Path(args.case).expanduser().resolve()
            if not case.is_relative_to(project) or not case.is_dir():
                fail('Case must be an existing directory inside project.')
            if task['skill'] == 'reverse-orchestrator':
                if not (case/'state.json').is_file() or read_json(case/'state.json').get('schema_version') != 1:
                    fail('Reverse case identity missing: state.json schema_version=1')
            if task['skill'] == 'mobile-app-orchestrator':
                st_file = case/'state.json'
                if not st_file.is_file():
                    fail('Mobile case identity missing: state.json schema_version=1')
                cst = read_json(st_file)
                if cst.get('schema_version') != 1 or cst.get('orchestrator') != 'mobile-app-orchestrator':
                    fail('Mobile case identity mismatch: expected mobile-app-orchestrator schema_version=1')
            task['case'] = str(case)
            save(run, state, 'case-attached', task=task['id'], case=str(case))
            return task
        if verb == 'verify':
            return verify_task(run, state, get_task(state, args.task), read_json(args.results))
        if verb == 'blocked':
            task = get_task(state, args.task)
            if not args.reason.strip():
                fail('Concrete blocker required.')
            task.update(status='blocked', blocker=args.reason)
            save(run, state, 'task-blocked', task=task['id'], reason=args.reason)
            return task
        if verb == 'supersede':
            old=get_task(state,args.task); new=get_task(state,args.by)
            if old['id']==new['id'] or old['status']=='superseded' or new['status']=='superseded' or not args.reason.strip():
                fail('Use distinct live tasks and a concrete supersession reason.')
            if not set(old['criteria']).issubset(new['criteria']):
                fail('Replacement must preserve every original acceptance criterion.')
            for criterion in old['criteria']:
                if old.get('expected_exit',{}).get(criterion,0)!=new.get('expected_exit',{}).get(criterion,0):
                    fail('Replacement cannot weaken declared exit expectations.')
            frontier=list(new['dependencies']); seen=set()
            while frontier:
                key=frontier.pop()
                if key==old['id']:
                    fail('Replacement cannot depend on the task it supersedes.')
                if key not in seen:
                    seen.add(key); frontier.extend(state['tasks'][key]['dependencies'])
            for task in state['tasks'].values():
                if old['id'] in task['dependencies']:
                    task['dependencies']=[new['id'] if d==old['id'] else d for d in task['dependencies']]
                    if task['status']=='verified': task['status']='invalidated'
            old.update(status='superseded',superseded_by=new['id'],supersession_reason=args.reason)
            save(run,state,'task-superseded',task=old['id'],replacement=new['id'],reason=args.reason)
            return old
        if verb == 'resume':
            recovered = []
            for task in state['tasks'].values():
                if task['status'] == 'running':
                    for attempt in task['attempts']:
                        if attempt['status'] == 'running':
                            pid = attempt.get('pid')
                            identity = attempt.get('process_identity')
                            if pid and owned_process(pid,attempt):
                                try:
                                    if os.name == 'posix':
                                        os.killpg(pid, signal.SIGKILL)
                                except ProcessLookupError:
                                    pass
                            elif pid:
                                attempt['cleanup_unverified']='Owned process identity was not observable; verify resource cleanup through the specialist. No unrelated PID was signalled.'
                            attempt.update(status='interrupted', finished_at=now(), exit_code=130)
                    task['status'] = 'interrupted'
                    recovered.append(task['id'])
            diag = diagnose(state)
            dirty = {x['task'] for key, x in state['evidence'].items()
                     if any(e['evidence']==key for e in diag['evidence_errors'])}
            if diag['input_errors']:
                dirty.update(state['tasks'])
            # Transitively invalidate dependent tasks even if they previously passed.
            changed = True
            while changed:
                changed = False
                for key, task in state['tasks'].items():
                    if key not in dirty and any(d in dirty for d in task['dependencies']):
                        dirty.add(key)
                        changed = True
            for key in dirty:
                state['tasks'][key]['status'] = 'invalidated'
            save(run, state, 'run-resumed', recovered=recovered, invalidated=sorted(dirty))
            return {'recovered': recovered, 'invalidated': sorted(dirty), **effective(state),
                    **orphan_artifacts(run, state)}
        if verb == 'register':
            item = read_json(args.manifest)
            key = name(item['name'])
            if key in REGISTRY['skills'] or key in state['extensions']:
                fail('Cannot replace a builtin or existing extension.')
            if not item.get('role') or not item.get('capabilities') or not all(isinstance(x,str) and NAME_RE.fullmatch(x) for x in item['capabilities']):
                fail('Declare role and named operations.')
            if item.get('kind')=='host':
                guide=Path(item['guide_file']).expanduser().resolve()
                if not guide.is_relative_to(project) or not guide.is_file() or not item.get('package'):
                    fail('Host reference requires its package locator and project-local instruction snapshot.')
                state['extensions'][key]={**item,'guide_file':str(guide),'instructions_sha256':digest(guide),'integration':'untested'}
            else:
                directory = Path(item['skill_dir']).expanduser().resolve()
                if front_name(directory/'SKILL.md') != key:
                    fail('Manifest must match installed frontmatter name.')
                entry = (directory/item['entry']).resolve()
                if not entry.is_file() or not entry.is_relative_to(directory):
                    fail('Extension entry must exist inside the inspected skill.')
                state['extensions'][key] = {**item, 'skill_dir': str(directory), 'integration': 'untested'}
            save(run, state, 'extension-registered', skill=key)
            return state['extensions'][key]
        if verb == 'report':
            report = {'run': str(run), 'goal': state['goal'], 'detail': state['detail'],
                      **effective(state), **orphan_artifacts(run,state), 'route': state['route'], 'tasks': state['tasks'],
                      'evidence': state['evidence'], 'limitations': [
                          'Structural acceptance does not independently prove semantic correctness.',
                          'No device/model/memory execution is implied by adapter availability.']}
            atomic(run/'report.json', report)
            lines = ['# Rahbar report', '', 'Goal: ' + state['goal'], 'Status: ' + report['status'],
                     'Detail: ' + state['detail'], '', '## Tasks', '']
            for task in state['tasks'].values():
                lines += ['- ' + task['id'] + ': ' + task['status'] + ' — ' + task['goal'],
                          '  Criteria: ' + '; '.join(task['criteria'])]
                if task.get('blocker'):
                    lines += ['  Blocker: ' + task['blocker']]
            lines += ['', '## Integrity', '', json.dumps(diagnose(state), ensure_ascii=False),
                      '', 'Uncheckpointed artifacts (not accepted evidence): ' + json.dumps(orphan_artifacts(run,state)),
                      '', '## Evidence', '']
            lines += ['- ' + key + ': ' + ev['original_path'] + ' SHA-256 ' + ev['sha256']
                      for key, ev in state['evidence'].items()]
            (run/'report.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')
            save(run, state, 'report-generated', status=report['status'])
            return {'report_json': str(run/'report.json'), 'report_markdown': str(run/'report.md'),
                    'status': report['status']}
    fail('Unsupported command.')


if __name__ == '__main__':
    try:
        result = main()
        print(result if isinstance(result, str) else json.dumps(result, ensure_ascii=False, indent=2))
        # Execution failures remain nonzero to callers while preserving their logs/state.
        if isinstance(result, dict) and result.get('attempt', {}).get('exit_code', 0):
            sys.exit(1)
    except (ValueError, OSError, KeyError, TypeError, json.JSONDecodeError) as exc:
        print(json.dumps({'error': str(exc)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(2)
