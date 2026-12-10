# Kubernetes YAML

So far you have started containers by hand. You typed `podman run`, and the container ran until you stopped it. When the setup is written down in a file instead, you can store it in Git, read it later and run it again on another machine with one command.

Podman reads and writes Kubernetes YAML, the file format that Kubernetes uses to describe pods. This section shows you how to turn a running pod into such a file, how to run the file again and how to remove everything it created. It then adds the settings and the data a real application needs.

## What you will learn

The section moves from a single pod file to a complete application description:

- **Podman And Kubernetes YAML.** Export a running pod to Kubernetes YAML with `podman kube generate`, run the file with `podman kube play` and remove everything again with `podman kube down`.
- **ConfigMaps, Secrets And Volumes.** Give a pod its settings with a ConfigMap, its passwords with a Secret and lasting storage with a PersistentVolumeClaim, and roll out a change with `podman kube play --replace`.

## How this section works

Each module has its own playground: a private Fedora Linux virtual machine where you work as the normal user `student`. Start it from the first page of the module and keep it running while you read, because every page has commands to try.

When a page teaches a skill you can be graded on, a lab comes right after it. A lab gives you a short task on a fresh machine and checks your result. Each module ends with a summary and a short quiz.

## By the end of this section

You will be able to:

- export a pod to Kubernetes YAML and recreate it from that file;
- remove everything a YAML file created with one command;
- pass settings to a container from a ConfigMap, as variables or as files;
- explain what Podman makes from a Secret and from a PersistentVolumeClaim;
- update a running pod from a changed file without losing its data.
