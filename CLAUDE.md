# Writing style for this repo

All study text here (course pages, lab docs, READMEs, comments in YAML and
scripts) is for people learning a technical subject. This course is for
beginners: many readers have never run a container, many are not native
English speakers and many have no university degree. Never assume they know
Linux beyond opening a terminal, changing directory and editing a file.

## Technical documentation in plain English

This is technical documentation. Say exactly what the system does, with the
real technical terms, in clear and simple English. Never hide a concept
behind a metaphor, a made-up name or a vague word: the reader must learn the
words they will meet in the product, the logs and the error messages.

Strict guidelines:

1. Use the correct technical term every time (container, image, registry,
   tag, digest, volume, pod, user namespace, systemd unit). The
   first time a term appears in a file, define it in one plain sentence that
   says what it is and what it does. Spell out every acronym on first use.
2. No metaphors or analogies in explanations. Not "a shipping box", but
   "a container"; not "a recipe", but "a Containerfile"; not "the planet",
   but "the pod".
3. Simple sentences. Target a Flesch-Kincaid Grade Level of 8 or 9 for the
   prose around the terms. Keep sentences direct; split long sentences into
   two. No corporate buzzwords.
4. Use short paragraphs (max 3-4 sentences per paragraph).
5. Use the active voice ("conmon keeps the container's output", not "the
   output is kept").

## How this applies to course material

- **Know which file you are in.** A module has a short landing page, a few
  deep-dive parts and a summary page. The landing page is a map: goals, what
  to know first, the order of the parts. The real teaching goes in the parts.
  The summary closes the module. A lab
  has a task, a step-by-step solution and a short intro. Keep each file to its
  job. Do not add "Prerequisite: ... Next: ..." navigation lines to pages;
  the landing page and the course outline already give the order.
- **Name files in steps of ten.** The folder view shows the reading order.
  A section starts with `00-introduction.md`. Modules are `module-10`,
  `module-20`, `module-30`. In a module, the landing page is `course-000.md`,
  the parts are `course-010-<slug>.md`, `course-020-<slug>.md`, and the
  summary is always `course-100-summary.md`. Lab folders and lab names keep
  their own numbers, and question `id`s never change.
- **Keep each part short.** One idea per part, about 5 to 8 minutes of
  reading and at most about 8 command blocks, so a learner can finish it with
  the playground in one sitting of about 15 minutes. Split at a natural seam
  where each half ends with something the learner has seen work. Never split
  only to hit a number. When you split, give the new part a free step-ten
  number (or renumber the parts), fix every "Part N" reference in the module
  and `astrona.yaml`.
- **Read like a book, not like a web page.** Each part reads as a chapter of
  a technical book. Open with a short paragraph on the problem it solves and
  why it matters. Link each paragraph to the next with a transition sentence.
  Close with a paragraph that sums up what the reader now knows and the
  question still open, before `## Common pitfalls`. Write
  explanations as prose; keep bullets for real lists (fields, ordered steps,
  options). Use `##` only when the topic changes and `###` only inside a long
  section, never for a single command. Weave hands-on steps into the text:
  one or two sentences on what to run and why, the command, the real output,
  then a sentence or two on what it shows.
- **The module ends with a summary.** The last page of every module is
  `course-100-summary.md` with the title `# Summary`: a few short prose
  paragraphs on what the reader learned, organised by idea, optionally with
  one short list of key facts. It names no parts, modules, sections or
  chapters, and has no links, lab table, quiz or commands. Its last line is
  `<!-- astrona:playground:destroy -->` on its own line; the platform turns it
  into the step that removes the playground.
- **Every heading gets an intro.** A `##` section that has `###`
  subsections starts with one to three sentences that say what the section
  is about and why it matters, before the first `###`. Never put a `###`
  directly under a `##`.
- **Every module stands on its own.** Never refer to other sections or
  modules: no "see section 040", "as module 3 showed", "you met this in
  section 000", and no links to pages in another module. If the reader needs
  a fact from elsewhere, state the fact directly in one or two sentences.
  This also goes for parts of the same module: never write "Part 2 shows",
  "from Part 1" or "as in Part 3". Say the fact itself ("the commands below
  need the `scout` `DestinationRule` applied"). This includes the summary.
  The landing page does not have a "Where this fits" section.
- **Write words out in full.** Do not use informal short forms in prose:
  write "communications", "configuration", "repository", "administrator",
  "for example" and "that is", never "comms", "config", "repo", "admin",
  "e.g." or "i.e.". Names in code, commands and file paths stay as they are.
- **Product terms stay.** The product's own names are what the reader must learn
  (for example a command, a flag, a unit file key). Use them as they are and
  define each one in plain technical words the first time it appears in a
  file. Spell out acronyms on first use, with a short plain meaning.
- **The space theme is only for examples.** Space appears in two places and
  nowhere else: the names of the example containers, pods, volumes and
  networks (`bridge`, `cargo`, `beacon`, `probe`, the `starfleet` network)
  and the short scenario that opens a lab task or a practice exercise. The
  explanation around an example is plain technical text: write "the `bridge`
  container connects to the `cargo` database on port 5432", never "the
  bridge radios the cargo ship". Do not address the reader as an astronaut
  and do not use space metaphors for Podman concepts. Titles of pages and
  labs name the technical task ("Publish A Rootless Container On Port
  8080"), not a space story.
- **Show one real example before the rule.** Start with a concrete case the
  reader can run, then give the general rule.
- **Say which part does the work.** Readers often mix up the parts of a system
  that sit close together. Whenever something happens, say which component
  did it.
- **Never change code to fit the style.** Commands, configuration files, field
  names, resource names, log lines and command output stay exactly as they
  are. They were run and checked on a real system. Never make up command
  output. If you shorten it, say that you did.
- **Prose only.** The grade-level and sentence rules apply to explanations.
  They do not apply to code blocks, tables of field names or reference lists
  (those may stay short and dense).
- **Keep the page furniture the same.** Hands-on steps are part of the prose
  (see "Read like a book"), not boxes or headings of their own. A `> [!TIP]` box is
  only for a real tip: advice the reader can reuse beyond this one step (a
  habit, a shortcut, how to spot a problem). Everything else
  is a normal sentence: notes about the current step ("if the log line is
  old, run it again"), background facts, optional extra steps, and plain
  information. Never a command snippet, never two in a row, and most pages
  need zero or one tip. Each part ends with a
  `## Common pitfalls` `> [!WARNING]` block for that part only. Draw a
  picture wherever it explains a flow, an order, a state change or who does
  what better than text. Prefer a hand-drawn SVG in the module's `images/`
  folder (shown with `![Diagram: what it shows](images/<name>.svg)`): light
  box fills with dark text so it reads on light and dark pages, green for
  allowed, red dashed for dropped, real names in monospace, a `<title>` and
  `<desc>`. When an image has a version for each theme, name the pair
  `<name>.light.svg` and `<name>.dark.svg` (or `.png`) and show it with a
  `<picture>` element, the dark file as the `prefers-color-scheme: dark`
  source and the light file as the `<img>`:

  ```html
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/pod-network.dark.png">
    <img src="images/pod-network.light.png" alt="Two pods talking through the CNI">
  </picture>
  ```

  A dark image without `.dark.` in its name is shown on the light theme, so
  never give a dark drawing a plain name. One image that reads on both
  themes keeps a plain name and the Markdown image link above.
  Mermaid is still fine for a quick flow. Keep either under about
  12 boxes, and follow it with one sentence that says what it shows.
- **Labs come right after the part they practise.** Do not collect all
  graded labs at the end of a module. In `astrona.yaml`, put each lab (its
  `question.md` reading and the `lab` entry) right after the reading part it
  tests. If a part teaches a gradeable skill and no lab covers it, create a
  new lab. The part itself ends with `## Common pitfalls`; it has no
  `## Your mission` section or lab commands, because the platform shows the
  lab right after it.
- **Mermaid without HTML.** The platform renders Mermaid with HTML labels
  switched off, so `<br/>` and any other HTML tag break the drawing. Rules:
  - One line per box, no `<br/>`, no HTML. Keep the box to the thing's name
    (`"bridge"`, `"conmon"`, `"pod: starfleet"`).
  - Put the logic on the arrows: `E -->|"version: v2"| P2`,
    `I -->|"CDS"| C`, `A -->|"end-user: jason"| B`. Keep edge labels short.
  - Quote every label. Prefer `flowchart TB`; use `LR` only for a short chain.
  - Sequence diagrams: short participant aliases (`participant S as shuttle`)
    and short message text.
  - Anything longer (cluster names, full hostnames) goes in the sentence under
    the diagram.
- **Every course starts with an Introduction.** It lives in `sections/intro/`
  and is the first entry in `astrona.yaml` (`id: module-intro`, title
  "Introduction"). It has exactly these four pages, in this order:
  - `00-introduction.md`, `# Introduction`: what the introduction covers and its three
    pages, named in prose (no links), ending with the topic the course starts
    with.
  - `10-welcome.md`, `# Welcome To The Course`: who the course is for,
    the domain and what the reader can do at the end, the words the
    course uses, the example app, how the course is laid out and how to read
    a page.
  - `20-get-your-machine-ready.md`, `# Get Your Machine Ready`: the
    tools to install, the `astrona` commands used every day, and what to do
    when a start goes wrong.
  - `30-how-this-course-is-made.md`, `# How This Course Is Made`: how
    content is written and checked, "About the authors" (one HTML
    `<table>` per author or maintainer, no header row: 320 × 320 PNG photo, shown at 120 × 120, from
    `images/author/<handle>.png` beside one cell with three lines split by `<br>`:
    the bold name, a short bio, then the GitHub link and optional LinkedIn link; roles live only in `AUTHORS.md`; the format is in CONTRIBUTING.md;
    it must match `AUTHORS.md`, and `scripts/ci/check-authors.py` checks it),
    how to report a mistake, and the license.
  The Introduction teaches no product content and has no playground, labs or
  summary. Its only links are the repository's contributors page, issues
  page and license, and the GitHub and LinkedIn profiles of the authors.
- **No links to other course files.** A course page (every reading listed in
  `astrona.yaml`, the playground guide `docs/overview.md`, and a lab's
  `question.md` and `solution.md`) never links to or points the reader at
  another page or file of the repository: no links to parts, summaries,
  labs, `question.md`, other modules, sections or the Introduction, and no
  "see `practice.md`" or "open `config.yaml`". The platform shows the pages in
  the order of `astrona.yaml`, so a link only adds a second, often wrong,
  path. Name a thing in plain words when the reader needs it ("the task is on
  the next page"), and state a fact on the page itself instead of sending the
  reader somewhere else. Repository files for authors (the root `README.md`,
  a playground's `README.md`) may link.
- **No links to outside sources.** Course pages, labs and playground docs do
  not link to or point at outside websites (the one exception is the
  `resources` field of a lab entry in `astrona.yaml`) (official docs, GitHub, blogs,
  RFCs), and they have no "Reference" or "Official docs" lists. Everything the
  reader needs is explained on the page itself. Not affected: addresses the
  reader actually uses in a command or browser (`http://127.0.0.1:9080`,
  `curl https://httpbin.org`), and the Introduction's contributors and
  "report a mistake" links.
- **Configuration goes to a file first.** Whenever the reader writes a
  file (a Containerfile, a Compose file, a Kubernetes YAML file, a Quadlet
  unit, `registries.conf`), use three separate steps:
  1. "Save this as `Containerfile`:" (or `~/.config/containers/systemd/bridge.container`)
     followed by a plain code block with only the file. No
     `cat > file <<'EOF'`, no shell around it.
  2. "Build it:" / "Start it:" followed by a ` ```sh ` block with only the
     command that uses the file.
  3. "Then check the result:" followed by the check commands, if any.
  Never put shell variables inside a file the reader saves. Never tell the
  reader to use something from the playground's folder in this repository:
  they start the playground with `astrona run`, so that folder is not on
  their machine.
- **Rootless first.** Every command runs as the normal user `student`
  without `sudo`, unless the page says why it needs root (installing a
  package, `loginctl enable-linger`). Never show `sudo podman` as the normal
  way to run a container.
- **Helpers have readable names.** Shell helper functions and variables use
  names that say what they do (`check_route`, `count_versions`,
  `$SERVICE_URL`), never single letters.

## Labs (Podman Fundamentals ATS142–ATS147)

The graded labs follow the exam-style lab mechanics of ATS031, adapted to a
Fedora virtual machine instead of a kind cluster. Copy from an existing lab
of this repository; `scripts/ci/check-course-structure.py` enforces the
rules below.

- **The lab runtime.** Every lab and playground runs in one QEMU virtual
  machine (`runtime.type: qemu`): Fedora 45 with SELinux enforcing. The
  image is the course image
  `ghcr.io/astrona-io/fedora-qcow2-image:45-podman-20261209-amd64` (podman
  layer of astrona-io/qcow2-base-image, pinned with `image.checksum`, the
  sha256 of the pulled qcow2, which is the digest of the flattened
  artifact's only layer: `oras manifest fetch <source> | jq -r
  '.layers[0].digest'`): the pinned Podman packages from the
  frozen `fedora` repository, `student` with lingering enabled and every
  pinned image are already in place, so the bootstrap's install and preload
  steps find them there and download nothing. Only the Podman install lab
  and playground of ATS142 (`sections/section-010/module-20`) run on the
  plain Fedora Cloud 45 image, where the learner installs Podman. The image
  block in `config.yaml` is the same in every other lab and playground (the
  check allows only these two blocks), so a switch to another image changes
  that block only. The learner works as `student`, a
  normal user with rootless Podman, a systemd user session kept alive by
  `loginctl enable-linger`, pasta for networking and Quadlet.
- **Pinned versions.** `scripts/ci/lab-files/vm-helpers.sh` pins the Podman
  packages (`podman-6.1.3-1.fc45`, installed from the frozen `fedora`
  release repository only, never from `updates`) and every container image,
  by tag and digest. Every lab and playground carries that file unchanged as
  `bootstrap/helpers.sh`. Change a pin there, copy the file into every lab
  and playground, and regenerate the `vm/` folders.
- **Preload every image.** The bootstrap copies every image a lab or a
  solution uses into the learner's rootless store with `preload_image`
  (Docker Hub images through `mirror.gcr.io` first; an image already in the
  store at its pinned digest is not copied again), so no lab depends on a
  registry rate limit. A lab that pushes uses the lab registry on
  `localhost:5000` (`start_lab_registry`), a root container the learner
  does not see in `podman ps`.
- **The lab guard.** `vm/install.sh` writes the lab name to
  `/etc/astrona-lab`. `bootstrap/setup.sh`, `solution/apply.sh`,
  `validate.sh` and `testing/check.py` refuse to run unless that file names
  their own lab, so no script ever changes the machine it was not made for.
- **Generated `vm/` folder.** astrona pipes each script alone into the VM
  and copies no other file. Never edit `vm/`; change the lab files and run
  `python3 scripts/ci/vm-lab.py <lab or playground directory>`. The check
  fails on a stale `vm/` file.
- **One grader per outcome.** `config.yaml` lists `validation.scripts`, one
  per outcome, each with `description` and `points`, sourced from
  `vm/validate-<outcome>.sh`. `testing/check.py` grades one outcome and
  prints one `PASS:` or `FAIL:` line. It runs as the VM administrator user and
  runs `podman` as `student` with `podman()`, `inspect()`, `exists()`,
  `user_file()` and `as_user()`. Tag `requirements.json` entries with
  `"outcome"` and put `live.py` checks under `if wants('<id>'):`.
  `requirements.json` names the `lab` and the `user`. `check.py`,
  `verify-start.sh`, `wait-solved.sh` and the wrappers are identical in every
  lab; do not edit them per lab.
- **Unique names.** Every container, pod, volume, network, secret, image tag
  and file a lab grades carries the lab's course number (`bridge-147`,
  `cargo-147`), so a learner's leftovers from another lab never pass or
  break a check.
- **`testing.init`.** `vm/verify-start.sh` (every outcome fails at the
  start), then `vm/apply-solution.sh`, then `vm/wait-solved.sh`.
- **Lab time.** The lab's `astrona.yaml` entry sets `estimated_duration`
  (at most `20m`). `question.md` carries no time line.
- **Reboot without a reboot.** A lab about a service that survives a reboot
  checks the unit file, `systemctl --user is-enabled` and linger, never a
  real reboot.
- **Hands off** `task_kind`, `tags` and `topic`: other tooling owns them.
  Question difficulty is `beginner` (level 1) or `intermediate` (level 2),
  never `advanced`.

### Lab docs: question and solution

A lab folder has no `README.md`. `question.md` has no front matter: the
student is already inside the lab VM.

`question.md` is short and has no hints, about 15 lines:

- `# <Title>`, then one or two sentences that say what the learner starts
  with.
- The task as 3 to 5 numbered points. Each point matches one grader outcome
  in `config.yaml` and says, in plain words, what must be true when the
  learner is done.
- One closing line of constraints (what must not be created or changed).
- No "check your work" commands, no hints, no tab tour, no time line.

The lab has three solution pages. Each starts with front matter: `title`,
`order` (10, 20, 30) and `summary` (one sentence). astrona finds them; no
`config.yaml` key is needed.

- `solution.md` (`order: 10`): `# <Title> — Solution`, then one paragraph:
  keep `astrona submit --watch` running in a second terminal; each check
  passes as its task is done. `## Step 1: look at the starting state` with
  read-only commands, one `## Step N: <what> (check `<outcome>`)` per task
  with the commands and the output they print, and a last step that ends
  with `astrona submit --watch`.
- `solution.explained.md` (`order: 20`): why each step works and which
  Podman component does the work.
- `solution.common-mistakes.md` (`order: 30`): the mistakes the graders
  reject, each with the symptom and the fix.

All or nothing, checked for every lab:

- **Untouched lab fails every check.** Start the lab, change nothing, submit:
  every outcome prints `FAIL:`, none crashes. Start each `if wants('<id>'):`
  block with the guard that needs the learner's object, so a missing object
  fails at once.
- **Reference solution passes every check.** After `solution/apply.sh` every
  outcome prints `PASS:`.
- **`solution.md` is the reference solution.** Its commands and files are
  the same as `solution/apply.sh`, in the order `question.md` lists the
  tasks. A learner who follows it passes every check.
- `astrona test` proves both states. Until it has run, say a lab was checked
  by reading, not tested. Do not run `astrona test` or `astrona run` while
  authoring; CI tests the labs a pull request changes.

## About this repo

This repository is one domain of **Podman Fundamentals**, the Astrona
training path **ATP027** (ATS142 to ATS147). Podman Fundamentals is an
Astrona course, not a certification: `astrona.yaml` has no `certification`
block and the question banks have no `exam_code`.

### Playground and graded lab scope

A module that teaches commands has one private, ungraded playground
(`module-N0/playground/`) and graded labs (`module-N0/labs/lab-NN/`). A
module that only teaches ideas has neither; it ends with its quiz. Register
each graded task, its launch entry and its solution directly after the
reading it practises.

Most labs and playgrounds have not been run end to end yet. Do not write
command output you have not seen, and keep the sentence in
`sections/intro/30-how-this-course-is-made.md` that says the authors are still
running every lab until they all pass.

### Teaching structure and depth

The section begins with its own introduction. Every module contains a landing
page, developed parts and a final `# Summary` page. A module with a
playground has `<!-- astrona:playground -->` on its landing page, and its
summary ends with `<!-- astrona:playground:destroy -->` on its own line.

Linux is the default host. macOS and Windows run Podman inside a Linux
virtual machine that `podman machine` manages; say so where it changes a
command, and never assume Docker is installed. Stress what makes Podman
different: no daemon, and no root.

### Reusable question data

Write original single-choice questions as YAML question banks. Each module
has one `sections/section-010/module-N0/quiz.yaml` with 5 to 8 questions, and
the course ends with `sections/final-domain-quiz.yaml`, sized by the domain
weight (about 0.8 questions per weight percent). Use the contract in
`scripts/ci/question-bank.schema.json`. Register every bank in
`astrona.yaml` as a `type: quiz` entry with `path`, `question_count` and
`pass_score`, after the module summary it checks.

### Review and authoring checks

The repository holds only what the platform and CI read: no planning,
coverage, sources or authoring files (`AUTHORING.yaml`, `CURRICULUM.md`,
`.astrona/` and the like). Do not add them.

Check every command and flag against the Podman documentation
(https://docs.podman.io) for the pinned version. `podman generate systemd`
is deprecated; teach Quadlet (`podman quadlet` and unit files in
`~/.config/containers/systemd/`) instead.

Run the same checks as CI before a pull request:

```sh
python3 -m pip install -r scripts/ci/requirements.txt
python3 scripts/ci/test-course-structure.py
python3 scripts/ci/check-course-structure.py   # registration, module order, lab layout
python3 scripts/ci/test-assessments.py
python3 scripts/ci/check-assessments.py        # quiz banks against the schema
python3 scripts/ci/check-authors.py            # intro page 30 against AUTHORS.md
```

CI boots only the labs and playgrounds a pull request changes
(`scripts/ci/list-environments.sh`).

### Releases: a locked OCI copy of the course

Publishing a GitHub release runs `.github/workflows/release.yml`. It needs a
tag such as `v1.2.0` on a commit that is already on `main`. It runs the
course checks and then pushes the course to
`ghcr.io/<owner>/courses/<repo>:<version>`. A version is published once.
