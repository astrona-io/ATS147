# Live checks for ats-147-lab-030-02-01. Runs inside testing/check.py.
# Every outcome needs its learner object first: the container beacon-147, or
# the release in the registry.

FIVE_SECONDS = 5 * 1000 * 1000 * 1000
IMAGE = 'localhost:5000/beacon-147:stable'
VERSION_LABEL = 'org.opencontainers.image.version'

def beacon():
    assert exists('container', 'beacon-147'), 'The container beacon-147 does not exist'
    return inspect('container', 'beacon-147')

def unit_property(name):
    result = as_user(['systemctl', '--user', 'show', 'beacon-147.service', '-p', name, '--value'], success=False)
    return result.stdout.strip()

def registry_version():
    result = as_user(['skopeo', 'inspect', 'docker://' + IMAGE], success=False)
    assert result.returncode == 0, 'skopeo inspect cannot read ' + IMAGE + ' from the registry'
    return (json.loads(result.stdout).get('Labels') or {}).get(VERSION_LABEL)

if wants('unit-settings'):
    container = beacon()
    config = container.get('Config', {})
    labels = config.get('Labels') or {}
    assert labels.get('PODMAN_SYSTEMD_UNIT') == 'beacon-147.service', 'beacon-147 must run in beacon-147.service'
    user_file('.config/containers/systemd/beacon-147.container')
    assert unit_property('ActiveState') == 'active', 'beacon-147.service is not active'
    assert container.get('ImageName') == IMAGE, 'beacon-147 must run ' + IMAGE
    bindings = (container.get('HostConfig') or {}).get('PortBindings') or {}
    ports = [binding.get('HostPort') for binding in bindings.get('80/tcp') or []]
    assert '8147' in ports, 'beacon-147 must publish port 8147 to port 80'
    assert labels.get('io.containers.autoupdate') == 'registry', 'beacon-147 must use the auto-update policy registry'
    assert (config.get('sdNotifyMode') or config.get('SdNotifyMode')) == 'healthy', 'systemd must wait until beacon-147 is healthy (Notify=healthy)'

if wants('health-action'):
    config = beacon().get('Config', {})
    health = config.get('Healthcheck') or {}
    test = ' '.join(health.get('Test') or [])
    assert 'http://127.0.0.1' in test, 'The health check of beacon-147 must request http://127.0.0.1/'
    assert health.get('Interval') == FIVE_SECONDS, 'The health check of beacon-147 must run every 5s'
    assert health.get('Retries') == 2, 'beacon-147 must turn unhealthy after 2 failures in a row'
    assert config.get('HealthcheckOnFailureAction') == 'kill', 'Podman must kill beacon-147 when it turns unhealthy'
    assert unit_property('Restart') == 'on-failure', 'systemd must restart beacon-147.service on failure'

if wants('new-release-pushed'):
    assert registry_version() == '2.0', 'The registry does not hold the release from ~/beacon-147/Containerfile as ' + IMAGE

if wants('rolled-back'):
    container = beacon()
    assert registry_version() == '2.0', 'The new release is not in the registry, so no update was tried'
    release = podman('images', '-q', '--filter', 'label=' + VERSION_LABEL + '=2.0', success=False).stdout.split()
    assert release, 'The new release is not in the local store; podman auto-update has not pulled it'
    running = inspect('image', container.get('Image', ''))
    assert (running.get('Labels') or {}).get(VERSION_LABEL) != '2.0', 'beacon-147 runs the new release, not the previous image'
    assert inspect('image', IMAGE).get('Id') == container.get('Image'), IMAGE + ' must point to the previous image again'
    assert unit_property('ActiveState') == 'active', 'beacon-147.service is not active'
    state = container.get('State', {})
    assert (state.get('Health') or {}).get('Status') == 'healthy', 'beacon-147 is not healthy'
    run = podman('healthcheck', 'run', 'beacon-147', success=False)
    assert run.returncode == 0, 'podman healthcheck run beacon-147 fails'
