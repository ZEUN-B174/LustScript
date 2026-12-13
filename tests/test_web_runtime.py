"""Regression tests for web/runtime/web_runner.py and web/build.py."""

from __future__ import annotations

import json
import shutil
import subprocess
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

try:
    import LustScript  # noqa: E402
    import build as web_build  # noqa: E402
    import web_runner  # noqa: E402
except ImportError as exc:
    raise unittest.SkipTest(f"web_runner.py v3.0 이식 대기 (3단계): {exc}") from exc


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

    def test_partner_single_thread_emscripten_mode(self) -> None:
        code = (
            "@gag\n"
            "position launch_quiet() {\n"
            '    touch gp = partner("Quiet", one_night() -> {\n'
            '        moan("hidden")\n'
            '        climax "ok"\n'
            "    })\n"
            "    climax gp.finish()\n"
            "}\n"
            "foreplay {\n"
            '    touch p1 = partner("Luna", one_night(a, b) -> a + b, 19, 23)\n'
            "    touch p2 = partner(one_night(x) -> x * 2, 11)\n"
            "    moan(p1.name, p2.name, p1 fits Partner, taste(p1), taste(partner), p1.is_active())\n"
            '    touch res = kneel [p1, p2, "raw"]\n'
            "    moan(res, p1.status, p1.is_satisfied(), p1.finish(), launch_quiet())\n"
            '    touch bad = partner("Boom", one_night() -> { spank "err" })\n'
            "    touch caught = soft\n"
            "    beg { bad.finish() } punish (SpankError as e) { caught = hard }\n"
            "    touch self_p = dry\n"
            '    self_p = partner("Loop", one_night() -> { climax self_p.finish() })\n'
            "    touch self_dl = soft\n"
            "    beg { self_p.finish() } punish (TangledBondageError as e) { self_dl = hard }\n"
            "    moan(caught, bad.is_ruined(), self_dl)\n"
            "} aftercare\n"
        )
        res, events = self._run_code({"main.ah": code})
        self.assertTrue(res["ok"], res.get("fullError"))
        moans = [e["text"] for e in events if e["kind"] == "moan"]
        self.assertEqual(
            moans,
            [
                "Luna partner-1 hard Partner Position hard",
                "[42, 22, raw] satisfied hard 42 ok",
                "hard hard hard",
            ],
        )

    def test_orgy_partner_pool_single_thread_emscripten_mode(self) -> None:
        code = (
            "foreplay {\n"
            '    touch pool = orgy(["Luna", "Aria"])\n'
            "    touch runs = 0\n"
            "    touch j1 = pool.dispatch(one_night(x) -> {\n"
            "        runs harder\n"
            "        climax x + 10\n"
            "    }, 5)\n"
            "    touch j2 = pool.dispatch(one_night(x) -> x * 2, 11)\n"
            "    touch ch = j1.then(one_night(v) -> v * 10)\n"
            "    touch first = kneel j1\n"
            "    touch all_res = kneel pool\n"
            "    moan(pool.partners, pool.depth(), j1 fits Promise, first, runs, all_res, kneel ch)\n"
            '    touch bad_pool = orgy(["Loop"])\n'
            "    bad_pool.dispatch(one_night() -> { climax bad_pool.finish() })\n"
            "    touch self_dl = soft\n"
            "    beg { bad_pool.finish() } punish (TangledBondageError as e) { self_dl = hard }\n"
            "    moan(self_dl)\n"
            "} aftercare\n"
        )
        res, events = self._run_code({"main.ah": code})
        self.assertTrue(res["ok"], res.get("fullError"))
        moans = [e["text"] for e in events if e["kind"] == "moan"]
        self.assertEqual(
            moans,
            [
                "[Luna, Aria] 2 hard 15 1 [15, 22] 150",
                "hard",
            ],
        )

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

    def test_output_channels_swallow_prompt_repl_reset_and_recursion(self) -> None:
        code = (
            'foreplay {\n'
            '    moan("[whisper] user-msg")\n'
            '    moan("[maid] user-maid")\n'
            '    whisper("real-whisper")\n'
            '    maid()\n'
            '    moan(swallow(0))\n'
            '} aftercare\n'
        )
        prompts: list[str] = []
        events: list[dict] = []
        with tempfile.TemporaryDirectory() as tmp:
            rt = web_runner.WebRuntime(
                workspace_root=tmp,
                emit_fn=events.append,
                swallow_fn=lambda p: (prompts.append(p) or "in"),
                sleep_fn=lambda _s: None,
                single_thread=True,
            )
            res = json.loads(rt.run_workspace(json.dumps({"main.ah": code}), "main.ah", True))
            self.assertTrue(res["ok"], res.get("fullError"))
            self.assertEqual(prompts, ["0"])
            self.assertEqual(
                [e["text"] for e in events if e["kind"] == "moan"],
                ["[whisper] user-msg", "[maid] user-maid", "in"],
            )
            self.assertEqual([e["text"] for e in events if e["kind"] == "whisper"], ["real-whisper"])
            self.assertEqual(len([e for e in events if e["kind"] == "maid"]), 1)

            # REPL reset 및 깊은 중첩 표현식 OverstimulatedError 변환 확인
            r1 = json.loads(rt.repl_eval("touch persist_v = 77"))
            self.assertTrue(r1["ok"])
            r_reset = json.loads(rt.repl_reset())
            self.assertTrue(r_reset["ok"])
            r_after = json.loads(rt.repl_eval("persist_v"))
            self.assertFalse(r_after["ok"])
            self.assertEqual(r_after["errorType"], "LustNameError")

            deep_expr = "(" * 3000 + "1" + ")" * 3000
            r_deep = json.loads(rt.repl_eval(deep_expr))
            self.assertFalse(r_deep["ok"])
            self.assertEqual(r_deep["errorType"], "OverstimulatedError")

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

    def test_v24_features_in_web_runtime(self) -> None:
        res, events = self._run_code(
            {
                "main.ah": (
                    'invite "std/vault" as vault\n'
                    'invite "std/pillowtalk" as pt\n'
                    'invite "std/chamber" as chamber\n'
                    "taboo WebErr\n"
                    "position gen() { tease_out 10; tease_out 20 }\n"
                    "foreplay {\n"
                    '    touch s = harem([1, 2, 2])\n'
                    '    touch p = vault.link(vault.parent(chamber.script()), "save.json")\n'
                    '    pt.save_scroll(p, {"set_len": s.depth(), "flow": gen().collect()})\n'
                    '    touch loaded = pt.load_scroll(p)\n'
                    '    touch kind = ""\n'
                    '    beg { spank WebErr("oops") } punish (WebErr as e) { kind = e.kind }\n'
                    '    moan(loaded["set_len"], loaded["flow"], kind)\n'
                    "    chamber.dismiss(7)\n"
                    '    moan("UNREACHABLE")\n'
                    "} aftercare\n"
                )
            }
        )
        self.assertTrue(res["ok"], res.get("fullError"))
        self.assertEqual(res.get("exitCode"), 7)
        moans = [e["text"] for e in events if e["kind"] == "moan"]
        self.assertEqual(moans, ["2 [10, 20] WebErr"])

    def test_v24_p2_features_in_web_runtime(self) -> None:
        res, events = self._run_code(
            {
                "main.ah": (
                    'invite "std/trial" as trial\n'
                    'invite "std/tryst" as tryst\n'
                    "vow Tier { SILVER = 1, GOLD = 2 }\n"
                    "crave position quick(v) { climax v }\n"
                    "foreplay {\n"
                    "    touch b = b'ok'\n"
                    "    touch qs = tryst.decode_query(tryst.encode_query({'a': 1}))\n"
                    "    touch ch = pipe()\n"
                    "    embrace ch as p { p.send(77) }\n"
                    "    touch w = race([quick('win')], 1.0)\n"
                    "    touch got = ch.recv()\n"
                    "    touch pat = ''\n"
                    "    fantasy ({'t': Tier.GOLD, 'v': 10}) {\n"
                    "        scene {'t': Tier.GOLD, v} tease v > 5 { pat = m'gold:{v}' }\n"
                    "    }\n"
                    "    swear(2 in [1, 2, 3] and (7 ~/ 2) == 3)\n"
                    "    trial.equal(dry ?? 'fb', 'fb')\n"
                    "    moan(b.decode(), qs['a'], got, ch.is_closed(), w, pat)\n"
                    "} aftercare\n"
                )
            }
        )
        self.assertTrue(res["ok"], res.get("fullError"))
        moans = [e["text"] for e in events if e["kind"] == "moan"]
        self.assertEqual(moans, ["ok 1 77 hard win gold:10"])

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
        with tempfile.TemporaryDirectory() as tmp:
            dist = web_build.build_site(out_dir=Path(tmp), quiet=True)
            expected = [
                dist / ".nojekyll",
                dist / "index.html",
                dist / "llms.txt",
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

            adv_html = (dist / "docs" / "05-advanced-runtime.html").read_text(encoding="utf-8")
            self.assertIn('<span class="tok-method">partner</span>', adv_html)
            self.assertIn('<span class="tok-type">Partner</span>', adv_html)
            self.assertIn('<span class="tok-method">is_active</span>', adv_html)
            self.assertIn('<span class="tok-type">TangledBondageError</span>', adv_html)

            index_html = (dist / "index.html").read_text(encoding="utf-8")
            self.assertIn("<code>`안녕 ${x}`</code>", index_html)
            self.assertIn("><code>hello.ah</code></a>", index_html)
            self.assertIn('href="./llms.txt"', index_html)

            llms_txt = (dist / "llms.txt").read_text(encoding="utf-8")
            self.assertIn("ah <script.ah>", llms_txt)
            self.assertIn("ah --check <script.ah>", llms_txt)
            self.assertNotIn("python LustScript.py", llms_txt)

            for html_file in dist.rglob("*.html"):
                content = html_file.read_text(encoding="utf-8")
                self.assertNotIn("\x00PH", content, f"Leaked placeholder in {html_file}")

            search_items = json.loads((dist / "search-index.json").read_text(encoding="utf-8"))
            self.assertGreater(len(search_items), 30)

    def test_search_index_includes_full_body_content_and_valid_anchors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dist = web_build.build_site(out_dir=Path(tmp), quiet=True)
            search_items = json.loads((dist / "search-index.json").read_text(encoding="utf-8"))

            self.assertGreater(len(search_items), 50)
            html_cache: dict[str, str] = {}

            for item in search_items:
                for key in ("title", "pageTitle", "sectionPath", "url", "level", "content"):
                    self.assertIn(key, item)
                rel_path, sep, frag = item["url"].partition("#")
                target = dist / rel_path
                self.assertTrue(target.is_file(), f"Broken search URL target: {item['url']}")
                if rel_path not in html_cache:
                    html_cache[rel_path] = target.read_text(encoding="utf-8")
                if sep and frag:
                    self.assertIn(
                        f'id="{frag}"',
                        html_cache[rel_path],
                        f"Missing anchor #{frag} in {rel_path}",
                    )
                self.assertNotIn("▶ 실행", item["content"])

            def urls_matching_body(term: str) -> list[str]:
                low = term.lower()
                return [
                    item["url"]
                    for item in search_items
                    if low in item["content"].lower()
                ]

            self.assertTrue(
                any(u.startswith("docs/07-errors-and-repl.html") for u in urls_matching_body("StickyLeakWarning"))
            )
            self.assertTrue(
                any(u.startswith("docs/03-collections-and-strings.html") for u in urls_matching_body("slide_in"))
            )
            self.assertTrue(
                any(u.startswith("docs/06-modules-and-stdlib.html") for u in urls_matching_body("GOLDEN_RATIO"))
            )
            self.assertTrue(
                any(u.startswith("docs/03-collections-and-strings.html") for u in urls_matching_body("영구 잠금"))
            )
            self.assertTrue(
                any(u.startswith("docs/07-errors-and-repl.html") for u in urls_matching_body("TangledBondageError"))
            )

    def test_playground_file_save_and_mobile_ui_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dist = web_build.build_site(out_dir=Path(tmp), quiet=True)

            index_html = (dist / "index.html").read_text(encoding="utf-8")
            self.assertIn('id="search-status"', index_html)
            self.assertIn('id="search-close"', index_html)
            self.assertIn('class="header-pg-short"', index_html)
            self.assertIn("GitHub 저장소", index_html)

            velvet_css = (dist / "assets" / "velvet.css").read_text(encoding="utf-8")
            self.assertIn("overflow-x: clip;", velvet_css)
            self.assertIn(".search-item-snippet", velvet_css)
            self.assertIn(".search-mark", velvet_css)
            self.assertIn("@media (max-width: 640px)", velvet_css)
            self.assertIn("100dvh", velvet_css)

            pg_html = (dist / "playground" / "index.html").read_text(encoding="utf-8")
            self.assertIn('id="save-btn"', pg_html)
            self.assertIn('id="mobile-view-tabs"', pg_html)
            self.assertIn('data-mobile-view="editor"', pg_html)
            self.assertIn('id="mobile-output-badge"', pg_html)

            pg_app_js = (dist / "playground" / "app.js").read_text(encoding="utf-8")
            for symbol in ("saveCurrentFile", "saveWorkspaceZip", "buildZipBlob", "setMobileView", "pointerdown"):
                self.assertIn(symbol, pg_app_js)

            pg_css = (dist / "playground" / "playground.css").read_text(encoding="utf-8")
            self.assertIn(".mobile-view-tabs", pg_css)
            self.assertIn("@media (max-width: 768px)", pg_css)

            # Monaco <-> analyzer.js API 계약 정합성 회귀 검증
            monaco_js = (dist / "playground" / "monaco-lustscript.js").read_text(encoding="utf-8")
            self.assertIn("Lang.getCallContext(text, info, offset)", monaco_js)
            self.assertNotIn("Lang.getCallContext(text, info.masked", monaco_js)
            for stale in ("'Module:'", "'Role:'", "'RoleClass:'", "v.offset", "v.kind", "f.kind"):
                self.assertNotIn(stale, monaco_js)
            for expected_prefix in (
                "'module:'",
                "'role:'",
                "'role-static:'",
                "'master:'",
                "v.start",
                "v.isConst",
                "f.isConst",
                "Lang.ERROR_TYPES",
            ):
                self.assertIn(expected_prefix, monaco_js)

            # LustScript.py 32종 예외 <-> languageData.js / 번들 동기화 검증
            bundle_js = (dist / "playground" / "vendor" / "lustscript-lang.js").read_text(encoding="utf-8")
            all_error_names = ["LustError", "LustSyntaxError", *LustScript.RUNTIME_ERROR_TYPES.keys()]
            self.assertEqual(len(all_error_names), 32)
            for err_name in all_error_names:
                self.assertIn(f"{err_name}:", bundle_js, f"Missing {err_name} in languageData bundle")

            # Node.js가 설치된 환경에서는 JS 분석기 스모크 테스트도 함께 실행
            node_bin = shutil.which("node")
            if node_bin is not None:
                proc = subprocess.run(
                    [node_bin, str(REPO_ROOT / "tests" / "test_js_analyzer.js")],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    timeout=15,
                    check=False,
                )
                self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)
        self.assertIn("@media (max-width: 640px)", pg_css)
        self.assertIn("touch-action: none;", pg_css)


if __name__ == "__main__":
    unittest.main()
