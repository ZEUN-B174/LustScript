"""Regression tests for web/runtime/web_runner.py and web/build.py (v3.0.0)."""

from __future__ import annotations

import json
import re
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

import lustscript  # noqa: E402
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

    def test_examples_single_thread_mode(self) -> None:
        hello_code = (REPO_ROOT / "hello.ah").read_text(encoding="utf-8-sig")
        res, events = self._run_code({"hello.ah": hello_code}, entry="hello.ah")
        self.assertTrue(res["ok"], res.get("fullError"))
        self.assertEqual([e["text"] for e in events if e["kind"] == "moan"], ["Hello, World!"])

        hw_code = (REPO_ROOT / "hello_world.ah").read_text(encoding="utf-8-sig")
        res_hw, events_hw = self._run_code({"hello_world.ah": hw_code}, entry="hello_world.ah", debug=False)
        self.assertTrue(res_hw["ok"], res_hw.get("fullError"))
        self.assertEqual([e["text"] for e in events_hw if e["kind"] == "moan"], ["Hello, World!"])
        self.assertFalse(any(e["kind"] == "whisper" for e in events_hw))
        self.assertTrue(any(e["kind"] == "whimper" for e in events_hw))
        self.assertEqual(len(res_hw["inspector"]["workers"]), 2)
        self.assertTrue(all(w["status"] == "satisfied" for w in res_hw["inspector"]["workers"]))

        demo_code = (REPO_ROOT / "demo.ah").read_text(encoding="utf-8-sig")
        res_demo, events_demo = self._run_code({"demo.ah": demo_code}, entry="demo.ah")
        self.assertTrue(res_demo["ok"], res_demo.get("fullError"))
        self.assertFalse(any(e["kind"] == "warning" for e in events_demo))

        trial_code = (REPO_ROOT / "velvet_trial.ah").read_text(encoding="utf-8-sig")
        res_trial, events_trial = self._run_code(
            {"velvet_trial.ah": trial_code},
            entry="velvet_trial.ah",
            inputs=["아리하", "1", "2", "3", "4", "safeword"],
        )
        self.assertTrue(res_trial["ok"], res_trial.get("fullError"))
        self.assertTrue(any("시련 결과 및 결산" in e.get("text", "") for e in events_trial if e["kind"] == "moan"))

    def test_multifile_invite_locked_and_concurrency_inspector(self) -> None:
        files = {
            "helper.ah": (
                "chastity TAG = 'Velvet'\n"
                "locked touch secret = 'hidden'\n"
                "position greet(name) { climax m'[{TAG}] {name}' }\n"
            ),
            "main.ah": (
                "invite './helper.ah' as h\n"
                "from './helper.ah' invite greet\n"
                "invite 'std/chamber' as ch\n"
                "foreplay {\n"
                "  touch lock = cuffs()\n"
                "  touch p = partner('solo', one_night(x) -> greet(x), 'Aria')\n"
                "  touch pool = orgy(['Luna', 'Sera'])\n"
                "  touch box = [0]\n"
                "  caress i in 1 all_the_way 3 {\n"
                "    pool.dispatch(one_night(v) -> {\n"
                "      lock.tie_up(1.0)\n"
                "      beg { box[0] += v } soothe { lock.untie() }\n"
                "      climax v * 10\n"
                "    }, i)\n"
                "  }\n"
                "  moan(ch.bed(), p.finish(), pool.finish(), box[0], h.TAG)\n"
                "} aftercare\n"
            ),
        }
        res, events = self._run_code(files, entry="main.ah")
        self.assertTrue(res["ok"], res.get("fullError"))
        moans = [e["text"] for e in events if e["kind"] == "moan"]
        self.assertEqual(moans, ["web [Velvet] Aria [10, 20, 30] 6 Velvet"])

        ins = res["inspector"]
        self.assertEqual(ins["safewords"]["version"], lustscript.__version__)
        self.assertEqual(ins["safewords"]["platform"], "web")
        self.assertEqual(len(ins["workers"]), 2)
        self.assertEqual([w["kind"] for w in ins["workers"]], ["partner", "orgy"])
        global_names = {g["name"] for g in ins["globals"]}
        self.assertIn("pool", global_names)
        self.assertIn("box", global_names)

        bad_files = {
            "helper.ah": files["helper.ah"],
            "main.ah": "invite './helper.ah' as h\nmoan(h.secret)\n",
        }
        res_bad, events_bad = self._run_code(bad_files, entry="main.ah")
        self.assertFalse(res_bad["ok"])
        self.assertEqual(res_bad["errorType"], "BoundaryViolationError")
        self.assertEqual(res_bad["file"], "main.ah")
        self.assertEqual(res_bad["line"], 2)
        self.assertTrue(any(e["kind"] == "error" and e.get("file") == "main.ah" for e in events_bad))

        helper_err_files = {
            "helper.ah": "position boom() {\n    spank 'boom'\n}\n",
            "main.ah": "invite './helper.ah' as h\nh.boom()\n",
        }
        res_helper_err, events_helper_err = self._run_code(helper_err_files, entry="main.ah")
        self.assertFalse(res_helper_err["ok"])
        self.assertEqual(res_helper_err["errorType"], "SpankError")
        self.assertEqual(res_helper_err["file"], "helper.ah")
        self.assertEqual(res_helper_err["line"], 2)
        self.assertTrue(any(e["kind"] == "error" and e.get("file") == "helper.ah" for e in events_helper_err))

        blind_files = {
            "main.ah": "@blindfold\nposition hidden() {\n    spank 'secret'\n}\nhidden()\n",
        }
        res_blind, events_blind = self._run_code(blind_files, entry="main.ah")
        self.assertFalse(res_blind["ok"])
        self.assertEqual(res_blind["errorType"], "BlindfoldedError")
        self.assertIsNone(res_blind["file"])
        self.assertIsNone(res_blind["line"])
        self.assertTrue(any(e["kind"] == "error" and e.get("file") is None for e in events_blind))

    def test_warnings_errors_and_retreat_exit_code(self) -> None:
        res_w, events_w = self._run_code({"main.ah": "foreplay { moan(1) }\n"})
        self.assertTrue(res_w["ok"])
        self.assertTrue(any(e["kind"] == "warning" and e["name"] == "NoAftercareWarning" for e in events_w))

        res_e, _ = self._run_code({"main.ah": "touch x = 1\ntouch y = x + 'a'\n"})
        self.assertFalse(res_e["ok"])
        self.assertEqual(res_e["errorType"], "LustTypeError")
        self.assertEqual(res_e["line"], 2)

        res_exit, _ = self._run_code({"main.ah": "invite 'std/chamber' as ch\nch.retreat(5)\n"})
        self.assertTrue(res_exit["ok"])
        self.assertEqual(res_exit["exitCode"], 5)

    def test_repl_multiline_eval_and_reset(self) -> None:
        events: list[dict] = []
        with tempfile.TemporaryDirectory() as tmp:
            rt = web_runner.WebRuntime(workspace_root=tmp, emit_fn=events.append, single_thread=True)

            r1 = json.loads(rt.repl_eval("touch x = 20"))
            self.assertTrue(r1["ok"])
            self.assertFalse(r1["needsMore"])

            r2 = json.loads(rt.repl_eval("x + 22"))
            self.assertTrue(r2["ok"])
            self.assertEqual(r2["value"], "42")
            self.assertEqual(r2["valueType"], "Number")

            r3 = json.loads(rt.repl_eval("position add1(n) {"))
            self.assertTrue(r3["ok"])
            self.assertTrue(r3["needsMore"])

            r4 = json.loads(rt.repl_eval("climax n + 1\n}"))
            self.assertTrue(r4["ok"])
            self.assertFalse(r4["needsMore"])

            r5 = json.loads(rt.repl_eval("add1(x)"))
            self.assertEqual(r5["value"], "21")

            nested_files = json.dumps(
                {
                    "main.ah": "moan(1)\n",
                    "lib/helper.ah": "position boom() {\n    spank 'boom'\n}\n",
                }
            )
            r_inv = json.loads(rt.repl_eval('invite "./lib/helper.ah" as h', files_json=nested_files))
            self.assertTrue(r_inv["ok"])

            events.clear()
            r_err = json.loads(rt.repl_eval("h.boom()"))
            self.assertFalse(r_err["ok"])
            self.assertEqual(r_err["errorType"], "SpankError")
            self.assertEqual(r_err["file"], "lib/helper.ah")
            self.assertEqual(r_err["line"], 2)
            self.assertTrue(any(e["kind"] == "error" and e.get("file") == "lib/helper.ah" for e in events))

            r_reset = json.loads(rt.repl_eval(".reset"))
            self.assertTrue(r_reset["ok"])
            self.assertEqual(r_reset["inspector"]["globals"], [])

    def test_build_site_v3_artifacts_and_examples_syntax(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dist = web_build.build_site(Path(tmp) / "dist", quiet=True)
            self.assertTrue((dist / "index.html").is_file())
            self.assertTrue((dist / "llms.txt").is_file())
            self.assertTrue((dist / "search-index.json").is_file())
            self.assertTrue((dist / "assets" / "velvet.css").is_file())
            self.assertTrue((dist / "playground" / "playground.css").is_file())
            self.assertTrue((dist / "playground" / "runtime" / "web_runner.py").is_file())
            self.assertTrue((dist / "playground" / "runtime" / "manifest.json").is_file())
            manifest = json.loads((dist / "playground" / "runtime" / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["version"], lustscript.__version__)
            self.assertEqual(len(manifest["files"]), 10)
            self.assertFalse((dist / "playground" / "runtime" / "LustScript.py").exists())

            pkg_dir = dist / "playground" / "runtime" / "lustscript"
            self.assertTrue(pkg_dir.is_dir())
            py_files = sorted(p.name for p in pkg_dir.glob("*.py"))
            self.assertEqual(len(py_files), 10)
            self.assertIn("interpreter.py", py_files)

            for slug in (
                "01-basics",
                "02-control-and-functions",
                "03-collections-and-strings",
                "04-oop",
                "05-advanced-runtime",
                "06-modules-and-stdlib",
                "07-errors-and-repl",
                "vscode-extension",
            ):
                self.assertTrue((dist / "docs" / f"{slug}.html").is_file(), slug)

            for math_slug in (
                "02-control-and-functions",
                "03-collections-and-strings",
                "06-modules-and-stdlib",
            ):
                doc_html = (dist / "docs" / f"{math_slug}.html").read_text(encoding="utf-8")
                self.assertIn('<span class="math">', doc_html, math_slug)
                article_m = re.search(r'<article class="markdown-body">(.*?)</article>', doc_html, re.S)
                self.assertIsNotNone(article_m, math_slug)
                prose = re.sub(r"<pre><code>.*?</code></pre>|<code>.*?</code>", "", article_m.group(1), flags=re.S)
                self.assertEqual(re.findall(r"\$[^$\n<>]{1,40}\$", prose), [], math_slug)

            examples_js = (dist / "playground" / "examples.js").read_text(encoding="utf-8")
            prefix = "window.LUSTSCRIPT_EXAMPLES = "
            start = examples_js.index(prefix) + len(prefix)
            presets = json.loads(examples_js[start:].rstrip().rstrip(";"))
            for key, preset in presets.items():
                for fname, src in preset["files"].items():
                    lustscript.check_syntax(src)
                    self.assertTrue(fname.endswith(".ah"), (key, fname))


if __name__ == "__main__":
    unittest.main()
