# Live checks for ats-147-lab-010-02-01. Runs inside testing/check.py.
# The pod bridge-147 must be a new pod from ~/kube-147/bridge-147.yaml, with
# the container bridge-147-web as podman kube play names it, and the volume
# bridge-147-data must still hold the token that the lab start wrote.

def saved_value(name):
    result = command(['sudo', '-n', 'cat', '/var/lib/astrona-147/' + name], success=False)
    assert result.returncode == 0, 'The lab start state is missing; restart the lab'
    return result.stdout.strip()

def require_web():
    assert exists('pod', 'bridge-147'), 'The pod bridge-147 does not exist'
    assert exists('container', 'bridge-147-web'), 'The container bridge-147-web does not exist; create the pod with podman kube play'
    container = inspect('container', 'bridge-147-web')
    assert container.get('State', {}).get('Running') is True, 'The container bridge-147-web must be running'
    return container

if wants('secret-env'):
    assert exists('secret', 'bridge-147-secret'), 'The Podman secret bridge-147-secret does not exist; add the Secret to the file and play it'
    text = user_file('kube-147/bridge-147.yaml')
    assert 'kind: Secret' in text, 'bridge-147.yaml does not define a Secret'
    assert 'name: bridge-147-secret' in text, 'bridge-147.yaml does not name the Secret bridge-147-secret'
    assert 'secretKeyRef' in text, 'bridge-147.yaml does not read DB_PASSWORD from the Secret with secretKeyRef'
    container = require_web()
    environment = container.get('Config', {}).get('Env') or []
    assert 'DB_PASSWORD=cargo-147-pass' in environment, 'bridge-147-web has no DB_PASSWORD=cargo-147-pass; check the base64 value and replace the pod'

if wants('page-v2'):
    text = user_file('kube-147/bridge-147.yaml')
    assert '<h1>bridge-147 v2</h1>' in text, 'The ConfigMap in bridge-147.yaml does not hold the v2 page'
    require_web()
    page = as_user(['curl', '-fsS', 'http://localhost:8147/'], success=False)
    assert page.returncode == 0, 'Nothing answers on http://localhost:8147/'
    assert '<h1>bridge-147 v2</h1>' in page.stdout, 'Port 8147 still serves the old page; replace the pod'

if wants('data-kept'):
    assert exists('pod', 'bridge-147'), 'The pod bridge-147 does not exist'
    pod = inspect('pod', 'bridge-147')
    assert pod.get('Id') != saved_value('bridge-147.id'), 'bridge-147 is still the original pod; play the changed file with --replace'
    assert pod.get('State') == 'Running', 'The pod bridge-147 must be running'
    container = require_web()
    assert container.get('Pod') == pod.get('Id'), 'bridge-147-web must belong to the pod bridge-147'
    mounts = [mount for mount in container.get('Mounts') or [] if mount.get('Destination') == '/data']
    assert mounts and mounts[0].get('Name') == 'bridge-147-data', 'bridge-147-web must mount the volume bridge-147-data at /data'
    token = podman('exec', 'bridge-147-web', 'cat', '/data/token.txt', success=False)
    assert token.returncode == 0, 'The volume bridge-147-data no longer holds token.txt'
    assert token.stdout.strip() == saved_value('bridge-147-data.token'), 'token.txt in bridge-147-data changed; keep the volume'
