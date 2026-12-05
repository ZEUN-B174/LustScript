"""
LustScript Web Runtime Adapter (Pyodide / Browser Web Worker)
=============================================================
LustScript.py 원본을 수정하지 않고 브라우저(Emscripten/Pyodide) 환경에서
100% 호환 실행하기 위한 경량 어댑터 모듈입니다.

주요 역할:
- Emscripten 싱글스레드 환경에서 crave/kneel(LustPromise), partner(LustPartner), orgy(LustOrgy) 호환 실행
- moan / whisper / whimper / warning / maid / error 이벤트를 구조화된 dict로 스트리밍
- SharedArrayBuffer/Atomics 기반 동기 swallow(prompt) 및 refractory(ms) 브리지 연동
- 멀티파일 가상 워크스페이스(/workspace) 마운트로 상대 경로 invite 지원
- 대화형 REPL 세션 및 실시간 raw 힙 / Promise / 최상위 변수 인스펙터 스냅샷 제공
"""

from __future__ import annotations

import concurrent.futures
import json
import math as py_math
import shutil
import sys
import threading
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

import LustScript


class _NoOpExecutor:
    """Emscripten 환경에서 OS 스레드를 생성하지 않는 더미 Executor."""

    def submit(self, fn: Callable[..., Any], *args: Any, **kwargs: Any) -> concurrent.futures.Future[Any]:
        return concurrent.futures.Future()

    def shutdown(self, wait: bool = True, *, cancel_futures: bool = False) -> None:
        return None


class WebLustPartner(LustScript.LustPartner):
    """싱글스레드 WASM 환경용 LustPartner 호환 래퍼 (LustPartner 상속으로 isinstance/fits 완벽 호환)."""

    def __init__(self, raw_args: tuple[Any, ...], interpreter: LustScript.Interpreter) -> None:
        name, fn, call_args = LustScript.LustPartner._parse_init_args(raw_args, interpreter)
        self._name = name
        self._interpreter = interpreter
        self._fn = fn
        self._call_args = call_args
        self._parent_gag = interpreter._get_gag_depth()
        self._status: str = "active"
        self._value: Any = None
        self._error: Optional[BaseException] = None
        self._executed: bool = False
        self._running_inline: bool = False
        self._done = threading.Event()
        self._thread = None  # type: ignore[assignment]
        self._thread_id = None

    @property
    def status(self) -> str:
        return self._status

    def finish(self, timeout: Any = None, *, _line: Optional[int] = None) -> Any:
        LustScript.LustPartner._validate_timeout(timeout, _line)
        if self._running_inline:
            raise LustScript.TangledBondageError(
                f"partner '{self._name}'이(가) 자기 자신의 종료를 기다리려다 스스로 얽혔습니다 (Self-Deadlock).",
                _line,
            )
        if not self._executed:
            snap = self._interpreter._snapshot_tls()
            next_depth = snap[3] + 1
            if self._interpreter.max_call_depth > 0 and next_depth > self._interpreter.max_call_depth:
                self._error = LustScript.OverstimulatedError(
                    f"호출 깊이가 너무 깊어 한도({self._interpreter.max_call_depth}회)를 초과했습니다.",
                    _line,
                )
                self._status = "ruined"
                self._executed = True
            else:
                self._running_inline = True
                try:
                    self._interpreter._reset_tls(gag_depth=self._parent_gag, call_depth=next_depth)
                    res = self._interpreter.call_function(self._fn, self._call_args, _line)
                    self._value = res
                    self._status = "satisfied"
                except LustScript.LustRuntimeError as exc:
                    self._error = exc
                    self._status = "ruined"
                except Exception as exc:
                    self._error = LustScript.LustRuntimeError(
                        f"partner '{self._name}' 실행 중 오류: {exc}", _line
                    )
                    self._status = "ruined"
                finally:
                    self._executed = True
                    self._running_inline = False
                    self._done.set()
                    self._interpreter._restore_tls(snap)
        if self._status == "satisfied":
            return self._value
        if isinstance(self._error, LustScript.LustRuntimeError):
            raise self._error
        raise LustScript.LustRuntimeError(
            f"partner '{self._name}' 실행 중 오류: {self._error}", _line
        )


class WebLustOrgy(LustScript.LustOrgy):
    """싱글스레드 WASM 환경용 LustOrgy 호환 래퍼 (LustOrgy 상속으로 isinstance/fits 완벽 호환)."""

    def __init__(self, partners: Any, interpreter: LustScript.Interpreter) -> None:
        self._partner_names = LustScript.LustOrgy._parse_partners(partners, interpreter)
        self._interpreter = interpreter
        self._promises: List[LustScript.LustPromise] = []
        self._finished = False
        self._running_inline = False

    def _is_worker_thread(self) -> bool:
        return self._running_inline

    def _should_run_inline(self) -> bool:
        return True

    def dispatch(self, fn: Any, *args: Any) -> LustScript.LustPromise:
        if self._finished:
            raise LustScript.LustRuntimeError(
                "이미 finish()로 종료된 orgy 풀에는 작업을 추가할 수 없습니다."
            )
        if not isinstance(
            fn,
            (
                LustScript.LustFunction,
                LustScript.BoundMethod,
                LustScript.StaticMethodRef,
                LustScript.LustBuiltin,
            ),
        ):
            raise LustScript.LustTypeError(
                "orgy.dispatch()에는 position, one_night 또는 role 메서드를 넘겨야 합니다."
            )
        parent_gag = self._interpreter._get_gag_depth()
        arg_list = list(args)
        promise = LustScript.LustPromise(
            name=f"orgy:{LustScript.LustOrgy._task_label(fn)}",
            interpreter=self._interpreter,
        )

        def runner(base_call_depth: int = 0) -> None:
            next_depth = base_call_depth + 1
            if self._interpreter.max_call_depth > 0 and next_depth > self._interpreter.max_call_depth:
                promise._ruin(
                    LustScript.OverstimulatedError(
                        f"호출 깊이가 너무 깊어 한도({self._interpreter.max_call_depth}회)를 초과했습니다."
                    )
                )
                return
            prev_running = self._running_inline
            self._running_inline = True
            self._interpreter._reset_tls(gag_depth=parent_gag, call_depth=next_depth)
            try:
                res = self._interpreter.call_function(fn, arg_list, None)
                promise._satisfy(res)
            except LustScript.LustRuntimeError as exc:
                promise._ruin(exc)
            except Exception as exc:
                promise._ruin(LustScript.RuinedPromiseError(f"orgy 작업 실행 중 오류: {exc}"))
            finally:
                if not promise._event.is_set():
                    promise._ruin(LustScript.RuinedPromiseError("orgy 작업이 비정상 종료되었습니다."))
                self._running_inline = prev_running
                self._interpreter._reset_tls()

        promise._bind_orgy_task(runner, self)
        if isinstance(self._interpreter, WebInterpreter):
            self._interpreter._tracked_promises.append(promise)
        self._promises.append(promise)
        return promise

    def finish(self, timeout: Any = None, *, _line: Optional[int] = None) -> LustScript.LustList:
        LustScript.LustOrgy._validate_timeout(timeout, _line)
        if self._running_inline:
            raise LustScript.TangledBondageError(
                "orgy 풀의 partner가 자기 자신이 속한 orgy의 finish()를 기다리려다 스스로 얽혔습니다 (Self-Deadlock).",
                _line,
            )
        if self._finished:
            raise LustScript.LustRuntimeError("이미 finish()로 종료된 orgy 풀입니다.", _line)
        idx = 0
        try:
            while idx < len(self._promises):
                p = self._promises[idx]
                idx += 1
                if not p._event.is_set():
                    p._try_run_inline()
            final_promises = list(self._promises)
        finally:
            self._finished = True
            self._promises.clear()
        results = LustScript.LustList()
        for p in final_promises:
            results.append(p.await_result(_line))
        return results


def _safe_preview(val: Any, max_len: int = 120) -> str:
    try:
        text = LustScript.format_lust_value(val)
    except Exception:
        text = repr(val)
    if len(text) > max_len:
        return text[: max_len - 1] + "…"
    return text


class WebInterpreter(LustScript.Interpreter):
    """브라우저 Web Worker와 구조화 이벤트로 통신하는 LustScript 인터프리터."""

    def __init__(
        self,
        debug: bool = True,
        emit_fn: Optional[Callable[[Dict[str, Any]], None]] = None,
        swallow_fn: Optional[Callable[[str], str]] = None,
        sleep_fn: Optional[Callable[[float], None]] = None,
        single_thread: Optional[bool] = None,
    ) -> None:
        self._emit_fn = emit_fn or (lambda _evt: None)
        self._swallow_fn = swallow_fn
        self._sleep_fn = sleep_fn
        self._single_thread = (
            (sys.platform == "emscripten") if single_thread is None else bool(single_thread)
        )
        self._tracked_promises: List[LustScript.LustPromise] = []
        super().__init__(debug=debug)
        if self._single_thread:
            try:
                self._async_pool.shutdown(wait=False)
            except Exception:
                pass
            self._async_pool = _NoOpExecutor()  # type: ignore[assignment]

    def _emit_event(self, event: Dict[str, Any]) -> None:
        self._emit_fn(event)

    def _in_async_pool_thread(self) -> bool:
        if self._single_thread:
            return True
        return super()._in_async_pool_thread()

    def _is_single_thread(self) -> bool:
        return self._single_thread or super()._is_single_thread()

    def _track_promise(self, promise: LustScript.LustPromise) -> None:
        if promise not in self._tracked_promises:
            self._tracked_promises.append(promise)

    def _submit_async(self, fn: Callable[[], None]) -> concurrent.futures.Future[Any]:
        owner = getattr(fn, "__self__", None)
        if isinstance(owner, LustScript.LustPromise):
            self._track_promise(owner)
        if self._single_thread:
            return concurrent.futures.Future()
        return super()._submit_async(fn)

    def _emit_stdout(self, text: str) -> None:
        with self._io_lock:
            self._emit_event({"kind": "moan", "text": text})

    def _emit_warning(self, name: str, message: str) -> None:
        with self._io_lock:
            self._emit_event({"kind": "warning", "name": name, "text": message})

    def _register_builtins(self) -> None:
        super()._register_builtins()

        def web_whimper(*args: Any) -> None:
            msg = " ".join(LustScript.format_lust_value(a) for a in args)
            with self._io_lock:
                self._emit_event({"kind": "whimper", "text": msg})

        def web_whisper(*args: Any) -> None:
            if not self.debug:
                return
            msg = " ".join(LustScript.format_lust_value(a) for a in args)
            with self._io_lock:
                self._emit_event({"kind": "whisper", "text": msg})

        def web_maid() -> int:
            cleaned = self.heap.sweep_all()
            with self._io_lock:
                self._emit_event(
                    {"kind": "maid", "text": f"백그라운드 정리 완료: 미해제 메모리 {cleaned}개 회수됨."}
                )
            return cleaned

        def web_swallow(prompt: Any = "") -> str:
            prompt_text = "" if prompt is None else LustScript.format_lust_value(prompt)
            if self._swallow_fn is None:
                raise LustScript.LustRuntimeError(
                    "현재 환경에서는 대화형 swallow() 입력 브리지가 연결되어 있지 않습니다."
                )
            with self._io_lock:
                return str(self._swallow_fn(prompt_text))

        def web_refractory(ms: Any) -> None:
            if not LustScript._is_number(ms) or ms < 0 or not py_math.isfinite(ms):
                raise LustScript.LustTypeError(
                    "refractory(ms)에는 0 이상의 유한한 밀리초 숫자가 필요합니다."
                )
            secs = float(ms) / 1000.0
            if self._sleep_fn is not None:
                self._sleep_fn(secs)
            else:
                time.sleep(secs)

        def web_partner(*args: Any) -> LustScript.LustPartner:
            if self._single_thread:
                return WebLustPartner(args, self)
            return LustScript.LustPartner(args, self)

        def web_orgy(partners: Any = 2) -> LustScript.LustOrgy:
            if self._single_thread:
                return WebLustOrgy(partners, self)
            return LustScript.LustOrgy(partners, self)

        overrides = {
            "whimper": web_whimper,
            "whisper": web_whisper,
            "maid": web_maid,
            "swallow": web_swallow,
            "refractory": web_refractory,
            "partner": web_partner,
            "orgy": web_orgy,
        }
        for name, fn in overrides.items():
            if name in self.builtins_env.cells:
                self.builtins_env.cells[name].value = LustScript.LustBuiltin(name, fn)

    def get_inspector_state(self) -> Dict[str, Any]:
        """현재 가상 힙, Promise 상태, 최상위 변수 스냅샷을 JSON 직렬화 가능한 형태로 반환합니다."""
        with self.heap._lock:
            active_slots = [
                {
                    "addr": f"0x{addr:04x}",
                    "type": LustScript.lust_type_name(val),
                    "value": _safe_preview(val, 96),
                }
                for addr, val in sorted(self.heap._memory.items())
            ]
            freed_slots = [f"0x{addr:04x}" for addr in sorted(self.heap._freed)]

        promises: List[Dict[str, Any]] = []
        for idx, p in enumerate(self._tracked_promises[-50:], start=1):
            st = p.status
            entry: Dict[str, Any] = {
                "id": idx,
                "name": p.name,
                "status": st,
            }
            if st == "satisfied":
                entry["detail"] = _safe_preview(p._value, 80)
            elif st == "ruined" and p._error is not None:
                entry["detail"] = str(p._error)[:100]
            promises.append(entry)

        globals_list: List[Dict[str, Any]] = []
        for name, cell in self.global_env.cells.items():
            globals_list.append(
                {
                    "name": name,
                    "kind": "chastity" if cell.is_const else "touch",
                    "type": LustScript.lust_type_name(cell.value),
                    "value": _safe_preview(cell.value, 96),
                }
            )

        return {
            "heap": {
                "active": active_slots,
                "freed": freed_slots,
                "leakedCount": len(active_slots),
            },
            "promises": promises,
            "globals": globals_list,
        }


class WebRuntime:
    """Web Worker 안에서 스크립트 실행 및 영속 REPL을 관리하는 세션 매니저."""

    def __init__(
        self,
        workspace_root: str = "/workspace",
        emit_fn: Optional[Callable[[Dict[str, Any]], None]] = None,
        swallow_fn: Optional[Callable[[str], str]] = None,
        sleep_fn: Optional[Callable[[float], None]] = None,
        single_thread: Optional[bool] = None,
    ) -> None:
        self.workspace_root = Path(workspace_root)
        self.emit_fn = emit_fn or (lambda _evt: None)
        self.swallow_fn = swallow_fn
        self.sleep_fn = sleep_fn
        self.single_thread = single_thread
        self._repl_interp: Optional[WebInterpreter] = None
        self._repl_buffer: List[str] = []

    def _safe_workspace_path(self, rel_name: str) -> Path:
        cleaned = rel_name.replace("\\", "/").lstrip("/")
        parts = [p for p in cleaned.split("/") if p and p != "."]
        if not parts or any(p == ".." for p in parts):
            raise LustScript.LustRuntimeError(f"허용되지 않는 워크스페이스 파일 이름입니다: {rel_name}")
        return self.workspace_root.joinpath(*parts)

    def _sync_workspace(self, files: Dict[str, str]) -> None:
        if self.workspace_root.exists():
            shutil.rmtree(self.workspace_root)
        self.workspace_root.mkdir(parents=True, exist_ok=True)
        for name, content in files.items():
            target = self._safe_workspace_path(name)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")

    def run_workspace(
        self,
        files_json: str,
        entry_file: str = "main.ah",
        debug: bool = True,
    ) -> str:
        files: Dict[str, str] = json.loads(files_json)
        self._sync_workspace(files)
        entry_path = self._safe_workspace_path(entry_file)
        if not entry_path.is_file():
            raise LustScript.LustRuntimeError(f"실행할 파일 '{entry_file}'을 찾을 수 없습니다.")

        source = entry_path.read_text(encoding="utf-8-sig")
        interp = WebInterpreter(
            debug=debug,
            emit_fn=self.emit_fn,
            swallow_fn=self.swallow_fn,
            sleep_fn=self.sleep_fn,
            single_thread=self.single_thread,
        )

        started = time.perf_counter()
        result: Dict[str, Any] = {"ok": True}
        try:
            interp.run(source, check_leaks=True, file_path=entry_path)
            if interp.exit_code is not None:
                result["exitCode"] = interp.exit_code
        except RecursionError:
            err = LustScript.OverstimulatedError("호출 또는 표현식 중첩 깊이가 한도를 초과했습니다.")
            result = {
                "ok": False,
                "needsMore": False,
                "errorType": err.kind,
                "line": err.line,
                "message": err.raw_message,
                "fullError": str(err),
            }
            self.emit_fn({"kind": "error", "errorType": err.kind, "line": err.line, "message": err.raw_message, "text": str(err)})
        except LustScript.LustError as err:
            result = {
                "ok": False,
                "errorType": err.kind,
                "line": err.line,
                "message": err.raw_message,
                "fullError": str(err),
            }
            self.emit_fn(
                {
                    "kind": "error",
                    "errorType": err.kind,
                    "line": err.line,
                    "message": err.raw_message,
                    "text": str(err),
                }
            )
        except Exception as exc:
            result = {
                "ok": False,
                "errorType": exc.__class__.__name__,
                "line": None,
                "message": str(exc),
                "fullError": f"{exc.__class__.__name__}: {exc}",
            }
            self.emit_fn(
                {
                    "kind": "error",
                    "errorType": exc.__class__.__name__,
                    "line": None,
                    "message": str(exc),
                    "text": f"내부 런타임 오류 ({exc.__class__.__name__}): {exc}",
                }
            )
        finally:
            elapsed_ms = round((time.perf_counter() - started) * 1000.0, 2)
            result["elapsedMs"] = elapsed_ms
            result["inspector"] = interp.get_inspector_state()

        return json.dumps(result, ensure_ascii=False)

    def repl_reset(self, debug: bool = True) -> str:
        self._repl_interp = WebInterpreter(
            debug=debug,
            emit_fn=self.emit_fn,
            swallow_fn=self.swallow_fn,
            sleep_fn=self.sleep_fn,
            single_thread=self.single_thread,
        )
        self._repl_buffer.clear()
        return json.dumps(
            {
                "ok": True,
                "needsMore": False,
                "inspector": self._repl_interp.get_inspector_state(),
            },
            ensure_ascii=False,
        )

    def repl_eval(self, line: str, debug: bool = True, files_json: Optional[str] = None) -> str:
        if files_json is not None:
            files: Dict[str, str] = json.loads(files_json)
            self._sync_workspace(files)

        if self._repl_interp is None:
            self._repl_interp = WebInterpreter(
                debug=debug,
                emit_fn=self.emit_fn,
                swallow_fn=self.swallow_fn,
                sleep_fn=self.sleep_fn,
                single_thread=self.single_thread,
            )
        else:
            self._repl_interp.debug = debug

        if not self._repl_buffer and line.strip() in (".reset", "reset"):
            return self.repl_reset(debug=debug)

        self._repl_buffer.append(line)
        code = "\n".join(self._repl_buffer)
        balance = LustScript.count_brace_balance(code)
        if balance > 0:
            return json.dumps(
                {
                    "ok": True,
                    "needsMore": True,
                    "inspector": self._repl_interp.get_inspector_state(),
                },
                ensure_ascii=False,
            )

        self._repl_buffer.clear()
        if not code.strip():
            return json.dumps(
                {
                    "ok": True,
                    "needsMore": False,
                    "inspector": self._repl_interp.get_inspector_state(),
                },
                ensure_ascii=False,
            )

        interp = self._repl_interp
        result: Dict[str, Any] = {"ok": True, "needsMore": False}
        entry_anchor = self.workspace_root / "__repl__.ah"
        interp._file_stack.append(entry_anchor)
        interp._get_frame_stack().append(LustScript._ExecFrame("<repl>", "__repl__.ah", None))
        try:
            tokens = LustScript.Lexer(code).tokenize()
            program = LustScript.Parser(tokens).parse()
            if len(program.statements) == 1 and isinstance(program.statements[0], LustScript.ExprStmt):
                val = interp.eval_expr(program.statements[0].expr, interp.global_env)
                if val is not None:
                    result["value"] = LustScript.format_lust_value(val)
                    result["valueType"] = LustScript.lust_type_name(val)
            else:
                for stmt in program.statements:
                    interp.exec_stmt(stmt, interp.global_env)
        except LustScript._DismissSignal as sig:
            result["exitCode"] = sig.code
        except LustScript._ClimaxSignal:
            err = LustScript.LustRuntimeError(
                "'climax'는 함수(position/one_night) 내부에서만 사용할 수 있습니다."
            )
            result = {
                "ok": False,
                "needsMore": False,
                "errorType": err.kind,
                "line": err.line,
                "message": err.raw_message,
                "fullError": str(err),
            }
            self.emit_fn({"kind": "error", "errorType": err.kind, "line": err.line, "message": err.raw_message, "text": str(err)})
        except (LustScript._SafewordSignal, LustScript._DeeperSignal):
            err = LustScript.LustRuntimeError(
                "'safeword'/'deeper'는 반복문(thrust/caress) 내부에서만 사용할 수 있습니다."
            )
            result = {
                "ok": False,
                "needsMore": False,
                "errorType": err.kind,
                "line": err.line,
                "message": err.raw_message,
                "fullError": str(err),
            }
            self.emit_fn({"kind": "error", "errorType": err.kind, "line": err.line, "message": err.raw_message, "text": str(err)})
        except RecursionError:
            err = LustScript.OverstimulatedError("호출 또는 표현식 중첩 깊이가 한도를 초과했습니다.")
            result = {
                "ok": False,
                "needsMore": False,
                "errorType": err.kind,
                "line": err.line,
                "message": err.raw_message,
                "fullError": str(err),
            }
            self.emit_fn({"kind": "error", "errorType": err.kind, "line": err.line, "message": err.raw_message, "text": str(err)})
        except LustScript.LustError as err:
            if isinstance(err, LustScript.LustRuntimeError):
                interp._attach_error_context(err)
            result = {
                "ok": False,
                "needsMore": False,
                "errorType": err.kind,
                "line": err.line,
                "message": err.raw_message,
                "fullError": str(err),
            }
            self.emit_fn(
                {
                    "kind": "error",
                    "errorType": err.kind,
                    "line": err.line,
                    "message": err.raw_message,
                    "text": str(err),
                }
            )
        except Exception as exc:
            result = {
                "ok": False,
                "needsMore": False,
                "errorType": exc.__class__.__name__,
                "line": None,
                "message": str(exc),
                "fullError": f"{exc.__class__.__name__}: {exc}",
            }
            self.emit_fn(
                {
                    "kind": "error",
                    "errorType": exc.__class__.__name__,
                    "line": None,
                    "message": str(exc),
                    "text": f"내부 런타임 오류 ({exc.__class__.__name__}): {exc}",
                }
            )
        finally:
            interp._get_frame_stack().pop()
            interp._file_stack.pop()
            result["inspector"] = interp.get_inspector_state()

        return json.dumps(result, ensure_ascii=False)
