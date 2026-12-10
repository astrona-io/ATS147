# Find Generator Errors

You save a Quadlet file, reload systemd and start the service, and systemd answers that the service does not exist. Nothing ran, so the container has no log and Podman has no error to show. The problem is in the step before the service: the Quadlet generator read your file and refused to turn it into a unit. This page shows where the generator reports that refusal and how to read it.

## A service that is not found

The Quadlet generator is the program that systemd runs on every `systemctl --user daemon-reload`. It reads each Quadlet file and writes a service unit for it. When a file has a mistake, the generator skips that file and writes no unit. Start with a file that has one wrong letter. Save this as `~/.config/containers/systemd/beacon.container`:

```ini
[Unit]
Description=beacon web server

[Container]
ContainerName=beacon
Image=docker.io/library/nginx:1.30.8-alpine
PublishPorts=8080:80
```

The key should be `PublishPort`, without the `s`. Reload systemd and try to start the service:

```sh
systemctl --user daemon-reload
systemctl --user start beacon.service
```

```text
Failed to start beacon.service: Unit beacon.service not found.
```

The outputs on this page were captured on a Podman 6.1.0 machine with other names, another port and another user, then changed to match this page. `daemon-reload` printed nothing, so it did not tell you that the generator skipped a file. systemd only knows that no unit called `beacon.service` exists.

`podman quadlet list` reads the folder itself, so it still shows the file. Its `STATUS` column tells you that systemd has no unit for it:

```sh
podman quadlet list
```

```text
NAME              UNIT NAME       PATH ON DISK                                              STATUS      APPLICATION  POD
beacon.container  beacon.service  /home/student/.config/containers/systemd/beacon.container  Not loaded
```

`Not loaded` together with `Unit beacon.service not found.` means the problem is in the file, not in the container. `podman quadlet print beacon.container` prints the file as Quadlet sees it, which helps when you are not sure which file it read.

## Run the generator by hand

The generator can run without systemd in dry-run mode. In this mode it reads your Quadlet files, prints its messages and the units it would write, and changes nothing. The generator for your user is a link to `/usr/libexec/podman/quadlet`. Run it with `--user` for your own files and `--dryrun` to change nothing:

```sh
/usr/lib/systemd/system-generators/podman-system-generator --user --dryrun
```

```text
quadlet-generator[2481]: Loading source unit file /home/student/.config/containers/systemd/beacon.container
quadlet-generator[2481]: converting "beacon.container": unsupported key 'PublishPorts' in group 'Container' in /home/student/.config/containers/systemd/beacon.container
quadlet-generator[2481]: processing encountered some errors
```

The second line names the file, the key and the section. The generator accepts only the keys that Quadlet knows, so one typo removes the whole service. After you fix the file, the same command prints the full unit under a line such as `---beacon.service---`, with the `podman run` command in `ExecStart=`. The extra flag `-v` prints more debug lines.

![Diagram: a service that does not start is checked in two steps; Unit not found leads to the Quadlet dry run, systemd-analyze verify and journalctl -g quadlet-generator; a service that exists but failed leads to systemctl --user status and journalctl --user -u](images/debug-flow.svg)

The dry run reads every Quadlet file of your user, so its output gets long when you have many files. The environment variable `QUADLET_UNIT_DIRS` makes it read one folder only: copy the files you want to test into a new folder and put `QUADLET_UNIT_DIRS=<folder>` in front of the command.

## Two more ways to see the error

You do not always need the full dry run. `systemd-analyze` is the systemd tool that checks unit files. With `--generators=true` it runs the generators first, then checks the unit you name:

```sh
systemd-analyze --user --generators=true verify beacon.service
```

```text
quadlet-generator[2502]: converting "beacon.container": unsupported key 'PublishPorts' in group 'Container' in /home/student/.config/containers/systemd/beacon.container
quadlet-generator[2502]: processing encountered some errors
/usr/lib/systemd/user-generators/podman-user-generator failed with exit status 1.
Unit beacon.service not found.
```

When the file is correct, this command prints nothing and ends with exit status 0. That makes it a quick check after every change.

Your systemd user instance also keeps the generator messages from the last `daemon-reload` in the journal. The journal is the log store of systemd, and `journalctl` reads it. `--user` reads the journal of your user, `-b` limits it to the current boot, and `-g` keeps only the lines that match a pattern:

```sh
journalctl --user -b -g quadlet-generator
```

```text
Dec 10 08:27:41 localhost.localdomain systemd[2516]: quadlet-generator[2516]: converting "beacon.container": unsupported key 'PublishPorts' in group 'Container' in /home/student/.config/containers/systemd/beacon.container
Dec 10 08:27:41 localhost.localdomain systemd[2516]: quadlet-generator[2516]: processing encountered some errors
```

The output is shortened to the last lines. This is the place to look when someone else reloaded systemd and you did not see any message.

## Files that point at other files

A `.container` file can point at other Quadlet files: `Pod=starfleet.pod` joins a pod, and `Volume=cargo.volume:/usr/share/nginx/html` mounts a volume. The value names a Quadlet file, and that file must exist. Save this as `~/.config/containers/systemd/bridge.container`:

```ini
[Container]
ContainerName=bridge
Image=docker.io/library/nginx:1.30.8-alpine
Pod=starfleet.pod
Volume=cargo.volume:/usr/share/nginx/html
```

There is no `starfleet.pod` and no `cargo.volume` file yet. Run the dry run again:

```sh
/usr/lib/systemd/system-generators/podman-system-generator --user --dryrun
```

```text
quadlet-generator[2533]: Loading source unit file /home/student/.config/containers/systemd/bridge.container
quadlet-generator[2533]: converting "bridge.container": requested Quadlet source cargo.volume was not found
quadlet-generator[2533]: processing encountered some errors
```

The output is shortened to the lines about `bridge.container`. The generator reports one problem per file and stops there. Once `cargo.volume` exists, the next dry run reports the pod instead: `quadlet pod unit starfleet.pod does not exist`. The fix is the same in both cases: create the missing file, or change the value to the name of a file that exists. `Pod=starfleet` without `.pod` is also wrong, because the value must name the file.

A file with the wrong extension, such as `starfleet.pods` or `beacon.conatiner`, gets no error at all. The generator reads only the extensions it knows (`.container`, `.pod`, `.volume`, `.network`, `.kube`, `.image`, `.build` and `.artifact`), so the dry run does not even print a `Loading source unit file` line for it. When a file is missing from that list, check its name before you check its content.

You can now find out why systemd has no unit for a Quadlet file: read the dry run, check one unit with `systemd-analyze verify`, or search the journal. What is still open is a service that systemd knows, but that fails when it starts.

## Common pitfalls

> [!WARNING]
> - `systemctl --user daemon-reload` does not report generator errors. Check the dry run or the journal after every change.
> - One unknown or misspelled key makes the generator skip the whole file.
> - `Pod=` and `Volume=` name Quadlet files. The file must exist, with its extension in the value.
> - A file with an unknown extension is ignored without any message.
