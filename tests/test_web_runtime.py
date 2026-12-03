"""Regression tests for web/runtime/web_runner.py and web/build.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
WEB_RUNTIME_DIR = REPO_ROOT / "web" / "runtime"
WEB_DIR = REPO_ROOT / "web"

for p in (str(REPO_ROOT), str(WEB_RUNTIME_DIR), str(WEB_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

import LustScript  # noqa: E402
import build as web_build  # noqa: E402
import web_runner  # noqa: E402


class TestWebRuntime(unittest.TestCase):
    def _run_code(
        self,
        files: dict[str, str],
        entry: str = "main.ah",
        debug: bool = True,
        inputs: list[str] | None = None,
    ) -> tuple[dict, list[dict]]:
        events: list[dict] = []
        it = iter(inputs or [])
        with tempfile.TemporaryDirectory() as tmp:
            rt = web_runner.WebRuntime(
                workspace_root=tmp,
                emit_fn=events.append,
                swallow_fn=lambda _prompt: next(it, ""),
                sleep_fn=lambda _s: None,
                single_thread=True,
            )
            res = json.loads(rt.run_workspace(json.dumps(files), entry, debug))
        return res, events

    def test_hello_world_single_thread_emscripten_mode(self) -> None:
        code = (REPO_ROOT / "hello_world.ah").read_text(encoding="utf-8-sig")
        res, events = self._run_code({"main.ah": code})
        self.assertTrue(res["ok"], res.get("fullError"))
        self.assertEqual(res["inspector"]["heap"]["leakedCount"], 0)
        self.assertEqual(res["inspector"]["heap"]["freed"], ["0x1000"])
        self.assertEqual(len(res["inspector"]["promises"]), 3)
        self.assertTrue(all(p["status"] == "satisfied" for p in res["inspector"]["promises"]))
        moans = [e["text"] for e in events if e["kind"] == "moan"]
        self.assertEqual(moans, ["Hello, World!"])

    def test_multifile_invite_and_orgy_and_cuffs(self) -> None:
        files = {
            "helper.ah": (
                "chastity FACTOR = 3\n"
                "position triple(x) { climax x * FACTOR }\n"
            ),
            "main.ah": (
                'from "./helper.ah" invite triple\n'
                "foreplay {\n"
                "    touch pool = orgy(2)\n"
                "    moan(pool fits Orgy, taste(pool))\n"
                "    pool.dispatch(triple, 4)\n"
                "    pool.dispatch(triple, 7)\n"
                "    moan(pool.finish())\n"
                "    touch lk = cuffs()\n"
                "    lk.tie_up()\n"
                "    beg { lk.tie_up() } punish (TangledBondageError as e) { whimper(e) }\n"
                "    lk.untie()\n"
                "} aftercare\n"
            ),
        }
        res, events = self._run_code(files)
        self.assertTrue(res["ok"], res.get("fullError"))
        moans = [e["text"] for e in events if e["kind"] == "moan"]
        self.assertEqual(moans, ["hard Orgy", "[12, 21]"])
        self.assertTrue(any(e["kind"] == "whimper" for e in events))

    def test_heap_leak_warning_and_inspector(self) -> None:
        code = (
            "foreplay {\n"
            "    raw {\n"
            '        touch p = stretch("unfreed")\n'
            "        moan(yank(p))\n"
            "    }\n"
            "} aftercare\n"
        )
        res, events = self._run_code({"main.ah": code})
        self.assertTrue(res["ok"])
        self.assertEqual(res["inspector"]["heap"]["leakedCount"], 1)
        self.assertEqual(res["inspector"]["heap"]["active"][0]["addr"], "0x1000")
        self.assertTrue(
            any(e["kind"] == "warning" and e["name"] == "StickyLeakWarning" for e in events)
        )

    def test_repl_multiline_and_expr_value(self) -> None:
        events: list[dict] = []
        with tempfile.TemporaryDirectory() as tmp:
            rt = web_runner.WebRuntime(
                workspace_root=tmp,
                emit_fn=events.append,
                sleep_fn=lambda _s: None,
                single_thread=True,
            )
            r1 = json.loads(rt.repl_eval("position add(a, b) {"))
            self.assertTrue(r1["needsMore"])
            r2 = json.loads(rt.repl_eval("    climax a + b"))
            self.assertTrue(r2["needsMore"])
            r3 = json.loads(rt.repl_eval("}"))
            self.assertFalse(r3["needsMore"])
            self.assertTrue(r3["ok"])
            r4 = json.loads(rt.repl_eval("add(19, 23)"))
            self.assertEqual(r4["value"], "42")
            self.assertEqual(r4["valueType"], "Number")

    def test_quiet_hides_whisper(self) -> None:
        code = 'foreplay { whisper("secret"); moan("visible") } aftercare\n'
        res, events = self._run_code({"main.ah": code}, debug=False)
        self.assertTrue(res["ok"])
        self.assertFalse(any(e["kind"] == "whisper" for e in events))
        self.assertEqual([e["text"] for e in events if e["kind"] == "moan"], ["visible"])

    def test_async_promise_on_ruin_single_thread(self) -> None:
        code = (
            "crave position risky(flag) {\n"
            "    tease (flag) { spank \"boom\" }\n"
            "    climax \"ok\"\n"
            "}\n"
            "foreplay {\n"
            '    touch recovered = kneel risky(hard).on_ruin(one_night(e) -> "saved:" + e)\n'
            "    moan(recovered)\n"
            "} aftercare\n"
        )
        res, events = self._run_code({"main.ah": code})
        self.assertTrue(res["ok"], res.get("fullError"))
        moans = [e["text"] for e in events if e["kind"] == "moan"]
        self.assertEqual(len(moans), 1)
        self.assertIn("saved:", moans[0])
        self.assertIn("boom", moans[0])
        statuses = [p["status"] for p in res["inspector"]["promises"]]
        self.assertEqual(statuses, ["ruined", "satisfied"])

    def test_velvet_trial_end_to_end(self) -> None:
        code = (REPO_ROOT / "velvet_trial.ah").read_text(encoding="utf-8-sig")
        res, events = self._run_code(
            {"main.ah": code},
            inputs=["테스터", "1", "2", "3", "1", "2", "1", "1", "1", "1"],
        )
        self.assertTrue(res["ok"], res.get("fullError"))
        self.assertEqual(res["inspector"]["heap"]["leakedCount"], 0)
        self.assertGreater(len(events), 20)


class TestWebBuild(unittest.TestCase):
    def test_static_site_build_outputs_and_links(self) -> None:
        web_build.build_site()
        dist = web_build.DIST_ROOT
        expected = [
            dist / ".nojekyll",
            dist / "index.html",
            dist / "search-index.json",
            dist / "assets" / "velvet.css",
            dist / "assets" / "docs.js",
            dist / "assets" / "lustscript-dark.svg",
            dist / "docs" / "01-basics.html",
            dist / "docs" / "07-errors-and-repl.html",
            dist / "playground" / "index.html",
            dist / "playground" / "app.js",
            dist / "playground" / "worker.js",
            dist / "playground" / "coi-serviceworker.js",
            dist / "playground" / "monaco-lustscript.js",
            dist / "playground" / "examples.js",
            dist / "playground" / "vendor" / "lustscript-lang.js",
            dist / "playground" / "runtime" / "LustScript.py",
            dist / "playground" / "runtime" / "web_runner.py",
        ]
        for path in expected:
            self.assertTrue(path.is_file(), f"Missing build artifact: {path}")

        basics_html = (dist / "docs" / "01-basics.html").read_text(encoding="utf-8")
        self.assertIn('data-action="run-code"', basics_html)
        self.assertIn('class="tok-kw-struct"', basics_html)
        self.assertIn('02-control-and-functions.html#6-예외-처리-beg--punish--soothe--spank', basics_html)

        ctrl_html = (dist / "docs" / "02-control-and-functions.html").read_text(encoding="utf-8")
        self.assertIn('id="6-예외-처리-beg--punish--soothe--spank"', ctrl_html)

        index_html = (dist / "index.html").read_text(encoding="utf-8")
        self.assertIn("<code>`안녕 ${x}`</code>", index_html)
        self.assertIn("><code>hello.ah</code></a>", index_html)

        for html_file in dist.rglob("*.html"):
            content = html_file.read_text(encoding="utf-8")
            self.assertNotIn("\x00PH", content, f"Leaked placeholder in {html_file}")

        search_items = json.loads((dist / "search-index.json").read_text(encoding="utf-8"))
        self.assertGreater(len(search_items), 30)


if __name__ == "__main__":
    unittest.main()
