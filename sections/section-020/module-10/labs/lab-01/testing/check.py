#!/usr/bin/env python3
"""Grade a Podman lab: object contracts, bounded behavior checks and live.py.

Run with no argument to grade the whole lab, or with an outcome id to grade
one outcome. Each entry in requirements.json and each `if wants(...)` block
in live.py belongs to one outcome; an entry without an outcome is a guard
and runs for every outcome. config.yaml lists one validation script per
outcome (validation/validate-<id>.sh), each with its points. Like the ATS031
graders it prints one `PASS:` or `FAIL:` line.

The file runs inside the lab VM as the VM administrator user. Every run first
checks that /etc/astrona-lab names this lab ("lab" in requirements.json), so
it never grades another machine. The learner works as the lab user ("user" in
requirements.json, default student) with rootless Podman, so podman() and
as_user() run commands as that user, inside that user's systemd session.
"""
import json
from pathlib import Path
import pwd
import subprocess
import sys

DIRECTORY = Path(__file__).resolve().parent
REQUIREMENTS = json.loads((DIRECTORY / 'requirements.json').read_text())
LAB = REQUIREMENTS['lab']
USER = REQUIREMENTS.get('user', 'student')
GUARD = Path('/etc/astrona-lab')
SELECTED = sys.argv[1] if len(sys.argv) > 1 else None
MATCHED = set()


def wants(outcome):
    """True when this outcome is being graded (or the whole lab is)."""
    if SELECTED is None or SELECTED == outcome:
        MATCHED.add(outcome)
        return True
    return False


def selected(check):
    outcome = check.get('outcome')
    return outcome is None or wants(outcome)


def command(args, *, success=True, timeout=30):
    result = subprocess.run(args, capture_output=True, text=True, timeout=timeout, cwd='/')
    if success:
        assert result.returncode == 0, 'Required command failed: ' + ' '.join(args[:3])
    return result


def user_home():
    return Path(pwd.getpwnam(USER).pw_dir)


def as_user(args, *, success=True, timeout=30):
    """Run a command as the lab user, inside that user's systemd session."""
    uid = pwd.getpwnam(USER).pw_uid
    environment = [
        f'HOME={user_home()}',
        f'XDG_RUNTIME_DIR=/run/user/{uid}',
        f'DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/{uid}/bus',
    ]
    return command(['sudo', '-n', '-u', USER, 'env', *environment, *args], success=success, timeout=timeout)


def podman(*args, success=True, timeout=30):
    """Run rootless podman as the lab user."""
    return as_user(['podman', *args], success=success, timeout=timeout)


def root_podman(*args, success=True, timeout=30):
    """Run rootful podman (the system store), for checks that the learner did not use sudo."""
    return command(['sudo', '-n', 'podman', *args], success=success, timeout=timeout)


def inspect(kind, name):
    """Inspect one object of the lab user's store: container, image, volume, network, pod or secret."""
    result = podman(kind, 'inspect', name, success=False)
    assert result.returncode == 0, f'Missing {kind} {name}'
    data = json.loads(result.stdout)
    return data[0] if isinstance(data, list) else data


def exists(kind, name):
    return podman(kind, 'exists', name, success=False).returncode == 0


def user_file(relative):
    """Text of a file in the lab user's home directory."""
    path = user_home() / relative
    result = command(['sudo', '-n', 'cat', str(path)], success=False)
    assert result.returncode == 0, f'Missing file ~/{relative}'
    return result.stdout


def contains(actual, expected):
    """Allow extra fields while preserving declared fields and lists."""
    if isinstance(expected, dict):
        return isinstance(actual, dict) and all(key in actual and contains(actual[key], value) for key, value in expected.items())
    if isinstance(expected, list):
        return isinstance(actual, list) and len(actual) == len(expected) and all(contains(left, right) for left, right in zip(actual, expected))
    return actual == expected


def object_check(check):
    data = inspect(check['kind'], check['name'])
    assert contains(data, check.get('expected', {})), f'{check["kind"]} {check["name"]} has the wrong settings'
    state = check.get('state')
    if state == 'running':
        assert data.get('State', {}).get('Running') is True, f'Container {check["name"]} must be running'
    elif state == 'exited-ok':
        status = data.get('State', {})
        assert status.get('Status') == 'exited' and status.get('ExitCode') == 0, f'Container {check["name"]} must have exited with code 0'
    elif state == 'pod-running':
        assert data.get('State') == 'Running', f'Pod {check["name"]} must be running'
    return data


def behavior_check(check):
    result = as_user(check['args'], success=not check.get('denied', False))
    if check.get('denied'):
        assert result.returncode != 0, 'Expected the request to fail'
    output = result.stdout.strip()
    if 'equals' in check:
        assert output == check['equals'], 'Command returned an unexpected value'
    for marker in check.get('contains', []):
        assert marker in output, 'Command did not return the expected result'
    return result


def main():
    try:
        name = GUARD.read_text().strip()
    except OSError:
        name = ''
    if name != LAB:
        sys.exit('Refusing to grade outside the lab VM of ' + LAB)
    for check in REQUIREMENTS.get('objects', []):
        if selected(check):
            object_check(check)
    for check in REQUIREMENTS.get('behavior', []):
        if selected(check):
            behavior_check(check)
    extra = DIRECTORY / 'live.py'
    if extra.exists():
        exec(compile(extra.read_text(), str(extra), 'exec'), globals())
    assert SELECTED is None or SELECTED in MATCHED, 'Unknown outcome: ' + SELECTED
    print('PASS: ' + (SELECTED or 'every outcome'))


if __name__ == '__main__':
    try:
        main()
    except (AssertionError, KeyError, ValueError, IndexError, OSError, subprocess.SubprocessError) as error:
        print('FAIL: ' + str(error))
        sys.exit(1)
