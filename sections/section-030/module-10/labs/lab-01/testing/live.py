# Live checks for ats-147-lab-030-01-01. Runs inside testing/check.py.
# Every outcome needs the container pulse-147 first.

TEN_SECONDS = 10 * 1000 * 1000 * 1000

def pulse():
    assert exists('container', 'pulse-147'), 'The container pulse-147 does not exist'
    return inspect('container', 'pulse-147')

if wants('health-check'):
    config = pulse().get('Config', {})
    health = config.get('Healthcheck') or {}
    test = ' '.join(health.get('Test') or [])
    assert 'http://127.0.0.1' in test, 'The health check of pulse-147 must request http://127.0.0.1/'
    assert health.get('Interval') == TEN_SECONDS, 'The health check of pulse-147 must run every 10s'
    assert health.get('Retries') == 2, 'pulse-147 must turn unhealthy after 2 failures in a row'

if wants('restart-on-failure'):
    config = pulse().get('Config', {})
    assert config.get('HealthcheckOnFailureAction') == 'restart', 'Podman must restart pulse-147 when it turns unhealthy'

if wants('healthy-now'):
    state = pulse().get('State', {})
    assert state.get('Running') is True, 'The container pulse-147 must be running'
    assert (state.get('Health') or {}).get('Status') == 'healthy', 'pulse-147 is not healthy'
    run = as_user(['podman', 'healthcheck', 'run', 'pulse-147'], success=False)
    assert run.returncode == 0, 'podman healthcheck run pulse-147 fails'
