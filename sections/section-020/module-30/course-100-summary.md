# Summary

A Quadlet service can fail in two places, and the first message tells you which. `Unit beacon.service not found.` means that the Quadlet generator rejected the file and wrote no unit. A failed job means that the unit exists, systemd ran it, and Podman stopped with an error.

The generator reports its errors in three places. The dry run, `/usr/lib/systemd/system-generators/podman-system-generator --user --dryrun`, reads your Quadlet files, prints each error and the units it would write, and changes nothing. `systemd-analyze --user --generators=true verify beacon.service` runs the generators and checks one unit; it prints nothing when the file is correct. `journalctl --user -b -g quadlet-generator` finds the messages of the last `daemon-reload`. `podman quadlet list` shows a rejected file as `Not loaded`.

Typical generator errors are an unknown or misspelled key, such as `PublishPorts`, and a reference to a Quadlet file that does not exist, such as `Pod=starfleet.pod` without a `starfleet.pod` file. The generator reports one problem per file at a time. A file with an unknown extension is ignored without any message.

For a service that fails to start, `systemctl --user status` shows the state and the exit status of the `podman run` command, and `journalctl --user -u <unit>` shows systemd's lines together with the `Error:` line from Podman. "A dependency job failed" points at another unit, often the `<name>-pod.service` of the pod. A container started by hand can hold the port that a service needs. When systemd stops retrying with "Start request repeated too quickly", `systemctl --user reset-failed` clears the failed state.

Key facts to remember:

- `daemon-reload` prints no generator errors; check the dry run or the journal.
- `Pod=` and `Volume=` name Quadlet files, with their extension.
- Read the log of the unit that failed first.

<!-- astrona:playground:destroy -->
