# Live checks for ats-147-lab-020-02-02. Runs inside testing/check.py.
# Each outcome starts with the .kube file, so an untouched lab fails every
# check at once. A reboot is never done: the boot check reads the generated
# unit and the link that the Quadlet generator made from WantedBy=default.target.

UNIT_FILE = '.config/containers/systemd/beacon-147.kube'
YAML_PATHS = ('Yaml=beacon-147.yaml', 'Yaml=/home/student/.config/containers/systemd/beacon-147.yaml')

def unit_lines():
    text = user_file(UNIT_FILE)
    return [line.strip().replace(' = ', '=') for line in text.splitlines()]

def systemctl(*args):
    return as_user(['systemctl', '--user', *args], success=False)

if wants('kube-unit'):
    lines = unit_lines()
    assert '[Kube]' in lines, 'beacon-147.kube has no [Kube] section'
    assert any(path in lines for path in YAML_PATHS), 'beacon-147.kube must set Yaml=beacon-147.yaml'
    assert 'PublishPort=8147:80' in lines, 'beacon-147.kube must set PublishPort=8147:80'
    assert 'AutoUpdate=registry' in lines, 'beacon-147.kube must set AutoUpdate=registry'

if wants('starts-at-boot'):
    lines = unit_lines()
    assert '[Install]' in lines and 'WantedBy=default.target' in lines, 'beacon-147.kube needs [Install] with WantedBy=default.target'
    enabled = systemctl('is-enabled', 'beacon-147.service')
    assert enabled.stdout.strip() == 'generated', 'systemd has no generated unit beacon-147.service; run systemctl --user daemon-reload'
    uid = pwd.getpwnam(USER).pw_uid
    link = f'/run/user/{uid}/systemd/generator/default.target.wants/beacon-147.service'
    assert command(['sudo', '-n', 'test', '-e', link], success=False).returncode == 0, 'default.target does not want beacon-147.service'

if wants('service-running'):
    unit_lines()
    active = systemctl('is-active', 'beacon-147.service')
    assert active.stdout.strip() == 'active', 'beacon-147.service is not active'
    pod = inspect('pod', 'beacon-147')
    assert pod.get('State') == 'Running', 'The pod beacon-147 must be running'
    container = inspect('container', 'beacon-147-web')
    assert container.get('State', {}).get('Running') is True, 'The container beacon-147-web must be running'
    labels = container.get('Config', {}).get('Labels') or {}
    assert labels.get('PODMAN_SYSTEMD_UNIT') == 'beacon-147.service', 'beacon-147 must be started by beacon-147.service, not by podman kube play'
    annotations = container.get('Config', {}).get('Annotations') or {}
    assert annotations.get('io.containers.autoupdate') == 'registry', 'beacon-147-web has no auto-update policy registry'
    page = as_user(['curl', '-fsS', 'http://localhost:8147/'], success=False)
    assert 'Welcome to nginx!' in page.stdout, 'Port 8147 does not serve the nginx page'
