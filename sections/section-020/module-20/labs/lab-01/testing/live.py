# Live checks for ats-147-lab-020-02-01. Runs inside testing/check.py.
# Each outcome starts with the Quadlet file it needs, so an untouched lab
# fails every check at once.

QUADLET_FOLDER = '.config/containers/systemd/'

def unit_lines(name):
    text = user_file(QUADLET_FOLDER + name)
    return [line.strip().replace(' = ', '=') for line in text.splitlines()]

def systemctl(*args):
    return as_user(['systemctl', '--user', *args], success=False)

if wants('network-volume'):
    network_lines = unit_lines('starfleet-147.network')
    volume_lines = unit_lines('cargo-147.volume')
    assert '[Network]' in network_lines and 'NetworkName=starfleet-147' in network_lines, 'starfleet-147.network needs [Network] with NetworkName=starfleet-147'
    assert 'Subnet=10.147.0.0/24' in network_lines, 'starfleet-147.network must set Subnet=10.147.0.0/24'
    assert '[Volume]' in volume_lines and 'VolumeName=cargo-147' in volume_lines, 'cargo-147.volume needs [Volume] with VolumeName=cargo-147'
    network = inspect('network', 'starfleet-147')
    subnets = [entry.get('subnet') for entry in network.get('subnets') or []]
    assert '10.147.0.0/24' in subnets, 'The network starfleet-147 does not use the subnet 10.147.0.0/24'
    assert exists('volume', 'cargo-147'), 'The volume cargo-147 does not exist'

if wants('build-unit'):
    lines = unit_lines('bridge-147.build')
    assert '[Build]' in lines and 'ImageTag=localhost/bridge-147:1.0' in lines, 'bridge-147.build needs [Build] with ImageTag=localhost/bridge-147:1.0'
    assert 'File=/home/student/bridge-147-site/Containerfile' in lines, 'bridge-147.build must set File=/home/student/bridge-147-site/Containerfile'
    assert 'SetWorkingDirectory=file' in lines, 'bridge-147.build must set SetWorkingDirectory=file'
    loaded = systemctl('show', '-p', 'LoadState', '--value', 'bridge-147-build.service')
    assert loaded.stdout.strip() == 'loaded', 'systemd has no unit bridge-147-build.service; run systemctl --user daemon-reload'
    assert exists('image', 'localhost/bridge-147:1.0'), 'The image localhost/bridge-147:1.0 does not exist'

if wants('service-running'):
    lines = unit_lines('bridge-147.container')
    assert 'Image=bridge-147.build' in lines, 'bridge-147.container must use Image=bridge-147.build'
    assert 'Network=starfleet-147.network' in lines, 'bridge-147.container must use Network=starfleet-147.network'
    assert 'Volume=cargo-147.volume:/data' in lines, 'bridge-147.container must use Volume=cargo-147.volume:/data'
    active = systemctl('is-active', 'bridge-147.service')
    assert active.stdout.strip() == 'active', 'bridge-147.service is not active'
    container = inspect('container', 'bridge-147')
    assert container.get('State', {}).get('Running') is True, 'The container bridge-147 must be running'
    labels = container.get('Config', {}).get('Labels') or {}
    assert labels.get('PODMAN_SYSTEMD_UNIT') == 'bridge-147.service', 'bridge-147 must be started by bridge-147.service, not by podman run'
    assert container.get('ImageName') == 'localhost/bridge-147:1.0', 'bridge-147 must run the image localhost/bridge-147:1.0'
    networks = (container.get('NetworkSettings') or {}).get('Networks') or {}
    assert 'starfleet-147' in networks, 'bridge-147 is not on the network starfleet-147'
    mounts = [(mount.get('Name'), mount.get('Destination')) for mount in container.get('Mounts') or []]
    assert ('cargo-147', '/data') in mounts, 'bridge-147 must mount the volume cargo-147 at /data'
    page = as_user(['curl', '-fsS', 'http://localhost:8147/'], success=False)
    assert 'bridge-147 status page' in page.stdout, 'Port 8147 does not serve the bridge-147 site'
