# Self-hosted developer infrastructure

**Question:** What do I need to run my own Git hosting, CI and deployments?

A typical stack is Gitea or Forgejo for Git, Woodpecker CI for pipelines, Coolify, Dokploy or CapRover for deployments, and Traefik or Caddy for TLS and routing. Add Uptime Kuma for checks and Dozzle for container logs. Every item runs on a single small server with Docker.

**Selection criteria:** Listed tools with self\_hosted: true that cover Git hosting, CI, deployment, routing, monitoring or container logs.

**Checked:** 2026-12-28 · 10 tools · pricing and licences were read from the sources linked on each tool page.

| Tool | What it does | Pricing | Licence | Self-hosted | No signup | Verified |
|---|---|---|---|---|---|---|
| [Caddy](https://caddyserver.com) | Web server and reverse proxy that obtains and renews TLS certificates automatically by default. | open\_source | Apache-2.0 | yes | unknown | maintainer_submitted 2026-12-28 |
| [CapRover](https://caprover.com) | Self-hosted app and database deployment server with one-click app templates and automatic HTTPS. | open\_source | — | yes | yes | verified 2026-12-28 |
| [Coolify](https://coolify.io) | Self-hosted platform for deploying applications, databases and static sites onto your own servers with Git-based deploys. | open\_source | Apache-2.0 | yes | yes | maintainer_submitted 2026-12-28 |
| [Dokploy](https://dokploy.com) | Self-hosted deployment platform built on Docker Swarm and Traefik with a web dashboard and CLI. | open\_source | — | yes | yes | verified 2026-12-28 |
| [Dozzle](https://dozzle.dev) | Lightweight web viewer for Docker container logs with live streaming and search. | open\_source | MIT | yes | yes | maintainer_submitted 2026-12-28 |
| [Forgejo](https://forgejo.org) | Self-hosted Git forge governed by a non-profit, with issues, pull requests and a built-in CI runner. | open\_source | — | yes | unknown | maintainer_submitted 2026-12-28 |
| [Gitea](https://about.gitea.com) | Lightweight self-hosted Git service with issues, pull requests, packages and CI. | open\_source | MIT | yes | yes | verified 2026-12-28 |
| [Traefik](https://traefik.io) | Reverse proxy and load balancer that discovers services from Docker, Kubernetes and other providers and issues certificates automatically. | open\_source | MIT | yes | unknown | verified 2026-12-28 |
| [Uptime Kuma](https://uptime.kuma.pet) | Self-hosted uptime monitor with web, TCP and DNS checks, status pages and notification integrations. | open\_source | MIT | yes | yes | maintainer_submitted 2026-12-28 |
| [Woodpecker CI](https://woodpecker-ci.org) | Container-based continuous integration server that plugs into Gitea, Forgejo and GitHub. | open\_source | Apache-2.0 | yes | unknown | verified 2026-12-28 |

> Pricing and limits change. The `Verified` column is the date a maintainer last confirmed the row; check the vendor page before you rely on it.
