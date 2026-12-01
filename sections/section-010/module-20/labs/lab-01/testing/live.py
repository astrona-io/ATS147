# Live checks for ats-147-lab-010-02-01. Runs inside testing/check.py.
# A reboot is never done: the boot check reads linger, the generated unit
# and the link that the Quadlet generator made from WantedBy=default.target.

UNIT_FILE = '.config/containers/systemd/beacon-147.container'

def unit_lines():
    text = user_file(UNIT_FILE)
    return [line.strip().replace(' = ', '=') for line in text.splitlines()]

def systemctl(*args):
    return as_user(['systemctl', '--user', *args], success=False)

if wants('unit-file'):
    lines = unit_lines()
    assert '[Container]' in lines, 'beacon-147.container has no [Container] section'
    assert 'ContainerName=beacon-147' in lines, 'beacon-147.container must set ContainerName=beacon-147'
    assert 'Image=docker.io/library/nginx:1.30.8-alpine' in lines, 'beacon-147.container must use docker.io/library/nginx:1.30.8-alpine'
    assert 'PublishPort=8147:80' in lines, 'beacon-147.container must publish 8147:80'

if wants('starts-at-boot'):
    lines = unit_lines()
    assert '[Install]' in lines and 'WantedBy=default.target' in lines, 'beacon-147.container needs [Install] with WantedBy=default.target'
    linger = command(['loginctl', 'show-user', USER, '-p', 'Linger'], success=False)
    assert linger.stdout.strip() == 'Linger=yes', 'Linger is not on for student'
    enabled = systemctl('is-enabled', 'beacon-147.service')
    assert enabled.stdout.strip() == 'generated', 'systemd has no generated unit beacon-147.service; run systemctl --user daemon-reload'
    uid = pwd.getpwnam(USER).pw_uid
    link = f'/run/user/{uid}/systemd/generator/default.target.wants/beacon-147.service'
    assert command(['sudo', '-n', 'test', '-e', link], success=False).returncode == 0, 'default.target does not want beacon-147.service'

if wants('service-running'):
    unit_lines()
    active = systemctl('is-active', 'beacon-147.service')
    assert active.stdout.strip() == 'active', 'beacon-147.service is not active'
    assert exists('container', 'beacon-147'), 'The container beacon-147 does not exist'
    container = inspect('container', 'beacon-147')
    assert container.get('State', {}).get('Running') is True, 'The container beacon-147 must be running'
    labels = container.get('Config', {}).get('Labels') or {}
    assert labels.get('PODMAN_SYSTEMD_UNIT') == 'beacon-147.service', 'beacon-147 must be started by beacon-147.service, not by podman run'
    page = as_user(['curl', '-fsS', 'http://localhost:8147/'], success=False)
    assert 'Welcome to nginx!' in page.stdout, 'Port 8147 does not serve the nginx page'
