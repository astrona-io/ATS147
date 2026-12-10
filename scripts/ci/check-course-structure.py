#!/usr/bin/env python3
"""Check registration, module order and the lab and playground layout.

Every lab and playground of a Podman course runs in a Fedora VM (runtime
qemu). Its scripts run there through the vm/ wrappers that
scripts/ci/vm-lab.py generates, and every script refuses to run unless
/etc/astrona-lab names its own lab.
"""
from pathlib import Path
import importlib.util
import json
import re
import sys
import yaml

ROOT = Path(__file__).resolve().parents[2]
SHARED = Path(__file__).resolve().parent / 'lab-files'
# Files every lab carries unchanged; the key is the path inside the lab.
SHARED_FILES = {
    'testing/check.py': 'check.py',
    'testing/verify-start.sh': 'verify-start.sh',
    'testing/wait-solved.sh': 'wait-solved.sh',
}
# The lab runs testing/verify-start.sh, solution/apply.sh and
# testing/wait-solved.sh inside its VM through the generated vm/ wrappers
# (scripts/ci/vm-lab.py), so config.yaml names those.
VM_LIFECYCLE = ['vm/verify-start.sh', 'vm/apply-solution.sh', 'vm/wait-solved.sh']
# The Podman install labs and playgrounds of ATS142 start without Podman, so
# they run on a plain base image: the Fedora ones on Fedora Cloud 45, the
# Ubuntu ones on Ubuntu 24.04. Each path maps to its image group. Every other
# lab and playground of the course runs on the course image, with Podman
# already installed.
INSTALL_ENVIRONMENTS = {
    '142': {
        'sections/section-020/module-10/labs/lab-01': 'install-fedora',
        'sections/section-020/module-10/playground': 'install-fedora',
        'sections/section-020/module-20/labs/lab-01': 'install-ubuntu',
        'sections/section-020/module-20/playground': 'install-ubuntu',
    },
}
spec = importlib.util.spec_from_file_location('vm_lab', Path(__file__).with_name('vm-lab.py'))
vm_lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vm_lab)
MAX_MINUTES = 20
DESTROY = '<!-- astrona:playground:destroy -->'
PLAYGROUND = '<!-- astrona:playground -->'
GUARD = '/etc/astrona-lab'
# Every lab keeps these solution pages next to solution.md.
SOLUTION_PAGES = ['solution.md', 'solution.explained.md', 'solution.common-mistakes.md']


def course_number(root):
    """The three digits of the training id, for example 142 for ATS142."""
    course = yaml.safe_load((root / 'astrona.yaml').read_text())
    return re.fullmatch(r'ATS(\d{3})', course['training']['id']).group(1)


def check_name(name, kind, number):
    pattern = rf'ats-{number}-lab-\d{{3}}-\d{{2}}-\d{{2}}' if kind == 'lab' else rf'ats-{number}-playground-\d{{3}}-\d{{2}}'
    if not re.fullmatch(pattern, name):
        raise ValueError(f'{name}: {kind} name must match {pattern}')


def check_vm(directory, cfg, label):
    """Shared rules for a lab or playground VM."""
    if cfg['runtime']['type'] != 'qemu':
        raise ValueError(f'{label}: runtime must be qemu')
    if [item.get('source') for item in cfg.get('bootstrap', {}).get('init', [])] != ['vm/install.sh']:
        raise ValueError(f'{label}: bootstrap.init must be vm/install.sh')
    if (directory / 'bootstrap/helpers.sh').read_bytes() != (SHARED / 'vm-helpers.sh').read_bytes():
        raise ValueError(f'{label}: bootstrap/helpers.sh differs from scripts/ci/lab-files/vm-helpers.sh')
    if GUARD not in (directory / 'bootstrap/setup.sh').read_text():
        raise ValueError(f'{label}: bootstrap/setup.sh needs the {GUARD} guard')


def check_sources(config, cfg):
    for stage in ('bootstrap', 'testing', 'teardown', 'validation'):
        block = cfg.get(stage) or {}
        items = block.get('init', []) + block.get('scripts', [])
        if block.get('script'):
            items.append(block['script'])
        for item in items:
            if item.get('type') in ('file', 'folder') and not (config.parent / item['source']).exists():
                raise ValueError(f'{config}: missing {stage} source {item["source"]}')


def check_lab(root, lab, entry, number):
    directory = root / lab
    cfg = yaml.safe_load((directory / 'config.yaml').read_text())
    name = cfg['metadata']['name']
    check_name(name, 'lab', number)
    check_vm(directory, cfg, lab)
    init = [item.get('source') for item in cfg.get('testing', {}).get('init', [])]
    if init != VM_LIFECYCLE:
        raise ValueError(f'{lab}: testing.init must be {VM_LIFECYCLE}')
    scripts = cfg.get('validation', {}).get('scripts', [])
    if not scripts or cfg['validation'].get('script'):
        raise ValueError(f'{lab}: validation needs one scripts entry per outcome')
    wrapper = (SHARED / 'validate-outcome.sh').read_bytes()
    for grader in scripts:
        if not grader.get('description') or not isinstance(grader.get('points'), int):
            raise ValueError(f'{lab}: grader {grader.get("name")} needs a description and points')
        source = f'vm/validate-{grader["name"]}.sh'
        if grader['source'] != source:
            raise ValueError(f'{lab}: grader {grader["name"]} must use {source}')
        if (directory / f'validation/validate-{grader["name"]}.sh').read_bytes() != wrapper:
            raise ValueError(f'{lab}: validation/validate-{grader["name"]}.sh differs from scripts/ci/lab-files/validate-outcome.sh')
    listed = {f'validation/validate-{grader["name"]}.sh' for grader in scripts}
    present = {str(path.relative_to(directory)) for path in directory.glob('validation/*')}
    if listed != present:
        raise ValueError(f'{lab}: validation/ files and config.yaml differ: {sorted(listed ^ present)}')
    for path, shared in SHARED_FILES.items():
        if (directory / path).read_bytes() != (SHARED / shared).read_bytes():
            raise ValueError(f'{lab}: {path} differs from scripts/ci/lab-files/{shared}')
    requirements = json.loads((directory / 'testing/requirements.json').read_text())
    if requirements.get('lab') != name or not requirements.get('user'):
        raise ValueError(f'{lab}: requirements.json needs "lab": "{name}" and the lab "user"')
    outcomes = {grader['name'] for grader in scripts}
    tagged = {item['outcome'] for key in ('objects', 'behavior') for item in requirements.get(key, []) if 'outcome' in item}
    live = directory / 'testing/live.py'
    if live.exists():
        tagged |= set(re.findall(r"wants\('([\w-]+)'\)", live.read_text()))
    if tagged != outcomes:
        raise ValueError(f'{lab}: graded outcomes and config.yaml differ: {sorted(tagged ^ outcomes)}')
    for script in ['validate.sh', 'solution/apply.sh']:
        if GUARD not in (directory / script).read_text():
            raise ValueError(f'{lab}: {script} needs the {GUARD} guard')
    for page in SOLUTION_PAGES:
        text = (directory / page).read_text() if (directory / page).exists() else ''
        if not text.startswith('---\n') or not re.search(r'^order: \d+$', text, re.M):
            raise ValueError(f'{lab}: {page} must exist with front matter (title, order, summary)')
    minutes = re.fullmatch(r'(\d+)m', str(entry.get('estimated_duration', '')))
    if not minutes or int(minutes.group(1)) > MAX_MINUTES:
        raise ValueError(f'{lab}: astrona.yaml needs estimated_duration Nm with N <= {MAX_MINUTES}')
    # Last, so a broken source file reports its own rule first.
    if vm_lab.stale(directory):
        raise ValueError(f'{lab}: stale {vm_lab.stale(directory)}; run python3 scripts/ci/vm-lab.py {lab}')
    return name


def check_playground(root, directory, number):
    label = str(directory.relative_to(root))
    cfg = yaml.safe_load((directory / 'config.yaml').read_text())
    check_name(cfg['metadata']['name'], 'playground', number)
    check_vm(directory, cfg, label)
    if vm_lab.stale(directory):
        raise ValueError(f'{label}: stale {vm_lab.stale(directory)}; run python3 scripts/ci/vm-lab.py {label}')


def module_of(path):
    match = re.match(r'sections/section-\d+/module-\d+/', path)
    return match.group(0) if match else None


def validate(root):
    course = yaml.safe_load((root / 'astrona.yaml').read_text())
    entries = [entry for module in course['modules'] for entry in module.get('content', [])]
    paths = [entry['path'] for entry in entries]
    if len(paths) != len(set(paths)):
        raise ValueError('course content paths must be unique')
    for path in paths:
        if not (root / path).exists():
            raise ValueError(f'missing registered content: {path}')
    labs = {entry['path']: entry for entry in entries if entry['type'] == 'lab'}
    actual = {str(path.parent.relative_to(root)) for path in root.glob('sections/**/labs/lab-*/config.yaml')}
    if set(labs) != actual:
        raise ValueError(f'lab registration mismatch: {sorted(set(labs) ^ actual)}')
    number = course_number(root)
    names, images = set(), {}
    install = INSTALL_ENVIRONMENTS.get(number, {})
    for config in sorted(root.glob('sections/**/config.yaml')):
        cfg = yaml.safe_load(config.read_text())
        name = cfg['metadata']['name']
        if name in names:
            raise ValueError(f'duplicate environment name: {name}')
        names.add(name)
        if cfg['runtime']['type'] != 'qemu':
            raise ValueError(f'{config}: unsupported runtime')
        check_sources(config, cfg)
        group = install.get(config.parent.relative_to(root).as_posix(), 'course')
        images.setdefault(group, set()).add(json.dumps([vm['image'] for vm in cfg['runtime']['qemu']], sort_keys=True))
    # One base image for the whole course (and one per group of Podman install
    # environments), so a switch changes every config.yaml.
    for group, found in images.items():
        if len(found) > 1:
            raise ValueError(f'every {group} lab and playground must use the same qemu image, found {len(found)}')
    for group, found in images.items():
        if group != 'course' and found == images.get('course'):
            raise ValueError(f'the {group} lab and playground must not use the course image, which has Podman installed')
    # Report every broken lab at once, not only the first.
    errors = []
    for lab, entry in labs.items():
        position = paths.index(lab)
        try:
            if paths[position - 1] != lab + '/question.md':
                raise ValueError(f'{lab}: question.md must immediately precede its lab')
            if position + 1 >= len(paths) or paths[position + 1] != lab + '/solution.md':
                raise ValueError(f'{lab}: solution.md must immediately follow its lab')
            check_lab(root, lab, entry, number)
        except (ValueError, KeyError, OSError) as error:
            errors.append(str(error))
    for playground in sorted(root.glob('sections/**/playground/config.yaml')):
        try:
            check_playground(root, playground.parent, number)
        except (ValueError, KeyError, OSError) as error:
            errors.append(str(error))
    if errors:
        raise ValueError('\n  '.join([f'{len(errors)} environments fail:'] + errors))
    # A module's entries are contiguous and its summary is its last reading.
    seen, previous = set(), None
    for entry in entries:
        module = module_of(entry['path'])
        if module and module != previous:
            if module in seen:
                raise ValueError(f'{module}: entries must be contiguous')
            seen.add(module)
        previous = module or previous
    for module in seen:
        own = [entry for entry in entries if module_of(entry['path']) == module and entry['type'] != 'quiz']
        last = own[-1]['path']
        if not re.fullmatch(re.escape(module) + r'course-\d+-summary\.md', last):
            raise ValueError(f'{module}: the summary must be the last entry, found {last}')
        # Only a module with a playground starts and removes one.
        has_playground = (root / module / 'playground').is_dir()
        ends = (root / last).read_text().rstrip().splitlines()[-1] == DESTROY
        if has_playground != ends:
            raise ValueError(f'{last}: must end with {DESTROY} exactly when the module has a playground')
        landing = (root / module / 'course-000.md').read_text()
        if has_playground != (PLAYGROUND in landing):
            raise ValueError(f'{module}course-000.md: needs {PLAYGROUND} exactly when the module has a playground')
    return len(labs), len(names) - len(labs)


if __name__ == '__main__':
    try:
        labs, playgrounds = validate(ROOT)
        print(f'PASS: {labs} labs and {playgrounds} playgrounds have valid registration and lifecycle files')
    except (ValueError, KeyError, OSError) as error:
        sys.exit(f'FAIL: {error}')
