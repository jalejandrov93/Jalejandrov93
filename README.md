<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img alt="Alejandro Vásquez, full-stack engineer and system architect. An animated map shows a request travelling from Claude Code through agent-hub to three coding agents." src="assets/banner-light.svg" width="100%">
</picture>

<p>
  <a href="https://codedbyjav.cc"><img alt="Portfolio: codedbyjav.cc" src="https://img.shields.io/badge/Portfolio-codedbyjav.cc-A3E635?style=flat-square&labelColor=15171B"></a>
  <a href="https://www.linkedin.com/in/javasquez26/"><img alt="LinkedIn: javasquez26" src="https://img.shields.io/badge/LinkedIn-javasquez26-A3E635?style=flat-square&logo=linkedin&logoColor=white&labelColor=15171B"></a>
</p>

I design and ship systems end to end: the data model, the Go service, the React app, the Kubernetes manifests, and the agents that help build all of it. I lead IT at Liceo Taller San Miguel and engineer the modernization of SENA's Public Employment Agency (APE), Colombia's public employment service.

## Public sector: SENA Public Employment Agency

> [!NOTE]
> These repositories are private to the APE organization. I'm happy to walk you through the architecture.

| Area | What I built | Stack |
| --- | --- | --- |
| Admin portal | Back-office portal for agency staff, part of a monorepo of independent apps | React, TypeScript, Turborepo |
| APE CMS | Content management for the agency, with its own rich-text editor and renderer suite | React, TipTap |
| Core services | The labor-intermediation business logic behind every app | Go, PostgreSQL |
| Matching engine | Candidate-to-vacancy matching driven by a trained weight vector | Python |
| Identity | Single sign-on shared by the agency's applications | Keycloak, OpenAPI |
| Platform | Test and production environments, dev containers and repository mirroring | Kubernetes, Kustomize |
| Accessibility | WCAG hooks, DOM tools and components shared across the apps | React, TypeScript |

## Open source

| Project | What it does | Stack |
| --- | --- | --- |
| [agent-hub](https://github.com/jalejandrov93/agent-hub) | MCP server that lets Claude Code delegate bounded tasks to the agy, opencode and Copilot CLIs, with routing, circuit breakers, hub-run verification and a local dashboard | JavaScript, MCP |
| [android-package-inspector](https://github.com/jalejandrov93/android-package-inspector) | Zero-dependency ADB package inspector with a local web UI, risk scoring and wireless ADB | Python |
| [moka-tss](https://github.com/jalejandrov93/moka-tss) | Desktop dashboard for Turing Smart Screen displays | Tauri 2, Python |
| [duplicati-status-monitor](https://github.com/jalejandrov93/duplicati-status-monitor) | Real-time monitoring for Duplicati backups | Next.js, MongoDB |

<details>
<summary><b>How agent-hub routes a task</b></summary>

```mermaid
flowchart LR
    CC[Claude Code] -- "dispatch (MCP)" --> HUB{{agent-hub}}
    HUB --> ROUTE[Route by task type<br/>health, quota, circuit breakers]
    ROUTE --> AGY[agy]
    ROUTE --> OC[opencode]
    ROUTE --> CP[Copilot CLI]
    AGY & OC & CP --> VERIFY[Hub-run verification]
    VERIFY --> JOBS[(Jobs and metrics)]
    JOBS --> DASH[Local dashboard]
    JOBS -. "result" .-> CC
```

</details>

## Also building

- **MCP servers** for intent-based infrastructure operations over SSH, a self-hosted Taiga instance, and FTP hosting with plan-and-token gated writes.
- **flybrain-lab**, a local neurocomputation lab on the FlyWire whole-brain *Drosophila* connectome, with a CPU-first spiking simulator and reproducible experiments.
- **School platforms** at Liceo Taller San Miguel for student tracking, study plans, enrollment and a digital library.

## Stack

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://skillicons.dev/icons?i=ts%2Cjs%2Cpython%2Cgo%2Creact%2Cnextjs%2Cnodejs%2Cfastapi%2Ctailwind%2Cpostgres%2Cprisma%2Cdocker%2Ckubernetes%2Cnginx%2Cgithubactions%2Clinux%2Ccloudflare%2Cvercel%2Craspberrypi%2Carduino%2Cblender%2Ctauri&theme=dark&perline=11">
  <img alt="TypeScript, JavaScript, Python, Go, React, Next.js, Node.js, FastAPI, Tailwind CSS, PostgreSQL, Prisma, Docker, Kubernetes, Nginx, GitHub Actions, Linux, Cloudflare, Vercel, Raspberry Pi, Arduino, Blender, Tauri" src="https://skillicons.dev/icons?i=ts%2Cjs%2Cpython%2Cgo%2Creact%2Cnextjs%2Cnodejs%2Cfastapi%2Ctailwind%2Cpostgres%2Cprisma%2Cdocker%2Ckubernetes%2Cnginx%2Cgithubactions%2Clinux%2Ccloudflare%2Cvercel%2Craspberrypi%2Carduino%2Cblender%2Ctauri&theme=light&perline=11">
</picture>

## Activity

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/jalejandrov93/Jalejandrov93/output/snake-dark.svg">
  <img alt="A snake eating my contribution graph" src="https://raw.githubusercontent.com/jalejandrov93/Jalejandrov93/output/snake-light.svg" width="100%">
</picture>

<img alt="Contribution calendar and most used languages" src="assets/metrics.svg" width="100%">

<details>
<summary><b>Coding time in the last 30 days</b></summary>

<!--START_SECTION:waka-->
<!--END_SECTION:waka-->

</details>
