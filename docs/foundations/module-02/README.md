---
title: "Module 2: Basics - DevOps Core"
sidebar_label: "2. Basics - DevOps Core"
description: "Learn Python fundamentals, common development tools, and Git basics. Then, gain Linux essentials, common tools, and bash scripting skills. Also, cover Docker fundamentals — finally, a hands-on with the HiveBox project"
image: /img/devops-core-preview.png
toc_max_heading_level: 2
tags:
  - Bash
  - Code
  - Containers
  - Development
  - Docker
  - Git
  - Linux
  - Operating System
  - Python
keywords:
  - Bash
  - Code
  - Containers
  - Development
  - Docker
  - Git
  - Linux
  - Operating System
  - Python
---

import {TargetAudience} from '@site/src/components/Audience';
import ModuleHeader from '@site/src/components/ModuleHeader';
import Quiz from '@site/src/components/Quiz';
import QuizData from './module-02-quiz.json';
import {SourceBadge, StatusBadge} from '@site/src/components/SreDev/Badges';
import {HttpRequestFlowDiagram} from '@site/src/components/SreDev/Diagrams';
import {
  ModuleGateSection,
  ModuleOverviewPanel,
  SectionAccordion,
  SupportingActivitiesDrawer,
} from '@site/src/components/Roadmap/ModuleExperience';

<ModuleHeader />

<p align="center">
  <img class="module-overview-image" alt="Module Overview" border="0" width="90%"
    src={require('./module-02-overview.png').default} />
</p>

## Module Overview {#module-overview}

<ModuleOverviewPanel
  moduleNum={2}
  focusAreasText="Code (40%), Operating System (40%), Containers (20%)"
  objectives={["Learn Python fundamentals, common development tools, and Git basics.", "Gain Linux essentials, common CLI tools, and Bash scripting skills.", "Cover Docker and container fundamentals plus HiveBox Phase 2 CLI."]}
/>

<SectionAccordion sectionId="sec-2-1" anchorId="21-code---python-fundamentals" title="2.1 Code - Python Fundamentals" defaultOpen={true}>

## 2.1 Code - Python Fundamentals {#21-code---python-fundamentals}

<img class="img-right" align="right" width="25%" src="/img/topics/code.png"></img>

### Audience {#21-audience}

<TargetAudience roles={['devops', 'software']} />

### What you need to know {#21-what-you-need-to-know}

- As a start, you need to learn a real programming langauge.
- Python is a good start, and it's one of the most popular programming languages nowadays.
- Learn the basics like data types, control flow, loops, and functions.
- Yet, the idea is not just learning the syntax but also adapting the developer mindset (i.e., don't write Python code like you write your Bash scripts!).
- More advanced topics will be covered in the next modules.

:::tip
If you come from a development background, you can use any language you know. Python or Golang are still recommended.
:::

### Resources {#21-resources}

- [Learn Python - Codecademy](https://www.codecademy.com/learn/learn-python): Interactive learning step by step to acquire the essential Python knowledge (the course is for Python 2, but it's fine).
- [Python Track - Exercism](https://exercism.org/tracks/python): More than 130 exercises grouped into 16 Python concepts with code analysis (finish only the `Learning Exercise`).

</SectionAccordion>

<SectionAccordion sectionId="sec-2-2" anchorId="22-code---common-development-tools" title="2.2 Code - Common Development Tools" defaultOpen={false}>

## 2.2 Code - Common Development Tools {#22-code---common-development-tools}

### Audience {#22-audience}

<TargetAudience roles={['devops', 'software']} />

### What you need to know {#22-what-you-need-to-know}

<img title="DevOps Loop" alt="DevOps Loop" class="img-right" align="right" width="40%" src="/img/devops-loop.png"></img>

- When you are writing code, you don't just use a text editor but code editor (maybe also IDE).
- Development tools enhance productivity, streamline the development process, increase code quality.
- Common features of development tools are syntax highlighting, code completion, code navigation, and debugging.
- Through this roadmap, you will get more tools to help you in your daily work.

### Resources {#22-resources}

- [Visual Studio Code](https://code.visualstudio.com/): The main code editor will be used in this roadmap.
- [Getting Started with Python in VS Code](https://code.visualstudio.com/docs/python/python-tutorial): How to use VS Code as a development tool for Python.
- [Python extension for Visual Studio Code](https://marketplace.visualstudio.com/items?itemName=ms-python.python): VS Code extension that provide essential features for Python like auto-completion, syntax checking, etc.

</SectionAccordion>

<SectionAccordion sectionId="sec-2-3" anchorId="23-code---git-basics" title="2.3 Code - Git Basics" defaultOpen={false}>

## 2.3 Code - Git Basics {#23-code---git-basics}

### Audience {#23-audience}

<TargetAudience roles={['devops', 'software']} />

### What you need to know {#23-what-you-need-to-know}

- When you create the code, you need to store it in a safe place using a Source Code Management (SCM) system.
- One of the known SCMs is [Git](https://git-scm.com/), which's widely used now via many platforms like GitHub and GitLab.
- You need to understand the Git basics like repository, branch, pull, push, commit, and so on because you will use them almost every day.
- Understanding Git is not important just for development, but also many workflows depend on it as a Source of Truth like `GitOps` (that will be covered in the next modules).

### Resources {#23-resources}

- [Git, The simple guide](https://rogerdudler.github.io/git-guide/): Step-by-step visual guide for getting started with Git.
- [Git cheat sheet](https://rogerdudler.github.io/git-guide/files/git_cheat_sheet.pdf): Quick reference for Git commands.
- [Getting Git right - Atlassian](https://www.atlassian.com/git): Detailed guide to Git with many tutorials and tips.

</SectionAccordion>

<SectionAccordion sectionId="sec-2-4" anchorId="24-operating-system---linux-fundamentals" title="2.4 Operating System - Linux Fundamentals" defaultOpen={false}>

## 2.4 Operating System - Linux Fundamentals {#24-operating-system---linux-fundamentals}

<img class="img-right" align="right" width="25%" src="/img/topics/operating-system.png"></img>

### Audience {#24-audience}

<TargetAudience roles={['devops', 'software']} />

### What you need to know {#24-what-you-need-to-know}

- In the servers world, Linux dominates the market. So it's necessary to learn and use Linux OS as a DevOps Engineer.
- As a DevOps engineer, it's less likely to make it without good knowledge on Linux.
- Linux mainly has two family groups: Debian/Ubuntu and Red Hat/CentOS, it's better to stick to one of them at the beginning.
- Start using a user-friendly Linux distribution like [Ubuntu](https://ubuntu.com/) on your laptop/desktop.
- Even it's still possible as a user to do a lot using the UI, but `The Terminal Is Your Friend`!
- As a starting point, you need at least to know `Directory Structure`, `Permissions`, and `Command Line Operations`.

### Resources {#24-resources}

- [Introduction to Linux - LinuxFoundationX](https://www.edx.org/learn/linux/the-linux-foundation-introduction-to-linux): A good starting point to get familiar with Linux OS (this course was promoted by Linus Torvalds, the founder of the Linux kernel).
- [Introduction to Linux - Chapters 1-6 - freeCodeCamp](https://www.freecodecamp.org/news/introduction-to-linux/): A great resource to learn all Linux fundamentals.

</SectionAccordion>

<SectionAccordion sectionId="sec-2-5" anchorId="25-operating-system---common-tools-and-commands" title="2.5 Operating System - Common Tools and Commands" defaultOpen={false}>

## 2.5 Operating System - Common Tools and Commands {#25-operating-system---common-tools-and-commands}

### Audience {#25-audience}

<TargetAudience roles={['devops', 'software']} />

### What you need to know {#25-what-you-need-to-know}

- As mentioned, the terminal is your friend! The power of Linux is in the Terminal and you need to be used to it be because you will use it on a daily basis.
- Get familiar with the GUI tool of the system you have, like Ubuntu.
- There are a couple of tools you need to master them like `echo`, `vim`, `grep`, `find`, `top`, `cut`, `sort`, `uniq`, `less`, `head`, and `tail`.
- You don't need to memorize all tools or their args, just think "what tool could help me to do that?" then you can always read its documentation.

### Resources {#25-resources}

- [Introduction to Linux - Chapter 7 - freeCodeCamp](https://www.freecodecamp.org/news/introduction-to-linux/#chapter-7-command-line-operations): This chapter focuses on the command line operations and the most common tools.
- [Top 50+ Linux Commands You MUST Know - DigitalOcean](https://www.digitalocean.com/community/tutorials/linux-commands): Top Linux commands that everyone should know (but not memorize!).
- [20 Linux commands every sysadmin should know - Opensource.com](https://opensource.com/article/17/7/20-sysadmin-commands): Another post about handy CLI tools.

</SectionAccordion>

<SectionAccordion sectionId="sec-2-6" anchorId="26-operating-system---bash-scripting-basics" title="2.6 Operating System - Bash Scripting Basics" defaultOpen={false}>

## 2.6 Operating System - Bash Scripting Basics {#26-operating-system---bash-scripting-basics}

### Audience {#26-audience}

<TargetAudience roles={['devops', 'software']} />

### What you need to know {#26-w6at-you-need-to-know}

- Now you know a dozen of individual CLI commands, but Linux allows you to automate many tasks by simply chaining a series of commands together.
- In shell scripts you can use all CLI commands plus a syntax similar to a programming language for if conditions, loops, and other helpers.
- Even you know some programming language like Python, you still will need and use shell scripts frequently.
- There are many shells and each one slightly different syntax, but `Bash` is one of the most popular ones.

### Resources {#26-resources}

- [Bash Track - Exercism](https://exercism.org/tracks/bash): More than 90 exercises in different levels (finish only the easy and medium tasks).
- [Bash Scripting Tutorial – Linux Shell Script and Command Line for Beginners - freeCodeCamp](https://www.freecodecamp.org/news/bash-scripting-tutorial-linux-shell-script-and-command-line-for-beginners/): Pretty good and structured guide to start with Bash scripting.
- [How to Write a Bash Script - A Simple Bash Scripting Tutorial - DataCamp](https://www.datacamp.com/tutorial/how-to-write-bash-script-tutorial): A simple getting started guide with integrated AI to explain the code.

</SectionAccordion>

<SectionAccordion sectionId="sec-2-7" anchorId="27-containers---docker-fundamentals" title="2.7 Containers - Docker Fundamentals" defaultOpen={false}>

## 2.7 Containers - Docker Fundamentals {#27-containers---docker-fundamentals}

<img class="img-right" align="right" width="25%" src="/img/topics/containers.png"></img>

### Audience {#27-audience}

<TargetAudience roles={['devops', 'software']} />

### What you need to know {#27-what-you-need-to-know}

- The container revolution can be traced back to the introduction of Docker in 2013 when Docker debuted for the first time at PyCon.
- Container adoption has been mainstream for a whole now, in fact, [containers are the new norm](https://www.cncf.io/reports/cncf-annual-survey-2022/)!
- That means, containerizing your application is not an option, it's a must from day one!
- First, you need to understand why containers have been invented and what are the problems that technology solves.
- You also need to understand the relation between containers and Kubernetes (which will be covered in the next modules).
- Docker is not the only tool for containers nowadays, but we will stick with it in this roadmap.
- It's important to understand the difference between Dockerfile, Docker image, and Docker container.

<p align="center">
  <img title="System, Containers, and Code" alt="System, Containers, and Code" border="0" width="90%" src="/img/system-container-code.png"/>
</p>

### Resources {#27-resources}

- [Get started guide - Docker Docs](https://docs.docker.com/get-started/): The official getting started guide for Docker.
- [Learn Docker in 2 Hours - KodeKloud](https://www.youtube.com/watch?v=zJ6WbK9zFpI): A crash course covers a full overview of all the Docker fundamentals.

</SectionAccordion>

<SectionAccordion sectionId="sec-2-8" anchorId="28-containers---docker-cli-basics" title="2.8 Containers - Docker CLI Basics" defaultOpen={false}>

## 2.8 Containers - Docker CLI Basics {#28-containers---docker-cli-basics}

### Audience {#28-audience}

<TargetAudience roles={['devops', 'software']} />

### What you need to know {#28-what-you-need-to-know}

- There are a couple of GUIs for Docker, but you are a DevOps engineer, get yourself familiar with the Docker CLI!
- You needed to know how to create, run, stop, and delete Docker containers from the CLI.
- We are not going to cover Docker Compose in this roadmap because Kubernetes will be our focus as an orchestration platform. However, if you needed to use Docker Compose, then use V2, which is now embedded in the Docker CLI `docker compose`.

### Resources {#28-resources}

- [Use the Docker command line - Docker Docs](https://docs.docker.com/engine/reference/commandline/cli/): The official documentation for Docker CLI. It's pretty useful and straightforward.
- [CLI Cheat Sheet - Docker Docs](https://docs.docker.com/get-started/docker_cheatsheet.pdf): One-page cheat sheet for Docker CLI commands.
- [21 Essential Commands Every Docker User Should Know - Linux Handbook](https://linuxhandbook.com/essential-docker-commands/): Another good list of common Docker CLI commands.

</SectionAccordion>

<ModuleGateSection
  kind="quiz"
  gateId="quiz-m2"
  anchorId="quiz"
  title="Module 2 Quiz"
  subtitle="Complete and pass the Module Quiz after finishing all official Sections (2.1–2.8)."
>

## Module 2 Quiz {#quiz}

<Quiz data={QuizData}/>

</ModuleGateSection>

<ModuleGateSection
  kind="interview"
  gateId="interview-m2"
  anchorId="interview-questions"
  title="Interview Questions"
  subtitle="Review and practice all official interview questions after completing the Module Quiz."
>

## Interview Questions {#interview-questions}

Review the interview questions related to [Module 2](../../interview/common-questions#module-2).

</ModuleGateSection>

<ModuleGateSection
  kind="hivebox"
  gateId="hivebox-phase-2"
  anchorId="hands-on"
  title="Hands-on — HiveBox Phase 2"
  subtitle="Explicit confirmation with project evidence/review is required — never auto-completed from GitHub issues or tasks."
>

## Hands-on — HiveBox Phase 2 {#hands-on}

Follow the instructions in the [HiveBox project phase 2](../../projects/hivebox#phase-2).

</ModuleGateSection>

<SupportingActivitiesDrawer moduleNum={2} title="Module 2 Supporting SRE Dev Activities & Extensions">

## SRE Dev Extension — Operational Foundations, Security & Scenarios {#sre-dev-module-02}

<p><SourceBadge type="extension" /> <StatusBadge status="In Progress" /></p>

> **Prerequisites & Scope Guardrail (Lean Module 2):** **Prerequisites:** `Module 1` (SDLC, DevSecOps pillars & AI SDLC Gate review) + local Linux/RHEL VM and container runtime access. Strengthens the official **Code (40%) · Operating System (40%) · Containers (20%)** core **without** overloading Module 2 with `Nginx`, `Databases`, `OOP/DSA`, `Docker Compose`, or Kubernetes internals (`Nginx` & `DB Basics` move cleanly to Modules 3–4 when REST APIs exist).

**Last Documented Baseline (`2026-12-14`):** Module 2 is **In Progress** (`111/111` subtopics Studied, `2/8` official sections Completed/Reviewed: `2.2` & `2.3`). **HiveBox Phase 2** (`v0.0.1` CLI) and **Python DevOps Libraries Integrated Lab** (`os, json, subprocess, requests` on `2026-12-13`) are **Completed**, while `venv/pip` isolation, `2.1` + `2.4–2.8` reviews, Quiz, and Interview stay open.

---

### A. API, HTTP, DNS & APIs-Before-Cloud Mental Model {#sre-dev-api}
- **Request Path Recap:** Client app -> DNS lookup -> TCP/TLS handshake -> HTTP Request (`Method`, `Headers`, `Body`, `Auth/Bearer Token`) -> Backend endpoint -> HTTP Response (`2xx/3xx/4xx/5xx`) + JSON payload.
- **APIs Before Cloud (`Conceptual`):** Understand that Cloud Consoles, CLIs (`aws`), and SDKs are simply authenticated HTTP API clients underneath.
- **Reliability Habits:** Always set explicit `timeout` values, inspect HTTP status codes and response schemas before using data, and understand retries with exponential backoff. *(Nginx Reverse Proxy routing moves to the `M3 -> M4` bridge once your first FastAPI backend exists).*

<HttpRequestFlowDiagram />

---

### B. Python Operational Integration & Core Engineering Literacy {#sre-dev-python}
- **Operational Python Libraries (`venv`, `pip`, `json`, `requests`, `os`, `subprocess`):** Isolate project dependencies with `venv`, parse and validate JSON safely against missing/malformed keys, read secrets from environment variables (never hardcoded), invoke external commands via list args (`subprocess.run([...])`) avoiding shell injection, and return meaningful exit codes.
- **Core Code Literacy & OS-to-Container Link:** Read unfamiliar Python/Bash scripts and trace execution flow; review Git/AI diffs carefully; connect Linux processes, filesystems (`df -i`), and `namespaces`/`cgroups` (`Conceptual`) to Docker containers ("every container is an isolated Linux process").

---

### C. Linux & Networking Operational Scenarios (Troubleshooting + RCA) {#sre-dev-linux-rca}

Do not practise CLI commands in isolation. Demonstrate structured diagnosis (`Symptom -> Signals/Logs -> Root Cause -> Fix -> Verification`) for these 8 real operational failures:

| Scenario | Primary Diagnostic Signals | Root Cause & Verification Focus |
| --- | --- | --- |
| **1. `systemd` service fails to start** | `systemctl status <svc>`, `journalctl -u <svc> -xe` | Bad ExecStart/unit config, missing env file, permission or port conflict |
| **2. Abnormal CPU or Memory spike** | `top` / `htop`, `ps aux --sort=-%mem`, `free -m`, `dmesg` (OOM) | Runaway worker/loop, memory leak, unclosed handles |
| **3. Disk reaches `100%` capacity** | `df -h`, `df -i` (inodes), `du -sh /*`, `lsof +L1` | Unrotated logs, deleted open files held by PID, LVM/XFS space exhaustion |
| **4. DNS resolution fails** | `dig`, `getent hosts`, `/etc/resolv.conf` | Missing DNS server, broken search domain, upstream timeout |
| **5. Service port is not listening** | `ss -tulpn`, firewall rules (`firewall-cmd`) | Bound to `127.0.0.1` instead of `0.0.0.0`, service crashed, blocked port |
| **6. App cannot reach Database** | Network check (`ss`/`nc`), DNS check, app error logs | Wrong port/host, missing DB credentials/env var, security/firewall rule |
| **7. `Permission Denied` error** | `ls -la`, `id`, `namei -l <path>`, SELinux/ACL checks | Wrong UID/GID ownership, missing execute bit on dirs, restrictive context |
| **8. Bash script fails silently / bad Exit Code** | `$?`, `set -euo pipefail`, `trap`, quoted variables | Unchecked pipeline failure, unquoted whitespace, masked error exit `0` |

---

### D. Operational Security from Day 1 {#sre-dev-security}
- **Never commit secrets to Git:** keep API keys, tokens, and passwords in `.env` (gitignored) or runtime environment variables.
- **Least Privilege & Linux Permissions:** configure narrow read/write/execute permissions; avoid `chmod 777` shortcuts.
- **AI Command Safety:** audit every AI-generated shell command (especially `rm`, `chown`, firewall, `chmod`, `sudo`) before execution; never run unverified scripts as `root`.

---

### E. Introductory AI Literacy (Concepts Only)
- Understand core terms cleanly: **Model**, **Prompt**, **Token**, **Inference**, **Context Window**, and **Output Uncertainty / Hallucination**.
- Use AI to explain syntax or draft small helpers while keeping secrets out of prompts and retaining line-by-line review responsibility.

---

### F. Module 2 Status, Closure Sequence & Bounded Project (`2026-12-12`)

> **Strict Track A vs. Track B Boundary (`v3` Correction):** Only items labeled **Official** (`2.1–2.8`, Official Quiz, HiveBox Phase 2 CLI, Official Interview Questions) belong to the Original Dynamic DevOps Roadmap (`Track A`). Items labeled **`Track B: SRE Dev Extension`** or **`Track B: Required SRE Dev Practice`** (`Python 6-Lib Recall`, `8 RCA Scenarios`, `Bash Health Check Script`, `Python System Inspector`) are our internal engineering requirements — **never** misattributed to Official Module 2, while still required to pass our personal **[Evidence Gate R0](/sre-dev/career-readiness)** (`Execute + Explain + Troubleshoot`). Site `P0/P1-A` updates do **not** close Module 2 learning progress.

| Topic / Workstream | Track Classification | Depth (`L1–L6`) | Learner Status | Mastery Evidence / Gap |
| --- | --- | --- | --- | --- |
| Python Fundamentals (`14/14` subtopics checked) | Track A (Official) | `L2–L3` (`Working -> Hands-on`) | `Studied` | `14/14` subtopics marked Studied; needs Adaptive Section Assessment (≥90%) + independent review |
| **Python DevOps Libraries Coursework** (`os, json, subprocess, requests`) | Track B (SRE Dev Extension — Non-Official) | `L2` (`Understand`) | `Completed` | Theoretical coursework closed `2026-12-12` (separated from practical recall lab) |
| **Python DevOps Libraries Integrated Practical Lab** (`os, json, subprocess, requests`) | Track B (SRE Dev Extension — Non-Official) | `L3` (`Hands-on`) | `Completed` | Completed `2026-12-13` (`10/10 unittest`, HTTP 200, runtime healthy). **Does NOT claim `venv/pip` mastery** — verify `venv + pip` isolation separately |
| Common Dev Tools (`10/10`) & Git Basics (`18/18`) | Track A (Official) | `L3` (`Hands-on`) | `Completed` | Evidenced via HiveBox branching & PR workflow (`2/8` official sections reviewed/completed) |
| Linux Fundamentals (`13/13` subtopics checked) | Track A (Official) | `L3–L4` (`Hands-on -> Operational`) | `Studied` | `13/13` subtopics marked Studied (RH124/RH134 storage work); Adaptive Section Assessment (≥90%) & review pending |
| Common Linux Tools (`14/14` subtopics checked) & 8 RCA Scenarios | Track A (Official) + Track B (RCA) | `L4` (`Operational`) | `Studied` / `Needs Review` | `14/14` subtopics Studied; needs Adaptive Section Assessment (≥90%) + independent 8 RCA drills |
| Bash Scripting Basics (`15/15` subtopics checked) | Track A (Official) | `L3` (`Hands-on`) | `Studied` | `15/15` subtopics marked Studied; Adaptive Section Assessment (≥90%) & Shell Scripts practical review pending |
| **Bash Health Check Script on RHEL** | **Track B (Required SRE Dev Practice — Non-Official)** | `L3–L4` (`Hands-on -> Operational`) | `Not Started` | **Internal operational practice (NOT an official Module 2 / HiveBox Phase 2 gate)** |
| Docker Fundamentals (`16/16`) & Docker CLI (`11/11`) | Track A (Official) | `L2–L3` (`Working -> Hands-on`) | `Studied` | `27/27` subtopics marked Studied + HiveBox CLI run; Adaptive Section Assessments (≥90%) & CLI lifecycle review pending (Compose excluded) |
| Introductory AI Literacy (Concepts Only) | Track B (SRE Dev Extension) | `L1` (`Awareness`) | `Not Started` | Prompt/Token/Hallucination concepts & line-by-line shell command review |
| Quiz & Interview Questions + Gate R0 Simulation | Track A + Gate R0 | `L4` (`Operational`) | `Not Started` | Final verification gate before Module 3 and `ATS CV v0.5` launch (`Module 2` stays `In Progress`) |

#### Bounded Mini-Project (After Core Closure Checks — Track B): `Python System Inspector`
- Collect selected RHEL system health signals safely using `os` / `subprocess` (no unsafe shell concatenation).
- Query one public JSON API via `requests` with explicit timeout, status check, missing-field validation, and clean error/retry behavior.
- Load configuration from environment variables, emit clear logs and proper exit codes, include unit tests for happy & failure inputs, and document all failure modes cleanly ahead of **[Gate R0](/sre-dev/career-readiness)**.
- **Employability Outcome (`Gate R0`):** Passing Module 2 + 8 RCA drills + `Python System Inspector` qualifies for **`Junior Linux Administrator`**, **`Cloud Operations Trainee`**, and **`IT / DevOps Intern`** applications (`ATS CV v0.5 & GitHub Portfolio Setup`).

See full five-dimension tracking on the [SRE Dev Dashboard](/sre-dev) and [Progress & Evidence Ledger](/sre-dev/progress-evidence).

</SupportingActivitiesDrawer>
