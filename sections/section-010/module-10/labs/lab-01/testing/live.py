# Live checks for ats-147-lab-010-01-01. Runs inside testing/check.py.
# The pod bridge-147 must come from the YAML file: a new pod ID, and the
# container named bridge-147-web, as podman kube play names it.

def original_pod_id():
    result = command(['sudo', '-n', 'cat', '/var/lib/astrona-147/bridge-147.id'], success=False)
    assert result.returncode == 0, 'The lab start state is missing; restart the lab'
    return result.stdout.strip()

def require_replayed_pod():
    assert exists('pod', 'bridge-147'), 'The pod bridge-147 does not exist'
    pod = inspect('pod', 'bridge-147')
    assert pod.get('Id') != original_pod_id(), 'bridge-147 is still the original pod; remove it and play the YAML file'
    assert pod.get('State') == 'Running', 'The pod bridge-147 must be running'
    assert exists('container', 'bridge-147-web'), 'The container bridge-147-web does not exist; create the pod with podman kube play'
    container = inspect('container', 'bridge-147-web')
    assert container.get('State', {}).get('Running') is True, 'The container bridge-147-web must be running'
    assert container.get('Pod') == pod.get('Id'), 'bridge-147-web must belong to the pod bridge-147'

if wants('yaml-saved'):
    text = user_file('kube-147/bridge-147.yaml')
    assert 'kind: Pod' in text, 'bridge-147.yaml does not describe a Pod'
    assert 'name: bridge-147' in text, 'bridge-147.yaml does not name the pod bridge-147'
    assert 'name: web' in text, 'bridge-147.yaml does not hold the container web'
    assert 'image: docker.io/library/nginx:1.30.8-alpine' in text, 'bridge-147.yaml does not use the nginx image of web'
    assert 'hostPort: 8147' in text, 'bridge-147.yaml does not publish host port 8147'

if wants('pod-replayed'):
    require_replayed_pod()
    assert not exists('container', 'web'), 'The original container web still exists'

if wants('serves'):
    require_replayed_pod()
    page = as_user(['curl', '-fsS', 'http://localhost:8147/'], success=False)
    assert page.returncode == 0, 'Nothing answers on http://localhost:8147/'
    assert 'Welcome to nginx!' in page.stdout, 'Port 8147 does not serve the nginx page'
