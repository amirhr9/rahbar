#!/usr/bin/env python3
"""Restore the pinned GSD distribution and expose tools to ChatGPT Work."""
import argparse, hashlib, json, os, shutil, subprocess, sys, tarfile, tempfile
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
LOCK = json.loads((SKILL / 'references/upstream.json').read_text(encoding='utf-8'))
VERSION = LOCK['version']
CACHE = Path(os.environ.get('XDG_CACHE_HOME', str(Path.home() / '.cache'))) / 'gsd-work' / VERSION
PACKAGE = CACHE / 'package'
HOST = CACHE / 'host'

def prepare():
    archive = SKILL / 'assets' / LOCK['archive']
    if hashlib.sha256(archive.read_bytes()).hexdigest() != LOCK['sha256']:
        raise RuntimeError('Pinned archive checksum mismatch; stop and restore the saved skill.')
    node = shutil.which('node')
    if not node:
        raise RuntimeError('Node.js 24+ is required. Restore an approved Node runtime before continuing.')
    version = subprocess.check_output([node, '--version'], text=True).strip()
    if int(version.lstrip('v').split('.')[0]) < 24:
        raise RuntimeError('This pinned GSD version requires Node.js 24+.')
    CACHE.mkdir(parents=True, exist_ok=True)
    marker = CACHE / 'work-install.json'
    if marker.exists():
        data = json.loads(marker.read_text(encoding='utf-8'))
        if data.get('sha256') == LOCK['sha256'] and (PACKAGE / 'gsd-core/bin/gsd-tools.cjs').is_file() and list(HOST.rglob('gsd-quick/SKILL.md')):
            return node
    if not PACKAGE.exists():
        with tempfile.TemporaryDirectory(prefix='extract-', dir=CACHE) as td:
            with tarfile.open(archive) as tar:
                for member in tar.getmembers():
                    path = Path(member.name)
                    if path.is_absolute() or '..' in path.parts or not path.parts or path.parts[0] != 'package' or member.issym() or member.islnk():
                        raise RuntimeError('Unexpected archive member: ' + member.name)
                tar.extractall(td, filter='data')
            shutil.move(str(Path(td, 'package')), str(PACKAGE))
    HOST.mkdir(exist_ok=True)
    command = [node, str(PACKAGE / 'bin/install.js'), '--codex', '--local', '--no-legacy-cleanup']
    result = subprocess.run(command, cwd=HOST, text=True, capture_output=True)
    (CACHE / 'installer.log').write_text(result.stdout + result.stderr, encoding='utf-8')
    if result.returncode:
        raise RuntimeError('Official installer failed. See ' + str(CACHE / 'installer.log'))
    if not list(HOST.rglob('gsd-quick/SKILL.md')):
        raise RuntimeError('Official installer did not create the expected quick workflow.')
    marker.write_text(json.dumps({'version': VERSION, 'sha256': LOCK['sha256'], 'node': version, 'runtime': 'codex', 'scope': 'isolated local host'}, indent=2))
    return node

def inventory():
    return {p.parent.name: str(p) for p in HOST.rglob('SKILL.md') if p.parent.name.startswith('gsd-')}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('prepare')
    sub.add_parser('doctor')
    flow = sub.add_parser('workflow'); flow.add_argument('name')
    agent = sub.add_parser('agent'); agent.add_argument('name')
    tools = sub.add_parser('tools'); tools.add_argument('--cwd', type=Path, required=True); tools.add_argument('args', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    node = prepare()
    if args.command == 'prepare':
        print(json.dumps({'version': VERSION, 'package': str(PACKAGE), 'host': str(HOST)}))
    elif args.command == 'doctor':
        workflows = inventory()
        missing = [n for n in ['gsd-new-project','gsd-plan-phase','gsd-execute-phase','gsd-verify-work','gsd-quick','gsd-resume-work'] if n not in workflows]
        roles = sorted(str(p) for p in HOST.rglob('gsd-*.toml'))
        print(json.dumps({'ok': not missing, 'version': VERSION, 'node': subprocess.check_output([node,'--version'],text=True).strip(), 'package': str(PACKAGE), 'host': str(HOST), 'workflow_count':len(workflows), 'agent_count':len(roles), 'missing':missing, 'workflows': workflows, 'limitations':['Native session hooks and role dispatch are not automatically registered in ChatGPT Work.', 'Standalone autonomous and MCP entrypoints require separate dependencies and host setup.']}, indent=2))
        return bool(missing)
    elif args.command == 'workflow':
        name = args.name if args.name.startswith('gsd-') else 'gsd-' + args.name
        path = inventory().get(name)
        if not path: raise RuntimeError('Unknown workflow; run doctor for the installed list.')
        print('Source file: '+path+'\n\n'+Path(path).read_text(encoding='utf-8'))
    elif args.command == 'agent':
        name = args.name if args.name.startswith('gsd-') else 'gsd-' + args.name
        paths = list(HOST.rglob(name+'.toml'))
        if len(paths)!=1: raise RuntimeError('Unknown or ambiguous role: '+name)
        print('Source file: '+str(paths[0])+'\n\n'+paths[0].read_text(encoding='utf-8'))
    else:
        cwd = args.cwd.expanduser().resolve()
        if not cwd.is_dir(): raise RuntimeError('Project directory does not exist.')
        command_args = args.args[1:] if args.args[:1] == ['--'] else args.args
        if not command_args: raise RuntimeError('Supply a GSD tools command after --.')
        return subprocess.run([node, str(PACKAGE / 'gsd-core/bin/gsd-tools.cjs'), *command_args], cwd=cwd).returncode
    return 0

if __name__ == '__main__':
    try: sys.exit(main())
    except (RuntimeError, OSError, ValueError) as exc:
        print('GSD error: '+str(exc), file=sys.stderr);sys.exit(1)
