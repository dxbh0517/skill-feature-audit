"""Fixture-app tests for skills/feature-audit/scripts/inventory.py (stdlib only, no network)."""
import contextlib
import importlib.util
import io
import json
import os
import tempfile
import textwrap
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "feature-audit" / "scripts" / "inventory.py"
spec = importlib.util.spec_from_file_location("inventory", SCRIPT)
inventory = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inventory)


def make_app(files):
    tmp = tempfile.TemporaryDirectory()
    for rel, body in files.items():
        p = Path(tmp.name, rel)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(textwrap.dedent(body))
    return tmp


class Base(unittest.TestCase):
    files = {}

    @classmethod
    def setUpClass(cls):
        cls.tmp = make_app(cls.files)
        cls.inv = inventory.scan(cls.tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def pages(self):
        return {r["route"] for r in self.inv["pages"]}

    def api(self):
        return {r["route"]: r["methods"] for r in self.inv["api"]}

    def tables(self):
        return [t["table"] for t in self.inv["tables"]]

    def jobs(self):
        return {j["job"]: j["source"] for j in self.inv["jobs"]}


class NextAppRouter(Base):
    files = {
        "next.config.mjs": "export default {}",
        "app/page.tsx": "export default function Home() {}",
        "app/(marketing)/about/page.tsx": "export default function About() {}",
        "app/blog/[slug]/page.tsx": "export default function Post() {}",
        "app/shop/[...parts]/page.tsx": "export default function Shop() {}",
        "app/@modal/login/page.tsx": "export default function M() {}",
        "app/_components/page.tsx": "export default function Private() {}",
        "app/(.photo)/page.tsx": "export default function Photo() {}",
        "app/dashboard/layout.tsx": "export default function L() {}",
        "app/api/users/[id]/route.ts": """
            export async function GET() {}
            export const DELETE = async () => {}
        """,
        "app/api/auth/[...nextauth]/route.ts": """
            const handler = NextAuth({})
            export { handler as GET, handler as POST }
        """,
        "src/lib/api.ts": """
            import axios from 'axios'
            const api = axios.create({})
            export const getUser = () => api.get('/users/me')
        """,
    }

    def test_pages(self):
        self.assertEqual(self.pages(), {"/", "/about", "/blog/[slug]", "/shop/[...parts]", "/login"})

    def test_route_handlers_and_methods(self):
        api = self.api()
        self.assertEqual(api["/api/users/[id]"], ["DELETE", "GET"])
        self.assertEqual(api["/api/auth/[...nextauth]"], ["GET", "POST"])

    def test_intercept_group_is_root(self):
        entry = [r for r in self.inv["pages"] if r["file"] == os.path.join("app", "(.photo)", "page.tsx")]
        self.assertEqual([r["route"] for r in entry], ["/"])

    def test_axios_client_calls_are_not_endpoints(self):
        self.assertNotIn("/users/me", self.api())

    def test_framework(self):
        self.assertEqual(self.inv["frameworks"], ["Next.js app router"])


class NextPagesRouter(Base):
    files = {
        "pages/index.tsx": "export default function I() {}",
        "pages/_app.tsx": "export default function A() {}",
        "pages/blog/[slug].tsx": "export default function P() {}",
        "pages/api/hello.ts": """
            export default function handler(req, res) {
              if (req.method === 'POST') return res.json({})
              res.json({})
            }
        """,
        "pages/api/users/[id].ts": """
            export default function handler(req, res) {
              switch (req.method) { case 'GET': break; case "PUT": break }
            }
        """,
        "src/components/pages/Card.tsx": "export default function C() {}",
        "e2e/pages/LoginPage.ts": "export class LoginPage {}",
        "pages/test/index.tsx": "export default function T() {}",
    }

    def test_pages(self):
        self.assertEqual(self.pages(), {"/", "/blog/[slug]", "/test"})

    def test_api(self):
        api = self.api()
        self.assertEqual(set(api), {"/api/hello", "/api/users/[id]"})
        self.assertEqual(api["/api/hello"], ["POST"])
        self.assertEqual(api["/api/users/[id]"], ["GET", "PUT"])

    def test_framework(self):
        self.assertEqual(self.inv["frameworks"], ["Next.js pages router"])


class Astro(Base):
    files = {
        "astro.config.mjs": "export default {}",
        "src/pages/index.astro": "---\n---",
        "src/pages/blog/[slug].astro": "---\n---",
        "src/pages/rss.xml.ts": "export async function GET() {}",
        "src/pages/api/subscribe.ts": "export const POST = async () => {}",
    }

    def test_pages_and_endpoints(self):
        self.assertEqual(self.pages(), {"/", "/blog/[slug]"})
        self.assertEqual(self.api(), {"/rss.xml": ["GET"], "/api/subscribe": ["POST"]})

    def test_framework_not_mislabelled_as_next(self):
        self.assertEqual(self.inv["frameworks"], ["Astro"])


class SvelteKit(Base):
    files = {
        "svelte.config.js": "export default {}",
        "src/routes/+page.svelte": "<h1>home</h1>",
        "src/routes/+layout.svelte": "<slot />",
        "src/routes/(app)/settings/+page.svelte": "",
        "src/routes/blog/[slug]/+page.svelte": "",
        "src/routes/blog/[slug]/+page.server.ts": "export async function load() {}",
        "src/routes/blog/[slug]/+page.ts": "export async function load() {}",
        "src/routes/api/items/+server.ts": "export async function GET() {}\nexport const POST = async () => {}",
    }

    def test_pages_once_each(self):
        routes = [r["route"] for r in self.inv["pages"]]
        self.assertEqual(sorted(routes), ["/", "/blog/[slug]", "/settings"])

    def test_server_endpoint(self):
        self.assertEqual(self.api(), {"/api/items": ["GET", "POST"]})

    def test_framework(self):
        self.assertEqual(self.inv["frameworks"], ["SvelteKit"])


class RemixFlatRoutes(Base):
    files = {
        "app/root.tsx": "export default function Root() {}",
        "app/routes/_index.tsx": "export default function I() {}",
        "app/routes/about.tsx": "export default function A() {}",
        "app/routes/users.$id.tsx": "export default function U() {}",
        "app/routes/users_.$id.edit.tsx": "export default function E() {}",
        "app/routes/_auth.login.tsx": "export default function L() {}",
        "app/routes/files.$.tsx": "export default function F() {}",
        "app/routes/settings.profile/route.tsx": "export default function P() {}",
        "app/routes/settings.profile/form.tsx": "export function Form() {}",
        "app/routes/api.health.ts": "export async function loader() {}\nexport async function action() {}",
    }

    def test_pages(self):
        self.assertEqual(self.pages(), {"/", "/about", "/users/:id", "/users/:id/edit", "/login",
                                        "/files/*", "/settings/profile"})

    def test_resource_route_is_api(self):
        self.assertEqual(self.api(), {"/api/health": ["GET", "POST"]})

    def test_folder_route_not_seen_as_next_route_handler(self):
        self.assertNotIn("/settings.profile", self.api())
        self.assertEqual(self.inv["frameworks"], ["Remix / React Router"])


class NextAppRoutesFolder(Base):
    files = {
        "next.config.js": "module.exports = {}",
        "app/routes/page.tsx": "export default function R() {}",
        "app/routes/route.ts": "export async function GET() {}",
    }

    def test_next_handles_app_routes(self):
        self.assertEqual(self.pages(), {"/routes"})
        self.assertEqual(self.api(), {"/routes": ["GET"]})
        self.assertNotIn("Remix / React Router", self.inv["frameworks"])


class RemixWithPackageJson(Base):
    files = {
        "next.config.js": "module.exports = {}",
        "package.json": '{"dependencies": {"@remix-run/react": "2"}}',
        "app/routes/about.tsx": "export default function A() {}",
    }

    def test_remix_deps_win(self):
        self.assertEqual(self.pages(), {"/about"})
        self.assertIn("Remix / React Router", self.inv["frameworks"])


class DeepConfig(unittest.TestCase):
    def test_config_found_at_depth(self):
        tmp = make_app({"packages/foo/apps/web/next.config.mjs": "export default {}"})
        try:
            self.assertIn("Next.js", inventory.config_frameworks(tmp.name))
        finally:
            tmp.cleanup()


class ServerHandlers(Base):
    files = {
        "src/express.ts": """
            const app = express()
            app.get('/users', list)
            app.post('/users', create)
            router.delete("/users/:id", remove)
        """,
        "src/hono.ts": """
            const app = new Hono()
            app.get('/health', (c) => c.text('ok'))
        """,
        "src/fastify.ts": """
            fastify.get('/items', async () => [])
            fastify.route({ method: ['PUT', 'PATCH'], url: '/items/:id', handler })
            server.route({ url: '/orders', method: 'POST', handler })
        """,
        "src/express.test.ts": "app.get('/from-test', x)",
    }

    def test_routes_and_merged_methods(self):
        api = self.api()
        self.assertEqual(api["/users"], ["GET", "POST"])
        self.assertEqual(api["/users/:id"], ["DELETE"])
        self.assertEqual(api["/health"], ["GET"])
        self.assertEqual(api["/items"], ["GET"])
        self.assertEqual(api["/items/:id"], ["PATCH", "PUT"])
        self.assertEqual(api["/orders"], ["POST"])

    def test_test_files_ignored(self):
        self.assertNotIn("/from-test", self.api())


class JobsAndSchema(Base):
    files = {
        "vercel.json": json.dumps({"crons": [{"path": "/api/cron/digest", "schedule": "0 8 * * *"}]}),
        "src/workers/email.ts": """
            import { Worker } from 'bullmq'
            new Worker('emails', async (job) => send(job.data))
        """,
        "src/workers/web.ts": "const w = new Worker(new URL('./x.js', import.meta.url))",
        "prisma/schema.prisma": """
            datasource db { provider = "postgresql" }
            model User {
              id Int @id
            }
            model Post {
              id Int @id
            }
        """,
        "src/db/schema.ts": """
            export const recs = pgTable('recommendations', {})
            export const alerts = sqliteTable("price_alerts", {})
        """,
    }

    def test_jobs(self):
        jobs = self.jobs()
        self.assertEqual(jobs["/api/cron/digest"], "vercel cron 0 8 * * *")
        self.assertEqual(jobs["email"], "code")
        self.assertNotIn("web", jobs)  # browser Web Worker, not a queue

    def test_orm_tables(self):
        self.assertEqual(sorted(self.tables()), ["Post", "User", "price_alerts", "recommendations"])


class RawSql(Base):
    files = {
        "db/001_init.sql": """
            CREATE TABLE users (id int);
            create table if not exists "public"."orders" (id int);
            CREATE TABLE `audit_log` (id int);
            CREATE UNLOGGED TABLE cache_rows (k text);
        """,
        "db/002_more.sql": "CREATE TABLE users (id int);",
    }

    def test_sql_tables(self):
        self.assertEqual(self.tables(), ["users", "orders", "audit_log", "cache_rows"])


class Diff(unittest.TestCase):
    def setUp(self):
        self.old = make_app({
            "app/page.tsx": "export default function H() {}",
            "app/stats/page.tsx": "export default function S() {}",
            "app/api/recs/route.ts": "export async function GET() {}",
            "prisma/schema.prisma": "model User {\n}\n",
        })
        self.new = make_app({
            "app/page.tsx": "export default function H() {}",
            "app/alerts/page.tsx": "export default function A() {}",
            "app/api/recs/route.ts": "export async function GET() {}\nexport async function POST() {}",
            "prisma/schema.prisma": "model User {\n}\nmodel Alert {\n}\n",
        })
        self.out = tempfile.TemporaryDirectory()

    def tearDown(self):
        for t in (self.old, self.new, self.out):
            t.cleanup()

    def run_main(self, *argv):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = inventory.main(list(argv))
        return code, buf.getvalue()

    def check(self, d):
        self.assertEqual({(r["kind"], r["item"]) for r in d["added"]}, {("page", "/alerts"), ("table", "Alert")})
        self.assertEqual({(r["kind"], r["item"]) for r in d["removed"]}, {("page", "/stats")})
        self.assertEqual(d["changed"], [{"kind": "api", "item": "/api/recs", "before": ["GET"], "after": ["GET", "POST"]}])

    def test_diff_against_json(self):
        prev = Path(self.out.name, "inventory.json")
        prev.write_text(json.dumps(inventory.scan(self.old.name)))
        code, out = self.run_main(self.new.name, "--json", "--diff", str(prev))
        self.assertEqual(code, 0)
        self.check(json.loads(out)["diff"])

    def test_diff_against_audit_markdown(self):
        prev = Path(self.out.name, "feature-audit.md")
        prev.write_text("# Feature audit\n\n| Feature | Status |\n| --- | --- |\n| Stats | pass |\n\n"
                        "## Inventory\n\n" + inventory.markdown(inventory.scan(self.old.name)).replace("## ", "### "))
        code, out = self.run_main(self.new.name, "--json", "--diff", str(prev))
        self.assertEqual(code, 0)
        self.check(json.loads(out)["diff"])
        code, md = self.run_main(self.new.name, "--diff", str(prev))
        self.assertIn("## Changes since feature-audit.md", md)
        self.assertIn("| removed | page | `/stats` |", md)

    def test_diff_missing_inventory(self):
        prev = Path(self.out.name, "notes.md")
        prev.write_text("nothing here\n")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code, _ = self.run_main(self.new.name, "--diff", str(prev))
        self.assertEqual(code, 2)
        self.assertIn("no inventory found", err.getvalue())


class Cli(unittest.TestCase):
    def test_bad_dir(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(inventory.main([os.path.join(tempfile.gettempdir(), "nope-xyz-404")]), 2)


if __name__ == "__main__":
    unittest.main()
