# How This Course Is Made

You will trust a course more when you know how it is made. This page explains how the authors write the content, how they check it, who the authors are, and what to do when you find a mistake.

## How the content is written

The course starts from what a beginner needs to use Podman well, from the first container to a service that starts with the machine. Each topic becomes a module small enough to learn in one sitting. The authors check every command and every flag against the official Podman documentation for the Podman version that the practice machines run.

The course uses the real technical terms, the same words you see in Podman, its error messages and its documentation. When a new term comes up for the first time, the page explains what it means in simple words. Each page also makes clear which part of the system does the work, for example whether Podman, conmon, the container runtime or systemd does a step. You always see a real example first, and the general rule comes after it.

## How the content is checked

Every command and every file on the pages is written for the same practice machine you run: Fedora Linux with SELinux turned on, a normal user called `student` and a pinned version of Podman. The authors never invent command output. When a page shortens a long output, it says so.

Each graded lab has a script that checks your machine when you submit. The script runs one check for each part of the task. The authors test each lab in two ways. First, the checks must all fail on a fresh lab that nobody has touched. Then, the checks must all pass after the reference solution runs. This makes sure the lab grades the task and not something else.

The authors are still running every lab and playground from start to finish on a live machine. If something does not work the way a page says, it is most likely a mistake on our side, and we want to hear about it.

## About the authors

Every course has people behind it. Authors write the pages, the labs and the questions. Maintainers review every change, answer your reports, and keep the labs working as Podman and its tools move on. Many more people help by reporting mistakes and sending fixes, and you can see all of them on the [contributors](https://github.com/astrona-io/ATS147/graphs/contributors) page.

<table>
  <tr>
    <td align="center" valign="top" width="120"><img src="images/author/parisnakitakejser.png" alt="Paris Nakita Kejser" width="120"></td>
    <td><strong>Paris Nakita Kejser</strong><br>Paris is the founder of Astrona.io and a Golden Kubestronaut, one of a small group of engineers who hold every Cloud Native Computing Foundation (CNCF) certification. As a public speaker and an active voice in local CNCF meetup groups, Paris shares practical Cloud Native knowledge with the community. Astrona.io brings that same hands-on approach to every learner.<br><a href="https://github.com/parisnakitakejser">GitHub</a> · <a href="https://www.linkedin.com/in/parisnakitakejser/">LinkedIn</a></td>
  </tr>
</table>

## Report a mistake

If you find an error, a step that does not work or a sentence that is hard to understand, please [report a mistake](https://github.com/astrona-io/ATS147/issues). Say which page it is on, quote the sentence or command, and describe what you expected to happen. If a playground or lab failed, add its name and the exact error message. Every report helps the next reader.

## License and ownership

This course is created by Astrona.io. You may use, change and share it for free, as long as you do not earn money with it and you keep the names of its authors and maintainers. The text, images and questions use the Creative Commons Attribution-NonCommercial-ShareAlike 4.0 license, and the scripts and lab files use the GNU Affero General Public License v3. The [license](https://github.com/astrona-io/ATS147/blob/main/NOTICE) notice explains which part uses which license. For commercial use, contact Astrona.io. Podman is a project of the Cloud Native Computing Foundation (CNCF). This course is independent practice material from Astrona.io; it is not made or endorsed by the Podman project.

The names of the example containers, such as `bridge` and `cargo`, are only labels. They have no special technical meaning.

With that, the introduction is complete. The course starts with Kubernetes YAML, a way to describe your containers in one file.
