# ConfigMaps, Secrets And Volumes In kube play

A pod file that only lists containers and images is not enough for a real application. The application also needs its settings, a password to reach its database and a place to keep data that must outlive the container. If you put those values straight into the pod, every change means editing the pod itself, and the password sits in plain text next to the image name.

Kubernetes keeps these things in their own objects: a ConfigMap for settings, a Secret for passwords and a PersistentVolumeClaim for storage. `podman kube play` reads all three from the same YAML file as the pod and turns each one into something Podman already knows: environment variables, files, a Podman secret or a named volume. This module builds such a file step by step, changes a setting and rolls the change out with `podman kube play --replace` while the data stays.

## What you will learn

After this module, you can:

- define a ConfigMap and pass its values to a container as environment variables or as files;
- give `podman kube play` a ConfigMap that lives in its own file with `--configmap`;
- define a Secret and use it as an environment variable or as a file, and explain why the file is safer;
- keep data in a PersistentVolumeClaim, which Podman creates as a named volume;
- change a ConfigMap, roll it out with `podman kube play --replace` and explain which objects `podman kube down` keeps.

## How the module is laid out

You start with **Settings From A ConfigMap**, where the pod `bridge` reads its mode and its web page from a ConfigMap. **Secrets And Lasting Data** then adds a password and a volume to the same file. **Change And Replace** edits the ConfigMap, replaces the running pod and checks that the data is still there. A graded lab follows right after it.

## Before you start

You should know how to run a pod from a Kubernetes YAML file with `podman kube play`, and remove it with `podman kube down`. A pod is a group of containers that share one network namespace. YAML is a text format of keys and values; a line with only `---` separates two objects in one YAML file. You do not need Kubernetes, and you do not need a cluster.

## Your playground

Your playground is a Fedora Linux 45 virtual machine with SELinux turned on and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The images `docker.io/library/nginx:1.30.8-alpine` and `docker.io/library/busybox:1.37.0` are already stored for `student`. Start your playground now and keep it running while you read:

<!-- astrona:playground -->
