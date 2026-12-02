"""LustScript (.ah) v2.1 표준 라이브러리(unittest) 기반 종합 회귀 테스트 스위트."""

from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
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
        self.assertLustRaises(
            ls.CollarViolationError,
            'foreplay { touch xs = [1].collar("k"); xs.slide_in(2) } aftercare',
        )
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

    def test_builtin_demo_and_bundled_examples(self) -> None:
        out, err, interp = self.run_lust(ls.DEMO_CODE)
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


if __name__ == "__main__":
    unittest.main()
