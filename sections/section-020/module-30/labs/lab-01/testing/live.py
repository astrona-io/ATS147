# Live checks for ats-147-lab-020-03-01. Runs inside testing/check.py.
# The setup writes a broken beacon-147.container and starts probe-147 by
# hand on port 8147; each block below fails at once on that starting state.

CONTAINER_FILE = '.config/containers/systemd/beacon-147.container'
POD_FILE = '.config/containers/systemd/starfleet-147.pod'

def unit_lines(relative):
    text = user_file(relative)
    return [line.strip().replace(' = ', '=') for line in text.splitlines()]

def systemctl(*args):
    return as_user(['systemctl', '--user', *args], success=False)

if wants('units-generated'):
    lines = unit_lines(CONTAINER_FILE)
    assert 'ContainerName=beacon-147' in lines, 'beacon-147.container must set ContainerName=beacon-147'
    assert 'Pod=starfleet-147.pod' in lines, 'beacon-147.container must join the pod with Pod=starfleet-147.pod'
    assert 'Image=docker.io/library/nginx:1.30.8-alpine' in lines, 'beacon-147.container must use docker.io/library/nginx:1.30.8-alpine'
    pod_lines = unit_lines(POD_FILE)
    assert 'PodName=starfleet-147' in pod_lines and 'PublishPort=8147:80' in pod_lines, 'starfleet-147.pod must keep PodName=starfleet-147 and PublishPort=8147:80'
    for unit in ('beacon-147.service', 'starfleet-147-pod.service'):
        state = systemctl('show', '-p', 'LoadState', '--value', unit)
        assert state.stdout.strip() == 'loaded', f'systemd has no unit {unit}; fix the file and run systemctl --user daemon-reload'

if wants('pod-member'):
    assert exists('container', 'beacon-147'), 'The container beacon-147 does not exist'
    container = inspect('container', 'beacon-147')
    assert container.get('State', {}).get('Running') is True, 'The container beacon-147 must be running'
    assert exists('pod', 'starfleet-147'), 'The pod starfleet-147 does not exist'
    pod = inspect('pod', 'starfleet-147')
    assert container.get('Pod') == pod.get('Id'), 'beacon-147 must run in the pod starfleet-147'
    labels = container.get('Config', {}).get('Labels') or {}
    assert labels.get('PODMAN_SYSTEMD_UNIT') == 'beacon-147.service', 'beacon-147 must be started by beacon-147.service, not by podman run'

if wants('service-serving'):
    for unit in ('beacon-147.service', 'starfleet-147-pod.service'):
        active = systemctl('is-active', unit)
        assert active.stdout.strip() == 'active', f'{unit} is not active'
    page = as_user(['curl', '-fsS', 'http://localhost:8147/'], success=False)
    assert 'Welcome to nginx!' in page.stdout, 'Port 8147 does not serve the nginx page'
