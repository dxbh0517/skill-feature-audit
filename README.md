# feature-audit

[![skills.sh](https://skills.sh/b/dxbh0517/skill-feature-audit)](https://skills.sh/dxbh0517/skill-feature-audit)

An agent skill that answers "does everything in this app still work?" It builds an
inventory of the app's pages, API endpoints, background jobs, and database tables,
groups them into features a user would name, checks each one in the browser or against
the API, and returns a pass / broken / partial / no data / untested table with evidence.
Small breaks get fixed along the way; larger ones are listed with a cause and a fix.

Part of [dxbh-skills](https://github.com/dxbh0517/dxbh-skills) — browse them all at
[skills.dxbh.dev](https://skills.dxbh.dev).

## Install

```sh
# 1. skills CLI
npx skills add dxbh0517/skill-feature-audit

# 2. hub installer
git clone https://github.com/dxbh0517/dxbh-skills && ./dxbh-skills/install.sh feature-audit

# 3. manual clone + symlink (pick your harness's skills folder)
git clone https://github.com/dxbh0517/skill-feature-audit
ln -s "$PWD/skill-feature-audit/skills/feature-audit" ~/.claude/skills/feature-audit
#   or ~/.agents/skills, ~/.cursor/skills, ~/.codex/skills
```

## Use it

Say things like:

- "re-evaluate all the features"
- "make sure each feature is working as intended"
- "audit the app" / "check everything works" / "what's broken"
- "no recommendations and the stats page no longer loads" (several features failing quietly)

Not for: reviewing a PR, debugging one known bug, layout checks across screen sizes
(see `responsive-qa`), visual polish (`design-pass`), or security/SEO audits.

## The inventory script

```sh
python3 skills/feature-audit/scripts/inventory.py path/to/app            # Markdown
python3 skills/feature-audit/scripts/inventory.py path/to/app --json
python3 skills/feature-audit/scripts/inventory.py path/to/app --diff old/inventory.json
```

Detects Next.js (app and pages routers), Astro, SvelteKit, Remix / React Router flat
routes, Express / Hono / Fastify / FastAPI / NestJS handlers, `vercel.json` crons and
queue workers, and Prisma / SQL / Drizzle tables. `--diff` accepts a previous `--json`
output or a previous audit Markdown file that contains the inventory, and lists what was
added, removed, or changed methods.

## Requirements

- Python 3.8+ (standard library only).
- A browser the agent can drive for UI checks: T3 Code preview tools, Playwright, or
  the harness's browser.
- Optional: `signalbox` or harness subagents to audit areas in parallel; `responsive-qa`
  and `ship` for follow-up.

## Privacy

- The inventory script only reads files; it runs nothing, makes no network calls, and
  never prints environment values.
- The audit file goes to the harness scratchpad or `${TMPDIR:-/tmp}/feature-audit/` by
  default. It lands in your repo (`docs/feature-audit.md`) only if you ask.
- Data checks are read-only SQL. The skill never writes to production data and asks
  before anything that sends email, charges money, or posts publicly.

## Development

```sh
python3 tools/check_skill.py
python3 -m unittest discover -s tests
```

## License

MIT
