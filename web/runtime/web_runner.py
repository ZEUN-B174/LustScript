"""
LustScript Web Runtime Adapter (Pyodide / Browser Web Worker)
=============================================================
LustScript.py 원본을 수정하지 않고 브라우저(Emscripten/Pyodide) 환경에서
100% 호환 실행하기 위한 경량 어댑터 모듈입니다.

주요 역할:
- Emscripten 싱글스레드 환경에서 crave/kneel(LustPromise) 및 orgy(LustOrgy) 호환 실행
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


class WebLustOrgy(LustScript.LustOrgy):
    """싱글스레드 WASM 환경용 LustOrgy 호환 래퍼 (LustOrgy 상속으로 isinstance/fits 완벽 호환)."""

    def __init__(self, workers: Any, interpreter: LustScript.Interpreter) -> None:
        if not LustScript._is_int(workers) or workers < 1:
            raise LustScript.LustTypeError("orgy(n)의 파트너 수는 1 이상의 정수여야 합니다.")
        self._workers = workers
        self._tasks: List[tuple[Any, List[Any], int]] = []
        self._interpreter = interpreter
        self._finished = False

    def dispatch(self, fn: Any, *args: Any) -> None:
        if self._finished:
            raise LustScript.LustRuntimeError(
                "이미 finish()로 종료된 orgy 풀에는 작업을 추가할 수 없습니다."
            )
        if not isinstance(fn, (LustScript.LustFunction, LustScript.BoundMethod, LustScript.StaticMethodRef)):
            raise LustScript.LustTypeError(
                "orgy.dispatch()에는 position, one_night 또는 role 메서드를 넘겨야 합니다."
            )
        parent_gag = self._interpreter._get_gag_depth()
        self._tasks.append((fn, list(args), parent_gag))

    def finish(self) -> LustScript.LustList:
        if self._finished:
            raise LustScript.LustRuntimeError("이미 finish()로 종료된 orgy 풀입니다.")
        self._finished = True
        results = LustScript.LustList()
        snap = self._interpreter._snapshot_tls()
        try:
            for fn, arg_list, parent_gag in self._tasks:
                self._interpreter._reset_tls(gag_depth=parent_gag)
                results.append(self._interpreter.call_function(fn, arg_list, None))
        finally:
            self._tasks.clear()
            self._interpreter._restore_tls(snap)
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

    def _submit_async(self, fn: Callable[[], None]) -> concurrent.futures.Future[Any]:
        owner = getattr(fn, "__self__", None)
        if isinstance(owner, LustScript.LustPromise):
            self._tracked_promises.append(owner)
        if self._single_thread:
            return concurrent.futures.Future()
        return super()._submit_async(fn)

    def _emit_stdout(self, text: str) -> None:
        with self._io_lock:
            if text.startswith("[whisper] "):
                self._emit_event({"kind": "whisper", "text": text[len("[whisper] "):]})
            elif text.startswith("[maid] "):
                self._emit_event({"kind": "maid", "text": text[len("[maid] "):]})
            else:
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

        def web_swallow(prompt: Any = "") -> str:
            prompt_text = LustScript.format_lust_value(prompt) if prompt else ""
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

        def web_orgy(workers: Any = 2) -> LustScript.LustOrgy:
            if self._single_thread:
                return WebLustOrgy(workers, self)
            return LustScript.LustOrgy(workers, self)

        overrides = {
            "whimper": web_whimper,
            "swallow": web_swallow,
            "refractory": web_refractory,
            "orgy": web_orgy,
        }
        for name, fn in overrides.items():
            if name in self.builtins_env.cells:
                self.builtins_env.cells[name].value = fn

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
        except LustScript.LustError as err:
            result = {
                "ok": False,
                "errorType": err.__class__.__name__,
                "line": err.line,
                "message": err.raw_message,
                "fullError": str(err),
            }
            self.emit_fn(
                {
                    "kind": "error",
                    "errorType": err.__class__.__name__,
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
        except LustScript._ClimaxSignal:
            err = LustScript.LustRuntimeError(
                "'climax'는 함수(position/one_night) 내부에서만 사용할 수 있습니다."
            )
            result = {
                "ok": False,
                "needsMore": False,
                "errorType": err.__class__.__name__,
                "line": err.line,
                "message": err.raw_message,
                "fullError": str(err),
            }
            self.emit_fn({"kind": "error", "errorType": err.__class__.__name__, "line": err.line, "message": err.raw_message, "text": str(err)})
        except (LustScript._SafewordSignal, LustScript._DeeperSignal):
            err = LustScript.LustRuntimeError(
                "'safeword'/'deeper'는 반복문(thrust/caress) 내부에서만 사용할 수 있습니다."
            )
            result = {
                "ok": False,
                "needsMore": False,
                "errorType": err.__class__.__name__,
                "line": err.line,
                "message": err.raw_message,
                "fullError": str(err),
            }
            self.emit_fn({"kind": "error", "errorType": err.__class__.__name__, "line": err.line, "message": err.raw_message, "text": str(err)})
        except LustScript.LustError as err:
            result = {
                "ok": False,
                "needsMore": False,
                "errorType": err.__class__.__name__,
                "line": err.line,
                "message": err.raw_message,
                "fullError": str(err),
            }
            self.emit_fn(
                {
                    "kind": "error",
                    "errorType": err.__class__.__name__,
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
            interp._file_stack.pop()
            result["inspector"] = interp.get_inspector_state()

        return json.dumps(result, ensure_ascii=False)
