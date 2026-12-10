# Welcome To The Course

Welcome, and thank you for joining. This course is part of Podman Fundamentals, a beginner course about Podman, the container tool that needs no daemon and no root. You will run every command yourself on a real Linux machine. At the end, you will know what each command does and why.

This page tells you who the course is for, what you will be able to do, and how the course works. Read it once before you start. It takes about five minutes.

## Who this course is for

This course is for beginners. You do not need to know containers, Docker or Kubernetes. You should be able to open a terminal, move between folders with `cd`, list files with `ls` and edit a text file. The course explains every other term the first time it appears.

Podman Fundamentals is an Astrona course, not a certification exam. It gives you the solid base that later courses, such as the Kubernetes and the Cloud Native security courses, build on. If you come from Docker, you will find that most commands are the same, and the course points out where Podman works differently.

## What you will be able to do

When you finish this part of the course, Toward Kubernetes And Services, you will be able to:

- Export running containers as Kubernetes YAML with `podman kube generate`, run and remove them again with `podman kube play` and `podman kube down`, and give them settings, secrets and storage.
- Run containers, networks, volumes, image builds and Kubernetes YAML as systemd services with Quadlet unit files, for your own user or for the whole machine, and find out why a unit does not start.
- Add a health check to a container, act when the check fails, keep the container current with `podman auto-update` and roll back an update that breaks it.
- Explain how kind runs a Kubernetes cluster on Podman, as the next step toward Kubernetes.

The sections of the course follow these goals, in the same order.

## Words you will see

A few words come back on almost every page. The course uses the real Podman terms, because these are the words you meet in the documentation, in error messages and in other courses.

- **Container:** a normal Linux process that runs with its own view of the file system, the network and the other processes, so it cannot see the rest of the machine.
- **Image:** a read-only package of files and settings. Podman starts a container from an image.
- **Registry:** a server that stores images, for example `quay.io` or `docker.io`. Podman pulls images from a registry and pushes images to it.
- **Rootless:** running containers as a normal user, without administrator (root) rights.
- **Daemon:** a program that runs all the time in the background and does work for other programs. Docker uses one; Podman does not.

Each module defines the other terms it needs, such as volume, pod or Quadlet, when they first appear. The most important words in this part are container, pod, Kubernetes YAML, Quadlet, systemd unit and health check.

## The example application

Every example and lab uses the same small application, so you can focus on Podman and not on a new app each time. The containers have short names: `bridge` is a web server, `cargo` is a database and `beacon` is a cache. They connect over a network called `starfleet`.

The names have no technical meaning. They are just easy to tell apart in a command or a log line. In a lab, the names get the course number at the end, for example `bridge-147`, so that what you leave behind in one lab never gets in the way of another.

## How the course is laid out

The course is split into sections, and each section groups modules about one larger topic. Each module covers one topic. A module has a landing page, one or more parts and a summary page. The landing page lists the goals and the order of the parts. The parts do the real teaching, one idea per part. A graded lab comes right after the part it practises. The summary page closes the module and repeats the key ideas. A short quiz follows each module, and a final quiz closes the course.

Most modules come with a playground. A playground is a private, ungraded practice machine: a Fedora Linux virtual machine that runs on your computer with QEMU, an emulator that runs a complete operating system. You log in as the normal user `student` and use Podman without root, the same way you would on your own Linux machine. Labs run in their own separate virtual machine, so you can try anything in the playground without any risk to your lab score.

## How to read a page

Each part reads like a short chapter of a book. It opens with the problem it solves, explains how Podman works, and then shows it on the playground. You run each command yourself and compare your output with the output on the page. Allow about 15 minutes per part, including the hands-on steps.

Each part ends with a "Common pitfalls" box. It lists the mistakes people make most often with that topic. Read it carefully: these are the mistakes that cost the most time.

When you reach a lab, try to solve the task on your own first. The task tells you what you start with, what to do and how the result must look, and the platform checks your machine when you submit. Open the solution only when you are done or truly stuck. You learn the most when you find the answer yourself.

Ready? The next page shows you how to set up your machine for the course.
