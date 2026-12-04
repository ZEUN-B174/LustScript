"""LustScript (.ah) v2.3 표준 라이브러리(unittest) 기반 종합 회귀 테스트 스위트."""

from __future__ import annotations

import contextlib
import gc
import io
import subprocess
import sys
import tempfile
import time
import unittest
import unittest.mock
from pathlib import Path
from typing import Optional, Tuple

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import LustScript as ls  # noqa: E402


class LustScriptTestCase(unittest.TestCase):
    """LustScript 인터프리터 실행 및 stdout/stderr 캡처용 베이스 클래스."""

    def run_lust(
        self,
        source: str,
        *,
        debug: bool = True,
        check_leaks: bool = True,
        file_path: Optional[Path] = None,
    ) -> Tuple[str, str, ls.Interpreter]:
        interp = ls.Interpreter(debug=debug)
        out_buf = io.StringIO()
        err_buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(out_buf), contextlib.redirect_stderr(err_buf):
                interp.run(source, check_leaks=check_leaks, file_path=file_path)
            return out_buf.getvalue(), err_buf.getvalue(), interp
        finally:
            interp._async_pool.shutdown(wait=True)

    def assertLustRaises(
        self,
        exc_type: type[BaseException],
        source: str,
        *,
        debug: bool = True,
        file_path: Optional[Path] = None,
    ) -> BaseException:
        interp = ls.Interpreter(debug=debug)
        out_buf = io.StringIO()
        err_buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(out_buf), contextlib.redirect_stderr(err_buf):
                with self.assertRaises(exc_type) as ctx:
                    interp.run(source, check_leaks=False, file_path=file_path)
            return ctx.exception
        finally:
            interp._async_pool.shutdown(wait=True)


class TestBasicsAndOperators(LustScriptTestCase):
    def test_foreplay_aftercare_and_warning(self) -> None:
        out, err, _ = self.run_lust('foreplay { moan("ok") } aftercare')
        self.assertEqual(out.strip(), "ok")
        self.assertEqual(err, "")

        out2, err2, _ = self.run_lust('foreplay { moan("warn") }')
        self.assertEqual(out2.strip(), "warn")
        self.assertIn("NoAftercareWarning", err2)

    def test_variables_and_chastity_rules(self) -> None:
        out, err, _ = self.run_lust(
            """
            foreplay {
                touch x
                moan(x)
                x = 42
                chastity C = 10
                moan(x, C)
            } aftercare
            """
        )
        self.assertEqual(out.splitlines(), ["dry", "42 10"])
        self.assertEqual(err, "")

        self.assertLustRaises(ls.LustSyntaxError, "foreplay { chastity C } aftercare")
        self.assertLustRaises(
            ls.ChastityViolationError,
            "foreplay { chastity C = 1; C = 2 } aftercare",
        )
        self.assertLustRaises(
            ls.ChastityViolationError,
            "foreplay { chastity C = 1; touch C = 2 } aftercare",
        )
        self.assertLustRaises(
            ls.ChastityViolationError,
            "touch moan = 1",
        )
        self.assertLustRaises(ls.LustNameError, "foreplay { moan(undefined_var) } aftercare")

    def test_bool_number_separation_and_type_errors(self) -> None:
        out, _, _ = self.run_lust(
            """
            foreplay {
                moan(hard == 1, soft == 0, hard == hard, soft != 0)
                touch d = {hard: "bool_true", 1: "num_one", soft: "bool_false", 0: "num_zero"}
                moan(d[hard], d[1], d[soft], d[0])
            } aftercare
            """
        )
        self.assertEqual(
            out.splitlines(),
            ["soft soft hard hard", "bool_true num_one bool_false num_zero"],
        )

        for bad_expr in [
            "hard + 1",
            "1 - soft",
            "hard * 2",
            "hard < 2",
            "-hard",
            '"점수: " + 10',
            '{"a": 1} + {"b": 2}',
        ]:
            with self.subTest(expr=bad_expr):
                self.assertLustRaises(
                    ls.LustTypeError,
                    f"foreplay {{ touch _v = {bad_expr} }} aftercare",
                )

        self.assertLustRaises(
            ls.LustTypeError,
            "foreplay { touch b = hard; b harder } aftercare",
        )

    def test_moan_strings_and_escapes(self) -> None:
        out, _, _ = self.run_lust(
            r"""
            foreplay {
                touch name = "velvet"
                touch score = 7
                moan(m"{name.scream()}={score + 3} {{lit}} \{esc\}")
                moan(m'nested={m"inner:{score * 2}"}')
            } aftercare
            """
        )
        self.assertEqual(
            out.splitlines(),
            ["VELVET=10 {lit} {esc}", "nested=inner:14"],
        )

        self.assertLustRaises(ls.LustSyntaxError, 'foreplay { moan(m"empty {}") } aftercare')
        self.assertLustRaises(ls.LustSyntaxError, 'foreplay { moan(m"bad }") } aftercare')

    def test_logic_short_circuit_cast_and_io(self) -> None:
        out, err, _ = self.run_lust(
            """
            foreplay {
                touch calls = 0
                position bump(v) {
                    calls harder
                    climax v
                }
                touch a = soft and bump(1)
                touch b = "ok" or bump(2)
                touch c = "" or bump("fallback")
                moan(a, b, c, calls)
                moan((12 roleplay_as String) + "!", "3.5" roleplay_as Number, "" roleplay_as Bool, "ab" roleplay_as List)
                whimper("err_msg")
                whisper("dbg_msg")
            } aftercare
            """,
            debug=False,
        )
        self.assertEqual(out.splitlines(), ["soft ok fallback 1", "12! 3.5 soft [a, b]"])
        self.assertIn("[whimper] err_msg", err)
        self.assertNotIn("dbg_msg", out)

    def test_circular_collection_equality_and_formatting(self) -> None:
        out, _, _ = self.run_lust(
            """
            foreplay {
                touch a = []
                a.slide_in(a)
                touch b = []
                b.slide_in(b)
                moan(a == b, a)
            } aftercare
            """
        )
        self.assertEqual(out.strip(), "hard [[...]]")

    def test_reserved_keyword_rejected_as_identifier(self) -> None:
        self.assertLustRaises(ls.LustSyntaxError, "foreplay { touch raw = 1 } aftercare")
        self.assertLustRaises(ls.LustSyntaxError, "foreplay { touch soothe = 1 } aftercare")

    def test_removed_duplicate_syntax_rejected(self) -> None:
        for bad_src in [
            "foreplay { touch x = hard && soft } aftercare",
            "foreplay { touch x = hard || soft } aftercare",
            "foreplay { touch x = !hard } aftercare",
            "# hash comment removed\nforeplay { moan(1) } aftercare",
        ]:
            with self.subTest(src=bad_src):
                self.assertLustRaises(ls.LustSyntaxError, bad_src)

        # != inequality operator must still work
        out, _, _ = self.run_lust("foreplay { moan(1 != 2, not soft) } aftercare")
        self.assertEqual(out.strip(), "hard hard")


class TestControlFlowAndFunctions(LustScriptTestCase):
    def test_tease_thrust_caress_and_ranges(self) -> None:
        out, _, _ = self.run_lust(
            """
            foreplay {
                touch res = []
                caress i in 0 edging 5 {
                    tease (i == 1) { deeper }
                    rough tease (i == 4) { safeword }
                    res.slide_in(i)
                }
                moan(res)
                moan(5 all_the_way 1 pace -2)

                touch pairs = []
                caress idx, ch in "ab" {
                    pairs.slide_in(m"{idx}:{ch}")
                }
                caress k, v in {"x": 1, "y": 2} {
                    pairs.slide_in(m"{k}={v}")
                }
                moan(pairs)
            } aftercare
            """
        )
        self.assertEqual(
            out.splitlines(),
            ["[0, 2, 3]", "[5, 3, 1]", "[0:a, 1:b, x=1, y=2]"],
        )

        out_long, _, _ = self.run_lust(
            """
            foreplay {
                touch i = 0
                thrust (i < 10001) {
                    i harder
                }
                moan(i)
            } aftercare
            """
        )
        self.assertEqual(out_long.strip(), "10001")

        self.assertLustRaises(
            ls.IgnoredSafewordException,
            "foreplay { thrust (hard) { touch x = 1 } } aftercare",
        )
        self.assertLustRaises(
            ls.RangeLimitError,
            "foreplay { touch r = 0 edging 100001 } aftercare",
        )
        self.assertLustRaises(
            ls.LustRuntimeError,
            "foreplay { touch r = 0 edging 5 pace 0 } aftercare",
        )
        self.assertLustRaises(
            ls.LustSyntaxError,
            "foreplay { safeword } aftercare",
        )
        self.assertLustRaises(
            ls.LustSyntaxError,
            "foreplay { caress i in 0 edging 2 { position f() { deeper } } } aftercare",
        )

    def test_position_climax_premature_and_recursion_limit(self) -> None:
        out, _, _ = self.run_lust(
            """
            position implicit_dry() {
                touch x = 1
            }
            position newline_climax() {
                climax
                // 다음 줄의 표현식은 별도 문장이므로 여기서는 생략
            }
            position early_ok(v) {
                tease (v < 0) { climax 0 }
                climax v
            }
            foreplay {
                moan(implicit_dry(), newline_climax(), early_ok(-3), early_ok(5))
            } aftercare
            """
        )
        self.assertEqual(out.strip(), "dry dry 0 5")

        self.assertLustRaises(
            ls.PrematureClimaxError,
            """
            position bad() {
                climax 1
                moan("unreachable")
            }
            foreplay { bad() } aftercare
            """,
        )
        self.assertLustRaises(
            ls.OverstimulatedError,
            """
            position inf(n) { climax inf(n + 1) }
            foreplay { inf(0) } aftercare
            """,
        )
        self.assertLustRaises(ls.LustSyntaxError, "foreplay { climax 1 } aftercare")

    def test_one_night_closure_and_dict_compound_expressions(self) -> None:
        out, _, _ = self.run_lust(
            """
            position make_counter(start) {
                touch n = start
                climax one_night() -> {
                    n harder
                    climax n
                }
            }
            foreplay {
                touch next_id = make_counter(10)
                touch wrap = one_night(v) -> {"k": v}
                touch peeked = one_night(v) -> {"k": v}.peek("k")
                touch merged = one_night(v) -> {"a": v}.entangle({"b": 2})
                moan(next_id(), next_id(), wrap(3), peeked("velvet"), merged(1))
            } aftercare
            """
        )
        self.assertEqual(
            out.strip(),
            "11 12 {'k': 3} velvet {'a': 1, 'b': 2}",
        )

    def test_decorators_gag_and_blindfold(self) -> None:
        out, err, _ = self.run_lust(
            """
            position inner() {
                moan("silenced_inner")
                whimper("kept_whimper")
            }
            @gag
            position quiet_fn() {
                moan("silenced_outer")
                inner()
                climax "done"
            }
            @blindfold
            position secret_fail() {
                spank "top secret reason"
            }
            foreplay {
                moan(quiet_fn())
                beg {
                    secret_fail()
                } punish (e) {
                    moan(e)
                }
            } aftercare
            """
        )
        lines = out.splitlines()
        self.assertEqual(lines[0], "done")
        self.assertIn("BlindfoldedError", lines[1])
        self.assertNotIn("top secret reason", lines[1])
        self.assertIn("[whimper] kept_whimper", err)

        self.assertLustRaises(
            ls.LustSyntaxError,
            "@unknown position f() { climax 1 }",
        )


class TestBegPunishSoothe(LustScriptTestCase):
    def test_all_try_catch_finally_paths(self) -> None:
        out, err, _ = self.run_lust(
            """
            position early_return() {
                touch val = 10
                beg {
                    climax val
                } soothe {
                    val = 999
                }
            }
            foreplay {
                touch log = []
                beg {
                    log.slide_in("try1")
                } punish (e) {
                    log.slide_in("catch1")
                } soothe {
                    log.slide_in("fin1")
                }

                beg {
                    beg {
                        spank "boom"
                    } soothe {
                        log.slide_in("inner_fin")
                    }
                } punish (e) {
                    log.slide_in("outer_catch")
                }

                caress i in 1 all_the_way 4 {
                    beg {
                        tease (i == 2) { deeper }
                        tease (i == 3) { safeword }
                        log.slide_in(m"body:{i}")
                    } soothe {
                        log.slide_in(m"clean:{i}")
                    }
                }

                beg {
                    touch noop = 1
                } soothe {
                    touch kept = []
                    caress n in 1 all_the_way 4 {
                        tease (n == 2) { deeper }
                        tease (n == 4) { safeword }
                        kept.slide_in(n)
                    }
                    touch doubled = kept.dress_up(one_night(x) -> { climax x * 2 })
                    log.slide_in(doubled.lace(","))
                }

                moan(early_return())
                moan(log.lace(" -> "))
            } aftercare
            """
        )
        self.assertEqual(
            out.splitlines(),
            [
                "10",
                "try1 -> fin1 -> inner_fin -> outer_catch -> body:1 -> clean:1 -> clean:2 -> clean:3 -> 2,6",
            ],
        )
        self.assertEqual(err, "")

    def test_soothe_static_syntax_restrictions(self) -> None:
        self.assertLustRaises(
            ls.LustSyntaxError,
            'foreplay { beg { moan("no handler") } } aftercare',
        )
        self.assertLustRaises(
            ls.LustSyntaxError,
            'foreplay { beg { moan("old keyword") } aftercare { moan("no") } } aftercare',
        )
        self.assertLustRaises(
            ls.LustSyntaxError,
            'position f() { beg { spank "e" } soothe { climax 1 } }',
        )
        self.assertLustRaises(
            ls.LustSyntaxError,
            'foreplay { caress i in 0 edging 2 { beg { touch a = i } soothe { safeword } } } aftercare',
        )
        self.assertLustRaises(
            ls.LustSyntaxError,
            'foreplay { caress i in 0 edging 2 { beg { touch a = i } soothe { deeper } } } aftercare',
        )

    def test_spank_raises_spank_error(self) -> None:
        self.assertLustRaises(ls.SpankError, 'foreplay { spank "ouch" } aftercare')


class TestCollectionsStringsAndCollar(LustScriptTestCase):
    def test_list_dict_string_methods_and_collar(self) -> None:
        out, _, _ = self.run_lust(
            """
            foreplay {
                touch arr = [3, 1, 2]
                arr.slide_in(4)
                arr.flip()
                touch popped = arr.pull_out()
                touch mapped = arr.seduce(one_night(x) -> x >= 2).dress_up(one_night(x) -> x * 10)
                touch summed = mapped.melt_into(one_night(a, b) -> a + b, 0)
                touch stroked = 0
                arr.stroke(one_night(x) -> { stroked = stroked + x })
                moan(popped, arr.holds(2), arr.spot(1), arr.spot(999), arr.peel(0, 2), arr.hold_back(), summed, stroked, arr.depth())

                touch d = {"a": 1, "b": 2}
                d.claim({"c": 3})
                touch removed = d.unfasten("b")
                touch merged = d.entangle({"d": 4})
                touch conf = merged.confess(one_night(k, v) -> v >= 3)
                moan(removed, d.kinks(), d.desires(), d.pairs(), d.into("a"), d.peek("z", 99), conf, d.depth())

                touch s = "  Hello Velvet  "
                moan(
                    s.undress().scream(),
                    s.undress().purr(),
                    s.undress().tear(" "),
                    s.undress().swap("Velvet", "Manor"),
                    s.hides("Vel"),
                    s.undress().leads_with("He"),
                    s.undress().trails_with("et"),
                    "abcdef".peel(1, 4),
                    "ab c".muffle("*"),
                    "ha".pant(3),
                    "abc".depth()
                )
            } aftercare
            """
        )
        self.assertEqual(
            out.splitlines(),
            [
                "3 hard 2 -1 [4, 2] [4, 2] 60 7 3",
                "2 [a, c] [1, 3] [[a, 1], [c, 3]] hard 99 {'c': 3, 'd': 4} 2",
                "HELLO VELVET hello velvet [Hello, Velvet] Hello Manor hard hard hard bcd ** * hahaha 3",
            ],
        )

    def test_collar_locks_and_host_method_blocking(self) -> None:
        out, _, _ = self.run_lust(
            """
            foreplay {
                touch xs = [1, 2].collar(hard)
                moan(xs.is_collared(), xs.spoil())
                xs.uncollar(hard)
                xs.slide_in(3)
                moan(xs)
            } aftercare
            """
        )
        self.assertEqual(out.splitlines(), ["hard [1, 2]", "[1, 2, 3]"])

        # CollarViolationError is a specialized ChastityViolationError
        self.assertTrue(issubclass(ls.CollarViolationError, ls.ChastityViolationError))
        # key mismatch: hard vs 1
        self.assertLustRaises(
            ls.CollarViolationError,
            "foreplay { touch xs = [1].collar(hard); xs.uncollar(1) } aftercare",
        )
        # permanent collar cannot be unlocked
        self.assertLustRaises(
            ls.CollarViolationError,
            'foreplay { touch xs = [1].collar(); xs.uncollar("k") } aftercare',
        )
        # mutating collared collection
        collar_err = self.assertLustRaises(
            ls.CollarViolationError,
            'foreplay { touch xs = [1].collar("k"); xs.slide_in(2) } aftercare',
        )
        self.assertIn("collar로 잠겨", str(collar_err))
        self.assertNotIn("정조대", str(collar_err))
        self.assertNotIn("목걸이", str(collar_err))
        # collection exceptions
        self.assertTrue(issubclass(ls.DryPullOutError, ls.DryCollectionError))
        self.assertLustRaises(ls.TooDeepError, "foreplay { touch a = [1]; moan(a[5]) } aftercare")
        self.assertLustRaises(ls.DryPullOutError, "foreplay { touch a = []; a.pull_out() } aftercare")
        self.assertLustRaises(ls.DryCollectionError, "foreplay { touch a = []; a.hold_back() } aftercare")
        self.assertLustRaises(ls.HardLimitError, 'foreplay { touch d = {}; moan(d["x"]) } aftercare')
        self.assertLustRaises(ls.TabooKeyError, "foreplay { touch d = {[1]: 2} } aftercare")

        # python built-in method leak & removed legacy names blocking
        for bad in [
            "touch a = []; a.append(1)",
            'touch s = "hi"; s.strip()',
            "touch d = {}; d.keys()",
            "len([1, 2])",
            "depth([1, 2])",
            "touch a = [1, 2]; a.edge()",
            "touch a = [1, 2]; a.tie_together()",
            "touch a = [1, 2]; a.climax_into(one_night(x, y) -> x + y, 0)",
            'touch d = {"a": 1}; d.dominate({"b": 2})',
            '"hi".roleplay("h", "H")',
            '"hi".foreplays_with("h")',
            '"hi".finishes_with("i")',
            '"hi".gag_text()',
            '"hi".tease_repeat(2)',
        ]:
            with self.subTest(code=bad):
                self.assertLustRaises(ls.LustRuntimeError, f"foreplay {{ {bad} }} aftercare")


class TestOOPRolesAndContracts(LustScriptTestCase):
    def test_dom_role_multilevel_inheritance_and_locked_isolation(self) -> None:
        out, _, _ = self.run_lust(
            """
            touch secret = "global_secret"

            dom role Base {
                exposed touch name = ""
                locked touch secret = "base_secret"
                intimate touch power = 10
                exposed position init(n) {
                    self.name = n
                }
                exposed position read_base() {
                    climax secret
                }
                exposed position describe() {
                    climax m"{self.name}:{power}"
                }
            }

            dom role Mid sub Base {
                locked touch secret = "mid_secret"
                obey exposed position describe() {
                    climax master.describe() + "+mid"
                }
                exposed position read_mid() {
                    climax secret
                }
            }

            role Leaf sub Mid {
                exposed position read_global_fallback() {
                    climax secret
                }
                exposed position boost() {
                    power = power + 5
                    climax describe()
                }
            }

            foreplay {
                touch obj = Leaf("aria")
                moan(obj.read_base(), obj.read_mid(), obj.read_global_fallback(), obj.boost())
            } aftercare
            """
        )
        self.assertEqual(out.strip(), "base_secret mid_secret global_secret aria:15+mid")

    def test_non_dom_role_inheritance_blocked(self) -> None:
        err = self.assertLustRaises(
            ls.LustTypeError,
            """
            role Plain {
                exposed touch x = 1
            }
            role Child sub Plain {}
            """,
        )
        self.assertIn("dom role", str(err))

        self.assertLustRaises(
            ls.LustTypeError,
            """
            touch not_a_role = 123
            role Child sub not_a_role {}
            """,
        )

    def test_boundary_disobedience_and_bidirectional_contract_checks(self) -> None:
        self.assertLustRaises(
            ls.BoundaryViolationError,
            """
            dom role Vault {
                locked touch pin = 1234
            }
            foreplay { moan(Vault().pin) } aftercare
            """,
        )
        self.assertLustRaises(
            ls.BoundaryViolationError,
            """
            dom role Vault {
                intimate touch pin = 1234
            }
            foreplay { moan(Vault().pin) } aftercare
            """,
        )
        self.assertLustRaises(
            ls.DisobedienceError,
            """
            dom role Base {
                locked position hidden() { climax 1 }
            }
            role Child sub Base {
                obey exposed position hidden() { climax 2 }
            }
            """,
        )
        # Missing method
        self.assertLustRaises(
            ls.ContractBreachError,
            """
            contract C { position act(x) }
            role R submits_to C {}
            """,
        )
        # Non-exposed implementation
        self.assertLustRaises(
            ls.ContractBreachError,
            """
            contract C { position act(x) }
            role R submits_to C {
                intimate position act(x) { climax x }
            }
            """,
        )
        # Arity mismatch
        self.assertLustRaises(
            ls.ContractBreachError,
            """
            contract C { position act(x) }
            role R submits_to C {
                exposed position act(x, y) { climax x }
            }
            """,
        )
        # Async contract implemented synchronously
        self.assertLustRaises(
            ls.ContractBreachError,
            """
            contract C { crave position fetch(x) }
            role R submits_to C {
                exposed position fetch(x) { climax x }
            }
            """,
        )
        # Sync contract implemented asynchronously (bidirectional check)
        self.assertLustRaises(
            ls.ContractBreachError,
            """
            contract C { position sync_only(x) }
            role R submits_to C {
                crave exposed position sync_only(x) { climax x }
            }
            """,
        )

    def test_mixed_modifier_and_decorator_order(self) -> None:
        out, _, _ = self.run_lust(
            """
            role Worker {
                crave @gag exposed position work(x) {
                    moan("muted")
                    climax x * 2
                }
            }
            foreplay {
                touch w = Worker()
                moan(kneel w.work(21))
            } aftercare
            """
        )
        self.assertEqual(out.strip(), "42")

    def test_auto_constructor_and_strict_declared_fields(self) -> None:
        # 1) init 미정의 시 선언된 인스턴스 touch 필드 순서대로 자동 생성자 동작 (상속·locked 포함)
        out, err, _ = self.run_lust(
            """
            dom role Circle {
                freeuse chastity SHAPE = "circle"
                exposed chastity UNIT = "cm"
                locked touch name
                locked touch diameter = 1.0

                exposed position explain() {
                    climax m"{self.name}:{self.diameter}{UNIT}"
                }
            }

            role Pizza sub Circle {
                exposed touch topping = "cheese"

                exposed position full() {
                    climax m"{self.explain()}+{self.topping}"
                }
            }

            dom role ParentShadow {
                locked touch secret = "p_sec"
                exposed touch tag = "p_tag"
                exposed position read_p() { climax secret }
            }

            role ChildShadow sub ParentShadow {
                locked touch secret = "c_sec"
                exposed touch tag = "c_tag"
                exposed touch extra = 0
                exposed position read_all() { climax m"{self.read_p()}|{secret}|{tag}|{extra}" }
            }

            foreplay {
                touch c0 = Circle()
                touch c1 = Circle("반쪽")
                touch c2 = Circle("원", 3.3)
                touch p1 = Pizza("피자", 12.8)
                touch p2 = Pizza("피자", 12.8, "페퍼로니")
                touch sh = ChildShadow("ps2", "t2", "cs2", 7)
                moan(c0.explain(), c1.explain(), c2.explain())
                moan(p1.full(), p2.full())
                moan(sh.read_all())
            } aftercare
            """
        )
        self.assertEqual(
            out.splitlines(),
            [
                "dry:1.0cm 반쪽:1.0cm 원:3.3cm",
                "피자:12.8cm+cheese 피자:12.8cm+페퍼로니",
                "ps2|cs2|t2|7",
            ],
        )
        self.assertEqual(err, "")

        # 2) 자동 생성자 인자 초과 및 초기화 가능한 인스턴스 touch 필드 부재 시 LustTypeError
        self.assertLustRaises(
            ls.LustTypeError,
            """
            role Box { exposed touch x = 1 }
            foreplay { touch b = Box(1, 2) } aftercare
            """,
        )
        self.assertLustRaises(
            ls.LustTypeError,
            """
            role ConstOnly {
                freeuse touch shared = 0
                exposed chastity FIXED = 1
            }
            foreplay { touch c = ConstOnly(9) } aftercare
            """,
        )

        # 3) 선언되지 않은 필드에 대입 금지 (init 내부, 일반 메서드 내부, 외부 모두 차단)
        self.assertLustRaises(
            ls.LustRuntimeError,
            """
            role Strict {
                exposed touch x = 1
                position init(v) {
                    self.undeclared = v
                }
            }
            foreplay { touch s = Strict(10) } aftercare
            """,
        )
        self.assertLustRaises(
            ls.LustRuntimeError,
            """
            role StrictMethod {
                exposed touch x = 1
                exposed position mutate() {
                    self.ghost = 99
                }
            }
            foreplay { StrictMethod().mutate() } aftercare
            """,
        )
        self.assertLustRaises(
            ls.LustRuntimeError,
            """
            role StrictExt { exposed touch x = 1 }
            foreplay { touch s = StrictExt(); s.ghost = 1 } aftercare
            """,
        )
        # 상위 dom의 locked 필드 대입 시도는 여전히 BoundaryViolationError
        self.assertLustRaises(
            ls.BoundaryViolationError,
            """
            dom role Base { locked touch pin = 1 }
            role Sub sub Base {
                exposed position hack() { self.pin = 2 }
            }
            foreplay { Sub().hack() } aftercare
            """,
        )
        # chastity 필드 대입 시도는 여전히 ChastityViolationError
        self.assertLustRaises(
            ls.ChastityViolationError,
            """
            role Fixed {
                exposed chastity code = 1
                position init(v) { self.code = v }
            }
            foreplay { Fixed(2) } aftercare
            """,
        )


class TestRawMemoryAsyncConcurrencyAndModules(LustScriptTestCase):
    def test_raw_memory_pointers_segfault_and_leak_warning(self) -> None:
        self.assertLustRaises(
            ls.RawRequiredError,
            "foreplay { touch x = 1; touch p = leash(x) } aftercare",
        )
        self.assertLustRaises(
            ls.BarebackSegfault,
            """
            foreplay {
                raw {
                    touch h = stretch(10)
                    drain(h)
                    moan(yank(h))
                }
            } aftercare
            """,
        )
        self.assertLustRaises(
            ls.BarebackSegfault,
            """
            foreplay {
                raw {
                    touch h = stretch(10)
                    drain(h)
                    drain(h)
                }
            } aftercare
            """,
        )

        # Leak warning when not drained
        _, err, _ = self.run_lust(
            "foreplay { raw { touch h = stretch(1) } } aftercare",
            check_leaks=True,
        )
        self.assertIn("StickyLeakWarning", err)

        # No leak warning when cleaned in beg/soothe or via maid()
        out, err2, _ = self.run_lust(
            """
            foreplay {
                raw {
                    touch h = stretch("data")
                    beg {
                        moan(yank(h))
                    } soothe {
                        drain(h)
                    }
                    touch left = stretch("cup")
                }
                maid()
            } aftercare
            """,
            check_leaks=True,
        )
        self.assertIn("data", out)
        self.assertIn("[maid]", out)
        self.assertEqual(err2, "")

    def test_async_promise_mixed_kneel_chaining_and_ruin(self) -> None:
        out, _, _ = self.run_lust(
            """
            crave position double_it(x) {
                refractory(15)
                tease (x < 0) { spank "neg" }
                climax x * 2
            }
            crave position nested_job(x) {
                climax (kneel double_it(x)) + 1
            }
            foreplay {
                touch p1 = double_it(5).then(one_night(v) -> v + 1)
                touch p2 = double_it(-1).on_ruin(one_night(e) -> "fixed")
                touch p3 = nested_job(10)
                touch res = kneel [p1, "plain", p2, p3]
                moan(res, p1.is_satisfied(), p2.status)
            } aftercare
            """
        )
        self.assertEqual(out.strip(), "[11, plain, fixed, 21] hard satisfied")

        self.assertLustRaises(
            ls.SpankError,
            """
            crave position boom() { spank "failed" }
            foreplay { kneel boom() } aftercare
            """,
        )

    def test_cuffs_and_orgy_concurrency(self) -> None:
        out, _, _ = self.run_lust(
            """
            foreplay {
                touch lock = cuffs()
                touch pool = orgy(2)
                touch total = 0
                pool.dispatch(one_night(n) -> {
                    lock.tie_up()
                    beg {
                        total = total + n
                        climax n
                    } soothe {
                        lock.untie()
                    }
                }, 10)
                pool.dispatch(one_night(n) -> {
                    lock.tie_up()
                    beg {
                        total = total + n
                        climax n
                    } soothe {
                        lock.untie()
                    }
                }, 25)
                touch done = pool.finish()
                moan(done, total)
            } aftercare
            """
        )
        self.assertEqual(out.strip(), "[10, 25] 35")

        # Self-deadlock
        self.assertLustRaises(
            ls.TangledBondageError,
            "foreplay { touch l = cuffs(); l.tie_up(); l.tie_up() } aftercare",
        )
        # Untie unlocked cuffs
        self.assertLustRaises(
            ls.TangledBondageError,
            "foreplay { touch l = cuffs(); l.untie() } aftercare",
        )
        # Dispatch after finish
        self.assertLustRaises(
            ls.LustRuntimeError,
            """
            foreplay {
                touch p = orgy(1)
                p.finish()
                p.dispatch(one_night() -> 1)
            } aftercare
            """,
        )

    def test_stdlib_and_external_module_invite(self) -> None:
        out, _, _ = self.run_lust(
            """
            invite "std/pleasure" as pleasure
            invite "std/afterglow" as glow
            foreplay {
                touch t0 = glow.pulse_ms()
                moan(pleasure.bare(-5), pleasure.restrain(150, 0, 100), pleasure.escalate(2, 3), pleasure.smooth(3.14159, 2), glow.elapsed_ms(t0) >= 0)
            } aftercare
            """
        )
        self.assertEqual(out.strip(), "5 100 8.0 3.14 hard")

        # Empty list stdlib functions raise DryCollectionError (not DryPullOutError)
        for expr in ["pleasure.bottom([])", "pleasure.peak([])", "pleasure.pick([])"]:
            with self.subTest(expr=expr):
                exc = self.assertLustRaises(
                    ls.DryCollectionError,
                    f'invite "std/pleasure" as pleasure\nforeplay {{ {expr} }} aftercare',
                )
                self.assertNotIsInstance(exc, ls.DryPullOutError)

        # Removed duplicate/renamed stdlib members raise LustNameError
        for removed in [
            'invite "std/afterglow" as glow\nforeplay { glow.linger(1) } aftercare',
            'invite "std/pleasure" as pleasure\nforeplay { pleasure.edge(5, 0, 10) } aftercare',
            'invite "std/pleasure" as pleasure\nforeplay { pleasure.climax_pow(2, 3) } aftercare',
        ]:
            with self.subTest(src=removed):
                self.assertLustRaises(ls.LustNameError, removed)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            (tmp_path / "helper.ah").write_text(
                '\ufeffchastity TAG = "MOD"\nposition tag(s) { climax m"{TAG}:{s}" }\n',
                encoding="utf-8",
            )
            (tmp_path / "cyc_a.ah").write_text('invite "cyc_b"\n', encoding="utf-8")
            (tmp_path / "cyc_b.ah").write_text('invite "cyc_a"\n', encoding="utf-8")
            main_file = tmp_path / "main.ah"

            out2, _, _ = self.run_lust(
                'invite "helper"\nforeplay { moan(helper.tag("ok")) } aftercare\n',
                file_path=main_file,
            )
            self.assertEqual(out2.strip(), "MOD:ok")

            self.assertLustRaises(
                ls.CircularInviteError,
                'invite "cyc_a"\n',
                file_path=main_file,
            )
            self.assertLustRaises(
                ls.ModuleInviteError,
                'invite "does_not_exist"\n',
                file_path=main_file,
            )


class TestReplAndExamples(LustScriptTestCase):
    def test_count_brace_balance(self) -> None:
        self.assertEqual(ls.count_brace_balance('foreplay { moan("}") }'), 0)
        self.assertGreater(ls.count_brace_balance("foreplay {\n  touch x = 1"), 0)
        self.assertGreater(ls.count_brace_balance("/* unclosed comment"), 0)
        self.assertEqual(ls.count_brace_balance('moan(m"hi {1 + 2} {{")'), 0)
        self.assertGreater(ls.count_brace_balance('moan(m"hi {1 +'), 0)

    def test_bundled_demo_and_examples(self) -> None:
        demo_path = ROOT_DIR / "demo.ah"
        out, err, _ = self.run_lust(
            demo_path.read_text(encoding="utf-8-sig"),
            file_path=demo_path,
        )
        self.assertIn("공용 풀 병렬 비동기 결과: [20, 40, 60]", out)
        self.assertNotIn("[WARNING]", err)

        hello_path = ROOT_DIR / "hello.ah"
        out_h, err_h, _ = self.run_lust(
            hello_path.read_text(encoding="utf-8-sig"),
            file_path=hello_path,
        )
        self.assertEqual(out_h.strip(), "Hello, World!")
        self.assertEqual(err_h, "")

        hw_path = ROOT_DIR / "hello_world.ah"
        out_hw, err_hw, _ = self.run_lust(
            hw_path.read_text(encoding="utf-8-sig"),
            file_path=hw_path,
        )
        self.assertIn("Hello, World!", out_hw)
        self.assertNotIn("[WARNING]", err_hw)


class TestV22Features(LustScriptTestCase):
    def test_compound_assign_unary_plus_power_string_cmp_and_ternary(self) -> None:
        out, err, _ = self.run_lust(
            """
            foreplay {
                touch x = +10
                x += 5
                x -= 3
                x *= 2
                x /= 4
                x %= 4
                x **= 3
                moan(x)

                touch s = "vel"
                s += "vet"
                touch xs = [1]
                xs += [2, 3]
                touch d = {"hp": 10}
                d["hp"] += 5
                touch arr = [2, 3]
                arr[1] **= 2
                moan(s, xs, d["hp"], arr)

                // 거듭제곱 우선순위: -2**2 == -4, 2**-3 == 0.125, 2**3**2 == 512, (-2)**2 == 4
                moan(-2 ** 2, 2 ** -3, 2 ** 3 ** 2, (-2) ** 2, +(+7))

                // 문자열 사전순 비교
                moan("apple" < "banana", "b" > "a", "a" <= "a", "z" >= "m")

                // 삼항 조건 표현식 (단락 평가 + 우결합 + 딕셔너리/람다 블록 공존)
                touch calls = 0
                position bump(v) { calls harder; climax v }
                touch r1 = hard ? bump("yes") : bump("no")
                touch r2 = soft ? "a" : hard ? "b" : "c"
                touch fn_block = one_night(v) -> {
                    climax v > 0 ? "pos" : "nonpos"
                }
                touch dyn_d = {hard ? "k1" : "k2": 99}
                moan(r1, r2, calls, fn_block(3), fn_block(-1), dyn_d["k1"])
            } aftercare
            """
        )
        self.assertEqual(
            out.splitlines(),
            [
                "8.0",
                "velvet [1, 2, 3] 15 [2, 9]",
                "-4 0.125 512 4 7",
                "hard hard hard hard",
                "yes b 1 pos nonpos 99",
            ],
        )
        self.assertEqual(err, "")

        # 단항 + 불리언 차단 / 이종 비교 차단 / 0 음수 제곱 / 음수 실수 제곱 차단
        for bad_expr in ["+hard", "+soft", '"a" < 1', "1 < 'a'", "hard < soft"]:
            with self.subTest(expr=bad_expr):
                self.assertLustRaises(
                    ls.LustTypeError, f"foreplay {{ touch v = {bad_expr} }} aftercare"
                )
        self.assertLustRaises(ls.LustRuntimeError, "foreplay { touch v = 0 ** -1 } aftercare")
        self.assertLustRaises(ls.LustRuntimeError, "foreplay { touch v = (-1) ** 0.5 } aftercare")
        self.assertLustRaises(
            ls.ChastityViolationError, "foreplay { chastity C = 1; C += 2 } aftercare"
        )
        self.assertLustRaises(
            ls.CollarViolationError,
            "foreplay { touch a = [1].collar('k'); a[0] += 1 } aftercare",
        )
        self.assertLustRaises(
            ls.HardLimitError,
            'foreplay { touch d = {}; d["missing"] += 1 } aftercare',
        )

    def test_number_literals_string_escapes_and_trailing_commas(self) -> None:
        out, err, _ = self.run_lust(
            r"""
            position add3(a, b, c,) {
                climax a + b + c
            }
            foreplay {
                touch n1 = 1_000_000
                touch n2 = 1.5e-2
                touch n3 = 2E+3
                touch n4 = 0xFF_00
                touch n5 = 0b1010_0101
                touch n6 = 0o755
                moan(n1, n2, n3, n4, n5, n6,)
                moan(add3(1, 2, 3,))

                touch esc = "\x41\u0042\u{2665}"
                touch zero_str = "a\0b"
                touch m_esc = m"hi:\u2665:\u{1F49C}:{add3(1, 1, 1,)}"
                moan(esc, zero_str.depth(), m_esc)
            } aftercare
            """
        )
        self.assertEqual(
            out.splitlines(),
            [
                "1000000 0.015 2000.0 65280 165 493",
                "6",
                "AB♥ 3 hi:♥:💜:3",
            ],
        )
        self.assertEqual(err, "")

        # count_brace_balance with \u{...} inside moan-string
        self.assertEqual(ls.count_brace_balance(r'moan(m"\u{1F49C} {1 + 2}")'), 0)

        for bad_lit in [
            "1__0",
            "1_",
            "0x",
            "0x1g",
            "0b102",
            "0o78",
            "1e+",
            r'"\x4"',
            r'"\u123"',
            r'"\u{}"',
            r'"\u{110000}"',
        ]:
            with self.subTest(lit=bad_lit):
                self.assertLustRaises(
                    ls.LustSyntaxError, f"foreplay {{ touch v = {bad_lit} }} aftercare"
                )

    def test_defaults_variadic_spread_and_duplicate_param_rejection(self) -> None:
        out, err, _ = self.run_lust(
            """
            position greet(name, prefix = "안녕", *tags,) {
                climax m"{prefix}, {name} ({tags.lace('/')})"
            }
            position fresh_box(item, box = []) {
                box.slide_in(item)
                climax box
            }
            position dep_default(a, b = a * 2) {
                climax a + b
            }
            foreplay {
                moan(greet("루나"))
                moan(greet("루나", "환영", "VIP", "S"))
                touch extras = ["A", "B"]
                moan(greet("루나", "어둠", *extras, "C"))
                moan(fresh_box(1), fresh_box(2))
                moan(dep_default(5), dep_default(5, 1))

                touch lam = one_night(x = 3, *rest,) -> x + rest.depth()
                moan(lam(), lam(10, 1, 2))

                touch l1 = [1, 2]
                touch l2 = [0, *l1, 3, *[],]
                touch d1 = {"a": 1, "b": 2}
                touch d2 = {**d1, "b": 20, "c": 3}
                touch lam_d = one_night(d) -> {**d, "ok": hard}
                moan(l2, d2, lam_d({"k": 1}))
            } aftercare
            """
        )
        self.assertEqual(
            out.splitlines(),
            [
                "안녕, 루나 ()",
                "환영, 루나 (VIP/S)",
                "어둠, 루나 (A/B/C)",
                "[1] [2]",
                "15 6",
                "3 12",
                "[0, 1, 2, 3] {'a': 1, 'b': 20, 'c': 3} {'k': 1, 'ok': hard}",
            ],
        )
        self.assertEqual(err, "")

        # 정적 문법 오류 검사
        for bad_def in [
            "position f(a, a) { climax a }",
            "position f(a = 1, b) { climax a }",
            "position f(*a, b) { climax a }",
            "position f(*a = []) { climax a }",
            "touch f = one_night(x, x) -> x",
        ]:
            with self.subTest(src=bad_def):
                self.assertLustRaises(ls.LustSyntaxError, bad_def)

        # 스프레드 타입 오류
        self.assertLustRaises(ls.LustTypeError, "foreplay { touch a = [*123] } aftercare")
        self.assertLustRaises(ls.LustTypeError, "foreplay { touch d = {**123} } aftercare")
        self.assertLustRaises(
            ls.LustTypeError,
            "position f(a) { climax a }\nforeplay { f(*123) } aftercare",
        )

    def test_destructuring_and_multi_assign_swap(self) -> None:
        out, err, _ = self.run_lust(
            """
            foreplay {
                touch [a, b] = [10, 20]
                touch [head, *mid, tail] = [1, 2, 3, 4, 5]
                touch [x, [y, z]] = [100, [200, 300]]
                chastity [C1, *CREST] = [7, 8, 9]

                touch p = {"name": "velvet", "lv": 5, "meta": {"tag": "vip"}}
                touch {name, lv: level, rank = "S", meta: {tag}} = p
                moan(a, b, head, mid, tail, x, y, z, C1, CREST)
                moan(name, level, rank, tag)

                // 다중 선언 + 다중 대입 스왑
                touch m, n = 1, 2
                m, n = n, m
                touch arr = [10, 20]
                arr[0], arr[1] = arr[1], arr[0]
                touch first, *rest = 1, 2, 3, 4
                touch *init_vals, last_val = [11, 22, 33]
                [*init_vals, last_val] = [44, 55, 66]
                moan(m, n, arr, first, rest, init_vals, last_val)
            } aftercare
            """
        )
        self.assertEqual(
            out.splitlines(),
            [
                "10 20 1 [2, 3, 4] 5 100 200 300 7 [8, 9]",
                "velvet 5 S vip",
                "2 1 [20, 10] 1 [2, 3, 4] [44, 55] 66",
            ],
        )
        self.assertEqual(err, "")

        # 에러 경로
        self.assertLustRaises(
            ls.ChastityViolationError,
            "foreplay { chastity [A, B] = [1, 2]; A = 9 } aftercare",
        )
        self.assertLustRaises(
            ls.HardLimitError,
            'foreplay { touch {missing} = {"a": 1} } aftercare',
        )
        self.assertLustRaises(
            ls.LustRuntimeError,
            "foreplay { touch [a, b] = [1, 2, 3] } aftercare",
        )
        self.assertLustRaises(
            ls.LustTypeError,
            "foreplay { touch [a, b] = 42 } aftercare",
        )
        self.assertLustRaises(
            ls.LustSyntaxError,
            "foreplay { touch [*a, *b] = [1, 2] } aftercare",
        )

    def test_typed_punish_clauses(self) -> None:
        out, err, _ = self.run_lust(
            """
            position probe(mode) {
                touch res = ""
                beg {
                    tease (mode == 1) {
                        touch xs = [1]
                        moan(xs[5])
                    } rough tease (mode == 2) {
                        touch d = {}
                        moan(d["nope"])
                    } rough tease (mode == 3) {
                        touch locked_xs = [1].collar()
                        locked_xs.slide_in(2)
                    } rough {
                        spank "custom"
                    }
                } punish (TooDeepError as e) {
                    res = "too_deep"
                } punish (HardLimitError, TabooKeyError as e) {
                    res = "dict_err"
                } punish (ChastityViolationError as e) {
                    res = "chastity_or_collar"
                } punish (e) {
                    res = "fallback"
                }
                climax res
            }
            foreplay {
                moan(probe(1), probe(2), probe(3), probe(4))
            } aftercare
            """
        )
        self.assertEqual(out.strip(), "too_deep dict_err chastity_or_collar fallback")
        self.assertEqual(err, "")

        # 미일치 타입은 상위로 전파되고 soothe는 실행됨
        out2, _, _ = self.run_lust(
            """
            foreplay {
                touch log = []
                beg {
                    beg {
                        spank "boom"
                    } punish (TooDeepError as e) {
                        log.slide_in("wrong")
                    } soothe {
                        log.slide_in("soothe")
                    }
                } punish (SpankError as e) {
                    log.slide_in("outer_spank")
                }
                moan(log)
            } aftercare
            """
        )
        self.assertEqual(out2.strip(), "[soothe, outer_spank]")

        # 알 수 없는 예외명 및 catch-all 뒤 punish 차단
        self.assertLustRaises(
            ls.LustSyntaxError,
            "foreplay { beg { spank 'x' } punish (NoSuchError as e) {} } aftercare",
        )
        self.assertLustRaises(
            ls.LustSyntaxError,
            "foreplay { beg { spank 'x' } punish (e) {} punish (SpankError as e2) {} } aftercare",
        )

    def test_taste_and_fits_runtime_type_system(self) -> None:
        out, err, _ = self.run_lust(
            """
            invite "std/pleasure" as pleasure
            contract Performer {
                exposed position act()
            }
            dom role BaseActor submits_to Performer {
                exposed position act() { climax "base" }
            }
            role StarActor sub BaseActor {}
            crave position async_noop() { climax 1 }
            position sync_noop() { climax 1 }

            foreplay {
                touch star = StarActor()
                touch prom = async_noop()
                touch lock = cuffs()
                touch pool = orgy(1)
                pool.finish()

                moan(
                    taste(42), taste("hi"), taste(hard), taste(dry),
                    taste([1]), taste({"a": 1}), taste(star), taste(StarActor),
                    taste(Performer), taste(sync_noop), taste(prom), taste(pleasure),
                    taste(lock), taste(pool),
                )
                moan(
                    42 fits Number, hard fits Number, hard fits Bool, dry fits Dry, dry fits dry,
                    [1] fits List, {"a": 1} fits Dict, sync_noop fits Position,
                    star fits StarActor, star fits BaseActor, star fits Performer,
                    "x" fits BaseActor,
                )
                kneel prom
            } aftercare
            """
        )
        self.assertEqual(
            out.splitlines(),
            [
                "Number String Bool Dry List Dict StarActor Role Contract Position Promise Module Cuffs Orgy",
                "hard soft hard hard hard hard hard hard hard hard hard soft",
            ],
        )
        self.assertEqual(err, "")

        # taste는 chastity 내장 함수
        self.assertLustRaises(ls.ChastityViolationError, "touch taste = 1")
        # 예약어 fits 식별자 불가
        self.assertLustRaises(ls.LustSyntaxError, "foreplay { touch fits = 1 } aftercare")
        # fits 우변이 타입/role/contract가 아니면 에러
        self.assertLustRaises(ls.LustTypeError, "foreplay { moan(1 fits 123) } aftercare")

    def test_fantasy_scene_rough_multibranch(self) -> None:
        out, err, _ = self.run_lust(
            """
            position classify(v) {
                touch res = ""
                fantasy (v) {
                    scene 1 {
                        res = "num_one"
                    }
                    scene hard {
                        res = "bool_hard"
                    }
                    scene "A", "B" {
                        res = "grade_ab"
                    }
                    rough {
                        res = "other"
                    }
                }
                climax res
            }
            foreplay {
                moan(classify(1), classify(hard), classify("B"), classify(99))
                // 반복문 안의 fantasy에서 safeword는 바깥 반복문을 탈출해야 함
                touch seen = []
                caress i in 0 all_the_way 4 {
                    fantasy (i) {
                        scene 2 { safeword }
                        rough { seen.slide_in(i) }
                    }
                }
                moan(seen)
            } aftercare
            """
        )
        self.assertEqual(out.splitlines(), ["num_one bool_hard grade_ab other", "[0, 1]"])
        self.assertEqual(err, "")

        # rough 뒤 scene 불가 / 중복 rough 불가 / soothe 탈출 차단
        self.assertLustRaises(
            ls.LustSyntaxError,
            "foreplay { fantasy (1) { rough {} scene 1 {} } } aftercare",
        )
        self.assertLustRaises(
            ls.LustSyntaxError,
            "foreplay { fantasy (1) { rough {} rough {} } } aftercare",
        )
        self.assertLustRaises(
            ls.LustSyntaxError,
            "position f() { beg { touch x = 1 } soothe { fantasy (1) { scene 1 { climax 1 } } } }",
        )

    def test_list_tame_slip_in_banish_and_cleanse(self) -> None:
        out, err, _ = self.run_lust(
            """
            foreplay {
                touch nums = [4, 1, 3, 2]
                nums.tame()
                moan(nums)
                nums.tame(dry, hard)
                moan(nums)

                touch words = ["bb", "a", "ccc", "dd"]
                words.tame(one_night(s) -> s.depth())
                moan(words)

                words.slip_in(1, "inserted")
                touch removed = words.banish("ccc")
                moan(words, removed)

                words.cleanse()
                touch d = {"a": 1, "b": 2}
                d.cleanse()
                moan(words.depth(), d.depth())
            } aftercare
            """
        )
        self.assertEqual(
            out.splitlines(),
            [
                "[1, 2, 3, 4]",
                "[4, 3, 2, 1]",
                "[a, bb, dd, ccc]",
                "[a, inserted, bb, dd] ccc",
                "0 0",
            ],
        )
        self.assertEqual(err, "")

        # collar 잠금 및 타입/미존재 오류 검사
        self.assertLustRaises(
            ls.CollarViolationError,
            "foreplay { touch a = [2, 1].collar('k'); a.tame() } aftercare",
        )
        self.assertLustRaises(
            ls.CollarViolationError,
            "foreplay { touch a = [1].collar('k'); a.slip_in(0, 2) } aftercare",
        )
        self.assertLustRaises(
            ls.CollarViolationError,
            "foreplay { touch a = [1].collar('k'); a.banish(1) } aftercare",
        )
        self.assertLustRaises(
            ls.CollarViolationError,
            "foreplay { touch a = [1].collar('k'); a.cleanse() } aftercare",
        )
        self.assertLustRaises(
            ls.CollarViolationError,
            'foreplay { touch d = {"a": 1}.collar("k"); d.cleanse() } aftercare',
        )
        self.assertLustRaises(
            ls.LustTypeError,
            'foreplay { touch a = [1, "a"]; a.tame() } aftercare',
        )
        self.assertLustRaises(
            ls.LustTypeError,
            "foreplay { touch a = [hard, soft]; a.tame() } aftercare",
        )
        self.assertLustRaises(
            ls.LustRuntimeError,
            "foreplay { touch a = [1, 2]; a.banish(99) } aftercare",
        )

    def test_oop_freeuse_static_and_moan_as_hook(self) -> None:
        out, err, _ = self.run_lust(
            """
            contract Printable {
                exposed position tag(prefix)
            }

            dom role ManorBase submits_to Printable {
                freeuse chastity HOUSE = "Velvet"
                freeuse touch count = 0
                freeuse locked touch secret_seed = "DOM_STATIC"
                exposed touch name = ""
                exposed touch id = 0

                freeuse exposed position next_id(step = 1) {
                    count += step
                    climax count
                }
                freeuse exposed position read_dom_seed() {
                    climax secret_seed
                }

                position init(name) {
                    self.name = name
                    self.id = ManorBase.next_id()
                }
                exposed position tag(prefix = "Guest") {
                    climax m"{prefix}:{self.name}"
                }
                exposed position moan_as() {
                    climax m"{HOUSE}#{self.id}:{self.name}"
                }
            }

            role ManorGuest sub ManorBase {
                freeuse locked touch secret_seed = "SUB_STATIC"
                freeuse exposed position read_sub_seed() {
                    climax secret_seed
                }
                obey exposed position moan_as() {
                    climax m"[{master.moan_as()}]"
                }
            }

            role SelfLoop {
                exposed position moan_as() {
                    climax m"loop={self}"
                }
            }

            foreplay {
                touch g1 = ManorBase("Aria")
                touch g2 = ManorGuest("Luna")
                moan(g1, g2, m"fmt={g2}", g2 roleplay_as String)
                moan(ManorBase.HOUSE, ManorGuest.HOUSE, ManorBase.count, g2.count)
                moan(ManorBase.read_dom_seed(), ManorGuest.read_sub_seed())
                moan(SelfLoop())
                raw {
                    touch p = leash(ManorBase.count)
                    yank(p) += 10
                }
                moan(ManorBase.count)
            } aftercare
            """
        )
        self.assertEqual(
            out.splitlines(),
            [
                "Velvet#1:Aria [Velvet#2:Luna] fmt=[Velvet#2:Luna] [Velvet#2:Luna]",
                "Velvet Velvet 2 2",
                "DOM_STATIC SUB_STATIC",
                "loop=<SelfLoop instance>",
                "12",
            ],
        )
        self.assertEqual(err, "")

        # freeuse 제약 및 접근 제어 검사
        self.assertLustRaises(
            ls.ChastityViolationError,
            'role R { freeuse chastity X = 1 }\nforeplay { R.X = 2 } aftercare',
        )
        self.assertLustRaises(
            ls.BoundaryViolationError,
            'role R { freeuse locked touch s = 1 }\nforeplay { moan(R.s) } aftercare',
        )
        self.assertLustRaises(
            ls.LustNameError,
            'role R { freeuse position bad() { climax self } }\nforeplay { R.bad() } aftercare',
        )
        self.assertLustRaises(
            ls.LustSyntaxError,
            'dom role A { freeuse position f() {} }\nrole B sub A { freeuse obey position f() {} }',
        )
        self.assertLustRaises(
            ls.LustSyntaxError,
            'role R { freeuse position moan_as() { climax "x" } }',
        )
        self.assertLustRaises(
            ls.LustTypeError,
            'role R { exposed position moan_as() { climax 123 } }\nforeplay { moan(R()) } aftercare',
        )
        self.assertLustRaises(
            ls.LustTypeError,
            'role R { locked position moan_as() { climax "x" } }',
        )

    def test_from_invite_selective_import(self) -> None:
        out, err, _ = self.run_lust(
            """
            from "std/pleasure" invite PI, smooth as round_it
            from "std/afterglow" invite (
                elapsed_ms,
                pulse_ms as now_ms,
            )
            foreplay {
                touch t0 = now_ms()
                moan(round_it(PI, 3), elapsed_ms(t0) >= 0)
            } aftercare
            """
        )
        self.assertEqual(out.strip(), "3.142 hard")
        self.assertEqual(err, "")

        # 외부 .ah 파일 선택 임포트 + chastity 보호 + 미존재 심볼 에러
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            (tmp_path / "mylib.ah").write_text(
                'chastity RATE = 3\nposition triple(x) { climax x * RATE }\n',
                encoding="utf-8",
            )
            main_file = tmp_path / "main.ah"
            out2, _, _ = self.run_lust(
                'from "mylib" invite triple as t3, RATE\nforeplay { moan(t3(4), RATE) } aftercare\n',
                file_path=main_file,
            )
            self.assertEqual(out2.strip(), "12 3")

            self.assertLustRaises(
                ls.ChastityViolationError,
                'from "mylib" invite RATE\nforeplay { RATE = 99 } aftercare\n',
                file_path=main_file,
            )
            self.assertLustRaises(
                ls.ModuleInviteError,
                'from "mylib" invite nonexistent\n',
                file_path=main_file,
            )

    def test_partner_single_thread_lifecycle_and_kneel(self) -> None:
        out, err, _ = self.run_lust(
            """
            role Counter {
                exposed touch base = 10
                exposed position add(x) { climax self.base + x }
                freeuse exposed position mul(a, b) { climax a * b }
            }

            crave position async_tag(v) {
                refractory(10)
                climax m"async:{v}"
            }

            @gag
            position quiet_launcher() {
                touch gp = partner("Silent", one_night() -> {
                    moan("should-be-gagged")
                    climax "gagged-ok"
                })
                climax gp.finish()
            }

            foreplay {
                touch c = Counter(5)
                touch p1 = partner(one_night(x) -> x + 1, 41)
                touch p2 = partner("Luna", c.add, 7)
                touch p3 = partner("Static", Counter.mul, 6, 7)
                touch p4 = partner("Quick", one_night() -> "done")

                touch r1 = p1.finish()
                touch r1_again = p1.finish()
                touch r4 = kneel p4
                touch mixed = kneel [p2, p3, "plain", async_tag(9)]
                touch gagged = quiet_launcher()

                moan(p1.name, p2.name, taste(p1), p1 fits Partner, partner fits Position)
                moan(r1, r1_again, r4, p1.status, p1.is_active(), p1.is_satisfied(), p1.is_ruined())
                moan(mixed, gagged)
            } aftercare
            """
        )
        self.assertEqual(err, "")
        lines = out.strip().splitlines()
        self.assertEqual(lines[0], "partner-1 Luna Partner hard hard")
        self.assertEqual(lines[1], "42 42 done satisfied soft hard soft")
        self.assertEqual(lines[2], "[12, 42, plain, async:9] gagged-ok")

    def test_partner_timeout_errors_and_cuffs_integration(self) -> None:
        # 타임아웃 후 백그라운드 유지 + 재대기 성공 + 상주 루프 + cuffs 소유자 이름 표시
        out, err, _ = self.run_lust(
            """
            foreplay {
                touch gate = cuffs()
                gate.tie_up()
                touch slow = partner("Slow", one_night() -> {
                    gate.tie_up(2.0)
                    gate.untie()
                    climax "released"
                })

                touch timed_out = soft
                beg {
                    slow.finish(0.02)
                } punish (TangledBondageError as e) {
                    timed_out = hard
                }
                touch still_active = slow.is_active()
                gate.untie()
                touch final_val = slow.finish(2.0)

                // 이름 있는 partner가 잡은 cuffs의 타임아웃 & 무단 untie 메시지 확인
                touch hold = cuffs()
                touch release = cuffs()
                touch hold_acquired = soft
                release.tie_up()
                touch holder = partner("Mistress", one_night() -> {
                    hold.tie_up()
                    hold_acquired = hard
                    release.tie_up(2.0)
                    release.untie()
                    hold.untie()
                    climax "unlocked"
                })
                thrust (not hold_acquired) {
                    refractory(5)
                }
                touch timeout_msg = ""
                touch untie_msg = ""
                beg {
                    hold.tie_up(0.03)
                } punish (TangledBondageError as e) {
                    timeout_msg = e
                }
                beg {
                    hold.untie()
                } punish (TangledBondageError as e) {
                    untie_msg = e
                }
                release.untie()
                touch holder_res = holder.finish()

                // 공유 플래그로 제어하는 상주 백그라운드 스레드
                touch running = hard
                touch ticks = 0
                touch tlock = cuffs()
                touch bg = partner("Heartbeat", one_night() -> {
                    thrust (running) {
                        tlock.tie_up()
                        ticks harder
                        tlock.untie()
                        refractory(5)
                    }
                    climax ticks
                })
                refractory(30)
                running = soft
                touch bg_ticks = bg.finish()

                moan(timed_out, still_active, final_val, holder_res)
                moan(timeout_msg.hides("Mistress"), untie_msg.hides("Mistress"), bg_ticks >= 1)
            } aftercare
            """
        )
        self.assertEqual(err, "")
        lines = out.strip().splitlines()
        self.assertEqual(lines[0], "hard hard released unlocked")
        self.assertEqual(lines[1], "hard hard hard")

        # 예외 전파 + ruined 상태 + 멱등 재발생 + @blindfold
        out2, _, _ = self.run_lust(
            """
            @blindfold
            position hidden_fail() {
                spank "secret"
            }
            foreplay {
                touch bad = partner("Bad", one_night() -> { spank "boom" })
                touch first_err = ""
                touch second_err = ""
                beg { bad.finish() } punish (SpankError as e) { first_err = e }
                beg { bad.finish() } punish (SpankError as e) { second_err = e }

                touch bf = partner(hidden_fail)
                touch got_bf = soft
                beg { kneel bf } punish (BlindfoldedError as e) { got_bf = hard }

                moan(bad.status, bad.is_ruined(), first_err == second_err, got_bf)
            } aftercare
            """
        )
        self.assertEqual(out2.strip(), "ruined hard hard hard")

        # 자기 자신 대기(Self-Deadlock) -> TangledBondageError
        self.assertLustRaises(
            ls.TangledBondageError,
            """
            foreplay {
                touch gate = cuffs()
                gate.tie_up()
                touch me = dry
                me = partner("Self", one_night() -> {
                    gate.tie_up(2.0)
                    gate.untie()
                    climax me.finish()
                })
                gate.untie()
                me.finish()
            } aftercare
            """,
        )

        # 인자/타임아웃 검증 및 파이썬 메서드 누수 차단 + chastity 보호
        for bad_code in [
            "foreplay { partner() } aftercare",
            'foreplay { partner("") } aftercare',
            'foreplay { partner("   ", one_night() -> 1) } aftercare',
            'foreplay { partner("only_name") } aftercare',
            "foreplay { partner(123) } aftercare",
            "foreplay { touch p = partner(one_night() -> 1); p.finish(-1) } aftercare",
            "foreplay { touch p = partner(one_night() -> 1); p.finish(hard) } aftercare",
            'foreplay { touch p = partner(one_night() -> 1); p.finish("1") } aftercare',
        ]:
            with self.subTest(bad_code=bad_code):
                self.assertLustRaises(ls.LustTypeError, bad_code)

        for leak_attr in ["join()", "start()", "is_alive()"]:
            with self.subTest(leak_attr=leak_attr):
                self.assertLustRaises(
                    ls.LustRuntimeError,
                    f"foreplay {{ touch p = partner(one_night() -> 1); p.finish(); p.{leak_attr} }} aftercare",
                )

        self.assertLustRaises(
            ls.ChastityViolationError,
            "foreplay { partner = 1 } aftercare",
        )

    def test_orgy_partner_pool_names_promises_and_timeout(self) -> None:
        out, err, _ = self.run_lust(
            """
            foreplay {
                touch pool = orgy(["Luna", "Aria"])
                touch roster_copy = pool.partners
                roster_copy.slide_in("Intruder")
                touch exec_count = 0
                touch cnt_lock = cuffs()

                touch j1 = pool.dispatch(one_night(x) -> {
                    cnt_lock.tie_up()
                    exec_count harder
                    cnt_lock.untie()
                    climax x + 10
                }, 5)
                touch j2 = pool.dispatch(one_night(x) -> x * 3, 7)
                touch chained = j1.then(one_night(v) -> m"val={v}")

                touch j1_val = kneel j1
                touch pool_res = kneel pool
                touch p_default = orgy()
                touch p_default_len = p_default.depth()
                touch p_default_res = p_default.finish()

                // orgy(1) 내부에서 같은 풀에 중첩 dispatch + kneel 해도 데드락 없음
                touch solo_pool = orgy(["Solo"])
                solo_pool.dispatch(one_night() -> {
                    touch sub_job = solo_pool.dispatch(one_night(n) -> n * 10, 4)
                    climax (kneel sub_job) + 2
                })
                touch nested_res = kneel solo_pool

                // kneel [poolA, poolB] 리스트 병렬 대기
                touch pA = orgy(["A"])
                touch pB = orgy(["B"])
                pA.dispatch(one_night() -> 1)
                pB.dispatch(one_night() -> 2)
                touch multi_pools = kneel [pA, pB]

                moan(pool.partners, pool.depth(), j1 fits Promise, taste(j1))
                moan(j1_val, exec_count, pool_res, kneel chained)
                moan(p_default_len, p_default_res, nested_res, multi_pools)
            } aftercare
            """
        )
        self.assertEqual(err, "")
        lines = out.strip().splitlines()
        self.assertEqual(lines[0], "[Luna, Aria] 2 hard Promise")
        self.assertEqual(lines[1], "15 1 [15, 21] val=15")
        self.assertEqual(lines[2], "2 [] [42, 40] [[1], [2]]")

        # 이름 있는 orgy 파트너의 cuffs 소유자 표시 + finish(timeout) 재대기 + on_ruin 복구
        out2, err2, _ = self.run_lust(
            """
            foreplay {
                touch hold = cuffs()
                touch release = cuffs()
                touch acquired = soft
                release.tie_up()

                touch pool = orgy(["Mistress"])
                pool.dispatch(one_night() -> {
                    hold.tie_up()
                    acquired = hard
                    release.tie_up(2.0)
                    release.untie()
                    hold.untie()
                    climax "done"
                })
                thrust (not acquired) {
                    refractory(5)
                }

                touch timeout_msg = ""
                touch untie_msg = ""
                touch finish_to = soft
                beg { hold.tie_up(0.03) } punish (TangledBondageError as e) { timeout_msg = e }
                beg { hold.untie() } punish (TangledBondageError as e) { untie_msg = e }
                beg { pool.finish(0.02) } punish (TangledBondageError as e) { finish_to = hard }

                release.untie()
                touch done_res = pool.finish(2.0)

                touch fail_pool = orgy(["Risky"])
                touch bad_job = fail_pool.dispatch(one_night() -> { spank "oops" })
                touch recovered = kneel bad_job.on_ruin(one_night(e) -> "saved")
                touch saw_spank = soft
                beg { fail_pool.finish() } punish (SpankError as e) { saw_spank = hard }

                moan(timeout_msg.hides("Mistress"), untie_msg.hides("Mistress"), finish_to, done_res)
                moan(recovered, saw_spank)
            } aftercare
            """
        )
        self.assertEqual(err2, "")
        lines2 = out2.strip().splitlines()
        self.assertEqual(lines2[0], "hard hard hard [done]")
        self.assertEqual(lines2[1], "saved hard")

        # 풀 내부 파트너가 자기 풀의 finish()를 기다리면 Self-Deadlock -> TangledBondageError
        self.assertLustRaises(
            ls.TangledBondageError,
            """
            foreplay {
                touch pool = orgy(["SelfOrgy"])
                pool.dispatch(one_night() -> {
                    climax pool.finish()
                })
                pool.finish()
            } aftercare
            """,
        )

        # 잘못된 orgy(partners) 및 finish(timeout) 인자 검증
        for bad_code in [
            "foreplay { orgy(0) } aftercare",
            "foreplay { orgy(-2) } aftercare",
            "foreplay { orgy(hard) } aftercare",
            "foreplay { orgy([]) } aftercare",
            'foreplay { orgy([""]) } aftercare',
            'foreplay { orgy(["   "]) } aftercare',
            "foreplay { orgy([123]) } aftercare",
            'foreplay { orgy("Luna") } aftercare',
            "foreplay { touch p = orgy(1); p.finish(-1) } aftercare",
            "foreplay { touch p = orgy(1); p.finish(hard) } aftercare",
            'foreplay { touch p = orgy(1); p.finish("1") } aftercare',
        ]:
            with self.subTest(bad_code=bad_code):
                self.assertLustRaises(ls.LustTypeError, bad_code)

    def test_raw_python_exceptions_wrapped_and_dos_guards(self) -> None:
        # 초대형 범위는 OverflowError 대신 RangeLimitError
        self.assertLustRaises(
            ls.RangeLimitError,
            "foreplay { touch r = 0 edging (10 ** 30) } aftercare",
        )
        # 초대형 정수 실수 연산/문자열 변환/캐스트는 LustRuntimeError (raw Traceback 금지)
        for code in [
            "foreplay { touch x = (10 ** 400) / 2 } aftercare",
            "foreplay { touch x = (10 ** 400) + 1.0 } aftercare",
            "foreplay { touch x = (10 ** 5000) roleplay_as String } aftercare",
            'foreplay { touch x = "9".pant(5000) roleplay_as Number } aftercare',
            "foreplay { touch x = 10 ** 10 ** 8 } aftercare",
            'foreplay { touch x = "a".pant(2000000000) } aftercare',
        ]:
            with self.subTest(code=code):
                self.assertLustRaises(ls.LustRuntimeError, code)

        # 5000자리 정수 리터럴은 LustSyntaxError
        huge_lit = "9" * 5000
        self.assertLustRaises(
            ls.LustSyntaxError,
            f"foreplay {{ touch x = {huge_lit} }} aftercare",
        )

        # 대형 인덱스 접근/추출은 TooDeepError, slip_in은 안전 클램프
        self.assertLustRaises(
            ls.TooDeepError,
            "foreplay { touch a = [1, 2]; a.pull_out(10 ** 30) } aftercare",
        )
        self.assertLustRaises(
            ls.TooDeepError,
            "foreplay { touch a = [1, 2]; touch x = a[10 ** 30] } aftercare",
        )
        out, err, _ = self.run_lust(
            """
            foreplay {
                touch a = [1, 2]
                a.slip_in(10 ** 30, 99)
                a.slip_in(-(10 ** 30), 0)
                moan(a)
            } aftercare
            """
        )
        self.assertEqual(err, "")
        self.assertEqual(out.strip(), "[0, 1, 2, 99]")

        # 복합 대입 RHS 중 컬렉션 변경 시 raw IndexError/부활 대신 Lust 예외
        self.assertLustRaises(
            ls.TooDeepError,
            """
            foreplay {
                touch a = [10]
                position nuke() { a.cleanse(); climax 5 }
                a[0] += nuke()
            } aftercare
            """,
        )
        self.assertLustRaises(
            ls.HardLimitError,
            """
            foreplay {
                touch d = {"a": 10}
                position nuke() { d.unfasten("a"); climax 5 }
                d["a"] += nuke()
            } aftercare
            """,
        )

    def test_collar_reentrant_bypass_nan_keys_tame_and_lexer_edges(self) -> None:
        # RHS / key_fn 내부에서 collar() 호출 시에도 잠금 우회 불가
        out, err, _ = self.run_lust(
            """
            foreplay {
                touch arr = [10]
                position lock_arr() { arr.collar(); climax 5 }
                touch c1 = soft
                beg { arr[0] += lock_arr() } punish (CollarViolationError as e) { c1 = hard }

                touch d = {"a": 10}
                position lock_d() { d.collar(); climax 5 }
                touch c2 = soft
                beg { d["a"] += lock_d() } punish (CollarViolationError as e) { c2 = hard }

                touch xs = [3, 1, 2]
                touch c3 = soft
                beg {
                    xs.tame(one_night(x) -> {
                        tease (not xs.is_collared()) { xs.collar() }
                        climax x
                    })
                } punish (CollarViolationError as e) { c3 = hard }

                moan(c1, arr, c2, d["a"], c3, xs)
            } aftercare
            """
        )
        self.assertEqual(err, "")
        self.assertEqual(out.strip(), "hard [10] hard 10 hard [3, 1, 2]")

        # NaN 딕셔너리 키는 TabooKeyError
        for code in [
            'foreplay { touch n = "nan" roleplay_as Number; touch d = {n: 1} } aftercare',
            'foreplay { touch n = "nan" roleplay_as Number; touch d = {}; d[n] = 1 } aftercare',
            'foreplay { touch n = "nan" roleplay_as Number; touch d = {}; d.into(n) } aftercare',
        ]:
            with self.subTest(code=code):
                self.assertLustRaises(ls.TabooKeyError, code)

        # tame 길이 0·1 검증 및 고차 메서드 스냅샷 순회
        for bad_tame in [
            "foreplay { [hard].tame() } aftercare",
            'foreplay { touch n = "nan" roleplay_as Number; [n].tame() } aftercare',
            'foreplay { touch n = "nan" roleplay_as Number; [1].tame(one_night(x) -> n) } aftercare',
            "foreplay { [].tame(123) } aftercare",
        ]:
            with self.subTest(bad_tame=bad_tame):
                self.assertLustRaises(ls.LustTypeError, bad_tame)

        out2, err2, _ = self.run_lust(
            """
            role Number {}
            foreplay {
                touch arr = [1, 2]
                arr.stroke(one_night(x) -> { arr.slide_in(x * 10) })
                moan(arr, Number() fits Number, 123 fits Number)
            } aftercare
            """
        )
        self.assertEqual(err2, "")
        self.assertEqual(out2.strip(), "[1, 2, 10, 20] hard soft")

        # 십진수 뒤 인접 식별자 차단
        for bad_num in [
            "foreplay { touch x = 0all_the_way 3 } aftercare",
            "foreplay { touch x = 1fits Number } aftercare",
            "foreplay { touch x = 10roleplay_as String } aftercare",
        ]:
            with self.subTest(bad_num=bad_num):
                self.assertLustRaises(ls.LustSyntaxError, bad_num)

        # count_brace_balance: 괄호/대괄호 및 미닫힘 일반 문자열 인식
        self.assertGreater(ls.count_brace_balance('from "std/pleasure" invite (\n    PI,'), 0)
        self.assertEqual(ls.count_brace_balance('from "std/pleasure" invite (\n    PI,\n)'), 0)
        self.assertGreater(ls.count_brace_balance('touch s = "hello'), 0)
        self.assertEqual(ls.count_brace_balance('touch s = "hello\nworld"'), 0)

    def test_default_param_decorators_and_call_depth(self) -> None:
        out, err, _ = self.run_lust(
            """
            @gag
            position silent_def(x = moan("LEAK_SYNC")) {
                climax "ok"
            }

            @gag
            crave position silent_async_def(x = moan("LEAK_ASYNC")) {
                climax "aok"
            }

            @blindfold
            position blind_def(x = 1 / 0) {
                climax x
            }

            @blindfold
            crave position blind_async_def(x = 1 / 0) {
                climax x
            }

            @blindfold
            position blind_rec(a = 1, b = blind_rec()) {
                climax a
            }

            position plain_rec(a = 1, b = plain_rec()) {
                climax a
            }

            foreplay {
                touch r1 = silent_def()
                touch r2 = kneel silent_async_def()
                touch b1 = soft
                touch b2 = soft
                touch b3 = soft
                touch o1 = soft
                beg { blind_def() } punish (BlindfoldedError as e) { b1 = hard }
                beg { kneel blind_async_def() } punish (BlindfoldedError as e) { b2 = hard }
                beg { blind_rec() } punish (BlindfoldedError as e) { b3 = hard }
                beg { plain_rec() } punish (OverstimulatedError as e) { o1 = hard }
                moan(r1, r2, b1, b2, b3, o1)
            } aftercare
            """
        )
        self.assertEqual(err, "")
        self.assertNotIn("LEAK_", out)
        self.assertEqual(out.strip(), "ok aok hard hard hard hard")

    def test_oop_intimate_override_three_level_locked_init_and_leash_static(self) -> None:
        out, err, _ = self.run_lust(
            """
            contract Pingable {
                exposed position ping()
            }

            dom role Base {
                intimate touch power = 10
                intimate position hook() { climax "base" }
                exposed position run() { climax m"{self.hook()}:{self.power}" }
                exposed position try_child_secret() { climax self.child_only }
            }

            role Child sub Base {
                intimate touch power = 99
                intimate touch child_only = "hidden"
                obey intimate position hook() { climax "child" }
            }

            dom role Grand {
                exposed position ping() { climax "Grand" }
            }

            dom role Mid sub Grand {
                locked position ping() { climax "MidLocked" }
                exposed position call_mid_locked() { climax self.ping() }
            }

            role Leaf sub Mid submits_to Pingable {
                obey exposed position ping() { climax master.ping() + "+Leaf" }
            }

            role SecretBox {
                freeuse touch count = 0
                exposed touch label = ""
                locked position init(lbl) {
                    self.label = lbl
                    SecretBox.count += 1
                }
                freeuse exposed position create(lbl) {
                    climax SecretBox(lbl)
                }
            }

            foreplay {
                touch c = Child()
                touch ext_blocked = soft
                touch base_blocked = soft
                beg { c.hook() } punish (BoundaryViolationError as e) { ext_blocked = hard }
                beg { c.try_child_secret() } punish (BoundaryViolationError as e) { base_blocked = hard }

                touch lf = Leaf()
                touch mid_val = lf.call_mid_locked()
                touch leaf_val = lf.ping()

                touch ctor_blocked = soft
                beg { SecretBox("no") } punish (BoundaryViolationError as e) { ctor_blocked = hard }
                touch box = SecretBox.create("yes")
                raw {
                    touch p = leash(box.count)
                    yank(p) = 42
                }
                moan(c.run(), ext_blocked, base_blocked)
                moan(mid_val, leaf_val, ctor_blocked, box.label, SecretBox.count)
            } aftercare
            """
        )
        self.assertEqual(err, "")
        lines = out.strip().splitlines()
        self.assertEqual(lines[0], "child:99 hard hard")
        self.assertEqual(lines[1], "MidLocked Grand+Leaf hard yes 42")

        # crave position init() 금지 및 obey locked 금지
        self.assertLustRaises(
            ls.LustTypeError,
            "role BadInit { crave position init() {} }",
        )
        self.assertLustRaises(
            ls.DisobedienceError,
            """
            dom role P { exposed position greet() {} }
            role C sub P { obey locked position greet() {} }
            """,
        )

    def test_concurrency_orgy_static_dict_safety_promise_then_module_lock_and_daemon(self) -> None:
        # 1) orgy.dispatch(StaticMethodRef) + 2) LustDict 동시성 + 3) orgy(1) 내부 .then() + 70개 체이닝 + 4) moan_as TLS 복원
        out, err, _ = self.run_lust(
            """
            role Worker {
                freeuse exposed position double(x) { climax x * 2 }
            }

            role SelfFmt {
                exposed touch pool
                exposed position moan_as() {
                    touch j = self.pool.dispatch(one_night() -> "ok")
                    kneel j
                    climax m"fmt({self})"
                }
            }

            crave position quick(x) { climax x + 1 }

            foreplay {
                // StaticMethodRef dispatch
                touch p_static = orgy(1)
                p_static.dispatch(Worker.double, 21)
                touch static_res = p_static.finish()

                // orgy(1) worker 내부에서 child.then() 대기 -> 데드락 없음
                touch p_nested = orgy(1)
                touch outer = p_nested.dispatch(one_night() -> {
                    touch inner = p_nested.dispatch(one_night() -> 10)
                    touch ch = inner.then(one_night(v) -> v * 3)
                    climax kneel ch
                })
                touch nested_res = p_nested.finish()

                // 70개 .then() 부착 후 작업 내부에서 crave 대기 -> 공용 풀 고갈 데드락 없음
                touch p_fan = orgy(1)
                touch root_job = p_fan.dispatch(one_night() -> {
                    refractory(20)
                    climax kneel quick(41)
                })
                touch chains = []
                caress i in 0 edging 70 {
                    chains.slide_in(root_job.then(one_night(v) -> v + i))
                }
                touch fan_vals = kneel chains
                p_fan.finish()

                // LustDict 동시 수정 + 문자열화 -> raw RuntimeError 없음
                touch shared = {}
                touch mutator = partner("Mut", one_night() -> {
                    caress i in 0 edging 200 {
                        shared[m"k{i}"] = i
                        shared.unfasten(m"k{i}")
                    }
                    climax "done"
                })
                caress j in 0 edging 100 {
                    touch s = shared roleplay_as String
                }
                touch mut_res = mutator.finish()

                // orgy(1) 인라인 실행 시 moan_as formatting_ids 복원
                touch p_fmt = orgy(1)
                touch sf = SelfFmt(p_fmt)
                touch fmt_str = p_fmt.dispatch(one_night() -> sf roleplay_as String)
                touch fmt_out = p_fmt.finish()

                moan(static_res, nested_res, fan_vals.depth(), fan_vals[69], mut_res, fmt_out)
            } aftercare
            """
        )
        self.assertEqual(err, "")
        self.assertEqual(out.strip(), "[42] [30, 10] 70 111 done [fmt(<SelfFmt instance>), ok]")

        # 모듈 본문 내 partner가 invite 호출 + 라이브 셀 export + 예약어 모듈명 차단
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            (tmp_dir / "conc_mod.ah").write_text(
                'touch count = 0\n'
                'position inc() { count += 1 }\n'
                'touch p = partner("ModP", one_night() -> {\n'
                '    invite "std/pleasure"\n'
                '    climax pleasure.bare(-7)\n'
                '})\n'
                'touch boot_val = kneel p\n',
                encoding="utf-8",
            )
            (tmp_dir / "raw.ah").write_text("touch x = 1\n", encoding="utf-8")
            main_ah = tmp_dir / "main.ah"
            main_ah.write_text(
                'invite "conc_mod"\n'
                'foreplay {\n'
                '    conc_mod.inc()\n'
                '    conc_mod.inc()\n'
                '    touch kw_blocked = soft\n'
                '    beg { invite "raw" } punish (ModuleInviteError as e) { kw_blocked = hard }\n'
                '    moan(conc_mod.boot_val, conc_mod.count, kw_blocked)\n'
                '} aftercare\n',
                encoding="utf-8",
            )
            interp = ls.Interpreter(debug=False)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                interp.run(main_ah.read_text(encoding="utf-8"), file_path=main_ah)
            self.assertEqual(buf.getvalue().strip(), "7 2 hard")

        # swallow(0) / swallow(soft) 및 moan_as()에서 moan() 호출하는 객체 전달 시 데드락 없음
        prompts_seen: list[str] = []

        def fake_input(p: str = "") -> str:
            prompts_seen.append(p)
            return "ok"

        with unittest.mock.patch("builtins.input", side_effect=fake_input):
            out3, err3, _ = self.run_lust(
                """
                role LoudPrompt {
                    exposed position moan_as() {
                        moan("inside-moan-as")
                        climax "PROMPT>"
                    }
                }
                foreplay {
                    swallow(0)
                    swallow(soft)
                    swallow(LoudPrompt())
                } aftercare
                """
            )
        self.assertEqual(err3, "")
        self.assertEqual(out3.strip(), "inside-moan-as")
        self.assertEqual(prompts_seen, ["0", "soft", "PROMPT>"])

        # 미대기 crave 작업이 있어도 데몬 풀 덕분에 프로세스가 즉시 종료됨
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "bg.ah"
            script.write_text(
                "crave position slow() { refractory(10000); climax 1 }\n"
                "foreplay { slow(); moan('exit-now') } aftercare\n",
                encoding="utf-8",
            )
            proc = subprocess.run(
                [sys.executable, str(ROOT_DIR / "LustScript.py"), str(script)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=4,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(proc.stdout.strip(), "exit-now")

        # 파일 인자 없이 실행하면 기본으로 REPL 진입
        proc_default_repl = subprocess.run(
            [sys.executable, str(ROOT_DIR / "LustScript.py")],
            input='touch a = 21\nmoan(a * 2)\nexit\n',
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=5,
            check=False,
        )
        self.assertEqual(proc_default_repl.returncode, 0, proc_default_repl.stderr)
        self.assertIn("Interactive REPL", proc_default_repl.stdout)
        self.assertIn("42", proc_default_repl.stdout)

        # --quiet --repl 모드에서 whisper 숨김 확인
        proc_repl = subprocess.run(
            [sys.executable, str(ROOT_DIR / "LustScript.py"), "--quiet", "--repl"],
            input='whisper("hidden")\nmoan("shown")\nexit\n',
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=5,
            check=False,
        )
        self.assertEqual(proc_repl.returncode, 0, proc_repl.stderr)
        self.assertNotIn("hidden", proc_repl.stdout)
        self.assertIn("shown", proc_repl.stdout)

    def test_builtin_error_clean_messages_early_climax_aftercare_and_abandoned_orgy_gc(self) -> None:
        # 내장 메서드 인자 개수 오류 시 파이썬 내부명(str.upper, <lambda>) 미노출
        with self.assertRaises(ls.LustTypeError) as ctx1:
            self.run_lust('foreplay { "abc".scream(1) } aftercare')
        self.assertIn("String.scream()", str(ctx1.exception))
        self.assertNotIn("str.upper", str(ctx1.exception))

        with self.assertRaises(ls.LustTypeError) as ctx2:
            self.run_lust("foreplay { [1].depth(1) } aftercare")
        self.assertIn("List.depth()", str(ctx2.exception))
        self.assertNotIn("<lambda>", str(ctx2.exception))

        # 함수 안 foreplay { climax ... }에서 aftercare 누락 시에도 NoAftercareWarning 출력
        out, err, _ = self.run_lust(
            """
            position early_exit() {
                foreplay {
                    climax 7
                }
            }
            foreplay {
                moan(early_exit())
            } aftercare
            """
        )
        self.assertEqual(out.strip(), "7")
        self.assertIn("NoAftercareWarning", err)

        # finish() 없이 버려진 orgy 풀은 GC 시 weakref.finalize로 워커 스레드 종료
        interp = ls.Interpreter(debug=False)
        pool = ls.LustOrgy(["GcPartnerA", "GcPartnerB"], interp)
        threads = list(pool._threads)
        self.assertTrue(all(t.is_alive() for t in threads))
        del pool
        gc.collect()
        deadline = time.monotonic() + 2.0
        while any(t.is_alive() for t in threads) and time.monotonic() < deadline:
            time.sleep(0.02)
        self.assertFalse(any(t.is_alive() for t in threads))

    def test_cli_version_help_eval_stdin_inspect_check_and_repl_help(self) -> None:
        cli_script = str(ROOT_DIR / "LustScript.py")

        def run_cli(*cli_args: str, stdin_text: Optional[str] = None) -> subprocess.CompletedProcess[str]:
            return subprocess.run(
                [sys.executable, cli_script, *cli_args],
                input=stdin_text,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=5,
                check=False,
            )

        # 버전 상수 및 -V / --version
        self.assertEqual(ls.LUSTSCRIPT_VERSION, "v2.3.0")
        self.assertEqual(ls.__version__, "v2.3.0")
        for flag in ("-V", "--version"):
            proc = run_cli(flag)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(proc.stdout.strip(), "LustScript v2.3.0 (Full-Immersion Edition)")

        # -h / --help 한글 도움말 및 예시
        for flag in ("-h", "--help"):
            proc = run_cli(flag)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("--version", proc.stdout)
            self.assertIn("--eval", proc.stdout)
            self.assertIn("--inspect", proc.stdout)
            self.assertIn("--check", proc.stdout)
            self.assertIn("실행 예시:", proc.stdout)

        # -c / --eval 및 -q 단축 플래그, 빈 문자열 처리
        proc_eval = run_cli("-c", 'whisper("dbg"); moan(20 + 22)')
        self.assertEqual(proc_eval.returncode, 0, proc_eval.stderr)
        self.assertIn("[whisper] dbg", proc_eval.stdout)
        self.assertIn("42", proc_eval.stdout)

        proc_quiet_eval = run_cli("-q", "--eval", 'whisper("hidden"); moan("ok")')
        self.assertEqual(proc_quiet_eval.returncode, 0, proc_quiet_eval.stderr)
        self.assertNotIn("hidden", proc_quiet_eval.stdout)
        self.assertEqual(proc_quiet_eval.stdout.strip(), "ok")

        proc_empty_eval = run_cli("-c", "")
        self.assertEqual(proc_empty_eval.returncode, 0, proc_empty_eval.stderr)
        self.assertEqual(proc_empty_eval.stdout, "")

        # '-' 표준 입력 실행 (선행 UTF-8 BOM 포함 허용)
        proc_stdin = run_cli("-", stdin_text='\ufeffforeplay { moan("from-stdin") } aftercare\n')
        self.assertEqual(proc_stdin.returncode, 0, proc_stdin.stderr)
        self.assertEqual(proc_stdin.stdout.strip(), "from-stdin")

        # --check: 실행 없이 문법만 검사 (부작용/런타임 예외 미발생)
        proc_check_ok = run_cli("--check", "-c", 'foreplay { moan("NO_RUN"); spank "boom" } aftercare')
        self.assertEqual(proc_check_ok.returncode, 0, proc_check_ok.stderr)
        self.assertEqual(proc_check_ok.stdout, "")
        self.assertEqual(proc_check_ok.stderr, "")

        proc_check_stdin = run_cli("--check", "-", stdin_text="touch x = 1 + 2\n")
        self.assertEqual(proc_check_stdin.returncode, 0, proc_check_stdin.stderr)
        self.assertEqual(proc_check_stdin.stdout, "")

        proc_check_err = run_cli("--check", "-c", "touch raw = 1")
        self.assertEqual(proc_check_err.returncode, 1)
        self.assertIn("LustSyntaxError", proc_check_err.stderr)

        with tempfile.TemporaryDirectory() as tmp:
            ok_file = Path(tmp) / "ok.ah"
            ok_file.write_text(
                "touch base = 10\nposition triple(n) { climax n * 3 }\nmoan(triple(base))\n",
                encoding="utf-8",
            )
            bad_file = Path(tmp) / "bad.ah"
            bad_file.write_text("foreplay {\n    moan(1)\n", encoding="utf-8")

            proc_check_file_ok = run_cli("--check", str(ok_file))
            self.assertEqual(proc_check_file_ok.returncode, 0, proc_check_file_ok.stderr)
            self.assertEqual(proc_check_file_ok.stdout, "")

            proc_check_file_bad = run_cli("--check", str(bad_file))
            self.assertEqual(proc_check_file_bad.returncode, 1)
            self.assertIn("LustSyntaxError", proc_check_file_bad.stderr)

            # -i / --inspect: 파일 실행 후 변수·함수 유지한 채 REPL 진입
            proc_inspect_file = run_cli(
                "-i",
                str(ok_file),
                stdin_text="moan(triple(base + 4))\nexit\n",
            )
            self.assertEqual(proc_inspect_file.returncode, 0, proc_inspect_file.stderr)
            self.assertIn("30", proc_inspect_file.stdout)
            self.assertIn("Interactive REPL", proc_inspect_file.stdout)
            self.assertIn("42", proc_inspect_file.stdout)

        # -i -c: 초기 코드에서 런타임 오류가 나도 상태 유지하며 REPL 진입
        proc_inspect_err = run_cli(
            "--inspect",
            "-c",
            'touch kept = 7; spank "fail-early"',
            stdin_text="moan(kept * 6)\nexit\n",
        )
        self.assertEqual(proc_inspect_err.returncode, 0)
        self.assertIn("SpankError", proc_inspect_err.stderr)
        self.assertIn("42", proc_inspect_err.stdout)

        # REPL 내부 help 명령어 확인
        proc_repl_help = run_cli(stdin_text="help\ntouch z = 9\nmoan(z)\nexit\n")
        self.assertEqual(proc_repl_help.returncode, 0, proc_repl_help.stderr)
        self.assertIn("LustScript (.ah) REPL 도움말", proc_repl_help.stdout)
        self.assertIn("exit, quit", proc_repl_help.stdout)
        self.assertIn("9", proc_repl_help.stdout)

        # 상호 배타 옵션 조합 거부 (exit code 2)
        for bad_args in (
            ("-c", "moan(1)", str(ROOT_DIR / "hello.ah")),
            ("--repl", str(ROOT_DIR / "hello.ah")),
            ("--repl", "-c", "moan(1)"),
            ("--check",),
            ("--check", "--repl"),
            ("--check", "-i", "-c", "moan(1)"),
        ):
            proc_bad = run_cli(*bad_args)
            self.assertEqual(proc_bad.returncode, 2, f"expected exit 2 for {bad_args}, got {proc_bad.returncode}")


if __name__ == "__main__":
    unittest.main()
