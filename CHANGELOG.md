# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-11-28

### Added

- Standalone repo layout (`skills/feature-audit/`), `skill.json`, trigger evals, CI.
- `inventory.py --diff <previous inventory.json or feature-audit.md>` lists added, removed,
  and method-changed routes, jobs, and tables since the last audit.
- Fixture tests for Next.js (app and pages routers), Astro, SvelteKit, Remix/React Router,
  Express/Hono/Fastify, Vercel crons, queue workers, Prisma, SQL, and Drizzle.

### Changed

- The audit file defaults to the scratchpad or `${TMPDIR:-/tmp}/feature-audit/<repo>-<stamp>/`;
  `docs/feature-audit.md` only when asked.
- Harness-neutral: subagent, browser, and ask-user steps work in T3 Code, Claude Code,
  Codex, and Cursor; signalbox is optional.

### Fixed

- Remix folder and flat routes, resource routes; SvelteKit duplicate pages; Next.js
  re-exported handlers; pages/api method detection; Fastify routes; merged methods per path;
  axios client calls no longer reported as endpoints; schema-qualified SQL tables;
  Web Workers and test files no longer counted; Astro endpoint labelling.
