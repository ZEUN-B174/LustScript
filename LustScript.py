r"""
LustScript (.ah) Interpreter v2.4.0 (Full-Immersion Edition)
============================================================
컴퓨터공학의 핵심 개념과 심화 문법을 LustScript 어휘와 세계관으로 완벽 구현한
단일 파일 재귀 하강(Recursive-Descent) 인터프리터입니다.

지원 기능:
- 프로그램 구조: foreplay { ... } aftercare (누락 시 NoAftercareWarning)
- 변수/상수/구조 분해: touch / chastity (재할당 시 ChastityViolationError),
  리스트·딕셔너리 구조 분해(touch [a, *rest] = ..., touch {k, k2: v = 0} = ...), 다중 대입(a, b = b, a)
- 리터럴/컬렉션/형변환/타입 검사: hard, soft, dry, 숫자(1_000, 1e5, 0xff, 0b1010, 0o77),
  문자열("..."/'...', \uXXXX/\u{...}/\xXX/\0), 바이트열(b"..."/b'...', flesh()), Moan-string(m"...{expr:spec}..." 포맷 지정자 지원),
  리스트([..., *xs]), 딕셔너리({k: v, **d}), 집합(harem([...])), 열거형(vow), roleplay_as (Bytes 포함), taste(x), x fits Type|Role|Contract|Taboo|Vow
- 연산자: 산술(+, -, *, /, ~/, %, **), 비트(&, |, ^, ~, <<, >>), 단항(+, -, ~, not),
  복합 대입(+=, -=, *=, /=, ~/=, %=, **=, &=, |=, ^=, <<=, >>=, ??=),
  비교(==, !=, 숫자/문자열/Bytes < <= > >=), 멤버십(in / not in), Null 병합(??), 옵셔널 체이닝(?. / ?.[ / ?.(),
  삼항 조건(cond ? a : b), 논리(and, or, not), 증감(harder, gentler)
- 컬렉션/문자열/바이트/제너레이터/열거형 전용 메서드 & collar 락 (파이썬 내장 메서드 누수 완전 차단):
  - 공통 길이: .depth()
  - List: slide_in, slip_in, pull_out, banish, cleanse, tame, dress_up, seduce, melt_into, stroke,
          holds, spot, lace, peel, flip, hold_back, collar, uncollar, is_collared, spoil, depth
  - Dict: kinks, desires, pairs, into, peek, unfasten, cleanse, entangle, claim, confess,
          collar, uncollar, is_collared, spoil, depth
  - Set (harem): claim, dismiss, release, cleanse, holds, depth, to_list, entangle, overlap,
                 exclude, clash, bows_to, dominates, seduce, dress_up, stroke, collar, uncollar, is_collared, spoil
  - Bytes (b"..." / flesh): depth, decode, hex, peel, holds, to_list
  - Vow (열거형): members, from_value, from_name, depth (멤버 속성: name, value, vow)
  - Flow (tease_out 제너레이터): next, is_spent, take, skip, dress_up, seduce, collect, close
  - String: scream, purr, undress, tear, swap, hides, leads_with, trails_with,
            peel, muffle, pant, depth
  - 전용 예외: TooDeepError, OverstimulatedError, RangeLimitError, DryCollectionError,
              DryPullOutError, HardLimitError, TabooKeyError, ChastityViolationError,
              CollarViolationError, VaultError, PillowtalkError, FetishError, TrystError, SwearError
- 제어문: tease / rough, fantasy / scene / rough (구조적 패턴 매칭: fits Type as v, [a, *rest], {k: v}, _, tease 가드),
          thrust (동적 실행 상한 / --no-limits), embrace res [as alias] { ... } (자동 리소스 정리),
          caress [i,] x in iterable { ... } (RangeExpr·Flow·Pipe·Bytes·Vow·caress_flow() 지원),
          범위 표현식(edging / all_the_way / pace), deeper, safeword
- 함수/제너레이터/클로저: position (기본값 매개변수, *rest, **kwargs, 키워드 인자 fn(a=1, **d), 호출 스프레드 *arr, 후행 쉼표),
               climax (도달 불가 코드 감지 시 PrematureClimaxError), tease_out (지연 제너레이터 Flow), one_night (람다)
- 데코레이터: @gag (moan 음소거), @blindfold (에러 위치 및 원인·스택 은폐), @getter/@setter (role 프로퍼티), 사용자 정의 @expr 데코레이터
- 예외 처리/테스트: beg / punish (내장·커스텀 taboo 다중 분기, 구조화 에러 객체 kind/message/line/file/trace/trace_text/cause) /
             soothe / spank (생성·전달·단독 재발생), taboo 커스텀 예외 계층 선언, swear(cond, msg) 단언, --test 테스트 러너
- 입출력/유틸: moan, whimper, whisper, swallow, refractory(ms), taste(x), harem([iter]), flesh([src]), pipe([cap]), race(tasks), swear(cond)
- 가상 raw 메모리: raw { ... }, leash(var), yank(ptr), stretch(val), drain(ptr), maid()
  (해제된 메모리 접근 시 BarebackSegfault, 미해제 종료 시 StickyLeakWarning)
- 동시성/동기화: cuffs (tie_up / untie, 데드락 시 TangledBondageError), partner (단일 스레드), orgy (워커 파트너 스레드 풀), pipe (스레드 안전 채널)
- 객체지향/상속: dom role / role / sub, contract / submits_to, obey, master, self,
  freeuse (정적 필드·메서드), @getter/@setter 프로퍼티, position moan_as() (문자열화 훅),
  caress_flow() (커스텀 이터러블), enter_embrace()/leave_embrace() (자동 리소스 정리),
  연산자 오버로딩(op_add/sub/mul/div/floordiv/mod/pow/eq/lt/le/gt/ge/index/set_index/contains/neg),
  접근 제어자 exposed / intimate / locked (상속 간 locked 필드·메서드 완전 격리 지원,
  위반 시 BoundaryViolationError, ContractBreachError, DisobedienceError)
- 비동기/프라미스: crave position (공용 스레드 풀 기반), kneel expr (단일/리스트 병렬 대기),
  Promise 상태(aching / satisfied / ruined), .then() / .on_ruin() / .cancel() / .is_cancelled() / .await_for(timeout), race(tasks, timeout)
- 모듈 시스템: invite "module.ah" [as alias], from "module.ah" invite a, b [as c],
  locked 최상위 비공개 심볼 제어, chamber.is_main() 엔트리포인트 가드,
  내장 표준 모듈("std/pleasure", "std/afterglow", "std/vault", "std/chamber", "std/pillowtalk", "std/fetish", "std/tryst", "std/trial"),
  모듈 캐싱 및 순환 참조 감지(CircularInviteError)

사용법:
  python LustScript.py                      # 대화형 REPL 모드 실행
  python LustScript.py script.ah            # .ah 파일 실행
  python LustScript.py -c "moan(1 + 2)"     # 한 줄 코드 즉시 실행
  python LustScript.py -                    # 표준 입력(stdin)에서 코드 실행
  python LustScript.py -i script.ah         # 실행 후 상태를 유지한 채 REPL 진입
  python LustScript.py --check script.ah    # 실행 없이 문법(렉싱·파싱)만 검사
  python LustScript.py --test [paths...]    # test_*.ah / *_test.ah 테스트 실행
  python LustScript.py -q script.ah         # whisper 디버그 로그 비활성화 (--quiet)
  python LustScript.py --repl               # 대화형 REPL 모드 명시 실행
  python LustScript.py -V                   # 버전 정보 출력 (--version)
  python LustScript.py -h                   # 도움말 출력 (--help)
"""

from __future__ import annotations

import argparse
from collections import deque
import concurrent.futures
import datetime
import http.server
import inspect
import json as py_json
import math as py_math
import os
import platform as py_platform
import queue
import random as py_random
import re as py_re
import shutil
import socketserver
import sys
import urllib.error
import urllib.parse
import urllib.request
import weakref
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, Generator, Iterator, List, Optional, Tuple

LUSTSCRIPT_VERSION = "v2.4.0"
LUSTSCRIPT_SERIES = "v2.4"
LUSTSCRIPT_EDITION = "Full-Immersion Edition"
__version__ = LUSTSCRIPT_VERSION


# =============================================================================
# 1. 커스텀 에러 및 내부 제어 시그널 정의
# =============================================================================

@dataclass(frozen=True)
class CallFrame:
    """런타임 호출 스택 프레임."""
    name: str
    file: str
    line: Optional[int]


@dataclass
class _ExecFrame:
    """실행 중 현재 호출 스택의 가변 프레임."""
    name: str
    file: str
    line: Optional[int] = None


class LustError(Exception):
    """LustScript 모든 예외의 최상위 클래스."""

    def __init__(
        self,
        message: str,
        line: Optional[int] = None,
        *,
        file: Optional[str] = None,
        trace: Optional[List[CallFrame]] = None,
        taboo_type: Optional[Any] = None,
        cause: Optional[Any] = None,
    ) -> None:
        self.raw_message = message
        self.line = line
        self.file = file
        self.trace: List[CallFrame] = list(trace) if trace else []
        self.taboo_type = taboo_type
        self.cause = cause
        self._is_blindfolded = False
        super().__init__(self.format_summary())

    @property
    def kind(self) -> str:
        if self.taboo_type is not None:
            return self.taboo_type.name
        return self.__class__.__name__

    def format_summary(self) -> str:
        loc = f" [line {self.line}]" if self.line is not None else ""
        return f"{self.kind}{loc}: {self.raw_message}"

    def format_full(self) -> str:
        summary = self.format_summary()
        if self._is_blindfolded or not self.trace:
            return summary
        lines = [summary, "  스택 추적 (최근 호출이 아래):"]
        for frame in self.trace:
            loc = f"{frame.file}:{frame.line}" if frame.line is not None else frame.file
            lines.append(f"    at {frame.name} ({loc})")
        return "\n".join(lines)

    def __str__(self) -> str:
        return self.format_full()


class LustSyntaxError(LustError):
    """문법(렉싱/파싱) 오류."""


class LustRuntimeError(LustError):
    """일반 런타임 오류."""


class LustNameError(LustRuntimeError):
    """정의되지 않은 변수/함수 접근 오류."""


class LustTypeError(LustRuntimeError):
    """타입 불일치 오류."""


class TooDeepError(LustRuntimeError):
    """리스트나 문자열의 인덱스 범위를 벗어났을 때 발생."""


class OverstimulatedError(LustRuntimeError):
    """함수 호출, 재귀 또는 비동기 체이닝 중첩 깊이가 한도(150회)를 초과했을 때 발생."""


class RangeLimitError(LustRuntimeError):
    """범위 표현식(edging / all_the_way) 크기가 상한(100,000개)을 초과했을 때 발생."""


class DryCollectionError(LustRuntimeError):
    """비어 있는 컬렉션에서 요소를 추출하거나 최솟값·최댓값 등을 구하려 할 때 발생."""


class DryPullOutError(DryCollectionError):
    """비어 있는 리스트에서 pull_out()을 시도할 때 발생."""


class HardLimitError(LustRuntimeError):
    """딕셔너리에 존재하지 않는 키(하드 리밋)에 접근하거나 해제하려 할 때 발생."""


class TabooKeyError(LustTypeError):
    """딕셔너리 키로 사용할 수 없는 금기 타입(리스트/딕셔너리 등)을 넣으려 할 때 발생."""


class ChastityViolationError(LustRuntimeError):
    """chastity 상수를 재선언·재할당·변조하려 할 때 발생."""


class CollarViolationError(ChastityViolationError):
    """collar로 잠긴 컬렉션을 변경하거나 잘못된 열쇠·영구 잠금을 해제하려 할 때 발생."""


class PrematureClimaxError(LustRuntimeError):
    """블록 내에 도달할 수 없는 코드가 남아있는데 climax를 호출했을 때 발생."""


class IgnoredSafewordException(LustRuntimeError):
    """thrust 루프가 한계 횟수를 초과해 무한 루프에 빠졌을 때 발생."""


class BarebackSegfault(LustRuntimeError):
    """해제되었거나 잘못된 메모리 포인터를 yank/drain하려 할 때 발생."""


class RawRequiredError(LustRuntimeError):
    """raw { ... } 블록 바깥에서 포인터나 힙 메모리를 조작하려 할 때 발생."""


class TangledBondageError(LustRuntimeError):
    """cuffs 락 또는 partner/orgy의 데드락, 타임아웃, 잘못된 해제 시 발생."""


class SpankError(LustRuntimeError):
    """사용자가 spank 키워드로 직접 던진 예외."""


class BoundaryViolationError(LustRuntimeError):
    """locked 또는 intimate 멤버의 접근 경계를 침범했을 때 발생."""


class ContractBreachError(LustRuntimeError):
    """submits_to로 계약한 contract의 필수 메서드를 제대로 구현하지 않았을 때 발생."""


class DisobedienceError(LustRuntimeError):
    """상위 dom 클래스에 없는 메서드에 obey(오버라이드)를 선언했을 때 발생."""


class RuinedPromiseError(LustRuntimeError):
    """crave 비동기 작업이 ruined 상태로 실패했을 때 발생."""


class ModuleInviteError(LustRuntimeError):
    """invite로 모듈을 불러오지 못했을 때 발생."""


class CircularInviteError(ModuleInviteError):
    """모듈들이 서로를 순환 invite할 때 발생."""


class BlindfoldedError(LustRuntimeError):
    """@blindfold 데코레이터가 적용된 함수에서 예외가 탈출할 때 스택/원인을 가림."""

    def __init__(self) -> None:
        super().__init__(
            "??? (blindfolded: 눈이 가려져 에러 발생 위치와 상세 원인을 알 수 없습니다.)",
            line=None,
        )
        self._is_blindfolded = True


class VaultError(LustRuntimeError):
    """std/vault 파일·디렉터리 I/O 작업 중 발생한 오류."""


class PillowtalkError(LustRuntimeError):
    """std/pillowtalk JSON 직렬화/역직렬화 중 발생한 오류."""


class FetishError(LustRuntimeError):
    """std/fetish 정규표현식 문법 또는 매칭 중 발생한 오류."""


class TrystError(LustRuntimeError):
    """std/tryst HTTP 클라이언트/서버 및 네트워크 작업 중 발생한 오류."""


class SwearError(LustRuntimeError):
    """swear() 또는 std/trial 단언(assertion) 실패 시 발생."""


RUNTIME_ERROR_TYPES: Dict[str, type[LustRuntimeError]] = {
    "LustRuntimeError": LustRuntimeError,
    "LustNameError": LustNameError,
    "LustTypeError": LustTypeError,
    "TabooKeyError": TabooKeyError,
    "TooDeepError": TooDeepError,
    "OverstimulatedError": OverstimulatedError,
    "RangeLimitError": RangeLimitError,
    "DryCollectionError": DryCollectionError,
    "DryPullOutError": DryPullOutError,
    "HardLimitError": HardLimitError,
    "ChastityViolationError": ChastityViolationError,
    "CollarViolationError": CollarViolationError,
    "PrematureClimaxError": PrematureClimaxError,
    "IgnoredSafewordException": IgnoredSafewordException,
    "BarebackSegfault": BarebackSegfault,
    "RawRequiredError": RawRequiredError,
    "TangledBondageError": TangledBondageError,
    "SpankError": SpankError,
    "BoundaryViolationError": BoundaryViolationError,
    "ContractBreachError": ContractBreachError,
    "DisobedienceError": DisobedienceError,
    "RuinedPromiseError": RuinedPromiseError,
    "ModuleInviteError": ModuleInviteError,
    "CircularInviteError": CircularInviteError,
    "BlindfoldedError": BlindfoldedError,
    "VaultError": VaultError,
    "PillowtalkError": PillowtalkError,
    "FetishError": FetishError,
    "TrystError": TrystError,
    "SwearError": SwearError,
}


# 내부 제어 흐름용 시그널 (일반 예외로 잡히지 않도록 Exception 직접 상속)
class _ClimaxSignal(Exception):
    def __init__(self, value: Any) -> None:
        self.value = value


class _SafewordSignal(Exception):
    pass


class _DeeperSignal(Exception):
    pass


class _DismissSignal(Exception):
    """chamber.dismiss(code)로 정상 종료를 요청할 때 사용하는 내부 시그널."""

    def __init__(self, code: int = 0) -> None:
        self.code = code


# =============================================================================
# 2. 렉서 (Lexer / Tokenizer)
# =============================================================================

KEYWORDS = {
    "foreplay": "FOREPLAY",
    "aftercare": "AFTERCARE",
    "touch": "TOUCH",
    "chastity": "CHASTITY",
    "hard": "HARD",
    "soft": "SOFT",
    "dry": "DRY",
    "tease": "TEASE",
    "rough": "ROUGH",
    "fantasy": "FANTASY",
    "scene": "SCENE",
    "thrust": "THRUST",
    "caress": "CARESS",
    "in": "IN",
    "edging": "EDGING",
    "all_the_way": "ALL_THE_WAY",
    "pace": "PACE",
    "deeper": "DEEPER",
    "safeword": "SAFEWORD",
    "harder": "HARDER",
    "gentler": "GENTLER",
    "position": "POSITION",
    "climax": "CLIMAX",
    "one_night": "ONE_NIGHT",
    "beg": "BEG",
    "punish": "PUNISH",
    "soothe": "SOOTHE",
    "spank": "SPANK",
    "taboo": "TABOO",
    "tease_out": "TEASE_OUT",
    "vow": "VOW",
    "embrace": "EMBRACE",
    "raw": "RAW",
    "leash": "LEASH",
    "yank": "YANK",
    "roleplay_as": "ROLEPLAY_AS",
    "fits": "FITS",
    "role": "ROLE",
    "dom": "DOM",
    "sub": "SUB",
    "contract": "CONTRACT",
    "submits_to": "SUBMITS_TO",
    "obey": "OBEY",
    "freeuse": "FREEUSE",
    "exposed": "EXPOSED",
    "intimate": "INTIMATE",
    "locked": "LOCKED",
    "crave": "CRAVE",
    "kneel": "KNEEL",
    "from": "FROM",
    "invite": "INVITE",
    "as": "AS",
    "and": "AND",
    "or": "OR",
    "not": "NOT",
}

THREE_CHAR_TOKENS = {
    "**=": "STAR_STAR_ASSIGN",
    "~/=": "TILDE_SLASH_ASSIGN",
    "??=": "QUESTION_QUESTION_ASSIGN",
    "<<=": "LSHIFT_ASSIGN",
    ">>=": "RSHIFT_ASSIGN",
}

TWO_CHAR_TOKENS = {
    "->": "ARROW",
    "==": "EQ",
    "!=": "NEQ",
    "<=": "LTE",
    ">=": "GTE",
    "+=": "PLUS_ASSIGN",
    "-=": "MINUS_ASSIGN",
    "*=": "STAR_ASSIGN",
    "/=": "SLASH_ASSIGN",
    "%=": "PERCENT_ASSIGN",
    "**": "STAR_STAR",
    "~/": "TILDE_SLASH",
    "??": "QUESTION_QUESTION",
    "?.": "QDOT",
    "<<": "LSHIFT",
    ">>": "RSHIFT",
    "&=": "AMP_ASSIGN",
    "|=": "PIPE_ASSIGN",
    "^=": "CARET_ASSIGN",
}

SINGLE_CHAR_TOKENS = {
    "(": "LPAREN",
    ")": "RPAREN",
    "{": "LBRACE",
    "}": "RBRACE",
    "[": "LBRACKET",
    "]": "RBRACKET",
    ",": "COMMA",
    ".": "DOT",
    ":": "COLON",
    ";": "SEMICOLON",
    "?": "QUESTION",
    "+": "PLUS",
    "-": "MINUS",
    "*": "STAR",
    "/": "SLASH",
    "%": "PERCENT",
    "@": "AT",
    "=": "ASSIGN",
    "<": "LT",
    ">": "GT",
    "&": "AMP",
    "|": "PIPE",
    "^": "CARET",
    "~": "TILDE",
}

COMPOUND_ASSIGN_OPS = {
    "PLUS_ASSIGN": "+",
    "MINUS_ASSIGN": "-",
    "STAR_ASSIGN": "*",
    "SLASH_ASSIGN": "/",
    "TILDE_SLASH_ASSIGN": "~/",
    "PERCENT_ASSIGN": "%",
    "STAR_STAR_ASSIGN": "**",
    "AMP_ASSIGN": "&",
    "PIPE_ASSIGN": "|",
    "CARET_ASSIGN": "^",
    "LSHIFT_ASSIGN": "<<",
    "RSHIFT_ASSIGN": ">>",
    "QUESTION_QUESTION_ASSIGN": "??",
}


BUILTIN_DECORATORS = frozenset({"gag", "blindfold", "getter", "setter"})
VALID_DECORATORS = BUILTIN_DECORATORS


def _is_ascii_digit(ch: str) -> bool:
    return "0" <= ch <= "9"


def _is_number(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool)


def _is_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool)


@dataclass(frozen=True)
class Token:
    kind: str
    value: Any
    line: int
    col: int


class Lexer:
    """LustScript 소스 코드를 토큰 스트림으로 분해합니다."""

    def __init__(self, source: str, start_line: int = 1) -> None:
        if source.startswith("\ufeff"):
            source = source[1:]
        self.source = source
        self.pos = 0
        self.line = start_line
        self.col = 1
        self.length = len(source)

    def _peek(self, offset: int = 0) -> str:
        idx = self.pos + offset
        return self.source[idx] if idx < self.length else "\0"

    def _advance(self) -> str:
        ch = self.source[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return ch

    def _skip_whitespace_and_comments(self) -> None:
        while self.pos < self.length:
            ch = self._peek()
            if ch in (" ", "\t", "\r", "\n"):
                self._advance()
            elif ch == "/" and self._peek(1) == "/":
                while self.pos < self.length and self._peek() != "\n":
                    self._advance()
            elif ch == "/" and self._peek(1) == "*":
                start_line = self.line
                self._advance()
                self._advance()
                closed = False
                while self.pos < self.length:
                    if self._peek() == "*" and self._peek(1) == "/":
                        self._advance()
                        self._advance()
                        closed = True
                        break
                    self._advance()
                if not closed:
                    raise LustSyntaxError("닫히지 않은 블록 주석(/* ... */)입니다.", start_line)
            else:
                break

    def _read_escape(self, start_line: int) -> str:
        """문자열 / moan-string 내부의 '\\' 직후 이스케이프 시퀀스를 해석합니다."""
        if self.pos >= self.length:
            raise LustSyntaxError("문자열 이스케이프가 끝나지 않았습니다.", start_line)
        esc = self._advance()
        escapes = {"n": "\n", "t": "\t", "r": "\r", "\\": "\\", '"': '"', "'": "'", "0": "\0"}
        if esc in escapes:
            return escapes[esc]
        if esc == "x":
            hex_digits: List[str] = []
            for _ in range(2):
                ch = self._peek()
                if ch in "0123456789abcdefABCDEF":
                    hex_digits.append(self._advance())
                else:
                    raise LustSyntaxError(
                        "\\x 이스케이프에는 16진수 2자리(\\xXX)가 필요합니다.", start_line
                    )
            return chr(int("".join(hex_digits), 16))
        if esc == "u":
            if self._peek() == "{":
                self._advance()  # '{'
                hex_digits = []
                while self.pos < self.length and self._peek() != "}":
                    ch = self._peek()
                    if ch in "0123456789abcdefABCDEF":
                        hex_digits.append(self._advance())
                    else:
                        raise LustSyntaxError(
                            "\\u{...} 유니코드 이스케이프에는 16진수만 사용할 수 있습니다.",
                            start_line,
                        )
                if self.pos >= self.length or self._peek() != "}":
                    raise LustSyntaxError("닫히지 않은 \\u{...} 유니코드 이스케이프입니다.", start_line)
                self._advance()  # '}'
                if not hex_digits or len(hex_digits) > 6:
                    raise LustSyntaxError(
                        "\\u{...} 유니코드 이스케이프에는 1~6자리 16진수가 필요합니다.", start_line
                    )
                code_point = int("".join(hex_digits), 16)
                if code_point > 0x10FFFF:
                    raise LustSyntaxError("유효 범위를 벗어난 유니코드 코드 포인트입니다.", start_line)
                return chr(code_point)
            hex_digits = []
            for _ in range(4):
                ch = self._peek()
                if ch in "0123456789abcdefABCDEF":
                    hex_digits.append(self._advance())
                else:
                    raise LustSyntaxError(
                        "\\u 이스케이프에는 16진수 4자리(\\uXXXX) 또는 \\u{...}가 필요합니다.",
                        start_line,
                    )
            return chr(int("".join(hex_digits), 16))
        return esc

    def _read_string(self, quote: str, start_line: int, start_col: int) -> Token:
        self._advance()
        chars: List[str] = []
        while self.pos < self.length and self._peek() != quote:
            ch = self._advance()
            if ch == "\\":
                chars.append(self._read_escape(start_line))
            else:
                chars.append(ch)
        if self.pos >= self.length:
            raise LustSyntaxError("닫히지 않은 문자열 리터럴입니다.", start_line)
        self._advance()
        return Token("STRING", "".join(chars), start_line, start_col)

    def _scan_raw_string(self, quote: str, start_line: int) -> str:
        """보간 표현식 내부의 일반 문자열 리터럴을 원문 그대로 스캔합니다."""
        buf: List[str] = [self._advance()]  # opening quote
        while self.pos < self.length and self._peek() != quote:
            ch = self._advance()
            buf.append(ch)
            if ch == "\\":
                if self.pos >= self.length:
                    raise LustSyntaxError("문자열 이스케이프가 끝나지 않았습니다.", start_line)
                buf.append(self._advance())
        if self.pos >= self.length:
            raise LustSyntaxError("닫히지 않은 문자열 리터럴입니다.", start_line)
        buf.append(self._advance())  # closing quote
        return "".join(buf)

    def _scan_raw_moan_string(self, start_line: int) -> str:
        """보간 표현식 내부의 중첩 moan-string(m\"...\")을 원문 그대로 스캔합니다."""
        buf: List[str] = [self._advance()]  # 'm'
        quote = self._advance()
        buf.append(quote)
        while self.pos < self.length and self._peek() != quote:
            ch = self._peek()
            if ch == "\\":
                buf.append(self._advance())
                if self.pos >= self.length:
                    raise LustSyntaxError("문자열 이스케이프가 끝나지 않았습니다.", start_line)
                esc = self._advance()
                buf.append(esc)
                if esc == "u" and self._peek() == "{":
                    buf.append(self._advance())  # '{'
                    while self.pos < self.length and self._peek() not in ("}", quote):
                        buf.append(self._advance())
                    if self.pos < self.length and self._peek() == "}":
                        buf.append(self._advance())
            elif ch == "{":
                if self._peek(1) == "{":
                    buf.append(self._advance())
                    buf.append(self._advance())
                else:
                    nested_line = self.line
                    buf.append(self._advance())  # '{'
                    buf.append(self._read_interpolation_expr(nested_line))
                    buf.append("}")
            elif ch == "}":
                if self._peek(1) == "}":
                    buf.append(self._advance())
                    buf.append(self._advance())
                else:
                    raise LustSyntaxError(
                        "moan-string 안에서 단독 '}'는 '}}'로 이스케이프해야 합니다.", self.line
                    )
            else:
                buf.append(self._advance())
        if self.pos >= self.length:
            raise LustSyntaxError("닫히지 않은 moan-string 리터럴입니다.", start_line)
        buf.append(self._advance())  # closing quote
        return "".join(buf)

    def _read_interpolation_expr(self, expr_line: int) -> str:
        """moan-string의 '{' 직후부터 대응되는 '}' 직전까지 표현식 원문을 추출합니다."""
        depth = 1
        buf: List[str] = []
        while self.pos < self.length:
            ch = self._peek()
            if ch == "m" and self._peek(1) in ('"', "'") and (
                not buf or not (buf[-1].isalnum() or buf[-1] == "_")
            ):
                buf.append(self._scan_raw_moan_string(self.line))
            elif ch in ('"', "'"):
                buf.append(self._scan_raw_string(ch, self.line))
            elif ch == "/" and self._peek(1) == "*":
                c_line = self.line
                buf.append(self._advance())
                buf.append(self._advance())
                closed = False
                while self.pos < self.length:
                    if self._peek() == "*" and self._peek(1) == "/":
                        buf.append(self._advance())
                        buf.append(self._advance())
                        closed = True
                        break
                    buf.append(self._advance())
                if not closed:
                    raise LustSyntaxError("닫히지 않은 블록 주석(/* ... */)입니다.", c_line)
            elif ch == "/" and self._peek(1) == "/":
                while self.pos < self.length and self._peek() != "\n":
                    buf.append(self._advance())
            elif ch == "{":
                depth += 1
                buf.append(self._advance())
            elif ch == "}":
                depth -= 1
                self._advance()
                if depth == 0:
                    return "".join(buf)
                buf.append("}")
            else:
                buf.append(self._advance())
        raise LustSyntaxError("닫히지 않은 moan-string 보간('{')입니다.", expr_line)

    def _read_moan_string(self, start_line: int, start_col: int) -> Token:
        self._advance()  # 'm'
        quote = self._advance()
        parts: List[Tuple[bool, str, int]] = []
        lit_chars: List[str] = []
        lit_line = self.line

        while self.pos < self.length and self._peek() != quote:
            ch = self._peek()
            if ch == "\\":
                self._advance()
                lit_chars.append(self._read_escape(start_line))
            elif ch == "{":
                if self._peek(1) == "{":
                    self._advance()
                    self._advance()
                    lit_chars.append("{")
                else:
                    if lit_chars:
                        parts.append((False, "".join(lit_chars), lit_line))
                        lit_chars = []
                    expr_line = self.line
                    self._advance()  # '{'
                    expr_src = self._read_interpolation_expr(expr_line)
                    if not expr_src.strip():
                        raise LustSyntaxError(
                            "moan-string 보간 '{}' 안에는 표현식이 필요합니다.", expr_line
                        )
                    parts.append((True, expr_src, expr_line))
                    lit_line = self.line
            elif ch == "}":
                if self._peek(1) == "}":
                    self._advance()
                    self._advance()
                    lit_chars.append("}")
                else:
                    raise LustSyntaxError(
                        "moan-string 안에서 단독 '}'는 '}}'로 이스케이프해야 합니다.", self.line
                    )
            else:
                lit_chars.append(self._advance())

        if self.pos >= self.length:
            raise LustSyntaxError("닫히지 않은 moan-string 리터럴입니다.", start_line)
        self._advance()  # closing quote
        if lit_chars:
            parts.append((False, "".join(lit_chars), lit_line))
        return Token("MOAN_STRING", parts, start_line, start_col)

    def _read_digits_with_sep(self, allowed: str, start_line: int) -> str:
        digits: List[str] = []
        prev_sep = False
        while self.pos < self.length:
            ch = self._peek()
            if ch in allowed:
                digits.append(self._advance())
                prev_sep = False
            elif ch == "_":
                if not digits or prev_sep:
                    raise LustSyntaxError("숫자 리터럴에서 '_' 구분자 위치가 잘못되었습니다.", start_line)
                self._advance()
                prev_sep = True
            else:
                break
        if prev_sep:
            raise LustSyntaxError("숫자 리터럴 끝에 '_'를 둘 수 없습니다.", start_line)
        return "".join(digits)

    def _read_number(self, start_line: int, start_col: int) -> Token:
        # 16진수(0x), 2진수(0b), 8진수(0o) 정수 리터럴
        if self._peek() == "0" and self._peek(1) in ("x", "X", "b", "B", "o", "O"):
            self._advance()  # '0'
            prefix = self._advance().lower()
            base_map = {
                "x": (16, "0123456789abcdefABCDEF"),
                "b": (2, "01"),
                "o": (8, "01234567"),
            }
            base, allowed = base_map[prefix]
            digits = self._read_digits_with_sep(allowed, start_line)
            if not digits or self._peek().isalnum() or self._peek() == "_":
                raise LustSyntaxError(
                    f"잘못된 {base}진수 리터럴입니다 ('0{prefix}...').", start_line
                )
            return Token("NUMBER", int(digits, base), start_line, start_col)

        dec_digits = "0123456789"
        int_part = self._read_digits_with_sep(dec_digits, start_line)
        parts: List[str] = [int_part]
        is_float = False

        if self._peek() == "." and _is_ascii_digit(self._peek(1)):
            is_float = True
            parts.append(self._advance())  # '.'
            parts.append(self._read_digits_with_sep(dec_digits, start_line))

        if self._peek() in ("e", "E"):
            is_float = True
            parts.append(self._advance())  # 'e' | 'E'
            if self._peek() in ("+", "-"):
                parts.append(self._advance())
            exp_part = self._read_digits_with_sep(dec_digits, start_line)
            if not exp_part:
                raise LustSyntaxError("잘못된 지수 표기 숫자 리터럴입니다.", start_line)
            parts.append(exp_part)

        if self._peek().isalpha() or self._peek() == "_":
            raise LustSyntaxError(
                f"잘못된 숫자 리터럴입니다 ('{''.join(parts)}{self._peek()}...').", start_line
            )

        text = "".join(parts)
        try:
            value: Any = float(text) if is_float else int(text)
        except ValueError:
            raise LustSyntaxError(
                "정수 리터럴의 자릿수가 허용 한도를 초과했습니다.", start_line
            )
        return Token("NUMBER", value, start_line, start_col)

    def _read_bytes_string(self, start_line: int, start_col: int) -> Token:
        self._advance()  # 'b'
        quote = self._advance()
        buf = bytearray()
        while self.pos < self.length and self._peek() != quote:
            ch = self._advance()
            if ch == "\\":
                if self.pos >= self.length:
                    raise LustSyntaxError("바이트 문자열 이스케이프가 끝나지 않았습니다.", start_line)
                esc = self._advance()
                simple = {
                    "n": 10,
                    "t": 9,
                    "r": 13,
                    "\\": 92,
                    '"': 34,
                    "'": 39,
                    "0": 0,
                }
                if esc in simple:
                    buf.append(simple[esc])
                elif esc == "x":
                    h1, h2 = self._peek(0), self._peek(1)
                    if not (
                        h1 in "0123456789abcdefABCDEF" and h2 in "0123456789abcdefABCDEF"
                    ):
                        raise LustSyntaxError("잘못된 \\xXX 바이트 이스케이프 시퀀스입니다.", start_line)
                    self._advance()
                    self._advance()
                    buf.append(int(h1 + h2, 16))
                else:
                    buf.extend(esc.encode("utf-8"))
            else:
                buf.extend(ch.encode("utf-8"))
        if self.pos >= self.length:
            raise LustSyntaxError("닫히지 않은 바이트 문자열 리터럴입니다.", start_line)
        self._advance()
        return Token("BYTES", bytes(buf), start_line, start_col)

    def _read_identifier(self, start_line: int, start_col: int) -> Token:
        chars: List[str] = []
        while self.pos < self.length and (self._peek().isalnum() or self._peek() == "_"):
            chars.append(self._advance())
        word = "".join(chars)
        kind = KEYWORDS.get(word, "IDENT")
        return Token(kind, word, start_line, start_col)

    def tokenize(self) -> List[Token]:
        tokens: List[Token] = []
        while self.pos < self.length:
            self._skip_whitespace_and_comments()
            if self.pos >= self.length:
                break

            start_line, start_col = self.line, self.col
            ch = self._peek()

            if ch == "m" and self._peek(1) in ('"', "'"):
                tokens.append(self._read_moan_string(start_line, start_col))
            elif ch == "b" and self._peek(1) in ('"', "'"):
                tokens.append(self._read_bytes_string(start_line, start_col))
            elif ch in ('"', "'"):
                tokens.append(self._read_string(ch, start_line, start_col))
            elif _is_ascii_digit(ch):
                tokens.append(self._read_number(start_line, start_col))
            elif ch.isalpha() or ch == "_":
                tokens.append(self._read_identifier(start_line, start_col))
            else:
                three = ch + self._peek(1) + self._peek(2)
                two = ch + self._peek(1)
                if three in THREE_CHAR_TOKENS:
                    self._advance()
                    self._advance()
                    self._advance()
                    tokens.append(Token(THREE_CHAR_TOKENS[three], three, start_line, start_col))
                elif two in TWO_CHAR_TOKENS:
                    self._advance()
                    self._advance()
                    tokens.append(Token(TWO_CHAR_TOKENS[two], two, start_line, start_col))
                elif ch in SINGLE_CHAR_TOKENS:
                    self._advance()
                    tokens.append(Token(SINGLE_CHAR_TOKENS[ch], ch, start_line, start_col))
                else:
                    raise LustSyntaxError(f"알 수 없는 문자입니다: '{ch}'", start_line)

        tokens.append(Token("EOF", None, self.line, self.col))
        return tokens


def count_brace_balance(source: str) -> int:
    """
    REPL 입력 버퍼의 중괄호({ / }) 균형을 계산합니다.
    일반 문자열, moan-string(m"..." 보간 포함), 주석(//, /* ... */)을 인식하며,
    닫히지 않은 블록 주석이나 moan-string 보간이 남아 있으면 양수(1 이상)를 반환합니다.
    """
    balance = 0
    i = 0
    n = len(source)
    in_string: Optional[str] = None
    in_block_comment = False
    # 각 원소는 [quote, interp_brace_depth]; interp_brace_depth == 0이면 리터럴 영역
    moan_stack: List[List[Any]] = []

    while i < n:
        ch = source[i]
        nxt = source[i + 1] if i + 1 < n else "\0"

        if in_block_comment:
            if ch == "*" and nxt == "/":
                in_block_comment = False
                i += 2
            else:
                i += 1
            continue

        if in_string is not None:
            if ch == "\\":
                i += 2
                continue
            if ch == in_string:
                in_string = None
            i += 1
            continue

        if moan_stack and moan_stack[-1][1] == 0:
            quote = moan_stack[-1][0]
            if ch == "\\":
                if nxt == "u" and i + 2 < n and source[i + 2] == "{":
                    i += 3
                    while i < n and source[i] not in ("}", quote):
                        i += 1
                    if i < n and source[i] == "}":
                        i += 1
                else:
                    i += 2
                continue
            if ch == quote:
                moan_stack.pop()
                i += 1
                continue
            if ch == "{" and nxt == "{":
                i += 2
                continue
            if ch == "}" and nxt == "}":
                i += 2
                continue
            if ch == "{":
                moan_stack[-1][1] = 1
                i += 1
                continue
            i += 1
            continue

        # 일반 코드 구간 (또는 moan-string 보간 표현식 내부)
        prev_ch = source[i - 1] if i > 0 else ""
        if ch == "m" and nxt in ('"', "'") and not (prev_ch.isalnum() or prev_ch == "_"):
            moan_stack.append([nxt, 0])
            i += 2
        elif ch in ('"', "'"):
            in_string = ch
            i += 1
        elif ch == "/" and nxt == "/":
            i += 2
            while i < n and source[i] != "\n":
                i += 1
        elif ch == "/" and nxt == "*":
            in_block_comment = True
            i += 2
        elif ch == "{":
            if moan_stack:
                moan_stack[-1][1] += 1
            else:
                balance += 1
            i += 1
        elif ch == "}":
            if moan_stack:
                moan_stack[-1][1] -= 1
            else:
                balance -= 1
            i += 1
        elif ch in ("(", "["):
            if not moan_stack:
                balance += 1
            i += 1
        elif ch in (")", "]"):
            if not moan_stack:
                balance -= 1
            i += 1
        else:
            i += 1

    if in_block_comment or in_string is not None or moan_stack:
        return max(balance, 1)
    return balance


# =============================================================================
# 3. 추상 구문 트리 (AST 노드 정의)
# =============================================================================

@dataclass
class Program:
    statements: List[Any]


@dataclass
class ForeplayStmt:
    body: List[Any]
    has_aftercare: bool
    line: int


@dataclass
class ParamSpec:
    name: str
    default: Optional[Any] = None
    has_default: bool = False
    is_variadic: bool = False
    is_kw_variadic: bool = False
    line: int = 0


@dataclass
class DecoratorSpec:
    expr: Any  # VarExpr | MemberExpr | CallExpr
    builtin_name: Optional[str]  # "gag" | "blindfold" | "getter" | "setter" | None
    line: int


@dataclass
class KeywordArg:
    name: str
    value: Any
    line: int


@dataclass
class KwSpreadArg:
    expr: Any
    line: int


@dataclass
class DestructListPattern:
    items: List[Tuple[bool, Any]]  # (is_starred, name | Expr | nested pattern)
    line: int


@dataclass
class DestructDictEntry:
    key: str
    target: Any  # str | nested pattern
    default: Optional[Any]
    has_default: bool
    line: int


@dataclass
class DestructDictPattern:
    entries: List[DestructDictEntry]
    line: int


@dataclass
class VarDecl:
    name: str
    init: Any
    is_const: bool
    line: int
    is_locked: bool = False


@dataclass
class DestructVarDecl:
    pattern: Any  # DestructListPattern | DestructDictPattern
    value: Any
    is_const: bool
    line: int
    is_locked: bool = False


@dataclass
class AssignStmt:
    target: Any
    value: Any
    line: int


@dataclass
class CompoundAssignStmt:
    target: Any
    op: str  # "+" | "-" | "*" | "/" | "%" | "**"
    value: Any
    line: int


@dataclass
class DestructAssignStmt:
    pattern: DestructListPattern
    value: Any
    line: int


@dataclass
class PostfixMutateStmt:
    target: Any
    op: str  # "harder" | "gentler"
    line: int


@dataclass
class TeaseStmt:
    condition: Any
    then_body: List[Any]
    else_body: Optional[List[Any]]
    line: int


@dataclass
class MatchWildcard:
    line: int


@dataclass
class MatchBind:
    name: str
    line: int


@dataclass
class MatchStar:
    name: Optional[str]
    line: int


@dataclass
class MatchLiteral:
    value: Any
    line: int


@dataclass
class MatchValueExpr:
    expr: Any
    line: int


@dataclass
class MatchListPattern:
    items: List[Any]
    line: int


@dataclass
class MatchDictPattern:
    entries: List[Tuple[Any, Any]]  # (key_literal, sub_pattern)
    line: int


@dataclass
class SceneBranch:
    values: List[Any]
    body: List[Any]
    line: int
    kind: str = "values"  # "values" | "fits" | "list" | "dict" | "wildcard"
    pattern: Any = None
    bind_name: Optional[str] = None
    guard: Optional[Any] = None


@dataclass
class FantasyStmt:
    subject: Any
    scenes: List[SceneBranch]
    default_body: Optional[List[Any]]
    line: int


@dataclass
class ThrustStmt:
    condition: Any
    body: List[Any]
    line: int


@dataclass
class CaressStmt:
    first_var: str
    second_var: Optional[str]
    iterable: Any
    body: List[Any]
    line: int


@dataclass
class DeeperStmt:
    line: int


@dataclass
class SafewordStmt:
    line: int


@dataclass
class PositionDecl:
    name: str
    params: List[ParamSpec]
    body: List[Any]
    decorators: List[str]
    line: int
    is_locked: bool = False
    is_generator: bool = False


@dataclass
class ClimaxStmt:
    value: Optional[Any]
    line: int


@dataclass
class TeaseOutStmt:
    value: Any
    line: int


@dataclass
class TabooDecl:
    name: str
    parent_expr: Optional[Any]  # None | VarExpr | MemberExpr
    line: int
    is_locked: bool = False


@dataclass
class VowDecl:
    name: str
    members: List[Tuple[str, Optional[Any], int]]  # (member_name, value_expr | None, line)
    line: int
    is_locked: bool = False


@dataclass
class EmbraceStmt:
    expr: Any
    alias: Optional[str]
    body: List[Any]
    line: int


@dataclass
class PunishClause:
    err_types: Optional[List[str]]  # None이면 전체 LustRuntimeError 포착 ("Name" 또는 "mod.Name")
    err_name: str
    body: List[Any]
    line: int


@dataclass
class BegPunishStmt:
    try_body: List[Any]
    punish_clauses: List[PunishClause]
    soothe_body: Optional[List[Any]]
    line: int


@dataclass
class SpankStmt:
    value: Optional[Any]  # None이면 현재 punish 예외 재발생
    line: int


@dataclass
class RawBlockStmt:
    body: List[Any]
    line: int


@dataclass
class InviteStmt:
    module_path: str
    alias: Optional[str]
    line: int
    is_locked: bool = False


@dataclass
class FromInviteStmt:
    module_path: str
    items: List[Tuple[str, str]]  # (orig_name, bind_name)
    line: int
    is_locked: bool = False


@dataclass
class CravePositionDecl:
    name: str
    params: List[ParamSpec]
    body: List[Any]
    decorators: List[str]
    line: int
    is_locked: bool = False


@dataclass
class ContractMethodSig:
    name: str
    params: List[ParamSpec]
    line: int
    is_async: bool = False


@dataclass
class ContractDecl:
    name: str
    methods: List[ContractMethodSig]
    line: int
    is_locked: bool = False


@dataclass
class RoleFieldDecl:
    name: str
    init: Any
    is_const: bool
    visibility: str  # "exposed" | "intimate" | "locked"
    line: int
    is_static: bool = False


@dataclass
class RoleMethodDecl:
    name: str
    params: List[ParamSpec]
    body: List[Any]
    decorators: List[str]
    visibility: str  # "exposed" | "intimate" | "locked"
    is_override: bool
    line: int
    is_async: bool = False
    is_static: bool = False
    is_generator: bool = False


@dataclass
class RoleDecl:
    name: str
    parent_name: Optional[str]
    contracts: List[str]
    fields: List[RoleFieldDecl]
    methods: List[RoleMethodDecl]
    is_dom: bool
    line: int
    is_locked: bool = False


@dataclass
class KneelExpr:
    expr: Any
    line: int


@dataclass
class ExprStmt:
    expr: Any
    line: int


# Expressions
@dataclass
class LiteralExpr:
    value: Any
    line: int


@dataclass
class MoanStringExpr:
    parts: List[Tuple[bool, Any, Optional[str]]]  # (is_expr, str | Expr, format_spec | None)
    line: int


@dataclass
class SpreadExpr:
    expr: Any
    line: int


@dataclass
class DictSpread:
    expr: Any
    line: int


@dataclass
class ListExpr:
    elements: List[Any]
    line: int


@dataclass
class DictExpr:
    pairs: List[Any]  # Tuple[Any, Any] | DictSpread
    line: int


@dataclass
class VarExpr:
    name: str
    line: int


@dataclass
class UnaryExpr:
    op: str
    operand: Any
    line: int


@dataclass
class BinaryExpr:
    op: str
    left: Any
    right: Any
    line: int


@dataclass
class TernaryExpr:
    condition: Any
    then_expr: Any
    else_expr: Any
    line: int


@dataclass
class FitsExpr:
    expr: Any
    target: Any
    line: int


@dataclass
class RangeExpr:
    start: Any
    end: Any
    step: Optional[Any]
    inclusive: bool
    line: int


@dataclass
class CastExpr:
    expr: Any
    target_type: str
    line: int


@dataclass
class CallExpr:
    callee: Any
    args: List[Any]
    line: int


@dataclass
class MemberExpr:
    obj: Any
    attr: str
    line: int


@dataclass
class OptionalStep:
    kind: str  # "member" | "index" | "call"
    optional: bool
    payload: Any  # attr str | index expr | args list
    line: int


@dataclass
class OptionalChainExpr:
    base: Any
    steps: List[OptionalStep]
    line: int


@dataclass
class IndexExpr:
    obj: Any
    index: Any
    line: int


@dataclass
class LeashExpr:
    target: Any  # VarExpr | MemberExpr
    line: int


@dataclass
class YankExpr:
    ptr_expr: Any
    line: int


@dataclass
class OneNightExpr:
    params: List[ParamSpec]
    body: Any  # List[Stmt] if is_block else Expr
    is_block: bool
    line: int
    is_generator: bool = False


def _split_moan_expr_and_spec(src: str, line: int) -> Tuple[str, Optional[str]]:
    """moan-string 보간 원문에서 최상위 포맷 지정자(':spec')를 분리합니다."""
    i = 0
    n = len(src)
    paren = 0
    bracket = 0
    brace = 0
    ternary = 0
    moan_stack: List[List[Any]] = []  # [quote, interp_depth]
    in_str: Optional[str] = None

    while i < n:
        ch = src[i]
        nxt = src[i + 1] if i + 1 < n else ""

        if in_str is not None:
            if ch == "\\":
                i += 2
                continue
            if ch == in_str:
                in_str = None
            i += 1
            continue

        if moan_stack and moan_stack[-1][1] == 0:
            q = moan_stack[-1][0]
            if ch == "\\":
                i += 2
                continue
            if ch == q:
                moan_stack.pop()
                i += 1
                continue
            if ch == "{":
                if nxt == "{":
                    i += 2
                    continue
                moan_stack[-1][1] = 1
                i += 1
                continue
            if ch == "}" and nxt == "}":
                i += 2
                continue
            i += 1
            continue

        if ch == "m" and nxt in ('"', "'") and (i == 0 or not (src[i - 1].isalnum() or src[i - 1] == "_")):
            moan_stack.append([nxt, 0])
            i += 2
            continue
        if ch in ('"', "'"):
            in_str = ch
            i += 1
            continue
        if ch == "/" and nxt == "/":
            i += 2
            while i < n and src[i] != "\n":
                i += 1
            continue
        if ch == "/" and nxt == "*":
            i += 2
            while i + 1 < n and not (src[i] == "*" and src[i + 1] == "/"):
                i += 1
            i += 2
            continue

        if moan_stack:
            if ch == "{":
                moan_stack[-1][1] += 1
            elif ch == "}":
                moan_stack[-1][1] -= 1
            i += 1
            continue

        if ch == "(":
            paren += 1
        elif ch == ")":
            paren = max(0, paren - 1)
        elif ch == "[":
            bracket += 1
        elif ch == "]":
            bracket = max(0, bracket - 1)
        elif ch == "{":
            brace += 1
        elif ch == "}":
            brace = max(0, brace - 1)
        elif paren == 0 and bracket == 0 and brace == 0:
            if ch == "?":
                if nxt in ("?", "."):
                    i += 2
                    continue
                ternary += 1
            elif ch == ":":
                if ternary > 0:
                    ternary -= 1
                else:
                    expr_part = src[:i]
                    spec_part = src[i + 1 :]
                    if not expr_part.strip():
                        raise LustSyntaxError(
                            "moan-string 보간('{:spec}')에서 표현식이 비어 있습니다.", line
                        )
                    return expr_part, spec_part
        i += 1

    return src, None


def _stmts_contain_tease_out(stmts: List[Any]) -> bool:
    """현재 함수 본문(중첩 함수 선언 제외)에 tease_out 문장이 있는지 판별합니다."""
    for stmt in stmts:
        if isinstance(stmt, TeaseOutStmt):
            return True
        if isinstance(stmt, (PositionDecl, CravePositionDecl, RoleDecl, ContractDecl)):
            continue
        if isinstance(stmt, TeaseStmt):
            if _stmts_contain_tease_out(stmt.then_body):
                return True
            if stmt.else_body is not None and _stmts_contain_tease_out(stmt.else_body):
                return True
        elif isinstance(stmt, FantasyStmt):
            for sc in stmt.scenes:
                if _stmts_contain_tease_out(sc.body):
                    return True
            if stmt.default_body is not None and _stmts_contain_tease_out(stmt.default_body):
                return True
        elif isinstance(stmt, (ThrustStmt, CaressStmt, ForeplayStmt, RawBlockStmt, EmbraceStmt)):
            if _stmts_contain_tease_out(stmt.body):
                return True
        elif isinstance(stmt, BegPunishStmt):
            if _stmts_contain_tease_out(stmt.try_body):
                return True
            for cl in stmt.punish_clauses:
                if _stmts_contain_tease_out(cl.body):
                    return True
            if stmt.soothe_body is not None and _stmts_contain_tease_out(stmt.soothe_body):
                return True
    return False


def _validate_generator_climax(stmts: List[Any]) -> None:
    """제너레이터(tease_out) 함수 안에서 값을 반환하는 climax expr을 차단합니다."""
    for stmt in stmts:
        if isinstance(stmt, ClimaxStmt):
            if stmt.value is not None:
                raise LustSyntaxError(
                    "제너레이터(tease_out) 함수에서는 값 없는 'climax'로만 조기 종료할 수 있습니다.",
                    stmt.line,
                )
        elif isinstance(stmt, (PositionDecl, CravePositionDecl, RoleDecl, ContractDecl)):
            continue
        elif isinstance(stmt, TeaseStmt):
            _validate_generator_climax(stmt.then_body)
            if stmt.else_body is not None:
                _validate_generator_climax(stmt.else_body)
        elif isinstance(stmt, FantasyStmt):
            for sc in stmt.scenes:
                _validate_generator_climax(sc.body)
            if stmt.default_body is not None:
                _validate_generator_climax(stmt.default_body)
        elif isinstance(stmt, (ThrustStmt, CaressStmt, ForeplayStmt, RawBlockStmt, EmbraceStmt)):
            _validate_generator_climax(stmt.body)
        elif isinstance(stmt, BegPunishStmt):
            _validate_generator_climax(stmt.try_body)
            for cl in stmt.punish_clauses:
                _validate_generator_climax(cl.body)
            if stmt.soothe_body is not None:
                _validate_generator_climax(stmt.soothe_body)


# =============================================================================
# 4. 파서 (Recursive-Descent Parser)
# =============================================================================

class Parser:
    """토큰 스트림을 LustScript AST로 변환합니다."""

    def __init__(self, tokens: List[Token], extra_taboo_names: Optional[set[str]] = None) -> None:
        self.tokens = tokens
        self.pos = 0
        self._loop_depth = 0
        self._func_depth = 0
        self._block_depth = 0
        self._known_taboo_names: set[str] = set(extra_taboo_names) if extra_taboo_names else set()
        self._prescan_taboo_names()

    def _prescan_taboo_names(self) -> None:
        """파일 내 선언된 taboo 예외 이름과 from ... invite 심볼을 미리 수집합니다."""
        i = 0
        n = len(self.tokens)
        while i < n:
            kind = self.tokens[i].kind
            if kind == "TABOO" and i + 1 < n and self.tokens[i + 1].kind == "IDENT":
                self._known_taboo_names.add(self.tokens[i + 1].value)
            elif kind == "FROM" and i + 2 < n and self.tokens[i + 1].kind == "STRING" and self.tokens[i + 2].kind == "INVITE":
                j = i + 3
                if j < n and self.tokens[j].kind == "LPAREN":
                    j += 1
                    while j < n and self.tokens[j].kind not in ("RPAREN", "EOF"):
                        if self.tokens[j].kind == "IDENT":
                            name = self.tokens[j].value
                            if j + 2 < n and self.tokens[j + 1].kind == "AS" and self.tokens[j + 2].kind == "IDENT":
                                name = self.tokens[j + 2].value
                                j += 3
                            else:
                                j += 1
                            self._known_taboo_names.add(name)
                        else:
                            j += 1
                else:
                    while j < n and self.tokens[j].kind == "IDENT":
                        name = self.tokens[j].value
                        if j + 2 < n and self.tokens[j + 1].kind == "AS" and self.tokens[j + 2].kind == "IDENT":
                            name = self.tokens[j + 2].value
                            j += 3
                        else:
                            j += 1
                        self._known_taboo_names.add(name)
                        if j < n and self.tokens[j].kind == "COMMA":
                            j += 1
                        else:
                            break
            i += 1

    def _current(self) -> Token:
        return self.tokens[self.pos]

    def _peek(self, offset: int = 1) -> Token:
        idx = self.pos + offset
        if idx < 0:
            return self.tokens[0]
        if idx >= len(self.tokens):
            return self.tokens[-1]
        return self.tokens[idx]

    def _previous(self) -> Token:
        return self.tokens[self.pos - 1]

    def _check(self, kind: str) -> bool:
        return self._current().kind == kind

    def _match(self, *kinds: str) -> Optional[Token]:
        if self._current().kind in kinds:
            tok = self._current()
            self.pos += 1
            return tok
        return None

    def _expect(self, kind: str, msg: str) -> Token:
        if self._check(kind):
            tok = self._current()
            self.pos += 1
            return tok
        cur = self._current()
        raise LustSyntaxError(f"{msg} (현재 토큰: '{cur.value}')", cur.line)

    def _skip_semicolons(self) -> None:
        while self._match("SEMICOLON"):
            pass

    def _looks_like_dict_literal(self) -> bool:
        """현재 토큰이 '{'일 때 딕셔너리 리터럴인지 코드 블록인지 선행 탐색합니다."""
        if not self._check("LBRACE"):
            return False
        i = self.pos + 1
        if i >= len(self.tokens) or self.tokens[i].kind == "RBRACE":
            return False
        if self.tokens[i].kind == "STAR_STAR":
            return True
        stmt_starters = {
            "FOREPLAY", "TOUCH", "CHASTITY", "TEASE", "FANTASY", "THRUST", "CARESS", "DEEPER",
            "SAFEWORD", "POSITION", "CLIMAX", "BEG", "SPANK", "RAW",
            "CONTRACT", "DOM", "ROLE", "CRAVE", "FROM", "INVITE", "AT",
        }
        if self.tokens[i].kind in stmt_starters:
            return False
        depth = 0
        ternary_depth = 0
        while i < len(self.tokens):
            kind = self.tokens[i].kind
            if kind in ("LPAREN", "LBRACKET", "LBRACE"):
                depth += 1
            elif kind in ("RPAREN", "RBRACKET", "RBRACE"):
                if depth == 0:
                    return False
                depth -= 1
            elif depth == 0:
                if kind == "QUESTION":
                    ternary_depth += 1
                elif kind == "COLON":
                    if ternary_depth > 0:
                        ternary_depth -= 1
                    else:
                        return True
                elif kind in ("SEMICOLON", "EOF"):
                    return False
            i += 1
        return False

    def _parse_params(self) -> List[ParamSpec]:
        """매개변수 목록(기본값, *rest, **kwargs 가변 인자, 후행 쉼표, 중복 검사 포함)을 파싱합니다."""
        self._expect("LPAREN", "'('가 필요합니다.")
        params: List[ParamSpec] = []
        seen_names: set[str] = set()
        seen_default = False
        seen_variadic = False
        seen_kw_variadic = False

        if not self._check("RPAREN"):
            while True:
                if self._check("RPAREN"):
                    break
                if seen_kw_variadic:
                    raise LustSyntaxError(
                        "키워드 가변 인자(**kwargs)는 매개변수 목록의 맨 마지막에만 둘 수 있습니다.",
                        self._current().line,
                    )
                is_kw_variadic = bool(self._match("STAR_STAR"))
                is_variadic = False if is_kw_variadic else bool(self._match("STAR"))
                if seen_variadic and not is_kw_variadic:
                    raise LustSyntaxError(
                        "가변 인자(*rest) 뒤에는 '**kwargs'만 둘 수 있습니다.",
                        self._current().line,
                    )
                ptok = self._expect("IDENT", "매개변수 이름이 필요합니다.")
                if ptok.value in seen_names:
                    raise LustSyntaxError(
                        f"매개변수 이름 '{ptok.value}'이(가) 중복되었습니다.", ptok.line
                    )
                seen_names.add(ptok.value)

                default_expr: Optional[Any] = None
                has_default = False
                if is_kw_variadic:
                    if self._check("ASSIGN"):
                        raise LustSyntaxError(
                            "키워드 가변 인자(**kwargs)에는 기본값을 지정할 수 없습니다.",
                            self._current().line,
                        )
                    seen_kw_variadic = True
                elif is_variadic:
                    if self._check("ASSIGN"):
                        raise LustSyntaxError(
                            "가변 인자(*rest)에는 기본값을 지정할 수 없습니다.",
                            self._current().line,
                        )
                    seen_variadic = True
                elif self._match("ASSIGN"):
                    default_expr = self._parse_expression()
                    has_default = True
                    seen_default = True
                elif seen_default:
                    raise LustSyntaxError(
                        f"기본값이 있는 매개변수 뒤에 필수 매개변수 '{ptok.value}'를 둘 수 없습니다.",
                        ptok.line,
                    )

                params.append(
                    ParamSpec(
                        name=ptok.value,
                        default=default_expr,
                        has_default=has_default,
                        is_variadic=is_variadic,
                        is_kw_variadic=is_kw_variadic,
                        line=ptok.line,
                    )
                )
                if not self._match("COMMA"):
                    break

        self._expect("RPAREN", "')'가 필요합니다.")
        return params

    def _parse_decl_list_pattern(self) -> DestructListPattern:
        tok = self._expect("LBRACKET", "리스트 구조 분해를 여는 '['가 필요합니다.")
        items: List[Tuple[bool, Any]] = []
        seen_star = False
        if not self._check("RBRACKET"):
            while True:
                if self._check("RBRACKET"):
                    break
                is_star = bool(self._match("STAR"))
                if is_star:
                    if seen_star:
                        raise LustSyntaxError(
                            "리스트 구조 분해 한 단계에는 '*' 나머지를 하나만 둘 수 있습니다.",
                            self._previous().line,
                        )
                    seen_star = True
                    name = self._expect("IDENT", "'*' 뒤에 변수 이름이 필요합니다.").value
                    items.append((True, name))
                elif self._check("LBRACKET"):
                    items.append((False, self._parse_decl_list_pattern()))
                elif self._check("LBRACE"):
                    items.append((False, self._parse_decl_dict_pattern()))
                else:
                    name = self._expect("IDENT", "구조 분해 변수 이름이 필요합니다.").value
                    items.append((False, name))
                if not self._match("COMMA"):
                    break
        self._expect("RBRACKET", "리스트 구조 분해를 닫는 ']'가 필요합니다.")
        return DestructListPattern(items, tok.line)

    def _parse_decl_dict_pattern(self) -> DestructDictPattern:
        tok = self._expect("LBRACE", "딕셔너리 구조 분해를 여는 '{'가 필요합니다.")
        entries: List[DestructDictEntry] = []
        if not self._check("RBRACE"):
            while True:
                if self._check("RBRACE"):
                    break
                cur = self._current()
                if cur.kind == "STRING":
                    self.pos += 1
                    key = cur.value
                    self._expect("COLON", "문자열 키 구조 분해 뒤에는 ':'와 대상 변수가 필요합니다.")
                    if self._check("LBRACKET"):
                        target: Any = self._parse_decl_list_pattern()
                    elif self._check("LBRACE"):
                        target = self._parse_decl_dict_pattern()
                    else:
                        target = self._expect("IDENT", "구조 분해 대상 변수 이름이 필요합니다.").value
                else:
                    key_tok = self._expect("IDENT", "딕셔너리 구조 분해 키 이름이 필요합니다.")
                    key = key_tok.value
                    if self._match("COLON"):
                        if self._check("LBRACKET"):
                            target = self._parse_decl_list_pattern()
                        elif self._check("LBRACE"):
                            target = self._parse_decl_dict_pattern()
                        else:
                            target = self._expect("IDENT", "구조 분해 대상 변수 이름이 필요합니다.").value
                    else:
                        target = key
                default_expr: Optional[Any] = None
                has_default = False
                if self._match("ASSIGN"):
                    default_expr = self._parse_expression()
                    has_default = True
                entries.append(DestructDictEntry(key, target, default_expr, has_default, cur.line))
                if not self._match("COMMA"):
                    break
        self._expect("RBRACE", "딕셔너리 구조 분해를 닫는 '}'가 필요합니다.")
        return DestructDictPattern(entries, tok.line)

    def _expr_to_assign_pattern(self, expr: ListExpr, line: int) -> DestructListPattern:
        items: List[Tuple[bool, Any]] = []
        seen_star = False
        for el in expr.elements:
            if isinstance(el, SpreadExpr):
                if seen_star:
                    raise LustSyntaxError(
                        "리스트 구조 분해 한 단계에는 '*' 나머지를 하나만 둘 수 있습니다.",
                        el.line,
                    )
                if not isinstance(el.expr, (VarExpr, YankExpr, IndexExpr, MemberExpr)):
                    raise LustSyntaxError("'*' 구조 분해 대상이 올바르지 않습니다.", el.line)
                seen_star = True
                items.append((True, el.expr))
            elif isinstance(el, ListExpr):
                items.append((False, self._expr_to_assign_pattern(el, el.line)))
            elif isinstance(el, (VarExpr, YankExpr, IndexExpr, MemberExpr)):
                items.append((False, el))
            else:
                raise LustSyntaxError("구조 분해 대입할 수 없는 대상입니다.", line)
        return DestructListPattern(items, expr.line)

    def _parse_rhs_multi_or_single(self, line: int) -> Any:
        first = self._parse_expression()
        if not self._check("COMMA"):
            return first
        vals: List[Any] = [first]
        while self._match("COMMA"):
            vals.append(self._parse_expression())
        return ListExpr(vals, line)

    def parse(self) -> Program:
        stmts: List[Any] = []
        self._skip_semicolons()
        while not self._check("EOF"):
            stmts.append(self._parse_statement())
            self._skip_semicolons()
        return Program(stmts)

    def _parse_block(self) -> List[Any]:
        self._expect("LBRACE", "'{' 블록 시작이 필요합니다.")
        stmts: List[Any] = []
        self._block_depth += 1
        try:
            self._skip_semicolons()
            while not self._check("RBRACE") and not self._check("EOF"):
                stmts.append(self._parse_statement())
                self._skip_semicolons()
            self._expect("RBRACE", "'}' 블록 닫기가 필요합니다.")
        finally:
            self._block_depth -= 1
        return stmts

    def _parse_decorator(self, allow_property: bool) -> DecoratorSpec:
        at_tok = self._expect("AT", "'@'가 필요합니다.")
        expr = self._parse_postfix()
        if not isinstance(expr, (VarExpr, MemberExpr, CallExpr)):
            raise LustSyntaxError("데코레이터(@) 뒤에는 식별자, 속성 또는 호출 표현식이 필요합니다.", at_tok.line)
        builtin_name: Optional[str] = None
        if isinstance(expr, VarExpr) and expr.name in BUILTIN_DECORATORS:
            builtin_name = expr.name
            if not allow_property and builtin_name in ("getter", "setter"):
                raise LustSyntaxError(
                    f"'@{builtin_name}' 프로퍼티 데코레이터는 role 내부 메서드에만 사용할 수 있습니다.",
                    at_tok.line,
                )
        return DecoratorSpec(expr=expr, builtin_name=builtin_name, line=at_tok.line)

    def _parse_statement(self) -> Any:
        start_line = self._current().line
        is_locked = False
        if self._match("LOCKED"):
            lock_tok = self._previous()
            if self._block_depth > 0:
                raise LustSyntaxError(
                    "'locked' 모듈 비공개 제어자는 파일 최상위 선언에만 사용할 수 있습니다.",
                    lock_tok.line,
                )
            is_locked = True

        decorators: List[Any] = []
        is_async = False
        while True:
            if self._check("AT"):
                decorators.append(self._parse_decorator(allow_property=False))
            elif self._match("CRAVE"):
                is_async = True
            else:
                break

        if decorators or is_async:
            if not self._check("POSITION"):
                raise LustSyntaxError(
                    "데코레이터(@)와 crave는 position 함수 선언 앞에만 붙일 수 있습니다.",
                    self._current().line,
                )
            pdecl = self._parse_position(decorators)
            if is_async:
                if pdecl.is_generator:
                    raise LustSyntaxError(
                        "'crave position'(비동기 함수)에서는 'tease_out' 제너레이터를 사용할 수 없습니다.",
                        pdecl.line,
                    )
                return CravePositionDecl(
                    name=pdecl.name,
                    params=pdecl.params,
                    body=pdecl.body,
                    decorators=pdecl.decorators,
                    line=start_line,
                    is_locked=is_locked,
                )
            pdecl.is_locked = is_locked
            return pdecl

        tok = self._current()

        if is_locked:
            if tok.kind in ("TOUCH", "CHASTITY"):
                decl = self._parse_var_decl()
                decl.is_locked = True
                return decl
            if tok.kind == "POSITION":
                pdecl = self._parse_position([])
                pdecl.is_locked = True
                return pdecl
            if tok.kind in ("DOM", "ROLE"):
                rdecl = self._parse_role()
                rdecl.is_locked = True
                return rdecl
            if tok.kind == "CONTRACT":
                cdecl = self._parse_contract()
                cdecl.is_locked = True
                return cdecl
            if tok.kind == "TABOO":
                tdecl = self._parse_taboo()
                tdecl.is_locked = True
                return tdecl
            if tok.kind == "VOW":
                vdecl = self._parse_vow()
                vdecl.is_locked = True
                return vdecl
            if tok.kind == "INVITE":
                idecl = self._parse_invite()
                idecl.is_locked = True
                return idecl
            if tok.kind == "FROM":
                fdecl = self._parse_from_invite()
                fdecl.is_locked = True
                return fdecl
            raise LustSyntaxError(
                "'locked' 뒤에는 touch/chastity, position, role, contract, taboo, vow 또는 invite 선언이 와야 합니다.",
                tok.line,
            )

        if tok.kind == "FOREPLAY":
            return self._parse_foreplay()
        if tok.kind in ("TOUCH", "CHASTITY"):
            return self._parse_var_decl()
        if tok.kind == "TEASE":
            return self._parse_tease()
        if tok.kind == "FANTASY":
            return self._parse_fantasy()
        if tok.kind == "THRUST":
            return self._parse_thrust()
        if tok.kind == "CARESS":
            return self._parse_caress()
        if tok.kind == "DEEPER":
            if self._loop_depth <= 0:
                raise LustSyntaxError(
                    "'deeper'는 반복문(thrust/caress) 내부에서만 사용할 수 있습니다.",
                    tok.line,
                )
            self.pos += 1
            return DeeperStmt(tok.line)
        if tok.kind == "SAFEWORD":
            if self._loop_depth <= 0:
                raise LustSyntaxError(
                    "'safeword'는 반복문(thrust/caress) 내부에서만 사용할 수 있습니다.",
                    tok.line,
                )
            self.pos += 1
            return SafewordStmt(tok.line)
        if tok.kind == "POSITION":
            return self._parse_position([])
        if tok.kind == "CLIMAX":
            return self._parse_climax()
        if tok.kind == "TEASE_OUT":
            return self._parse_tease_out()
        if tok.kind == "TABOO":
            return self._parse_taboo()
        if tok.kind == "VOW":
            return self._parse_vow()
        if tok.kind == "EMBRACE":
            return self._parse_embrace()
        if tok.kind == "BEG":
            return self._parse_beg_punish()
        if tok.kind == "SPANK":
            self.pos += 1
            if (
                self._check("RBRACE")
                or self._check("EOF")
                or self._check("SEMICOLON")
                or self._current().line > tok.line
            ):
                return SpankStmt(None, tok.line)
            val = self._parse_expression()
            return SpankStmt(val, tok.line)
        if tok.kind == "RAW":
            self.pos += 1
            body = self._parse_block()
            return RawBlockStmt(body, tok.line)
        if tok.kind == "FROM":
            return self._parse_from_invite()
        if tok.kind == "INVITE":
            return self._parse_invite()
        if tok.kind == "CONTRACT":
            return self._parse_contract()
        if tok.kind in ("DOM", "ROLE"):
            return self._parse_role()

        # '*a, b = ...' 형태의 다중 대입
        if tok.kind == "STAR":
            star_tok = self._match("STAR")
            assert star_tok is not None
            first_t = self._parse_postfix()
            if not isinstance(first_t, (VarExpr, YankExpr, IndexExpr, MemberExpr)):
                raise LustSyntaxError("'*' 구조 분해 대입 대상이 올바르지 않습니다.", star_tok.line)
            items: List[Tuple[bool, Any]] = [(True, first_t)]
            self._expect("COMMA", "'*' 대상 뒤에는 ','와 추가 대입 대상이 필요합니다.")
            while True:
                if self._check("STAR"):
                    raise LustSyntaxError(
                        "다중 대입에는 '*' 나머지를 하나만 둘 수 있습니다.", self._current().line
                    )
                nxt_expr = self._parse_expression()
                if isinstance(nxt_expr, ListExpr):
                    items.append((False, self._expr_to_assign_pattern(nxt_expr, nxt_expr.line)))
                elif isinstance(nxt_expr, (VarExpr, YankExpr, IndexExpr, MemberExpr)):
                    items.append((False, nxt_expr))
                else:
                    raise LustSyntaxError("대입할 수 없는 대상입니다.", tok.line)
                if not self._match("COMMA"):
                    break
            assign_tok = self._expect("ASSIGN", "다중 대입에는 '='가 필요합니다.")
            rhs = self._parse_rhs_multi_or_single(assign_tok.line)
            return DestructAssignStmt(DestructListPattern(items, tok.line), rhs, assign_tok.line)

        # 표현식, 대입문, 복합 대입문, 다중 대입문, 또는 증감문 (harder / gentler)
        expr = self._parse_expression()

        if self._check("COMMA"):
            items = []
            seen_star = False
            if isinstance(expr, ListExpr):
                items.append((False, self._expr_to_assign_pattern(expr, expr.line)))
            elif isinstance(expr, (VarExpr, YankExpr, IndexExpr, MemberExpr)):
                items.append((False, expr))
            else:
                raise LustSyntaxError("다중 대입할 수 없는 대상입니다.", tok.line)
            while self._match("COMMA"):
                if self._match("STAR"):
                    if seen_star:
                        raise LustSyntaxError(
                            "다중 대입에는 '*' 나머지를 하나만 둘 수 있습니다.",
                            self._previous().line,
                        )
                    seen_star = True
                    st_target = self._parse_postfix()
                    if not isinstance(st_target, (VarExpr, YankExpr, IndexExpr, MemberExpr)):
                        raise LustSyntaxError("'*' 구조 분해 대입 대상이 올바르지 않습니다.", self._previous().line)
                    items.append((True, st_target))
                else:
                    nxt_expr = self._parse_expression()
                    if isinstance(nxt_expr, ListExpr):
                        items.append((False, self._expr_to_assign_pattern(nxt_expr, nxt_expr.line)))
                    elif isinstance(nxt_expr, (VarExpr, YankExpr, IndexExpr, MemberExpr)):
                        items.append((False, nxt_expr))
                    else:
                        raise LustSyntaxError("다중 대입할 수 없는 대상입니다.", tok.line)
            assign_tok = self._expect("ASSIGN", "다중 대입에는 '='가 필요합니다.")
            rhs = self._parse_rhs_multi_or_single(assign_tok.line)
            return DestructAssignStmt(DestructListPattern(items, tok.line), rhs, assign_tok.line)

        if self._match("ASSIGN"):
            assign_line = self._previous().line
            if isinstance(expr, ListExpr):
                pattern = self._expr_to_assign_pattern(expr, assign_line)
                val = self._parse_expression()
                return DestructAssignStmt(pattern, val, assign_line)
            if not isinstance(expr, (VarExpr, YankExpr, IndexExpr, MemberExpr)):
                raise LustSyntaxError("대입할 수 없는 대상입니다.", assign_line)
            val = self._parse_expression()
            return AssignStmt(expr, val, assign_line)

        comp_tok = self._match(*COMPOUND_ASSIGN_OPS.keys())
        if comp_tok is not None:
            if not isinstance(expr, (VarExpr, YankExpr, IndexExpr, MemberExpr)):
                raise LustSyntaxError(
                    f"'{comp_tok.value}' 복합 대입은 변수, 객체 필드, 인덱스, 또는 yank(포인터)에만 사용할 수 있습니다.",
                    comp_tok.line,
                )
            val = self._parse_expression()
            return CompoundAssignStmt(expr, COMPOUND_ASSIGN_OPS[comp_tok.kind], val, comp_tok.line)

        if self._current().kind in ("HARDER", "GENTLER") and self._current().line == self._previous().line:
            op_tok = self._current()
            self.pos += 1
            if not isinstance(expr, (VarExpr, YankExpr, MemberExpr, IndexExpr)):
                raise LustSyntaxError(
                    f"'{op_tok.value}' 연산은 변수, 객체 필드, 인덱스, 또는 yank(포인터)에만 사용할 수 있습니다.",
                    op_tok.line,
                )
            return PostfixMutateStmt(expr, op_tok.value, op_tok.line)

        return ExprStmt(expr, tok.line)

    def _parse_invite(self) -> InviteStmt:
        tok = self._expect("INVITE", "'invite'가 필요합니다.")
        path_tok = self._expect("STRING", "invite 뒤에는 모듈 경로 문자열이 필요합니다.")
        alias: Optional[str] = None
        if self._match("AS"):
            alias = self._expect("IDENT", "'as' 뒤에 모듈 별칭(식별자)이 필요합니다.").value
        return InviteStmt(module_path=path_tok.value, alias=alias, line=tok.line)

    def _parse_from_invite(self) -> FromInviteStmt:
        tok = self._expect("FROM", "'from'이 필요합니다.")
        path_tok = self._expect("STRING", "from 뒤에는 모듈 경로 문자열이 필요합니다.")
        self._expect("INVITE", "from 모듈 경로 뒤에 'invite'가 필요합니다.")
        has_parens = bool(self._match("LPAREN"))
        items: List[Tuple[str, str]] = []
        while True:
            if has_parens and self._check("RPAREN"):
                break
            orig = self._expect("IDENT", "가져올 멤버 이름(식별자)이 필요합니다.").value
            bind = orig
            if self._match("AS"):
                bind = self._expect("IDENT", "'as' 뒤에 별칭(식별자)이 필요합니다.").value
            items.append((orig, bind))
            if not self._match("COMMA"):
                break
        if has_parens:
            self._expect("RPAREN", "')'가 필요합니다.")
        if not items:
            raise LustSyntaxError("from ... invite에는 최소 1개의 멤버 이름이 필요합니다.", tok.line)
        return FromInviteStmt(module_path=path_tok.value, items=items, line=tok.line)

    def _parse_foreplay(self) -> ForeplayStmt:
        tok = self._expect("FOREPLAY", "'foreplay'가 필요합니다.")
        body = self._parse_block()
        has_aftercare = bool(self._match("AFTERCARE"))
        return ForeplayStmt(body, has_aftercare, tok.line)

    def _parse_var_decl(self) -> Any:
        tok = self._current()
        self.pos += 1
        is_const = tok.kind == "CHASTITY"

        if self._check("LBRACKET"):
            pattern = self._parse_decl_list_pattern()
            self._expect("ASSIGN", "리스트 구조 분해 선언에는 '='와 초기값이 필요합니다.")
            val = self._parse_expression()
            return DestructVarDecl(pattern, val, is_const, tok.line)

        if self._check("LBRACE"):
            pattern_d = self._parse_decl_dict_pattern()
            self._expect("ASSIGN", "딕셔너리 구조 분해 선언에는 '='와 초기값이 필요합니다.")
            val = self._parse_expression()
            return DestructVarDecl(pattern_d, val, is_const, tok.line)

        if self._match("STAR"):
            first_name = self._expect("IDENT", "'*' 뒤에 변수 이름이 필요합니다.").value
            items: List[Tuple[bool, Any]] = [(True, first_name)]
            self._expect("COMMA", "'*' 변수 뒤에는 ','와 추가 변수 이름이 필요합니다.")
            while True:
                if self._check("STAR"):
                    raise LustSyntaxError(
                        "구조 분해 선언에는 '*' 나머지를 하나만 둘 수 있습니다.",
                        self._current().line,
                    )
                if self._check("LBRACKET"):
                    items.append((False, self._parse_decl_list_pattern()))
                elif self._check("LBRACE"):
                    items.append((False, self._parse_decl_dict_pattern()))
                else:
                    items.append((False, self._expect("IDENT", "변수 이름이 필요합니다.").value))
                if not self._match("COMMA"):
                    break
            assign_tok = self._expect("ASSIGN", "다중 변수 선언에는 '='와 초기값이 필요합니다.")
            val = self._parse_rhs_multi_or_single(assign_tok.line)
            return DestructVarDecl(DestructListPattern(items, tok.line), val, is_const, tok.line)

        name_tok = self._expect("IDENT", "변수 이름이 필요합니다.")
        if self._check("COMMA"):
            items = [(False, name_tok.value)]
            seen_star = False
            while self._match("COMMA"):
                if self._match("STAR"):
                    if seen_star:
                        raise LustSyntaxError(
                            "구조 분해 선언에는 '*' 나머지를 하나만 둘 수 있습니다.",
                            self._previous().line,
                        )
                    seen_star = True
                    items.append((True, self._expect("IDENT", "'*' 뒤에 변수 이름이 필요합니다.").value))
                elif self._check("LBRACKET"):
                    items.append((False, self._parse_decl_list_pattern()))
                elif self._check("LBRACE"):
                    items.append((False, self._parse_decl_dict_pattern()))
                else:
                    items.append((False, self._expect("IDENT", "변수 이름이 필요합니다.").value))
            assign_tok = self._expect("ASSIGN", "다중 변수 선언에는 '='와 초기값이 필요합니다.")
            val = self._parse_rhs_multi_or_single(assign_tok.line)
            return DestructVarDecl(DestructListPattern(items, tok.line), val, is_const, tok.line)

        if self._match("ASSIGN"):
            init = self._parse_expression()
        else:
            if is_const:
                raise LustSyntaxError(
                    "chastity 상수는 선언과 동시에 반드시 값을 지정해야 합니다.",
                    tok.line,
                )
            init = LiteralExpr(None, tok.line)
        return VarDecl(name_tok.value, init, is_const, tok.line)

    def _parse_tease(self) -> TeaseStmt:
        tok = self._expect("TEASE", "'tease'가 필요합니다.")
        cond = self._parse_expression()
        then_body = self._parse_block()
        else_body: Optional[List[Any]] = None
        if self._match("ROUGH"):
            if self._check("TEASE"):
                else_body = [self._parse_tease()]
            else:
                else_body = self._parse_block()
        return TeaseStmt(cond, then_body, else_body, tok.line)

    def _parse_match_subpattern(self) -> Any:
        tok = self._current()
        if self._match("LBRACKET"):
            return self._parse_match_list_pattern(tok.line)
        if self._match("LBRACE"):
            return self._parse_match_dict_pattern(tok.line)
        if self._match("NUMBER", "STRING"):
            return MatchLiteral(tok.value, tok.line)
        if self._match("BYTES"):
            return MatchLiteral(LustBytes(tok.value), tok.line)
        if self._match("MINUS"):
            ntok = self._expect("NUMBER", "패턴 '-' 뒤에 숫자가 필요합니다.")
            return MatchLiteral(-ntok.value, tok.line)
        if self._match("HARD"):
            return MatchLiteral(True, tok.line)
        if self._match("SOFT"):
            return MatchLiteral(False, tok.line)
        if self._match("DRY"):
            return MatchLiteral(None, tok.line)
        if self._match("IDENT"):
            if tok.value == "_":
                return MatchWildcard(tok.line)
            if self._check("DOT"):
                val_expr: Any = VarExpr(tok.value, tok.line)
                while self._match("DOT"):
                    attr_tok = self._expect("IDENT", "패턴 속성 이름이 필요합니다.")
                    val_expr = MemberExpr(val_expr, attr_tok.value, attr_tok.line)
                return MatchValueExpr(val_expr, tok.line)
            return MatchBind(tok.value, tok.line)
        raise LustSyntaxError(
            f"패턴 매칭에서 사용할 수 없는 토큰입니다: '{tok.value}'", tok.line
        )

    def _parse_match_list_pattern(self, start_line: int) -> MatchListPattern:
        items: List[Any] = []
        seen_star = False
        if not self._check("RBRACKET"):
            while True:
                if self._check("RBRACKET"):
                    break
                if self._match("STAR"):
                    st_line = self._previous().line
                    if seen_star:
                        raise LustSyntaxError(
                            "리스트 패턴 한 단계에는 '*' 나머지를 하나만 둘 수 있습니다.", st_line
                        )
                    seen_star = True
                    ntok = self._expect("IDENT", "'*' 뒤에 바인딩 변수 이름 또는 '_'가 필요합니다.")
                    items.append(MatchStar(None if ntok.value == "_" else ntok.value, st_line))
                else:
                    items.append(self._parse_match_subpattern())
                if not self._match("COMMA"):
                    break
        self._expect("RBRACKET", "리스트 패턴을 닫는 ']'가 필요합니다.")
        return MatchListPattern(items, start_line)

    def _parse_match_dict_pattern(self, start_line: int) -> MatchDictPattern:
        entries: List[Tuple[Any, Any]] = []
        if not self._check("RBRACE"):
            while True:
                if self._check("RBRACE"):
                    break
                cur = self._current()
                if self._match("STRING", "NUMBER"):
                    key_val: Any = cur.value
                    self._expect("COLON", "딕셔너리 패턴 키 뒤에 ':'가 필요합니다.")
                    sub_pat = self._parse_match_subpattern()
                elif self._match("IDENT"):
                    key_val = cur.value
                    if self._match("COLON"):
                        sub_pat = self._parse_match_subpattern()
                    else:
                        sub_pat = MatchBind(cur.value, cur.line)
                else:
                    raise LustSyntaxError(
                        "딕셔너리 패턴 키는 문자열, 숫자 또는 식별자여야 합니다.", cur.line
                    )
                entries.append((key_val, sub_pat))
                if not self._match("COMMA"):
                    break
        self._expect("RBRACE", "딕셔너리 패턴을 닫는 '}'가 필요합니다.")
        return MatchDictPattern(entries, start_line)

    def _parse_fantasy(self) -> FantasyStmt:
        tok = self._expect("FANTASY", "'fantasy'가 필요합니다.")
        subject = self._parse_expression()
        self._expect("LBRACE", "fantasy 본문을 여는 '{'가 필요합니다.")
        scenes: List[SceneBranch] = []
        default_body: Optional[List[Any]] = None
        self._skip_semicolons()

        while not self._check("RBRACE") and not self._check("EOF"):
            if self._match("SCENE"):
                scene_tok = self._previous()
                if default_body is not None:
                    raise LustSyntaxError(
                        "'rough' 기본 분기 뒤에 추가 'scene' 분기를 둘 수 없습니다.",
                        scene_tok.line,
                    )
                kind = "values"
                values: List[Any] = []
                pattern: Any = None
                bind_name: Optional[str] = None
                guard: Optional[Any] = None

                if self._match("FITS"):
                    kind = "fits"
                    pattern = self._parse_postfix()
                    if self._match("AS"):
                        bind_name = self._expect("IDENT", "'as' 뒤에 바인딩 변수 이름이 필요합니다.").value
                elif self._match("AS"):
                    kind = "wildcard"
                    bind_name = self._expect("IDENT", "'as' 뒤에 바인딩 변수 이름이 필요합니다.").value
                elif self._check("IDENT") and self._current().value == "_" and self._peek(1).kind in ("TEASE", "LBRACE"):
                    self.pos += 1
                    kind = "wildcard"
                elif self._check("LBRACKET"):
                    lbr = self._match("LBRACKET")
                    assert lbr is not None
                    kind = "list"
                    pattern = self._parse_match_list_pattern(lbr.line)
                elif self._check("LBRACE"):
                    lb = self._match("LBRACE")
                    assert lb is not None
                    kind = "dict"
                    pattern = self._parse_match_dict_pattern(lb.line)
                else:
                    values = [self._parse_expression()]
                    while self._match("COMMA"):
                        values.append(self._parse_expression())

                if self._match("TEASE"):
                    guard = self._parse_expression()
                body = self._parse_block()
                scenes.append(
                    SceneBranch(
                        values=values,
                        body=body,
                        line=scene_tok.line,
                        kind=kind,
                        pattern=pattern,
                        bind_name=bind_name,
                        guard=guard,
                    )
                )
            elif self._match("ROUGH"):
                rough_tok = self._previous()
                if default_body is not None:
                    raise LustSyntaxError(
                        "fantasy 블록 안에 'rough' 기본 분기는 한 번만 사용할 수 있습니다.",
                        rough_tok.line,
                    )
                default_body = self._parse_block()
            else:
                cur = self._current()
                raise LustSyntaxError(
                    f"fantasy 본문에는 'scene' 또는 'rough' 분기만 올 수 있습니다. (현재 토큰: '{cur.value}')",
                    cur.line,
                )
            self._skip_semicolons()

        self._expect("RBRACE", "fantasy 본문을 닫는 '}'가 필요합니다.")
        return FantasyStmt(subject, scenes, default_body, tok.line)

    def _parse_thrust(self) -> ThrustStmt:
        tok = self._expect("THRUST", "'thrust'가 필요합니다.")
        cond = self._parse_expression()
        self._loop_depth += 1
        try:
            body = self._parse_block()
        finally:
            self._loop_depth -= 1
        return ThrustStmt(cond, body, tok.line)

    def _parse_caress(self) -> CaressStmt:
        tok = self._expect("CARESS", "'caress'가 필요합니다.")
        first_var = self._expect("IDENT", "반복 변수 이름이 필요합니다.").value
        second_var: Optional[str] = None
        if self._match("COMMA"):
            second_var = self._expect("IDENT", "두 번째 반복 변수 이름이 필요합니다.").value
        self._expect("IN", "'caress' 반복 변수 뒤에 'in'이 필요합니다.")
        iterable = self._parse_expression()
        self._loop_depth += 1
        try:
            body = self._parse_block()
        finally:
            self._loop_depth -= 1
        return CaressStmt(first_var, second_var, iterable, body, tok.line)

    def _parse_position(self, decorators: List[str]) -> PositionDecl:
        tok = self._expect("POSITION", "'position'이 필요합니다.")
        name_tok = self._expect("IDENT", "함수 이름이 필요합니다.")
        params = self._parse_params()
        saved_loop_depth = self._loop_depth
        self._loop_depth = 0
        self._func_depth += 1
        try:
            body = self._parse_block()
        finally:
            self._func_depth -= 1
            self._loop_depth = saved_loop_depth
        is_gen = _stmts_contain_tease_out(body)
        if is_gen:
            _validate_generator_climax(body)
        return PositionDecl(name_tok.value, params, body, decorators, tok.line, is_generator=is_gen)

    def _parse_tease_out(self) -> TeaseOutStmt:
        tok = self._expect("TEASE_OUT", "'tease_out'이 필요합니다.")
        if self._func_depth <= 0:
            raise LustSyntaxError(
                "'tease_out'은 함수(position/one_night) 내부에서만 사용할 수 있습니다.",
                tok.line,
            )
        if (
            self._check("RBRACE")
            or self._check("EOF")
            or self._check("SEMICOLON")
            or self._current().line > tok.line
        ):
            return TeaseOutStmt(LiteralExpr(None, tok.line), tok.line)
        val = self._parse_expression()
        return TeaseOutStmt(val, tok.line)

    def _parse_taboo(self) -> TabooDecl:
        tok = self._expect("TABOO", "'taboo'가 필요합니다.")
        name_tok = self._expect("IDENT", "예외(taboo) 이름이 필요합니다.")
        self._known_taboo_names.add(name_tok.value)
        parent_expr: Optional[Any] = None
        if self._match("SUB"):
            p_tok = self._expect("IDENT", "상속받을 상위 예외 이름이 필요합니다.")
            parent_expr = VarExpr(p_tok.value, p_tok.line)
            while self._match("DOT"):
                attr_tok = self._expect("IDENT", "상위 예외 속성 이름이 필요합니다.")
                parent_expr = MemberExpr(parent_expr, attr_tok.value, attr_tok.line)
        return TabooDecl(name_tok.value, parent_expr, tok.line)

    def _parse_vow(self) -> VowDecl:
        tok = self._expect("VOW", "'vow'가 필요합니다.")
        name_tok = self._expect("IDENT", "열거형(vow) 이름이 필요합니다.")
        self._expect("LBRACE", "vow 본문을 여는 '{'가 필요합니다.")
        members: List[Tuple[str, Optional[Any], int]] = []
        seen: set[str] = set()
        self._skip_semicolons()
        while not self._check("RBRACE") and not self._check("EOF"):
            mtok = self._expect("IDENT", "열거형 멤버 이름이 필요합니다.")
            if mtok.value in seen:
                raise LustSyntaxError(
                    f"vow '{name_tok.value}'의 멤버 이름 '{mtok.value}'이(가) 중복되었습니다.",
                    mtok.line,
                )
            seen.add(mtok.value)
            val_expr: Optional[Any] = None
            if self._match("ASSIGN"):
                val_expr = self._parse_expression()
            members.append((mtok.value, val_expr, mtok.line))
            self._match("COMMA")
            self._skip_semicolons()
        self._expect("RBRACE", "vow 본문을 닫는 '}'가 필요합니다.")
        if not members:
            raise LustSyntaxError(f"vow '{name_tok.value}'에는 최소 1개의 멤버가 필요합니다.", tok.line)
        return VowDecl(name_tok.value, members, tok.line)

    def _parse_embrace(self) -> EmbraceStmt:
        tok = self._expect("EMBRACE", "'embrace'가 필요합니다.")
        expr = self._parse_expression()
        alias: Optional[str] = None
        if self._match("AS"):
            alias = self._expect("IDENT", "'as' 뒤에 리소스 바인딩 변수 이름이 필요합니다.").value
        body = self._parse_block()
        return EmbraceStmt(expr, alias, body, tok.line)

    def _parse_climax(self) -> ClimaxStmt:
        tok = self._expect("CLIMAX", "'climax'가 필요합니다.")
        if self._func_depth <= 0:
            raise LustSyntaxError(
                "'climax'는 함수(position/one_night) 내부에서만 사용할 수 있습니다.",
                tok.line,
            )
        if (
            self._check("RBRACE")
            or self._check("EOF")
            or self._check("SEMICOLON")
            or self._current().line > tok.line
        ):
            return ClimaxStmt(None, tok.line)
        val = self._parse_expression()
        return ClimaxStmt(val, tok.line)

    def _validate_soothe_stmts(self, stmts: List[Any], in_loop: bool = False) -> None:
        """soothe(finally) 블록 바깥으로 탈출하는 climax/safeword/deeper를 정적으로 차단합니다."""
        for stmt in stmts:
            if isinstance(stmt, ClimaxStmt):
                raise LustSyntaxError(
                    "soothe 블록 내부에서는 바깥으로 탈출하는 'climax'를 사용할 수 없습니다.",
                    stmt.line,
                )
            if isinstance(stmt, TeaseOutStmt):
                raise LustSyntaxError(
                    "soothe 블록 내부에서는 'tease_out'을 사용할 수 없습니다.",
                    stmt.line,
                )
            if isinstance(stmt, SafewordStmt):
                if not in_loop:
                    raise LustSyntaxError(
                        "soothe 블록 내부에서는 바깥 반복문으로 탈출하는 'safeword'를 사용할 수 없습니다.",
                        stmt.line,
                    )
                continue
            if isinstance(stmt, DeeperStmt):
                if not in_loop:
                    raise LustSyntaxError(
                        "soothe 블록 내부에서는 바깥 반복문으로 탈출하는 'deeper'를 사용할 수 없습니다.",
                        stmt.line,
                    )
                continue
            if isinstance(stmt, TeaseStmt):
                self._validate_soothe_stmts(stmt.then_body, in_loop=in_loop)
                if stmt.else_body is not None:
                    self._validate_soothe_stmts(stmt.else_body, in_loop=in_loop)
            elif isinstance(stmt, FantasyStmt):
                for sc in stmt.scenes:
                    self._validate_soothe_stmts(sc.body, in_loop=in_loop)
                if stmt.default_body is not None:
                    self._validate_soothe_stmts(stmt.default_body, in_loop=in_loop)
            elif isinstance(stmt, (ThrustStmt, CaressStmt)):
                self._validate_soothe_stmts(stmt.body, in_loop=True)
            elif isinstance(stmt, (ForeplayStmt, RawBlockStmt, EmbraceStmt)):
                self._validate_soothe_stmts(stmt.body, in_loop=in_loop)
            elif isinstance(stmt, BegPunishStmt):
                self._validate_soothe_stmts(stmt.try_body, in_loop=in_loop)
                for clause in stmt.punish_clauses:
                    self._validate_soothe_stmts(clause.body, in_loop=in_loop)
                if stmt.soothe_body is not None:
                    self._validate_soothe_stmts(stmt.soothe_body, in_loop=in_loop)

    def _parse_beg_punish(self) -> BegPunishStmt:
        tok = self._expect("BEG", "'beg'가 필요합니다.")
        try_body = self._parse_block()

        punish_clauses: List[PunishClause] = []
        has_catch_all = False
        while self._match("PUNISH"):
            p_tok = self._previous()
            if has_catch_all:
                raise LustSyntaxError(
                    "전체 예외를 포착하는 punish (err) 뒤에 추가 punish 블록을 둘 수 없습니다.",
                    p_tok.line,
                )
            self._expect("LPAREN", "'punish' 뒤에 '('가 필요합니다.")
            first_tok = self._expect("IDENT", "예외 변수 또는 예외 타입 이름이 필요합니다.")
            first_name = first_tok.value
            is_dotted = False
            while self._match("DOT"):
                is_dotted = True
                first_name += "." + self._expect("IDENT", "예외 타입 속성 이름이 필요합니다.").value
            err_types: Optional[List[str]] = None
            if is_dotted or self._check("COMMA") or self._check("AS"):
                err_types = [first_name]
                while self._match("COMMA"):
                    t_tok = self._expect("IDENT", "예외 타입 이름이 필요합니다.")
                    t_full = t_tok.value
                    while self._match("DOT"):
                        t_full += "." + self._expect("IDENT", "예외 타입 속성 이름이 필요합니다.").value
                    err_types.append(t_full)
                self._expect("AS", "예외 타입 지정 뒤에는 'as 변수명'이 필요합니다.")
                err_name = self._expect("IDENT", "예외 변수 이름이 필요합니다.").value
                for tname in err_types:
                    if "." not in tname and tname not in RUNTIME_ERROR_TYPES and tname not in self._known_taboo_names:
                        raise LustSyntaxError(
                            f"알 수 없는 예외 타입입니다: '{tname}'", first_tok.line
                        )
            else:
                err_name = first_tok.value
                has_catch_all = True
            self._expect("RPAREN", "')'가 필요합니다.")
            catch_body = self._parse_block()
            punish_clauses.append(PunishClause(err_types, err_name, catch_body, p_tok.line))

        soothe_body: Optional[List[Any]] = None
        if self._match("SOOTHE"):
            soothe_body = self._parse_block()
            self._validate_soothe_stmts(soothe_body, in_loop=False)

        if not punish_clauses and soothe_body is None:
            raise LustSyntaxError(
                "'beg' 블록 뒤에는 'punish' 또는 'soothe'가 필요합니다.",
                self._current().line,
            )

        return BegPunishStmt(try_body, punish_clauses, soothe_body, tok.line)

    def _parse_contract(self) -> ContractDecl:
        tok = self._expect("CONTRACT", "'contract'가 필요합니다.")
        name_tok = self._expect("IDENT", "contract 이름이 필요합니다.")
        self._expect("LBRACE", "contract 본문을 여는 '{'가 필요합니다.")
        methods: List[ContractMethodSig] = []
        self._skip_semicolons()
        while not self._check("RBRACE") and not self._check("EOF"):
            is_async = False
            while True:
                if self._match("EXPOSED"):
                    continue
                if self._match("CRAVE"):
                    is_async = True
                    continue
                break
            ptok = self._expect(
                "POSITION",
                "contract 내부에는 '[crave] position 이름(매개변수)' 형식의 메서드 규약만 선언할 수 있습니다.",
            )
            mname = self._expect("IDENT", "규약 메서드 이름이 필요합니다.").value
            params = self._parse_params()
            methods.append(
                ContractMethodSig(name=mname, params=params, line=ptok.line, is_async=is_async)
            )
            self._skip_semicolons()
        self._expect("RBRACE", "contract 본문을 닫는 '}'가 필요합니다.")
        return ContractDecl(name=name_tok.value, methods=methods, line=tok.line)

    def _parse_role(self) -> RoleDecl:
        start_tok = self._current()
        is_dom = bool(self._match("DOM"))
        self._expect("ROLE", "'role' 키워드가 필요합니다.")
        name_tok = self._expect("IDENT", "role 이름이 필요합니다.")

        parent_name: Optional[str] = None
        if self._match("SUB"):
            parent_name = self._expect("IDENT", "상속받을 상위 dom role 이름이 필요합니다.").value

        contracts: List[str] = []
        if self._match("SUBMITS_TO"):
            contracts.append(self._expect("IDENT", "이행할 contract 이름이 필요합니다.").value)
            while self._match("COMMA"):
                contracts.append(self._expect("IDENT", "contract 이름이 필요합니다.").value)

        self._expect("LBRACE", "role 본문을 여는 '{'가 필요합니다.")
        fields: List[RoleFieldDecl] = []
        methods: List[RoleMethodDecl] = []
        self._skip_semicolons()

        while not self._check("RBRACE") and not self._check("EOF"):
            decorators: List[Any] = []
            visibility = "exposed"
            vis_specified = False
            is_override = False
            is_async = False
            is_static = False

            while True:
                if self._check("AT"):
                    decorators.append(self._parse_decorator(allow_property=True))
                elif self._match("EXPOSED", "INTIMATE", "LOCKED"):
                    if vis_specified:
                        raise LustSyntaxError(
                            "접근 제어자는 멤버당 한 번만 지정할 수 있습니다.",
                            self._previous().line,
                        )
                    visibility = self._previous().value
                    vis_specified = True
                elif self._match("OBEY"):
                    is_override = True
                elif self._match("CRAVE"):
                    is_async = True
                elif self._match("FREEUSE"):
                    is_static = True
                else:
                    break

            cur = self._current()
            if cur.kind in ("TOUCH", "CHASTITY"):
                if decorators or is_override or is_async:
                    raise LustSyntaxError(
                        "데코레이터(@), obey, crave는 position 메서드 선언에만 붙일 수 있습니다.",
                        cur.line,
                    )
                vdecl = self._parse_var_decl()
                if not isinstance(vdecl, VarDecl):
                    raise LustSyntaxError(
                        "role 필드 선언에는 구조 분해를 사용할 수 없습니다.", vdecl.line
                    )
                fields.append(
                    RoleFieldDecl(
                        name=vdecl.name,
                        init=vdecl.init,
                        is_const=vdecl.is_const,
                        visibility=visibility,
                        line=vdecl.line,
                        is_static=is_static,
                    )
                )
            elif cur.kind == "POSITION":
                if is_static and is_override:
                    raise LustSyntaxError(
                        "freeuse(정적) 메서드는 obey로 오버라이드할 수 없습니다.",
                        cur.line,
                    )
                pdecl = self._parse_position(decorators)
                if is_static and pdecl.name in ("init", "moan_as"):
                    raise LustSyntaxError(
                        f"특수 메서드 '{pdecl.name}'는 freeuse(정적)로 선언할 수 없습니다.",
                        pdecl.line,
                    )
                if pdecl.is_generator and is_async:
                    raise LustSyntaxError(
                        "'crave position'(비동기 메서드)에서는 'tease_out' 제너레이터를 사용할 수 없습니다.",
                        pdecl.line,
                    )
                if pdecl.is_generator and pdecl.name in ("init", "moan_as"):
                    raise LustSyntaxError(
                        f"특수 메서드 '{pdecl.name}'는 제너레이터(tease_out)로 선언할 수 없습니다.",
                        pdecl.line,
                    )
                methods.append(
                    RoleMethodDecl(
                        name=pdecl.name,
                        params=pdecl.params,
                        body=pdecl.body,
                        decorators=pdecl.decorators,
                        visibility=visibility,
                        is_override=is_override,
                        line=pdecl.line,
                        is_async=is_async,
                        is_static=is_static,
                        is_generator=pdecl.is_generator,
                    )
                )
            else:
                raise LustSyntaxError(
                    f"role 본문에는 필드(touch/chastity) 또는 메서드(position)만 올 수 있습니다. (현재 토큰: '{cur.value}')",
                    cur.line,
                )
            self._skip_semicolons()

        self._expect("RBRACE", "role 본문을 닫는 '}'가 필요합니다.")
        return RoleDecl(
            name=name_tok.value,
            parent_name=parent_name,
            contracts=contracts,
            fields=fields,
            methods=methods,
            is_dom=is_dom,
            line=start_tok.line,
        )

    # --- 표현식 파싱 (우선순위 순) ---

    def _parse_expression(self) -> Any:
        return self._parse_ternary()

    def _parse_ternary(self) -> Any:
        expr = self._parse_nullish()
        if self._match("QUESTION"):
            q_tok = self._previous()
            then_expr = self._parse_expression()
            self._expect("COLON", "삼항 조건 표현식('?')에는 ':'가 필요합니다.")
            else_expr = self._parse_ternary()
            return TernaryExpr(expr, then_expr, else_expr, q_tok.line)
        return expr

    def _parse_nullish(self) -> Any:
        expr = self._parse_or()
        while self._match("QUESTION_QUESTION"):
            op_tok = self._previous()
            right = self._parse_or()
            expr = BinaryExpr("??", expr, right, op_tok.line)
        return expr

    def _parse_or(self) -> Any:
        expr = self._parse_and()
        while self._match("OR"):
            op_tok = self._previous()
            right = self._parse_and()
            expr = BinaryExpr("or", expr, right, op_tok.line)
        return expr

    def _parse_and(self) -> Any:
        expr = self._parse_bitor()
        while self._match("AND"):
            op_tok = self._previous()
            right = self._parse_bitor()
            expr = BinaryExpr("and", expr, right, op_tok.line)
        return expr

    def _parse_bitor(self) -> Any:
        expr = self._parse_bitxor()
        while self._match("PIPE"):
            op_tok = self._previous()
            right = self._parse_bitxor()
            expr = BinaryExpr("|", expr, right, op_tok.line)
        return expr

    def _parse_bitxor(self) -> Any:
        expr = self._parse_bitand()
        while self._match("CARET"):
            op_tok = self._previous()
            right = self._parse_bitand()
            expr = BinaryExpr("^", expr, right, op_tok.line)
        return expr

    def _parse_bitand(self) -> Any:
        expr = self._parse_equality()
        while self._match("AMP"):
            op_tok = self._previous()
            right = self._parse_equality()
            expr = BinaryExpr("&", expr, right, op_tok.line)
        return expr

    def _parse_equality(self) -> Any:
        expr = self._parse_comparison()
        while self._match("EQ", "NEQ"):
            op_tok = self._previous()
            right = self._parse_comparison()
            expr = BinaryExpr(op_tok.value, expr, right, op_tok.line)
        return expr

    def _parse_comparison(self) -> Any:
        expr = self._parse_range()
        while True:
            if self._match("LT", "LTE", "GT", "GTE"):
                op_tok = self._previous()
                right = self._parse_range()
                expr = BinaryExpr(op_tok.value, expr, right, op_tok.line)
            elif self._match("FITS"):
                op_tok = self._previous()
                target = self._parse_postfix()
                expr = FitsExpr(expr, target, op_tok.line)
            elif self._match("IN"):
                op_tok = self._previous()
                right = self._parse_range()
                expr = BinaryExpr("in", expr, right, op_tok.line)
            elif self._check("NOT") and self._peek(1).kind == "IN":
                op_tok = self._current()
                self.pos += 2
                right = self._parse_range()
                expr = BinaryExpr("not in", expr, right, op_tok.line)
            else:
                break
        return expr

    def _parse_range(self) -> Any:
        expr = self._parse_shift()
        if self._match("EDGING", "ALL_THE_WAY"):
            op_tok = self._previous()
            inclusive = op_tok.kind == "ALL_THE_WAY"
            end = self._parse_shift()
            step: Optional[Any] = None
            if self._match("PACE"):
                step = self._parse_shift()
            return RangeExpr(expr, end, step, inclusive, op_tok.line)
        return expr

    def _parse_shift(self) -> Any:
        expr = self._parse_term()
        while self._match("LSHIFT", "RSHIFT"):
            op_tok = self._previous()
            right = self._parse_term()
            expr = BinaryExpr(op_tok.value, expr, right, op_tok.line)
        return expr

    def _parse_term(self) -> Any:
        expr = self._parse_factor()
        while self._match("PLUS", "MINUS"):
            op_tok = self._previous()
            right = self._parse_factor()
            expr = BinaryExpr(op_tok.value, expr, right, op_tok.line)
        return expr

    def _parse_factor(self) -> Any:
        expr = self._parse_unary()
        while self._match("STAR", "SLASH", "TILDE_SLASH", "PERCENT"):
            op_tok = self._previous()
            right = self._parse_unary()
            expr = BinaryExpr(op_tok.value, expr, right, op_tok.line)
        return expr

    def _parse_unary(self) -> Any:
        if self._match("NOT", "MINUS", "PLUS", "TILDE"):
            op_tok = self._previous()
            operand = self._parse_unary()
            op = "not" if op_tok.kind == "NOT" else op_tok.value
            return UnaryExpr(op, operand, op_tok.line)
        return self._parse_power()

    def _parse_power(self) -> Any:
        expr = self._parse_cast()
        if self._match("STAR_STAR"):
            op_tok = self._previous()
            right = self._parse_unary()
            return BinaryExpr("**", expr, right, op_tok.line)
        return expr

    def _parse_cast(self) -> Any:
        expr = self._parse_postfix()
        while self._match("ROLEPLAY_AS"):
            cast_tok = self._previous()
            type_tok = self._expect("IDENT", "형변환 타입명(String, Number, Bool, List, Set, Bytes)이 필요합니다.")
            expr = CastExpr(expr, type_tok.value, cast_tok.line)
        return expr

    def _parse_call_args(self) -> List[Any]:
        args: List[Any] = []
        seen_kw = False
        if not self._check("RPAREN"):
            while True:
                if self._check("RPAREN"):
                    break
                if self._match("STAR_STAR"):
                    kw_line = self._previous().line
                    seen_kw = True
                    args.append(KwSpreadArg(self._parse_expression(), kw_line))
                elif self._match("STAR"):
                    if seen_kw:
                        raise LustSyntaxError(
                            "키워드 인자 뒤에 위치 스프레드('*')를 둘 수 없습니다.",
                            self._previous().line,
                        )
                    star_line = self._previous().line
                    args.append(SpreadExpr(self._parse_expression(), star_line))
                elif self._check("IDENT") and self._peek(1).kind == "ASSIGN":
                    name_tok = self._current()
                    self.pos += 2  # IDENT '='
                    seen_kw = True
                    args.append(KeywordArg(name_tok.value, self._parse_expression(), name_tok.line))
                else:
                    if seen_kw:
                        raise LustSyntaxError(
                            "키워드 인자 뒤에 위치 인자를 둘 수 없습니다.",
                            self._current().line,
                        )
                    args.append(self._parse_expression())
                if not self._match("COMMA"):
                    break
        self._expect("RPAREN", "함수 호출을 닫는 ')'가 필요합니다.")
        return args

    def _parse_postfix(self) -> Any:
        expr = self._parse_primary()
        opt_steps: Optional[List[OptionalStep]] = None
        opt_base: Any = None
        opt_line = getattr(expr, "line", 0)

        while True:
            if self._match("QDOT"):
                qtok = self._previous()
                if opt_steps is None:
                    opt_base = expr
                    opt_steps = []
                    opt_line = qtok.line
                if self._match("LBRACKET"):
                    idx_expr = self._parse_expression()
                    self._expect("RBRACKET", "옵셔널 인덱스 접근을 닫는 ']'가 필요합니다.")
                    opt_steps.append(OptionalStep("index", True, idx_expr, qtok.line))
                elif self._match("LPAREN"):
                    args = self._parse_call_args()
                    opt_steps.append(OptionalStep("call", True, args, qtok.line))
                else:
                    attr_tok = self._expect("IDENT", "옵셔널 체이닝('?.') 뒤에 속성 이름이 필요합니다.")
                    opt_steps.append(OptionalStep("member", True, attr_tok.value, attr_tok.line))
            elif self._match("DOT"):
                attr_tok = self._expect("IDENT", "속성 또는 메서드 이름이 필요합니다.")
                if opt_steps is not None:
                    opt_steps.append(OptionalStep("member", False, attr_tok.value, attr_tok.line))
                else:
                    expr = MemberExpr(expr, attr_tok.value, attr_tok.line)
            elif self._check("LPAREN") and self._current().line == self._previous().line:
                lparen = self._current()
                self.pos += 1
                args = self._parse_call_args()
                if opt_steps is not None:
                    opt_steps.append(OptionalStep("call", False, args, lparen.line))
                else:
                    expr = CallExpr(expr, args, lparen.line)
            elif self._check("LBRACKET") and self._current().line == self._previous().line:
                lbr = self._current()
                self.pos += 1
                idx_expr = self._parse_expression()
                self._expect("RBRACKET", "인덱스 접근을 닫는 ']'가 필요합니다.")
                if opt_steps is not None:
                    opt_steps.append(OptionalStep("index", False, idx_expr, lbr.line))
                else:
                    expr = IndexExpr(expr, idx_expr, lbr.line)
            else:
                break

        if opt_steps is not None:
            return OptionalChainExpr(opt_base, opt_steps, opt_line)
        return expr

    def _parse_dict(self) -> DictExpr:
        tok = self._expect("LBRACE", "딕셔너리를 여는 '{'가 필요합니다.")
        pairs: List[Any] = []
        if not self._check("RBRACE"):
            while True:
                if self._check("RBRACE"):
                    break
                if self._match("STAR_STAR"):
                    sp_line = self._previous().line
                    pairs.append(DictSpread(self._parse_expression(), sp_line))
                else:
                    key = self._parse_expression()
                    self._expect("COLON", "딕셔너리 키 뒤에 ':'가 필요합니다.")
                    val = self._parse_expression()
                    pairs.append((key, val))
                if not self._match("COMMA"):
                    break
        self._expect("RBRACE", "딕셔너리를 닫는 '}'가 필요합니다.")
        return DictExpr(pairs, tok.line)

    def _parse_primary(self) -> Any:
        tok = self._current()

        if self._match("NUMBER", "STRING"):
            return LiteralExpr(tok.value, tok.line)
        if self._match("BYTES"):
            return LiteralExpr(LustBytes(tok.value), tok.line)
        if self._match("MOAN_STRING"):
            parsed_parts: List[Tuple[bool, Any, Optional[str]]] = []
            for is_expr, content, part_line in tok.value:
                if not is_expr:
                    parsed_parts.append((False, content, None))
                else:
                    expr_src, fmt_spec = _split_moan_expr_and_spec(content, part_line)
                    sub_tokens = Lexer(expr_src, start_line=part_line).tokenize()
                    sub_parser = Parser(sub_tokens, extra_taboo_names=self._known_taboo_names)
                    sub_expr = sub_parser._parse_expression()
                    sub_parser._expect(
                        "EOF",
                        "moan-string 보간('{...}') 안에는 단일 표현식만 넣을 수 있습니다.",
                    )
                    parsed_parts.append((True, sub_expr, fmt_spec))
            return MoanStringExpr(parsed_parts, tok.line)
        if self._match("HARD"):
            return LiteralExpr(True, tok.line)
        if self._match("SOFT"):
            return LiteralExpr(False, tok.line)
        if self._match("DRY"):
            return LiteralExpr(None, tok.line)

        if self._match("LEASH"):
            self._expect("LPAREN", "leash 뒤에는 '('가 필요합니다.")
            target = self._parse_postfix()
            if not isinstance(target, (VarExpr, MemberExpr)):
                raise LustSyntaxError(
                    "leash() 안에는 변수 이름 또는 객체 필드(obj.field)만 올 수 있습니다.",
                    tok.line,
                )
            self._expect("RPAREN", "leash()를 닫는 ')'가 필요합니다.")
            return LeashExpr(target, tok.line)

        if self._match("KNEEL"):
            target = self._parse_postfix()
            return KneelExpr(target, tok.line)

        if self._match("YANK"):
            self._expect("LPAREN", "yank 뒤에는 '('가 필요합니다.")
            ptr_expr = self._parse_expression()
            self._expect("RPAREN", "yank()를 닫는 ')'가 필요합니다.")
            return YankExpr(ptr_expr, tok.line)

        if self._match("ONE_NIGHT"):
            params = self._parse_params()
            self._expect("ARROW", "one_night 매개변수 뒤에 '->'가 필요합니다.")
            if self._check("LBRACE") and not self._looks_like_dict_literal():
                saved_loop_depth = self._loop_depth
                self._loop_depth = 0
                self._func_depth += 1
                try:
                    body = self._parse_block()
                finally:
                    self._func_depth -= 1
                    self._loop_depth = saved_loop_depth
                is_gen = _stmts_contain_tease_out(body)
                if is_gen:
                    _validate_generator_climax(body)
                return OneNightExpr(params, body, True, tok.line, is_generator=is_gen)
            return OneNightExpr(params, self._parse_expression(), False, tok.line)

        if self._check("LBRACE"):
            return self._parse_dict()

        if self._match("LBRACKET"):
            elements: List[Any] = []
            if not self._check("RBRACKET"):
                while True:
                    if self._check("RBRACKET"):
                        break
                    if self._match("STAR"):
                        star_line = self._previous().line
                        elements.append(SpreadExpr(self._parse_expression(), star_line))
                    else:
                        elements.append(self._parse_expression())
                    if not self._match("COMMA"):
                        break
            self._expect("RBRACKET", "리스트를 닫는 ']'가 필요합니다.")
            return ListExpr(elements, tok.line)

        if self._match("LPAREN"):
            expr = self._parse_expression()
            self._expect("RPAREN", "괄호를 닫는 ')'가 필요합니다.")
            return expr

        if self._match("IDENT"):
            return VarExpr(tok.value, tok.line)

        raise LustSyntaxError(f"예상치 못한 토큰입니다: '{tok.value}'", tok.line)


# =============================================================================
# 5. 런타임 객체 (환경, 가상 힙/포인터, 함수, 모듈, 수갑, 스레드풀, OOP)
# =============================================================================

def _lust_equal(a: Any, b: Any, _seen: Optional[set[Tuple[int, int]]] = None) -> bool:
    """Bool(hard/soft)과 Number(1/0)를 엄격히 구분하는 재귀 동등 비교."""
    if isinstance(a, float) and py_math.isnan(a):
        return False
    if isinstance(b, float) and py_math.isnan(b):
        return False
    if a is b:
        return True
    if isinstance(a, bool) or isinstance(b, bool):
        return isinstance(a, bool) and isinstance(b, bool) and a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a == b
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return False
        pair = (id(a), id(b))
        seen = set() if _seen is None else _seen
        if pair in seen:
            return True
        seen.add(pair)
        try:
            return all(_lust_equal(x, y, seen) for x, y in zip(a, b))
        finally:
            seen.discard(pair)
    if isinstance(a, LustDict) and isinstance(b, LustDict):
        if len(a) != len(b):
            return False
        pair = (id(a), id(b))
        seen = set() if _seen is None else _seen
        if pair in seen:
            return True
        seen.add(pair)
        try:
            for k, v in a.items():
                if k not in b:
                    return False
                if not _lust_equal(v, b[k], seen):
                    return False
            return True
        finally:
            seen.discard(pair)
    if isinstance(a, LustSet) and isinstance(b, LustSet):
        if len(a) != len(b):
            return False
        return all(item in b for item in a.to_list())
    if isinstance(a, LustBytes) and isinstance(b, LustBytes):
        return a._data == b._data
    if isinstance(a, LustVowMember) or isinstance(b, LustVowMember):
        return a is b
    if isinstance(a, LustScar) and isinstance(b, LustScar):
        return (
            a.kind == b.kind
            and a.message == b.message
            and a.line == b.line
            and a.file == b.file
        )
    if isinstance(a, LustInstance) and a._interpreter is not None:
        op_m = a.role.find_method("op_eq")
        if (
            op_m is not None
            and op_m.visibility == "exposed"
            and not op_m.fn.is_async
            and not op_m.fn.is_generator
        ):
            pair = (id(a), id(b))
            eq_ids = a._interpreter._get_eq_pairs()
            if pair not in eq_ids:
                eq_ids.add(pair)
                try:
                    return is_truthy(
                        a._interpreter.call_function(BoundMethod(a, op_m), [b], None)
                    )
                finally:
                    eq_ids.discard(pair)
    if isinstance(b, LustInstance) and b._interpreter is not None:
        op_m = b.role.find_method("op_eq")
        if (
            op_m is not None
            and op_m.visibility == "exposed"
            and not op_m.fn.is_async
            and not op_m.fn.is_generator
        ):
            pair = (id(b), id(a))
            eq_ids = b._interpreter._get_eq_pairs()
            if pair not in eq_ids:
                eq_ids.add(pair)
                try:
                    return is_truthy(
                        b._interpreter.call_function(BoundMethod(b, op_m), [a], None)
                    )
                finally:
                    eq_ids.discard(pair)
    if isinstance(a, (list, LustDict, LustSet, LustScar, LustBytes)) or isinstance(
        b, (list, LustDict, LustSet, LustScar, LustBytes)
    ):
        return False
    return bool(a == b)


class LustBuiltin:
    """파이썬 함수/메서드 내부 구현 노출을 막는 LustScript 내장 호출 래퍼."""

    __slots__ = ("name", "fn")

    def __init__(self, name: str, fn: Callable[..., Any]) -> None:
        self.name = name
        self.fn = fn

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        return self.fn(*args, **kwargs)

    def __repr__(self) -> str:
        return f"<builtin {self.name}>"


class _CollarMixin:
    """리스트/딕셔너리 collar 잠금 믹스인 (스레드 안전 RLock 포함)."""

    _lock: threading.RLock
    _collared: bool
    _has_collar_key: bool
    _collar_key: Any

    def _init_collar(self) -> None:
        self._lock = threading.RLock()
        self._collared = False
        self._has_collar_key = False
        self._collar_key = None

    def ensure_uncollared(self, line: Optional[int] = None) -> None:
        with self._lock:
            if self._collared:
                raise CollarViolationError(
                    "collar로 잠겨 있는 컬렉션에 억지로 손을 댔습니다.", line
                )

    def apply_collar(
        self, args: Tuple[Any, ...], line: Optional[int] = None
    ) -> Any:
        if len(args) > 1:
            raise LustTypeError("collar()는 생략하거나 열쇠 1개만 전달할 수 있습니다.", line)
        with self._lock:
            if self._collared:
                raise CollarViolationError("이미 collar가 채워져 있습니다.", line)
            self._collared = True
            if len(args) == 1:
                self._has_collar_key = True
                self._collar_key = args[0]
            else:
                self._has_collar_key = False
                self._collar_key = None
        return self

    def release_collar(
        self, args: Tuple[Any, ...], line: Optional[int] = None
    ) -> Any:
        with self._lock:
            if not self._collared:
                raise CollarViolationError("채워져 있지도 않은 collar를 풀려고 했습니다.", line)
            if not self._has_collar_key:
                raise CollarViolationError("열쇠 없는 영구 collar는 절대 풀 수 없습니다.", line)
            if len(args) != 1:
                raise CollarViolationError("collar를 풀려면 올바른 열쇠 1개가 필요합니다.", line)
            if not _lust_equal(args[0], self._collar_key):
                raise CollarViolationError("collar 열쇠가 일치하지 않습니다.", line)
            self._collared = False
            self._has_collar_key = False
            self._collar_key = None
        return self


class LustList(_CollarMixin, list):
    """collar 잠금을 지원하는 LustScript 리스트."""

    def __init__(self, iterable: Any = ()) -> None:
        super().__init__(iterable)
        self._init_collar()

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, list):
            return False
        return _lust_equal(self, other)


class _LustKey:
    """LustDict 내부 키 래퍼: Bool(hard/soft)과 Number(1/0)의 해시·동등 충돌을 방지합니다."""

    __slots__ = ("value", "_tag")

    def __init__(self, value: Any) -> None:
        self.value = value
        if value is None:
            self._tag = 0
        elif isinstance(value, bool):
            self._tag = 1
        elif isinstance(value, (int, float)):
            self._tag = 2
        elif isinstance(value, LustBytes):
            self._tag = 4
        elif isinstance(value, LustVowMember):
            self._tag = 5
        else:
            self._tag = 3

    def __hash__(self) -> int:
        return hash((self._tag, self.value))

    def __eq__(self, other: object) -> bool:
        if isinstance(other, _LustKey):
            return self._tag == other._tag and self.value == other.value
        return False


class LustDict(_CollarMixin):
    """collar 잠금과 Bool/Number 키 분리, 스레드 안전을 지원하는 LustScript 딕셔너리."""

    def __init__(self, mapping: Any = ()) -> None:
        self._init_collar()
        self._data: Dict[_LustKey, Any] = {}
        if isinstance(mapping, LustDict):
            with mapping._lock:
                self._data = dict(mapping._data)
        elif isinstance(mapping, dict):
            for k, v in mapping.items():
                self._data[_LustKey(k)] = v
        else:
            for k, v in mapping:
                self._data[_LustKey(k)] = v

    def __len__(self) -> int:
        with self._lock:
            return len(self._data)

    def __contains__(self, key: Any) -> bool:
        lk = _LustKey(key)
        with self._lock:
            return lk in self._data

    def __getitem__(self, key: Any) -> Any:
        lk = _LustKey(key)
        with self._lock:
            return self._data[lk]

    def __setitem__(self, key: Any, value: Any) -> None:
        lk = _LustKey(key)
        with self._lock:
            self._data[lk] = value

    def get(self, key: Any, default: Any = None) -> Any:
        lk = _LustKey(key)
        with self._lock:
            return self._data.get(lk, default)

    def pop(self, key: Any) -> Any:
        lk = _LustKey(key)
        with self._lock:
            return self._data.pop(lk)

    def keys(self) -> List[Any]:
        with self._lock:
            return [k.value for k in self._data.keys()]

    def values(self) -> List[Any]:
        with self._lock:
            return list(self._data.values())

    def items(self) -> List[Tuple[Any, Any]]:
        with self._lock:
            return [(k.value, v) for k, v in self._data.items()]

    def update(self, other: Any) -> None:
        if isinstance(other, LustDict):
            with other._lock:
                snap = dict(other._data)
            with self._lock:
                self._data.update(snap)
        elif isinstance(other, dict):
            items = list(other.items())
            with self._lock:
                for k, v in items:
                    self._data[_LustKey(k)] = v
        else:
            items = list(other)
            with self._lock:
                for k, v in items:
                    self._data[_LustKey(k)] = v

    def clear(self) -> None:
        with self._lock:
            self._data.clear()

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, LustDict):
            return False
        return _lust_equal(self, other)

    def __repr__(self) -> str:
        return format_lust_value(self)


class LustSet(_CollarMixin):
    """collar 잠금, Bool/Number 분리, 삽입 순서 보존, 스레드 안전을 지원하는 LustScript 집합(Set)."""

    def __init__(self, items: Any = (), line: Optional[int] = None) -> None:
        self._init_collar()
        self._data: Dict[_LustKey, None] = {}
        if isinstance(items, LustSet):
            with items._lock:
                self._data = dict(items._data)
        else:
            for item in items:
                k = ensure_dict_key(item, line)
                self._data[_LustKey(k)] = None

    def __len__(self) -> int:
        with self._lock:
            return len(self._data)

    def __contains__(self, item: Any) -> bool:
        try:
            k = ensure_dict_key(item)
        except TabooKeyError:
            return False
        lk = _LustKey(k)
        with self._lock:
            return lk in self._data

    def add(self, item: Any, line: Optional[int] = None) -> None:
        k = ensure_dict_key(item, line)
        lk = _LustKey(k)
        with self._lock:
            self.ensure_uncollared(line)
            self._data[lk] = None

    def remove(self, item: Any, line: Optional[int] = None) -> None:
        k = ensure_dict_key(item, line)
        lk = _LustKey(k)
        with self._lock:
            self.ensure_uncollared(line)
            if lk not in self._data:
                raise HardLimitError(
                    f"집합(Set)에 존재하지 않는 요소 '{format_lust_value(item)}'을(를) 제거할 수 없습니다.",
                    line,
                )
            del self._data[lk]

    def discard(self, item: Any, line: Optional[int] = None) -> bool:
        k = ensure_dict_key(item, line)
        lk = _LustKey(k)
        with self._lock:
            self.ensure_uncollared(line)
            if lk in self._data:
                del self._data[lk]
                return True
            return False

    def clear(self, line: Optional[int] = None) -> None:
        with self._lock:
            self.ensure_uncollared(line)
            self._data.clear()

    def to_list(self) -> LustList:
        with self._lock:
            return LustList(k.value for k in self._data.keys())

    def union(self, other: LustSet) -> LustSet:
        res = LustSet(self)
        for item in other.to_list():
            res._data[_LustKey(item)] = None
        return res

    def intersection(self, other: LustSet) -> LustSet:
        res = LustSet()
        for item in self.to_list():
            if item in other:
                res._data[_LustKey(item)] = None
        return res

    def difference(self, other: LustSet) -> LustSet:
        res = LustSet()
        for item in self.to_list():
            if item not in other:
                res._data[_LustKey(item)] = None
        return res

    def symmetric_difference(self, other: LustSet) -> LustSet:
        res = LustSet()
        for item in self.to_list():
            if item not in other:
                res._data[_LustKey(item)] = None
        for item in other.to_list():
            if item not in self:
                res._data[_LustKey(item)] = None
        return res

    def issubset(self, other: LustSet) -> bool:
        return all(item in other for item in self.to_list())

    def issuperset(self, other: LustSet) -> bool:
        return all(item in self for item in other.to_list())

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, LustSet):
            return False
        return _lust_equal(self, other)

    def __repr__(self) -> str:
        return format_lust_value(self)


class LustTabooType:
    """taboo 선언으로 정의된 사용자 커스텀 예외 타입."""

    def __init__(
        self,
        name: str,
        parent: Any = SpankError,
        source_file: str = "<main>",
    ) -> None:
        self.name = name
        self.parent = parent  # LustTabooType | type[LustRuntimeError]
        self.source_file = source_file

    def base_exc_cls(self) -> type[LustRuntimeError]:
        cur: Any = self.parent
        while isinstance(cur, LustTabooType):
            cur = cur.parent
        if isinstance(cur, type) and issubclass(cur, LustRuntimeError):
            return cur
        return SpankError

    def is_sub_of(self, target: Any) -> bool:
        cur: Any = self
        while isinstance(cur, LustTabooType):
            if cur is target:
                return True
            cur = cur.parent
        if isinstance(target, type) and issubclass(target, LustRuntimeError):
            return isinstance(cur, type) and issubclass(cur, target)
        return False

    def create_error(
        self,
        message: str,
        line: Optional[int] = None,
        *,
        file: Optional[str] = None,
        cause: Optional[Any] = None,
    ) -> LustRuntimeError:
        exc_cls = self.base_exc_cls()
        return exc_cls(
            message,
            line,
            file=file,
            taboo_type=self,
            cause=cause,
        )

    def __repr__(self) -> str:
        pname = self.parent.name if isinstance(self.parent, LustTabooType) else self.parent.__name__
        return f"<taboo {self.name} sub {pname}>"


class LustScar:
    """punish / on_ruin / taboo 생성으로 다루는 구조화 에러 객체 (문자열 메서드·결합 하위 호환)."""

    def __init__(self, exc: LustRuntimeError) -> None:
        self._exc = exc

    @property
    def kind(self) -> str:
        return self._exc.kind

    @property
    def message(self) -> str:
        return self._exc.raw_message

    @property
    def line(self) -> Optional[int]:
        return self._exc.line

    @property
    def file(self) -> Optional[str]:
        return self._exc.file

    @property
    def summary(self) -> str:
        return self._exc.format_summary()

    @property
    def trace_text(self) -> str:
        return self._exc.format_full()

    @property
    def cause(self) -> Optional[LustScar]:
        c = self._exc.cause
        if isinstance(c, LustScar):
            return c
        if isinstance(c, LustRuntimeError):
            return LustScar(c)
        return None

    def trace_list(self) -> LustList:
        items = LustList()
        for frame in self._exc.trace:
            items.append(
                LustDict(
                    {
                        "name": frame.name,
                        "file": frame.file,
                        "line": frame.line,
                    }
                )
            )
        return items

    def matches_type(self, target: Any) -> bool:
        if isinstance(target, LustTabooType):
            return self._exc.taboo_type is not None and self._exc.taboo_type.is_sub_of(target)
        if isinstance(target, type) and issubclass(target, LustRuntimeError):
            return isinstance(self._exc, target)
        return False

    def __eq__(self, other: object) -> bool:
        if isinstance(other, LustScar):
            return _lust_equal(self, other)
        return False

    def __repr__(self) -> str:
        return self.summary


_FLOW_NO_DEFAULT = object()


class LustFlow:
    """tease_out 제너레이터 및 지연 파이프라인을 표현하는 이터레이터 객체."""

    def __init__(
        self,
        name: str,
        gen: Generator[Any, None, None],
        interpreter: Interpreter,
    ) -> None:
        self.name = name
        self._gen = gen
        self._interpreter = interpreter
        self._spent = False
        self._running = False

    def is_spent(self) -> bool:
        return self._spent

    def next_item(self, default: Any = _FLOW_NO_DEFAULT, line: Optional[int] = None) -> Any:
        if self._running:
            raise LustRuntimeError(
                f"이미 실행 중인 제너레이터 '{self.name}'에 재진입할 수 없습니다.", line
            )
        if self._spent:
            if default is not _FLOW_NO_DEFAULT:
                return default
            raise DryCollectionError(
                f"제너레이터 '{self.name}'이(가) 이미 끝까지 소진되었습니다.", line
            )
        self._running = True
        try:
            return next(self._gen)
        except StopIteration:
            self._spent = True
            if default is not _FLOW_NO_DEFAULT:
                return default
            raise DryCollectionError(
                f"제너레이터 '{self.name}'이(가) 이미 끝까지 소진되었습니다.", line
            )
        except BaseException:
            self._spent = True
            raise
        finally:
            self._running = False

    def close(self) -> None:
        if self._running:
            raise LustRuntimeError(
                f"실행 중인 제너레이터 '{self.name}'을(를) 내부에서 닫을 수 없습니다."
            )
        if not self._spent:
            self._spent = True
            try:
                self._gen.close()
            except LustError:
                raise
            except Exception as err:
                raise LustRuntimeError(f"제너레이터 '{self.name}' 종료 중 오류: {err}")

    def take(self, n: Any, line: Optional[int] = None) -> LustList:
        if not _is_int(n) or n < 0:
            raise LustTypeError("take(n)에는 0 이상의 정수가 필요합니다.", line)
        out = LustList()
        for _ in range(n):
            if self._spent:
                break
            try:
                val = self.next_item(line=line)
            except DryCollectionError:
                break
            out.append(val)
        return out

    def skip(self, n: Any, line: Optional[int] = None) -> LustFlow:
        if not _is_int(n) or n < 0:
            raise LustTypeError("skip(n)에는 0 이상의 정수가 필요합니다.", line)
        parent = self

        def _gen() -> Generator[Any, None, None]:
            skipped = 0
            while skipped < n:
                try:
                    parent.next_item(line=line)
                except DryCollectionError:
                    return
                skipped += 1
            while True:
                try:
                    val = parent.next_item(line=line)
                except DryCollectionError:
                    return
                yield val

        return LustFlow(f"{self.name}.skip({n})", _gen(), self._interpreter)

    def dress_up(self, fn: Any, line: Optional[int] = None) -> LustFlow:
        parent = self
        interp = self._interpreter

        def _gen() -> Generator[Any, None, None]:
            while True:
                try:
                    val = parent.next_item(line=line)
                except DryCollectionError:
                    return
                yield interp.call_function(fn, [val], line)

        return LustFlow(f"{self.name}.dress_up", _gen(), interp)

    def seduce(self, fn: Any, line: Optional[int] = None) -> LustFlow:
        parent = self
        interp = self._interpreter

        def _gen() -> Generator[Any, None, None]:
            while True:
                try:
                    val = parent.next_item(line=line)
                except DryCollectionError:
                    return
                if is_truthy(interp.call_function(fn, [val], line)):
                    yield val

        return LustFlow(f"{self.name}.seduce", _gen(), interp)

    def collect(self, line: Optional[int] = None) -> LustList:
        out = LustList()
        limit = self._interpreter.max_range_size
        count = 0
        while True:
            try:
                val = self.next_item(line=line)
            except DryCollectionError:
                break
            count += 1
            if limit > 0 and count > limit:
                raise RangeLimitError(
                    f"Flow.collect() 결과가 상한({limit}개)을 초과했습니다.", line
                )
            out.append(val)
        return out

    def __repr__(self) -> str:
        state = "spent" if self._spent else "flowing"
        return f"<Flow {self.name} [{state}]>"


class LustBytes:
    """불변 바이너리 바이트열(Bytes) 객체."""

    __slots__ = ("_data",)

    def __init__(self, data: bytes) -> None:
        self._data: bytes = bytes(data)

    def __len__(self) -> int:
        return len(self._data)

    def __getitem__(self, idx: Any) -> Any:
        res = self._data[idx]
        if isinstance(res, bytes):
            return LustBytes(res)
        return res

    def __hash__(self) -> int:
        return hash(self._data)

    def __eq__(self, other: object) -> bool:
        if isinstance(other, LustBytes):
            return self._data == other._data
        return False

    def format_literal(self) -> str:
        chunks: List[str] = ['b"']
        for b in self._data:
            if b == 0x5C:
                chunks.append("\\\\")
            elif b == 0x22:
                chunks.append('\\"')
            elif b == 0x0A:
                chunks.append("\\n")
            elif b == 0x0D:
                chunks.append("\\r")
            elif b == 0x09:
                chunks.append("\\t")
            elif 0x20 <= b <= 0x7E:
                chunks.append(chr(b))
            else:
                chunks.append(f"\\x{b:02x}")
        chunks.append('"')
        return "".join(chunks)

    def __repr__(self) -> str:
        return self.format_literal()


class LustVowMember:
    """vow 열거형(Enum)의 개별 멤버 객체."""

    __slots__ = ("vow", "name", "value")

    def __init__(self, vow: LustVow, name: str, value: Any) -> None:
        self.vow = vow
        self.name = name
        self.value = value

    def __hash__(self) -> int:
        return hash((id(self.vow), self.name))

    def __eq__(self, other: object) -> bool:
        return self is other

    def __repr__(self) -> str:
        return f"{self.vow.name}.{self.name}"


class LustVow:
    """vow 열거형(Enum) 타입 객체."""

    def __init__(
        self,
        name: str,
        entries: List[Tuple[str, Any]],
        source_file: str = "<main>",
    ) -> None:
        self.name = name
        self.source_file = source_file
        self._members: Dict[str, LustVowMember] = {}
        self._member_list: List[LustVowMember] = []
        for mname, mval in entries:
            member = LustVowMember(self, mname, mval)
            self._members[mname] = member
            self._member_list.append(member)

    def members(self) -> LustList:
        return LustList(self._member_list)

    def depth(self) -> int:
        return len(self._member_list)

    def from_name(self, name: Any, line: Optional[int] = None) -> LustVowMember:
        if not isinstance(name, str):
            raise LustTypeError(
                f"{self.name}.from_name()에는 문자열이 필요합니다.", line
            )
        if name not in self._members:
            raise HardLimitError(
                f"vow '{self.name}'에 멤버 '{name}'가 존재하지 않습니다.", line
            )
        return self._members[name]

    def from_value(self, value: Any, line: Optional[int] = None) -> LustVowMember:
        for member in self._member_list:
            if _lust_equal(member.value, value):
                return member
        raise HardLimitError(
            f"vow '{self.name}'에 값 '{format_lust_value(value)}'에 해당하는 멤버가 없습니다.",
            line,
        )

    def __repr__(self) -> str:
        return f"<vow {self.name} ({len(self._member_list)} members)>"


class LustPipe:
    """스레드 간 안전하게 값을 주고받는 채널/큐(pipe)."""

    def __init__(self, capacity: int = 0) -> None:
        self._capacity = capacity
        self._buf: deque[Any] = deque()
        self._closed = False
        self._cond = threading.Condition()

    @staticmethod
    def _validate_timeout(timeout: Any, fn_name: str, line: Optional[int] = None) -> Optional[float]:
        if timeout is None:
            return None
        if not _is_number(timeout) or timeout < 0 or not py_math.isfinite(timeout):
            raise LustTypeError(
                f"{fn_name}(timeout)에는 0 이상의 유한한 숫자 또는 dry가 필요합니다.", line
            )
        return float(timeout)

    def send(self, value: Any, timeout: Any = None, *, _line: Optional[int] = None) -> None:
        wait_secs = self._validate_timeout(timeout, "pipe.send", _line)
        deadline = None if wait_secs is None else (time.monotonic() + wait_secs)
        with self._cond:
            if self._closed:
                raise TangledBondageError("이미 닫힌 pipe에는 값을 보낼 수 없습니다.", _line)
            while self._capacity > 0 and len(self._buf) >= self._capacity and not self._closed:
                if deadline is None:
                    self._cond.wait()
                else:
                    rem = deadline - time.monotonic()
                    if rem <= 0:
                        raise TangledBondageError(
                            f"pipe가 가득 차서 제한 시간({timeout}초) 내에 send()할 수 없습니다.",
                            _line,
                        )
                    self._cond.wait(timeout=rem)
            if self._closed:
                raise TangledBondageError("대기 중 pipe가 닫혀 send()에 실패했습니다.", _line)
            self._buf.append(value)
            self._cond.notify()

    def recv(self, timeout: Any = None, *, _line: Optional[int] = None) -> Any:
        wait_secs = self._validate_timeout(timeout, "pipe.recv", _line)
        deadline = None if wait_secs is None else (time.monotonic() + wait_secs)
        with self._cond:
            while not self._buf and not self._closed:
                if deadline is None:
                    self._cond.wait()
                else:
                    rem = deadline - time.monotonic()
                    if rem <= 0:
                        raise TangledBondageError(
                            f"pipe에서 제한 시간({timeout}초) 내에 값을 받지 못했습니다.",
                            _line,
                        )
                    self._cond.wait(timeout=rem)
            if self._buf:
                val = self._buf.popleft()
                self._cond.notify()
                return val
            raise DryCollectionError("pipe가 닫혔으며 더 이상 받을 값이 없습니다.", _line)

    def try_recv(self, default: Any = None) -> Any:
        with self._cond:
            if self._buf:
                val = self._buf.popleft()
                self._cond.notify()
                return val
            return default

    def close(self) -> None:
        with self._cond:
            if not self._closed:
                self._closed = True
                self._cond.notify_all()

    def is_closed(self) -> bool:
        with self._cond:
            return self._closed

    def depth(self) -> int:
        with self._cond:
            return len(self._buf)

    def __repr__(self) -> str:
        state = "closed" if self.is_closed() else "open"
        cap = f"/{self._capacity}" if self._capacity > 0 else ""
        return f"<Pipe [{state}] ({self.depth()}{cap})>"


class _ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


class LustTrystServer:
    """std/tryst 경량 로컬 HTTP 서버 래퍼."""

    def __init__(
        self,
        host: str,
        port: int,
        handler_fn: Any,
        interpreter: Interpreter,
        json_encoder: Callable[[Any], str],
    ) -> None:
        self._interpreter = interpreter
        self._handler_fn = handler_fn
        self._json_encoder = json_encoder
        self._lock = threading.Lock()
        self._running = False
        self._closed = False
        self._thread: Optional[threading.Thread] = None
        parent_gag = interpreter._get_gag_depth()
        parent_files = list(interpreter._get_file_stack())
        server_ref = self

        class _Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: Any) -> None:
                return None

            def _dispatch(self) -> None:
                parsed = urllib.parse.urlsplit(self.path)
                raw_qs = parsed.query
                q_dict = LustDict()
                for k, vals in urllib.parse.parse_qs(raw_qs, keep_blank_values=True).items():
                    q_dict[k] = vals[0] if len(vals) == 1 else LustList(vals)
                hdrs = LustDict()
                for k, v in self.headers.items():
                    hdrs[k] = v
                content_len = 0
                raw_cl = self.headers.get("Content-Length")
                if raw_cl:
                    try:
                        content_len = max(0, int(raw_cl))
                    except ValueError:
                        content_len = 0
                raw_body = self.rfile.read(content_len) if content_len > 0 else b""
                body_str = raw_body.decode("utf-8", errors="replace")
                req_dict = LustDict(
                    {
                        "method": self.command,
                        "path": parsed.path,
                        "query": q_dict,
                        "raw_query": raw_qs,
                        "headers": hdrs,
                        "body": body_str,
                        "body_bytes": LustBytes(raw_body),
                    }
                )
                status = 200
                resp_headers: Dict[str, str] = {}
                resp_bytes: bytes = b""
                server_ref._interpreter._reset_tls(
                    gag_depth=parent_gag, file_stack=parent_files
                )
                try:
                    res = server_ref._interpreter.call_function(
                        server_ref._handler_fn, [req_dict], None
                    )
                    if isinstance(res, LustBytes):
                        resp_bytes = res._data
                        resp_headers.setdefault("Content-Type", "application/octet-stream")
                    elif isinstance(res, str):
                        resp_bytes = res.encode("utf-8")
                        resp_headers.setdefault("Content-Type", "text/plain; charset=utf-8")
                    elif isinstance(res, (LustDict, dict)):
                        st_val = res.get("status", 200) if isinstance(res, LustDict) else res.get("status", 200)
                        if not _is_int(st_val) or not (100 <= st_val <= 599):
                            raise TrystError("HTTP 응답 status는 100~599 사이의 정수여야 합니다.")
                        status = int(st_val)
                        h_val = res.get("headers")
                        if isinstance(h_val, (LustDict, dict)):
                            for hk, hv in h_val.items():
                                resp_headers[str(hk)] = format_lust_value(hv)
                        has_ct = any(k.lower() == "content-type" for k in resp_headers)
                        if "json" in res:
                            resp_bytes = server_ref._json_encoder(res["json"]).encode("utf-8")
                            if not has_ct:
                                resp_headers["Content-Type"] = "application/json; charset=utf-8"
                        elif "body" in res:
                            bval = res["body"]
                            if isinstance(bval, LustBytes):
                                resp_bytes = bval._data
                                if not has_ct:
                                    resp_headers["Content-Type"] = "application/octet-stream"
                            elif bval is None:
                                resp_bytes = b""
                            else:
                                resp_bytes = format_lust_value(bval).encode("utf-8")
                                if not has_ct:
                                    resp_headers["Content-Type"] = "text/plain; charset=utf-8"
                    elif res is None:
                        resp_bytes = b""
                    else:
                        resp_bytes = format_lust_value(res).encode("utf-8")
                        resp_headers.setdefault("Content-Type", "text/plain; charset=utf-8")
                except LustRuntimeError as exc:
                    status = 500
                    resp_headers = {"Content-Type": "text/plain; charset=utf-8"}
                    resp_bytes = exc.format_summary().encode("utf-8")
                except Exception as exc:
                    status = 500
                    resp_headers = {"Content-Type": "text/plain; charset=utf-8"}
                    resp_bytes = f"Internal Server Error: {exc}".encode("utf-8")
                finally:
                    server_ref._interpreter._reset_tls()

                self.send_response(status)
                for hk, hv in resp_headers.items():
                    if hk.lower() != "content-length":
                        self.send_header(hk, hv)
                self.send_header("Content-Length", str(len(resp_bytes)))
                self.end_headers()
                if self.command != "HEAD":
                    self.wfile.write(resp_bytes)

            def do_GET(self) -> None:
                self._dispatch()

            def do_POST(self) -> None:
                self._dispatch()

            def do_PUT(self) -> None:
                self._dispatch()

            def do_DELETE(self) -> None:
                self._dispatch()

            def do_PATCH(self) -> None:
                self._dispatch()

            def do_HEAD(self) -> None:
                self._dispatch()

            def do_OPTIONS(self) -> None:
                self._dispatch()

        try:
            self._httpd = _ThreadingHTTPServer((host, port), _Handler)
        except OSError as err:
            raise TrystError(f"HTTP 서버를 시작할 수 없습니다 ({host}:{port}): {err}")
        bound_host, bound_port = self._httpd.server_address[:2]
        self.host: str = str(bound_host)
        self.port: int = int(bound_port)

    @property
    def url(self) -> str:
        display_host = "127.0.0.1" if self.host in ("0.0.0.0", "") else self.host
        return f"http://{display_host}:{self.port}"

    def is_running(self) -> bool:
        with self._lock:
            return self._running

    def start(self) -> LustTrystServer:
        with self._lock:
            if self._closed:
                raise TrystError("이미 종료(stop)된 HTTP 서버는 다시 시작할 수 없습니다.")
            if self._running:
                return self
            self._running = True

        def _serve() -> None:
            try:
                self._httpd.serve_forever(poll_interval=0.05)
            finally:
                with self._lock:
                    self._running = False

        self._thread = threading.Thread(
            target=_serve,
            name=f"lust-tryst:{self.port}",
            daemon=True,
        )
        self._thread.start()
        return self

    def handle_once(self, timeout: Any = None) -> bool:
        if timeout is not None:
            if not _is_number(timeout) or timeout < 0 or not py_math.isfinite(timeout):
                raise LustTypeError("server.handle_once(timeout)에는 0 이상의 유한한 숫자 또는 dry가 필요합니다.")
        with self._lock:
            if self._closed:
                raise TrystError("이미 종료된 HTTP 서버입니다.")
            if self._running:
                raise TrystError("백그라운드 실행 중인 서버에서는 handle_once()를 호출할 수 없습니다.")
        handled = False
        orig_timeout = self._httpd.timeout
        self._httpd.timeout = None if timeout is None else float(timeout)
        orig_handle_timeout = self._httpd.handle_timeout

        def _on_timeout() -> None:
            nonlocal handled
            handled = False

        self._httpd.handle_timeout = _on_timeout  # type: ignore[method-assign]
        try:
            handled = True
            self._httpd.handle_request()
        finally:
            self._httpd.timeout = orig_timeout
            self._httpd.handle_timeout = orig_handle_timeout  # type: ignore[method-assign]
        return handled

    def stop(self) -> None:
        with self._lock:
            if self._closed:
                return
            self._closed = True
            was_running = self._running
            thread = self._thread
        if was_running:
            self._httpd.shutdown()
            if thread is not None:
                thread.join(timeout=2.0)
        self._httpd.server_close()

    def __repr__(self) -> str:
        state = "running" if self.is_running() else ("closed" if self._closed else "ready")
        return f"<Server {self.url} [{state}]>"


@dataclass
class VariableCell:
    value: Any
    is_const: bool


class Environment:
    """렉시컬 스코프를 관리하는 스레드 안전 환경."""

    def __init__(
        self,
        parent: Optional[Environment] = None,
        bound_instance: Optional[LustInstance] = None,
        bound_class: Optional[LustRole] = None,
        protected_parent: Optional[Environment] = None,
    ) -> None:
        self.parent = parent
        self.cells: Dict[str, VariableCell] = {}
        self.bound_instance = bound_instance
        self.bound_class = bound_class
        self.protected_parent = protected_parent
        self._lock = threading.RLock()

    def define(
        self,
        name: str,
        value: Any,
        is_const: bool = False,
        line: Optional[int] = None,
    ) -> None:
        if self.protected_parent is not None:
            with self.protected_parent._lock:
                parent_cell = self.protected_parent.cells.get(name)
                if parent_cell is not None and parent_cell.is_const:
                    raise ChastityViolationError(
                        f"잠겨 있는 상수 '{name}'을(를) 다시 선언하여 덮어쓸 수 없습니다.", line
                    )
        with self._lock:
            existing = self.cells.get(name)
            if existing is not None and existing.is_const:
                raise ChastityViolationError(
                    f"잠겨 있는 상수 '{name}'을(를) 다시 선언하여 덮어쓸 수 없습니다.", line
                )
            self.cells[name] = VariableCell(value=value, is_const=is_const)

    def enclosing_class(self) -> Optional[LustRole]:
        env: Optional[Environment] = self
        while env is not None:
            if env.bound_class is not None:
                return env.bound_class
            env = env.parent
        return None

    def resolve_cell(self, name: str, line: Optional[int] = None) -> VariableCell:
        env: Optional[Environment] = self
        deferred_boundary_err: Optional[BoundaryViolationError] = None
        while env is not None:
            with env._lock:
                if name in env.cells:
                    return env.cells[name]
            if env.bound_instance is not None:
                cell = env.bound_instance.resolve_field_cell(
                    name, env.bound_class, line, optional=True, ignore_foreign_locked=True
                )
                if cell is not None:
                    return cell
                static_cell = env.bound_instance.role.resolve_static_field_cell(
                    name, env.bound_class, line, optional=True, ignore_foreign_locked=True
                )
                if static_cell is not None:
                    return static_cell
                if deferred_boundary_err is None:
                    foreign = env.bound_instance._find_any_locked_slot(name)
                    if foreign is None:
                        foreign = env.bound_instance.role._find_any_locked_static_slot(name)
                    if foreign is not None:
                        deferred_boundary_err = BoundaryViolationError(
                            f"잠겨 있는(locked) 멤버 '{foreign.owner.name}.{name}'에 외부에서 무단 접근했습니다.",
                            line,
                        )
            elif env.bound_class is not None:
                static_cell = env.bound_class.resolve_static_field_cell(
                    name, env.bound_class, line, optional=True, ignore_foreign_locked=True
                )
                if static_cell is not None:
                    return static_cell
                if deferred_boundary_err is None:
                    foreign = env.bound_class._find_any_locked_static_slot(name)
                    if foreign is not None:
                        deferred_boundary_err = BoundaryViolationError(
                            f"잠겨 있는(locked) 멤버 '{foreign.owner.name}.{name}'에 외부에서 무단 접근했습니다.",
                            line,
                        )
            env = env.parent
        if deferred_boundary_err is not None:
            raise deferred_boundary_err
        raise LustNameError(f"정의되지 않은 이름입니다: '{name}'", line)

    def get(self, name: str, line: Optional[int] = None) -> Any:
        env: Optional[Environment] = self
        deferred_boundary_err: Optional[BoundaryViolationError] = None
        while env is not None:
            with env._lock:
                if name in env.cells:
                    return env.cells[name].value
            if env.bound_instance is not None:
                getter = env.bound_instance.lookup_getter(
                    name, env.bound_class, line, optional=True, ignore_foreign_locked=True
                )
                if getter is not None and env.bound_instance._interpreter is not None:
                    return env.bound_instance._interpreter.call_function(
                        BoundMethod(env.bound_instance, getter), [], line
                    )
                cell = env.bound_instance.resolve_field_cell(
                    name, env.bound_class, line, optional=True, ignore_foreign_locked=True
                )
                if cell is not None:
                    return cell.value
                method = env.bound_instance.lookup_method(
                    name, env.bound_class, line, optional=True, ignore_foreign_locked=True
                )
                if method is not None:
                    return BoundMethod(env.bound_instance, method)
                static_cell = env.bound_instance.role.resolve_static_field_cell(
                    name, env.bound_class, line, optional=True, ignore_foreign_locked=True
                )
                if static_cell is not None:
                    return static_cell.value
                static_method = env.bound_instance.role.lookup_static_method(
                    name, env.bound_class, line, optional=True, ignore_foreign_locked=True
                )
                if static_method is not None:
                    return StaticMethodRef(env.bound_instance.role, static_method)
                if deferred_boundary_err is None:
                    foreign_slot = (
                        env.bound_instance._find_any_locked_slot(name)
                        or env.bound_instance.role._find_any_locked_static_slot(name)
                    )
                    if foreign_slot is not None:
                        deferred_boundary_err = BoundaryViolationError(
                            f"잠겨 있는(locked) 멤버 '{foreign_slot.owner.name}.{name}'에 외부에서 무단 접근했습니다.",
                            line,
                        )
                    else:
                        foreign_method = (
                            env.bound_instance._find_any_locked_getter(name)
                            or env.bound_instance._find_any_locked_method(name)
                            or env.bound_instance.role._find_any_locked_static_method(name)
                        )
                        if foreign_method is not None:
                            deferred_boundary_err = BoundaryViolationError(
                                f"잠겨 있는(locked) 멤버 '{foreign_method.owner_class.name}.{name}'에 외부에서 무단 접근했습니다.",
                                line,
                            )
            elif env.bound_class is not None:
                static_cell = env.bound_class.resolve_static_field_cell(
                    name, env.bound_class, line, optional=True, ignore_foreign_locked=True
                )
                if static_cell is not None:
                    return static_cell.value
                static_method = env.bound_class.lookup_static_method(
                    name, env.bound_class, line, optional=True, ignore_foreign_locked=True
                )
                if static_method is not None:
                    return StaticMethodRef(env.bound_class, static_method)
                if deferred_boundary_err is None:
                    foreign_slot = env.bound_class._find_any_locked_static_slot(name)
                    if foreign_slot is not None:
                        deferred_boundary_err = BoundaryViolationError(
                            f"잠겨 있는(locked) 멤버 '{foreign_slot.owner.name}.{name}'에 외부에서 무단 접근했습니다.",
                            line,
                        )
                    else:
                        foreign_method = env.bound_class._find_any_locked_static_method(name)
                        if foreign_method is not None:
                            deferred_boundary_err = BoundaryViolationError(
                                f"잠겨 있는(locked) 멤버 '{foreign_method.owner_class.name}.{name}'에 외부에서 무단 접근했습니다.",
                                line,
                            )
            env = env.parent
        if deferred_boundary_err is not None:
            raise deferred_boundary_err
        raise LustNameError(f"정의되지 않은 이름입니다: '{name}'", line)

    def resolve_bound_property(
        self, name: str, line: Optional[int] = None
    ) -> Optional[Tuple[LustInstance, Optional[RoleMethod], Optional[RoleMethod]]]:
        env: Optional[Environment] = self
        while env is not None:
            with env._lock:
                if name in env.cells:
                    return None
            if env.bound_instance is not None:
                setter = env.bound_instance.lookup_setter(
                    name, env.bound_class, line, optional=True, ignore_foreign_locked=True
                )
                getter = env.bound_instance.lookup_getter(
                    name, env.bound_class, line, optional=True, ignore_foreign_locked=True
                )
                if setter is not None or getter is not None:
                    return (env.bound_instance, getter, setter)
                cell = env.bound_instance.resolve_field_cell(
                    name, env.bound_class, line, optional=True, ignore_foreign_locked=True
                )
                if cell is not None:
                    return None
            env = env.parent
        return None

    def assign(self, name: str, value: Any, line: Optional[int] = None) -> None:
        prop = self.resolve_bound_property(name, line)
        if prop is not None:
            inst, getter, setter = prop
            if setter is not None and inst._interpreter is not None:
                inst._interpreter.call_function(BoundMethod(inst, setter), [value], line)
                return
            if getter is not None:
                raise ChastityViolationError(
                    f"읽기 전용 @getter 속성 '{inst.role.name}.{name}'에는 값을 대입할 수 없습니다.",
                    line,
                )
        cell = self.resolve_cell(name, line)
        if cell.is_const:
            raise ChastityViolationError(
                f"잠겨 있는 상수 '{name}'에 억지로 손을 댔습니다.", line
            )
        cell.value = value


class LustModule:
    """invite로 불러온 모듈 네임스페이스 객체."""

    def __init__(
        self,
        name: str,
        exports: Dict[str, Any],
        source: str = "<builtin>",
        cells: Optional[Dict[str, VariableCell]] = None,
        private_names: Optional[set[str]] = None,
    ) -> None:
        self.name = name
        self.exports = exports
        self.source = source
        self._cells = cells
        self._private_names: set[str] = set(private_names) if private_names else set()

    def is_private(self, attr: str) -> bool:
        return attr in self._private_names

    def has_attr(self, attr: str) -> bool:
        if attr in self._private_names:
            return False
        if self._cells is not None:
            return attr in self._cells
        return attr in self.exports

    def get_attr(self, attr: str, line: Optional[int] = None) -> Any:
        if attr in self._private_names:
            raise BoundaryViolationError(
                f"모듈 '{self.name}'의 비공개(locked) 멤버 '{attr}'에는 외부에서 접근할 수 없습니다.",
                line,
            )
        if self._cells is not None and attr in self._cells:
            return self._cells[attr].value
        if attr in self.exports:
            return self.exports[attr]
        raise LustNameError(f"모듈 '{self.name}'에 '{attr}' 멤버가 없습니다.", line)

    def __repr__(self) -> str:
        return f"<module '{self.name}' ({self.source})>"


class VarPointer:
    """leash(var)로 생성된 변수 셀 포인터."""

    def __init__(self, name: str, cell: VariableCell) -> None:
        self.name = name
        self.cell = cell

    def read(self, line: Optional[int] = None) -> Any:
        return self.cell.value

    def write(self, value: Any, line: Optional[int] = None) -> None:
        if self.cell.is_const:
            raise ChastityViolationError(
                f"포인터로 잠겨 있는 상수 '{self.name}'를 건드렸습니다.", line
            )
        self.cell.value = value

    def __repr__(self) -> str:
        return f"<LeashPtr->{self.name} @ 0x{id(self.cell):x}>"


class HeapPointer:
    """stretch(val)로 가상 힙에 할당된 메모리 포인터."""

    def __init__(self, address: int, heap: VirtualHeap) -> None:
        self.address = address
        self.heap = heap

    def read(self, line: Optional[int] = None) -> Any:
        return self.heap.read(self.address, line)

    def write(self, value: Any, line: Optional[int] = None) -> None:
        self.heap.write(self.address, value, line)

    def __repr__(self) -> str:
        return f"<HeapPtr @ 0x{self.address:04x}>"


class VirtualHeap:
    """raw 블록에서 사용하는 가상 힙 메모리 관리자."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._next_addr = 0x1000
        self._memory: Dict[int, Any] = {}
        self._freed: set[int] = set()

    def stretch(self, initial_val: Any = None) -> HeapPointer:
        with self._lock:
            addr = self._next_addr
            self._next_addr += 16
            self._memory[addr] = initial_val
            return HeapPointer(addr, self)

    def read(self, addr: int, line: Optional[int] = None) -> Any:
        with self._lock:
            if addr in self._freed:
                raise BarebackSegfault(
                    f"이미 drain(해제)된 주소 0x{addr:04x}를 yank하려 했습니다 (Use-After-Free).",
                    line,
                )
            if addr not in self._memory:
                raise BarebackSegfault(f"유효하지 않은 메모리 주소 0x{addr:04x}입니다.", line)
            return self._memory[addr]

    def write(self, addr: int, value: Any, line: Optional[int] = None) -> None:
        with self._lock:
            if addr in self._freed:
                raise BarebackSegfault(
                    f"이미 drain(해제)된 주소 0x{addr:04x}에 쓰려 했습니다 (Use-After-Free).",
                    line,
                )
            if addr not in self._memory:
                raise BarebackSegfault(f"유효하지 않은 메모리 주소 0x{addr:04x}입니다.", line)
            self._memory[addr] = value

    def drain(self, ptr: Any, line: Optional[int] = None) -> None:
        if not isinstance(ptr, HeapPointer):
            raise BarebackSegfault("drain()은 stretch()로 할당된 힙 포인터에만 사용할 수 있습니다.", line)
        with self._lock:
            if ptr.address in self._freed:
                raise BarebackSegfault(
                    f"이미 비워진 주소 0x{ptr.address:04x}를 또 drain하려 했습니다 (Double Free).",
                    line,
                )
            if ptr.address not in self._memory:
                raise BarebackSegfault(f"할당되지 않은 주소 0x{ptr.address:04x}입니다.", line)
            del self._memory[ptr.address]
            self._freed.add(ptr.address)

    def leaked_count(self) -> int:
        with self._lock:
            return len(self._memory)

    def sweep_all(self) -> int:
        with self._lock:
            count = len(self._memory)
            for addr in list(self._memory.keys()):
                del self._memory[addr]
                self._freed.add(addr)
            return count


def _current_partner_label() -> Optional[str]:
    tname = threading.current_thread().name
    if tname.startswith("lust-partner:"):
        return tname[len("lust-partner:"):]
    return None


class LustCuffs:
    """데드락/타임아웃 감지가 가능한 뮤텍스(cuffs)."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._owner: Optional[int] = None
        self._owner_name: Optional[str] = None

    def _owner_desc(self) -> str:
        owner_name = self._owner_name
        if owner_name:
            return f"다른 partner('{owner_name}')"
        return "다른 partner"

    def tie_up(self, timeout: Any = 2.0) -> None:
        if not _is_number(timeout) or timeout < 0 or not py_math.isfinite(timeout):
            raise LustTypeError("tie_up(timeout)에는 0 이상의 유한한 숫자가 필요합니다.")
        tid = threading.get_ident()
        if self._owner == tid:
            raise TangledBondageError(
                "이미 본인이 채워둔 수갑(cuffs)을 또 잠그려다 스스로 얽혔습니다 (Self-Deadlock)."
            )
        if not self._lock.acquire(timeout=timeout):
            raise TangledBondageError(
                f"{self._owner_desc()}가 수갑(cuffs)을 풀어주지 않아 데드락 타임아웃이 발생했습니다."
            )
        self._owner = tid
        self._owner_name = _current_partner_label()

    def untie(self) -> None:
        tid = threading.get_ident()
        owner = self._owner
        if owner is None:
            raise TangledBondageError("묶여 있지도 않은 수갑(cuffs)을 풀려고 했습니다.")
        if owner != tid:
            raise TangledBondageError(
                f"{self._owner_desc()}가 채운 수갑을 무단으로 풀 수 없습니다."
            )
        self._owner = None
        self._owner_name = None
        self._lock.release()


class _DaemonThreadPool:
    """프로세스 종료를 가로막지 않는 경량 데몬 워커 스레드 풀."""

    def __init__(self, max_workers: int = 64, thread_name_prefix: str = "lust-async") -> None:
        self._max_workers = max(1, int(max_workers))
        self._prefix = thread_name_prefix
        self._lock = threading.Lock()
        self._queue: queue.Queue[Optional[Tuple[concurrent.futures.Future[Any], Callable[[], None]]]] = queue.Queue()
        self._workers: List[threading.Thread] = []
        self._idle_count = 0
        self._shutdown = False

    def _worker_loop(self) -> None:
        while True:
            with self._lock:
                self._idle_count += 1
            try:
                item = self._queue.get()
            finally:
                with self._lock:
                    self._idle_count -= 1
            if item is None:
                return
            fut, fn = item
            if not fut.set_running_or_notify_cancel():
                continue
            try:
                fn()
                fut.set_result(None)
            except BaseException as exc:
                fut.set_exception(exc)

    def submit(self, fn: Callable[[], None]) -> concurrent.futures.Future[Any]:
        fut: concurrent.futures.Future[Any] = concurrent.futures.Future()
        with self._lock:
            if self._shutdown:
                fut.cancel()
                return fut
            self._queue.put((fut, fn))
            if self._idle_count == 0 and len(self._workers) < self._max_workers:
                t = threading.Thread(
                    target=self._worker_loop,
                    name=f"{self._prefix}_{len(self._workers)}",
                    daemon=True,
                )
                self._workers.append(t)
                t.start()
        return fut

    def shutdown(self, wait: bool = False, *, cancel_futures: bool = False) -> None:
        with self._lock:
            if self._shutdown:
                return
            self._shutdown = True
            if cancel_futures:
                while True:
                    try:
                        item = self._queue.get_nowait()
                    except queue.Empty:
                        break
                    if item is not None:
                        item[0].cancel()
            workers = list(self._workers)
            for _ in workers:
                self._queue.put(None)
        if wait:
            for t in workers:
                t.join()


class LustPartner:
    """단일 워커 스레드(partner) 래퍼."""

    @staticmethod
    def _parse_init_args(
        raw_args: Tuple[Any, ...], interpreter: Interpreter
    ) -> Tuple[str, Any, List[Any]]:
        if not raw_args:
            raise LustTypeError(
                "partner()에는 실행할 함수(position, one_night 또는 role 메서드)가 필요합니다."
            )
        custom_name: Optional[str] = None
        if isinstance(raw_args[0], str):
            custom_name = raw_args[0]
            if not custom_name.strip():
                raise LustTypeError("partner()의 이름은 비어 있지 않은 문자열이어야 합니다.")
            if len(raw_args) < 2:
                raise LustTypeError(
                    "partner(name, fn, *args)에는 이름 뒤에 실행할 함수를 넘겨야 합니다."
                )
            fn = raw_args[1]
            call_args = list(raw_args[2:])
        else:
            fn = raw_args[0]
            call_args = list(raw_args[1:])
        if not isinstance(fn, (LustFunction, BoundMethod, StaticMethodRef, LustBuiltin)):
            raise LustTypeError(
                "partner()에는 position, one_night 또는 role 메서드를 넘겨야 합니다."
            )
        name = custom_name if custom_name is not None else interpreter._next_partner_name()
        return name, fn, call_args

    @staticmethod
    def _validate_timeout(timeout: Any, line: Optional[int] = None) -> Optional[float]:
        if timeout is None:
            return None
        if not _is_number(timeout) or timeout < 0 or not py_math.isfinite(timeout):
            raise LustTypeError(
                "partner.finish(timeout)에는 0 이상의 유한한 숫자 또는 dry가 필요합니다.",
                line,
            )
        return float(timeout)

    def __init__(self, raw_args: Tuple[Any, ...], interpreter: Interpreter) -> None:
        name, fn, call_args = self._parse_init_args(raw_args, interpreter)
        self._name = name
        self._interpreter = interpreter
        self._lock = threading.Lock()
        self._done = threading.Event()
        self._status: str = "active"
        self._value: Any = None
        self._error: Optional[BaseException] = None
        self._thread_id: Optional[int] = None
        self._callbacks: List[Callable[[], None]] = []

        parent_gag = interpreter._get_gag_depth()
        parent_files = list(interpreter._get_file_stack())

        def runner() -> None:
            with self._lock:
                self._thread_id = threading.get_ident()
            self._interpreter._reset_tls(gag_depth=parent_gag, file_stack=parent_files)
            try:
                res = self._interpreter.call_function(fn, call_args, None)
                with self._lock:
                    self._value = res
                    self._status = "satisfied"
            except LustRuntimeError as exc:
                with self._lock:
                    self._error = exc
                    self._status = "ruined"
            except Exception as exc:
                with self._lock:
                    self._error = LustRuntimeError(f"partner '{self._name}' 실행 중 오류: {exc}")
                    self._status = "ruined"
            finally:
                with self._lock:
                    if self._status == "active":
                        self._status = "ruined"
                    callbacks = self._callbacks
                    self._callbacks = []
                self._interpreter._reset_tls()
                self._done.set()
                for cb in callbacks:
                    cb()

        self._thread = threading.Thread(
            target=runner,
            name=f"lust-partner:{self._name}",
            daemon=True,
        )
        self._thread.start()

    @property
    def name(self) -> str:
        return self._name

    @property
    def status(self) -> str:
        with self._lock:
            return self._status

    def is_active(self) -> bool:
        return self.status == "active"

    def is_satisfied(self) -> bool:
        return self.status == "satisfied"

    def is_ruined(self) -> bool:
        return self.status == "ruined"

    def _on_settle(self, cb: Callable[[], None]) -> None:
        run_now = False
        with self._lock:
            if self._status != "active":
                run_now = True
            else:
                if not hasattr(self, "_callbacks"):
                    self._callbacks = []
                self._callbacks.append(cb)
        if run_now:
            cb()

    def finish(self, timeout: Any = None, *, _line: Optional[int] = None) -> Any:
        wait_secs = self._validate_timeout(timeout, _line)
        tid = threading.get_ident()
        with self._lock:
            own_tid = self._thread_id
        if tid == own_tid or (self._thread is not None and tid == self._thread.ident):
            raise TangledBondageError(
                f"partner '{self._name}'이(가) 자기 자신의 종료를 기다리려다 스스로 얽혔습니다 (Self-Deadlock).",
                _line,
            )
        if not self._done.wait(timeout=wait_secs):
            raise TangledBondageError(
                f"partner '{self._name}'이(가) 제한 시간({timeout}초) 내에 끝나지 않아 타임아웃이 발생했습니다.",
                _line,
            )
        if self._thread is not None:
            self._thread.join()
        with self._lock:
            status = self._status
            val = self._value
            err = self._error
        if status == "satisfied":
            return val
        if isinstance(err, LustRuntimeError):
            raise err
        raise LustRuntimeError(f"partner '{self._name}' 실행 중 오류: {err}", _line)

    def __repr__(self) -> str:
        return f"<Partner {self._name} ({self.status})>"


class LustOrgy:
    """여러 partner 스레드가 큐 작업을 분담하는 스레드 풀(orgy) 래퍼."""

    @staticmethod
    def _parse_partners(partners: Any, interpreter: Interpreter) -> List[str]:
        if _is_int(partners):
            if partners < 1:
                raise LustTypeError("orgy(partners)의 파트너 수는 1 이상의 정수여야 합니다.")
            return [interpreter._next_partner_name() for _ in range(partners)]
        if isinstance(partners, list):
            if not partners:
                raise LustTypeError("orgy(partners)에는 최소 1명 이상의 파트너가 필요합니다.")
            names: List[str] = []
            for item in partners:
                if not isinstance(item, str) or not item.strip():
                    raise LustTypeError(
                        "orgy(partners)의 파트너 이름은 모두 비어 있지 않은 문자열이어야 합니다."
                    )
                names.append(item)
            return names
        raise LustTypeError(
            "orgy(partners)에는 1 이상의 정수 또는 파트너 이름 문자열 리스트가 필요합니다."
        )

    @staticmethod
    def _validate_timeout(timeout: Any, line: Optional[int] = None) -> Optional[float]:
        if timeout is None:
            return None
        if not _is_number(timeout) or timeout < 0 or not py_math.isfinite(timeout):
            raise LustTypeError(
                "orgy.finish(timeout)에는 0 이상의 유한한 숫자 또는 dry가 필요합니다.",
                line,
            )
        return float(timeout)

    @staticmethod
    def _task_label(fn: Any) -> str:
        if isinstance(fn, LustFunction):
            return fn.name
        if isinstance(fn, BoundMethod):
            return f"{fn.instance.role.name}.{fn.method.fn.name}"
        if isinstance(fn, StaticMethodRef):
            return f"{fn.role.name}.{fn.method.fn.name}"
        return getattr(fn, "name", "task")

    @staticmethod
    def _worker_loop(
        q: queue.Queue[Optional[LustPromise]],
        lock: threading.Lock,
        worker_tids: set[int],
    ) -> None:
        tid = threading.get_ident()
        with lock:
            worker_tids.add(tid)
        try:
            while True:
                promise = q.get()
                if promise is None:
                    return
                promise._run_from_pool()
        finally:
            with lock:
                worker_tids.discard(tid)

    @staticmethod
    def _shutdown_workers(q: queue.Queue[Optional[LustPromise]], count: int) -> None:
        for _ in range(count):
            q.put(None)

    def __init__(self, partners: Any, interpreter: Interpreter) -> None:
        self._partner_names: List[str] = self._parse_partners(partners, interpreter)
        self._interpreter = interpreter
        self._lock = threading.Lock()
        self._queue: queue.Queue[Optional[LustPromise]] = queue.Queue()
        self._promises: List[LustPromise] = []
        self._worker_tids: set[int] = set()
        self._finished = False
        self._threads: List[threading.Thread] = []
        for pname in self._partner_names:
            t = threading.Thread(
                target=LustOrgy._worker_loop,
                args=(self._queue, self._lock, self._worker_tids),
                name=f"lust-partner:{pname}",
                daemon=True,
            )
            self._threads.append(t)
            t.start()
        self._finalizer = weakref.finalize(
            self, LustOrgy._shutdown_workers, self._queue, len(self._partner_names)
        )

    def _is_worker_thread(self) -> bool:
        tid = threading.get_ident()
        with self._lock:
            return tid in self._worker_tids

    def _should_run_inline(self) -> bool:
        return self._is_worker_thread()

    @property
    def partners(self) -> LustList:
        return LustList(self._partner_names)

    def depth(self) -> int:
        return len(self._partner_names)

    def dispatch(self, fn: Any, *args: Any) -> LustPromise:
        if not isinstance(fn, (LustFunction, BoundMethod, StaticMethodRef, LustBuiltin)):
            raise LustTypeError(
                "orgy.dispatch()에는 position, one_night 또는 role 메서드를 넘겨야 합니다."
            )
        parent_gag = self._interpreter._get_gag_depth()
        parent_files = list(self._interpreter._get_file_stack())
        arg_list = list(args)
        promise = LustPromise(name=f"orgy:{self._task_label(fn)}", interpreter=self._interpreter)

        def runner(base_call_depth: int = 0) -> None:
            next_depth = base_call_depth + (1 if base_call_depth > 0 else 0)
            if self._interpreter.max_call_depth > 0 and next_depth > self._interpreter.max_call_depth:
                promise._ruin(
                    OverstimulatedError(
                        f"호출 깊이가 너무 깊어 한도({self._interpreter.max_call_depth}회)를 초과했습니다."
                    )
                )
                return
            self._interpreter._reset_tls(
                gag_depth=parent_gag, call_depth=next_depth, file_stack=parent_files
            )
            try:
                res = self._interpreter.call_function(fn, arg_list, None)
                promise._satisfy(res)
            except LustRuntimeError as exc:
                promise._ruin(exc)
            except Exception as exc:
                promise._ruin(RuinedPromiseError(f"orgy 작업 실행 중 오류: {exc}"))
            finally:
                if not promise._event.is_set():
                    promise._ruin(RuinedPromiseError("orgy 작업이 비정상 종료되었습니다."))
                self._interpreter._reset_tls()

        promise._bind_orgy_task(runner, self)
        with self._lock:
            if self._finished:
                raise LustRuntimeError(
                    "이미 finish()로 종료된 orgy 풀에는 작업을 추가할 수 없습니다."
                )
            self._promises.append(promise)
        self._queue.put(promise)
        return promise

    def finish(self, timeout: Any = None, *, _line: Optional[int] = None) -> LustList:
        wait_secs = self._validate_timeout(timeout, _line)
        if self._is_worker_thread():
            raise TangledBondageError(
                "orgy 풀의 partner가 자기 자신이 속한 orgy의 finish()를 기다리려다 스스로 얽혔습니다 (Self-Deadlock).",
                _line,
            )
        deadline = None if wait_secs is None else (time.monotonic() + wait_secs)
        while True:
            with self._lock:
                if self._finished:
                    raise LustRuntimeError("이미 finish()로 종료된 orgy 풀입니다.", _line)
                snapshot = list(self._promises)
            for p in snapshot:
                if deadline is None:
                    p._event.wait()
                else:
                    rem = deadline - time.monotonic()
                    if rem <= 0 and not p._event.is_set():
                        raise TangledBondageError(
                            f"orgy 풀이 제한 시간({timeout}초) 내에 모든 작업을 끝내지 못해 타임아웃이 발생했습니다.",
                            _line,
                        )
                    if not p._event.wait(timeout=max(0.0, rem)):
                        raise TangledBondageError(
                            f"orgy 풀이 제한 시간({timeout}초) 내에 모든 작업을 끝내지 못해 타임아웃이 발생했습니다.",
                            _line,
                        )
            with self._lock:
                if self._finished:
                    raise LustRuntimeError("이미 finish()로 종료된 orgy 풀입니다.", _line)
                if len(self._promises) == len(snapshot):
                    self._finished = True
                    final_promises = list(self._promises)
                    self._promises.clear()
                    break

        if hasattr(self, "_finalizer"):
            self._finalizer.detach()
        for _ in self._threads:
            self._queue.put(None)
        for t in self._threads:
            t.join()

        results = LustList()
        for p in final_promises:
            results.append(p.await_result(_line))
        return results

    def __repr__(self) -> str:
        count = len(self._partner_names)
        preview = ", ".join(self._partner_names[:5])
        if count > 5:
            preview += ", ..."
        return f"<Orgy ({count} partners: {preview})>"


def _format_param_spec(p: ParamSpec) -> str:
    if p.is_kw_variadic:
        return f"**{p.name}"
    if p.is_variadic:
        return f"*{p.name}"
    if p.has_default:
        return f"{p.name}=..."
    return p.name


@dataclass
class LustFunction:
    name: str
    params: List[ParamSpec]
    body: Any
    is_block: bool
    closure: Environment
    decorators: List[str]
    is_async: bool = False
    is_generator: bool = False
    source_file: str = "<main>"

    def __repr__(self) -> str:
        prefix = "crave position" if self.is_async else "position"
        sig = ", ".join(_format_param_spec(p) for p in self.params)
        return f"<{prefix} {self.name}({sig})>"


class LustPromise:
    """공용 비동기 스레드 풀에서 실행되는 프라미스 객체 (aching / satisfied / ruined)."""

    def __init__(self, name: str, interpreter: Interpreter) -> None:
        self.name = name
        self._interpreter = interpreter
        self._lock = threading.Lock()
        self._event = threading.Event()
        self._status: str = "aching"
        self._value: Any = None
        self._error: Optional[BaseException] = None
        self._cancelled: bool = False
        self._started: bool = False
        self._scheduled: bool = False
        self._task: Optional[Callable[[int], None]] = None
        self._future: Optional[concurrent.futures.Future[Any]] = None
        self._owner_orgy: Optional[LustOrgy] = None
        self._depends_on: Optional[LustPromise] = None
        self._callbacks: List[Callable[[], None]] = []

    def _schedule(self, runner: Callable[[int], None]) -> None:
        self._task = runner
        self._scheduled = True
        self._interpreter._track_promise(self)
        self._future = self._interpreter._submit_async(self._run_from_pool)

    def _schedule_after(self, upstream: LustPromise, runner: Callable[[int], None]) -> None:
        self._task = runner
        self._depends_on = upstream
        self._interpreter._track_promise(self)
        upstream._on_settle(self._enqueue_ready)

    def _enqueue_ready(self) -> None:
        with self._lock:
            if self._started or self._scheduled or self._task is None:
                return
            self._scheduled = True
        self._future = self._interpreter._submit_async(self._run_from_pool)

    def _on_settle(self, cb: Callable[[], None]) -> None:
        run_now = False
        with self._lock:
            if self._status != "aching":
                run_now = True
            else:
                self._callbacks.append(cb)
        if run_now:
            cb()

    def _bind_orgy_task(self, runner: Callable[[int], None], owner_orgy: LustOrgy) -> None:
        self._task = runner
        self._owner_orgy = owner_orgy

    def _run_from_pool(self) -> None:
        with self._lock:
            if self._started:
                return
            self._started = True
            task = self._task
            self._task = None
        if task is not None:
            task(0)

    def _try_run_inline(self) -> bool:
        with self._lock:
            if self._started or self._task is None:
                return False
            self._started = True
            task = self._task
            self._task = None
            fut = self._future
        if fut is not None:
            fut.cancel()
        snap = self._interpreter._snapshot_tls()
        base_call_depth = snap[3]
        try:
            task(base_call_depth)
        finally:
            self._interpreter._restore_tls(snap)
        return True

    def _drive_if_needed(self) -> None:
        chain: List[LustPromise] = []
        seen: set[int] = set()
        cur: Optional[LustPromise] = self
        while cur is not None and not cur._event.is_set() and id(cur) not in seen:
            seen.add(id(cur))
            chain.append(cur)
            cur = cur._depends_on

        ran_upstream_inline = False
        for p in reversed(chain):
            if p._event.is_set():
                continue
            if p._depends_on is not None and not p._depends_on._event.is_set():
                break
            should_inline = False
            if p._owner_orgy is not None:
                should_inline = p._owner_orgy._should_run_inline()
            elif self._interpreter._in_async_pool_thread() or ran_upstream_inline:
                should_inline = True
            if should_inline and p._try_run_inline():
                ran_upstream_inline = True

    @property
    def status(self) -> str:
        with self._lock:
            return self._status

    def is_aching(self) -> bool:
        return self.status == "aching"

    def is_satisfied(self) -> bool:
        return self.status == "satisfied"

    def is_ruined(self) -> bool:
        return self.status == "ruined"

    def is_cancelled(self) -> bool:
        with self._lock:
            return self._cancelled

    def cancel(self) -> bool:
        with self._lock:
            if self._status != "aching":
                return False
            self._cancelled = True
            fut = self._future
            self._task = None
            self._started = True
        if fut is not None:
            fut.cancel()
        self._ruin(RuinedPromiseError(f"비동기 작업 '{self.name}'이(가) 취소되었습니다."))
        return True

    def await_for(self, timeout: Any, *, _line: Optional[int] = None) -> Any:
        if not _is_number(timeout) or timeout < 0 or not py_math.isfinite(timeout):
            raise LustTypeError(
                "promise.await_for(timeout)에는 0 이상의 유한한 숫자가 필요합니다.",
                _line,
            )
        if not self._event.is_set():
            self._drive_if_needed()
        if not self._event.wait(timeout=float(timeout)):
            raise TangledBondageError(
                f"비동기 작업 '{self.name}'이(가) 제한 시간({timeout}초) 내에 완료되지 않아 타임아웃이 발생했습니다.",
                _line,
            )
        return self.await_result(_line)

    def _satisfy(self, value: Any) -> None:
        with self._lock:
            if self._status != "aching":
                return
            self._status = "satisfied"
            self._value = value
            self._event.set()
            callbacks = self._callbacks
            self._callbacks = []
        for cb in callbacks:
            cb()

    def _ruin(self, err: BaseException) -> None:
        with self._lock:
            if self._status != "aching":
                return
            self._status = "ruined"
            self._error = err
            self._event.set()
            callbacks = self._callbacks
            self._callbacks = []
        for cb in callbacks:
            cb()

    def await_result(self, line: Optional[int] = None) -> Any:
        if not self._event.is_set():
            self._drive_if_needed()
        self._event.wait()
        with self._lock:
            if self._status == "satisfied":
                return self._value
            err = self._error
        if isinstance(err, LustRuntimeError):
            raise err
        raise RuinedPromiseError(f"비동기 작업 '{self.name}'이(가) 망쳐졌습니다: {err}", line)

    def then(self, callback: Any) -> LustPromise:
        chained = LustPromise(name=f"{self.name}.then", interpreter=self._interpreter)
        parent_gag = self._interpreter._get_gag_depth()
        parent_files = list(self._interpreter._get_file_stack())

        def runner(base_call_depth: int = 0) -> None:
            next_depth = base_call_depth + 1
            if self._interpreter.max_call_depth > 0 and next_depth > self._interpreter.max_call_depth:
                chained._ruin(
                    OverstimulatedError(
                        f"비동기 체이닝 깊이가 한도({self._interpreter.max_call_depth}회)를 초과했습니다."
                    )
                )
                return
            self._interpreter._reset_tls(
                gag_depth=parent_gag, call_depth=next_depth, file_stack=parent_files
            )
            try:
                val = self.await_result()
                res = self._interpreter.call_function(callback, [val], None)
                if isinstance(res, LustPromise):
                    res = res.await_result()
                chained._satisfy(res)
            except LustRuntimeError as exc:
                chained._ruin(exc)
            except Exception as exc:
                chained._ruin(RuinedPromiseError(f"then 체이닝 중 오류: {exc}"))
            finally:
                self._interpreter._reset_tls()

        chained._schedule_after(self, runner)
        return chained

    def on_ruin(self, callback: Any) -> LustPromise:
        chained = LustPromise(name=f"{self.name}.on_ruin", interpreter=self._interpreter)
        parent_gag = self._interpreter._get_gag_depth()
        parent_files = list(self._interpreter._get_file_stack())

        def runner(base_call_depth: int = 0) -> None:
            next_depth = base_call_depth + 1
            if self._interpreter.max_call_depth > 0 and next_depth > self._interpreter.max_call_depth:
                chained._ruin(
                    OverstimulatedError(
                        f"비동기 체이닝 깊이가 한도({self._interpreter.max_call_depth}회)를 초과했습니다."
                    )
                )
                return
            self._interpreter._reset_tls(
                gag_depth=parent_gag, call_depth=next_depth, file_stack=parent_files
            )
            try:
                val = self.await_result()
                chained._satisfy(val)
            except LustRuntimeError as err:
                try:
                    scar = LustScar(err)
                    res = self._interpreter.call_function(callback, [scar], None)
                    if isinstance(res, LustPromise):
                        res = res.await_result()
                    chained._satisfy(res)
                except LustRuntimeError as exc2:
                    chained._ruin(exc2)
                except Exception as exc2:
                    chained._ruin(RuinedPromiseError(f"on_ruin 복구 중 오류: {exc2}"))
            except Exception as exc:
                chained._ruin(RuinedPromiseError(f"on_ruin 처리 중 오류: {exc}"))
            finally:
                self._interpreter._reset_tls()

        chained._schedule_after(self, runner)
        return chained

    def __repr__(self) -> str:
        return f"<promise {self.name} [{self.status}]>"


@dataclass
class FieldSlot:
    cell: VariableCell
    visibility: str  # "exposed" | "intimate" | "locked"
    owner: LustRole
    access_owner: Optional[LustRole] = None


@dataclass
class RoleMethod:
    fn: LustFunction
    visibility: str
    owner_class: LustRole
    is_override: bool
    access_owner: Optional[LustRole] = None
    wrapper: Optional[Any] = None


@dataclass
class LustContract:
    name: str
    methods: List[ContractMethodSig]

    def __repr__(self) -> str:
        return f"<contract {self.name}>"


def _check_member_access(
    member_name: str,
    visibility: str,
    owner: LustRole,
    caller_class: Optional[LustRole],
    line: Optional[int],
    access_owner: Optional[LustRole] = None,
) -> None:
    if visibility == "exposed":
        return
    if visibility == "intimate":
        effective_owner = access_owner or owner
        if caller_class is not None and caller_class.is_sub_of(effective_owner):
            return
        raise BoundaryViolationError(
            f"친밀한(intimate) 멤버 '{owner.name}.{member_name}'는 상속 관계 내부에서만 접근할 수 있습니다.",
            line,
        )
    if visibility == "locked":
        if caller_class is owner:
            return
        raise BoundaryViolationError(
            f"잠겨 있는(locked) 멤버 '{owner.name}.{member_name}'에 외부에서 무단 접근했습니다.",
            line,
        )


class LustRole:
    """LustScript의 클래스(role / dom role) 정의."""

    def __init__(
        self,
        name: str,
        parent: Optional[LustRole],
        contracts: List[LustContract],
        field_decls: List[RoleFieldDecl],
        closure: Environment,
        is_dom: bool = False,
    ) -> None:
        self.name = name
        self.parent = parent
        self.contracts = contracts
        self.field_decls = field_decls
        self.closure = closure
        self.is_dom = is_dom
        self.methods: Dict[str, RoleMethod] = {}
        self.getters: Dict[str, RoleMethod] = {}
        self.setters: Dict[str, RoleMethod] = {}
        self.static_fields: Dict[str, FieldSlot] = {}
        self.static_locked_fields: Dict[Tuple[LustRole, str], FieldSlot] = {}
        self.static_methods: Dict[str, RoleMethod] = {}

    def is_sub_of(self, target: LustRole) -> bool:
        cur: Optional[LustRole] = self
        while cur is not None:
            if cur is target:
                return True
            cur = cur.parent
        return False

    def lineage(self) -> List[LustRole]:
        chain: List[LustRole] = []
        cur: Optional[LustRole] = self
        while cur is not None:
            chain.append(cur)
            cur = cur.parent
        chain.reverse()
        return chain

    def find_method(self, name: str) -> Optional[RoleMethod]:
        cur: Optional[LustRole] = self
        while cur is not None:
            if name in cur.methods:
                return cur.methods[name]
            cur = cur.parent
        return None

    def find_inheritable_method(self, name: str) -> Optional[RoleMethod]:
        cur: Optional[LustRole] = self
        while cur is not None:
            m = cur.methods.get(name)
            if m is not None and m.visibility != "locked":
                return m
            cur = cur.parent
        return None

    def find_inheritable_getter(self, name: str) -> Optional[RoleMethod]:
        cur: Optional[LustRole] = self
        while cur is not None:
            m = cur.getters.get(name)
            if m is not None and m.visibility != "locked":
                return m
            cur = cur.parent
        return None

    def find_inheritable_setter(self, name: str) -> Optional[RoleMethod]:
        cur: Optional[LustRole] = self
        while cur is not None:
            m = cur.setters.get(name)
            if m is not None and m.visibility != "locked":
                return m
            cur = cur.parent
        return None

    def find_inheritable_static_method(self, name: str) -> Optional[RoleMethod]:
        cur: Optional[LustRole] = self
        while cur is not None:
            m = cur.static_methods.get(name)
            if m is not None and m.visibility != "locked":
                return m
            cur = cur.parent
        return None

    def find_inheritable_static_field(self, name: str) -> Optional[FieldSlot]:
        cur: Optional[LustRole] = self
        while cur is not None:
            slot = cur.static_fields.get(name)
            if slot is not None:
                return slot
            cur = cur.parent
        return None

    def _find_any_locked_static_slot(self, name: str) -> Optional[FieldSlot]:
        for owner in reversed(self.lineage()):
            slot = owner.static_locked_fields.get((owner, name))
            if slot is not None:
                return slot
        return None

    def _find_any_locked_static_method(self, name: str) -> Optional[RoleMethod]:
        for owner in reversed(self.lineage()):
            method = owner.static_methods.get(name)
            if method is not None and method.visibility == "locked":
                return method
        return None

    def resolve_static_field_cell(
        self,
        name: str,
        caller_class: Optional[LustRole],
        line: Optional[int] = None,
        optional: bool = False,
        ignore_foreign_locked: bool = False,
    ) -> Optional[VariableCell]:
        if caller_class is not None and self.is_sub_of(caller_class):
            own_locked = caller_class.static_locked_fields.get((caller_class, name))
            if own_locked is not None:
                return own_locked.cell

        cur: Optional[LustRole] = self
        while cur is not None:
            slot = cur.static_fields.get(name)
            if slot is not None:
                _check_member_access(
                    name, slot.visibility, slot.owner, caller_class, line, slot.access_owner
                )
                return slot.cell
            cur = cur.parent

        if not ignore_foreign_locked:
            foreign_locked = self._find_any_locked_static_slot(name)
            if foreign_locked is not None:
                _check_member_access(name, "locked", foreign_locked.owner, caller_class, line)

        if optional:
            return None
        raise LustRuntimeError(
            f"role '{self.name}'에 freeuse(정적) 필드 '{name}'가 없습니다.", line
        )

    def lookup_static_method(
        self,
        name: str,
        caller_class: Optional[LustRole],
        line: Optional[int] = None,
        optional: bool = False,
        ignore_foreign_locked: bool = False,
    ) -> Optional[RoleMethod]:
        if caller_class is not None and self.is_sub_of(caller_class):
            own_method = caller_class.static_methods.get(name)
            if own_method is not None and own_method.visibility == "locked":
                return own_method

        cur: Optional[LustRole] = self
        foreign_locked: Optional[RoleMethod] = None
        while cur is not None:
            m = cur.static_methods.get(name)
            if m is not None:
                if m.visibility == "locked":
                    if foreign_locked is None:
                        foreign_locked = m
                else:
                    _check_member_access(
                        name, m.visibility, m.owner_class, caller_class, line, m.access_owner
                    )
                    return m
            cur = cur.parent

        if not ignore_foreign_locked and foreign_locked is not None:
            _check_member_access(name, "locked", foreign_locked.owner_class, caller_class, line)

        if optional:
            return None
        raise LustRuntimeError(
            f"role '{self.name}'에 freeuse(정적) 메서드 '{name}'가 없습니다.", line
        )

    def get_static_attr(
        self,
        name: str,
        caller_class: Optional[LustRole],
        line: Optional[int] = None,
        optional: bool = False,
        ignore_foreign_locked: bool = False,
    ) -> Any:
        cell = self.resolve_static_field_cell(
            name, caller_class, line, optional=True, ignore_foreign_locked=True
        )
        if cell is not None:
            return cell.value
        method = self.lookup_static_method(
            name, caller_class, line, optional=True, ignore_foreign_locked=True
        )
        if method is not None:
            return StaticMethodRef(self, method)
        if not ignore_foreign_locked:
            foreign_slot = self._find_any_locked_static_slot(name)
            if foreign_slot is not None:
                _check_member_access(name, "locked", foreign_slot.owner, caller_class, line)
            foreign_method = self._find_any_locked_static_method(name)
            if foreign_method is not None:
                _check_member_access(name, "locked", foreign_method.owner_class, caller_class, line)
        if optional:
            return _MISSING_ATTR
        raise LustRuntimeError(
            f"role '{self.name}'에 freeuse(정적) 속성 또는 메서드 '{name}'가 없습니다.", line
        )

    def set_static_field(
        self,
        name: str,
        value: Any,
        caller_class: Optional[LustRole],
        line: Optional[int] = None,
    ) -> None:
        cell = self.resolve_static_field_cell(name, caller_class, line, optional=True)
        if cell is not None:
            if cell.is_const:
                raise ChastityViolationError(
                    f"잠겨 있는 freeuse 상수 필드 '{self.name}.{name}'에 억지로 손을 댔습니다.",
                    line,
                )
            cell.value = value
            return
        raise LustRuntimeError(
            f"role '{self.name}'에 존재하지 않는 freeuse(정적) 필드 '{name}'에 대입할 수 없습니다.",
            line,
        )

    def __repr__(self) -> str:
        prefix = "dom role" if self.is_dom else "role"
        return f"<{prefix} {self.name}>"


_MISSING_ATTR = object()


class BoundMethod:
    def __init__(self, instance: LustInstance, method: RoleMethod) -> None:
        self.instance = instance
        self.method = method

    def __repr__(self) -> str:
        return f"<bound position {self.instance.role.name}.{self.method.fn.name}>"


class StaticMethodRef:
    def __init__(self, role: LustRole, method: RoleMethod) -> None:
        self.role = role
        self.method = method

    def __repr__(self) -> str:
        return f"<freeuse position {self.role.name}.{self.method.fn.name}>"


class MasterProxy:
    def __init__(self, instance: LustInstance, current_role: LustRole) -> None:
        self.instance = instance
        self.current_role = current_role

    def get_attr(self, name: str, line: Optional[int] = None) -> BoundMethod:
        if self.current_role.parent is None:
            raise LustRuntimeError(
                f"'{self.current_role.name}'에는 상위 dom 클래스가 없어 master.{name}에 접근할 수 없습니다.",
                line,
            )
        method = self.current_role.parent.find_inheritable_method(name)
        if method is None:
            raw_method = self.current_role.parent.find_method(name)
            if raw_method is not None and raw_method.visibility == "locked":
                raise BoundaryViolationError(
                    f"상위 dom의 잠겨 있는(locked) 메서드 '{raw_method.owner_class.name}.{name}'에는 master로도 접근할 수 없습니다.",
                    line,
                )
            raise LustNameError(
                f"상위 dom 클래스 '{self.current_role.parent.name}'에 메서드 '{name}'가 없습니다.",
                line,
            )
        return BoundMethod(self.instance, method)

    def __repr__(self) -> str:
        parent_name = self.current_role.parent.name if self.current_role.parent else "dry"
        return f"<master -> {parent_name}>"


class LustInstance:
    """
    role 인스턴스 객체.
    locked 필드는 (owner_class, name) 키로 별도 격리 저장하여
    상속 계층 간 같은 이름의 locked 필드가 서로 덮어쓰지 않도록 보장합니다.
    """

    def __init__(self, role: LustRole, interpreter: Optional[Interpreter] = None) -> None:
        self.role = role
        self._interpreter = interpreter
        self.fields: Dict[str, FieldSlot] = {}
        self.locked_fields: Dict[Tuple[LustRole, str], FieldSlot] = {}

    def _check_access(
        self,
        member_name: str,
        visibility: str,
        owner: LustRole,
        caller_class: Optional[LustRole],
        line: Optional[int],
        access_owner: Optional[LustRole] = None,
    ) -> None:
        _check_member_access(member_name, visibility, owner, caller_class, line, access_owner)

    def _find_any_locked_slot(self, name: str) -> Optional[FieldSlot]:
        for owner in reversed(self.role.lineage()):
            slot = self.locked_fields.get((owner, name))
            if slot is not None:
                return slot
        return None

    def _find_any_locked_method(self, name: str) -> Optional[RoleMethod]:
        for owner in reversed(self.role.lineage()):
            method = owner.methods.get(name)
            if method is not None and method.visibility == "locked":
                return method
        return None

    def _find_any_locked_getter(self, name: str) -> Optional[RoleMethod]:
        for owner in reversed(self.role.lineage()):
            method = owner.getters.get(name)
            if method is not None and method.visibility == "locked":
                return method
        return None

    def _find_any_locked_setter(self, name: str) -> Optional[RoleMethod]:
        for owner in reversed(self.role.lineage()):
            method = owner.setters.get(name)
            if method is not None and method.visibility == "locked":
                return method
        return None

    def _lookup_accessor(
        self,
        table_attr: str,
        name: str,
        caller_class: Optional[LustRole],
        line: Optional[int] = None,
        optional: bool = True,
        ignore_foreign_locked: bool = True,
    ) -> Optional[RoleMethod]:
        if caller_class is not None and self.role.is_sub_of(caller_class):
            own = getattr(caller_class, table_attr).get(name)
            if own is not None and own.visibility == "locked":
                return own
        cur: Optional[LustRole] = self.role
        foreign_locked: Optional[RoleMethod] = None
        while cur is not None:
            m = getattr(cur, table_attr).get(name)
            if m is not None:
                if m.visibility == "locked":
                    if foreign_locked is None:
                        foreign_locked = m
                else:
                    self._check_access(
                        name, m.visibility, m.owner_class, caller_class, line, m.access_owner
                    )
                    return m
            cur = cur.parent
        if not ignore_foreign_locked and foreign_locked is not None:
            self._check_access(name, "locked", foreign_locked.owner_class, caller_class, line)
        return None

    def lookup_getter(
        self,
        name: str,
        caller_class: Optional[LustRole],
        line: Optional[int] = None,
        optional: bool = True,
        ignore_foreign_locked: bool = True,
    ) -> Optional[RoleMethod]:
        return self._lookup_accessor(
            "getters", name, caller_class, line, optional, ignore_foreign_locked
        )

    def lookup_setter(
        self,
        name: str,
        caller_class: Optional[LustRole],
        line: Optional[int] = None,
        optional: bool = True,
        ignore_foreign_locked: bool = True,
    ) -> Optional[RoleMethod]:
        return self._lookup_accessor(
            "setters", name, caller_class, line, optional, ignore_foreign_locked
        )

    def resolve_field_cell(
        self,
        name: str,
        caller_class: Optional[LustRole],
        line: Optional[int] = None,
        optional: bool = False,
        ignore_foreign_locked: bool = False,
    ) -> Optional[VariableCell]:
        # 1) 호출자 클래스 자신의 locked 필드가 최우선 (이름 충돌 완전 격리)
        if caller_class is not None and self.role.is_sub_of(caller_class):
            own_locked = self.locked_fields.get((caller_class, name))
            if own_locked is not None:
                return own_locked.cell

        # 2) exposed / intimate 필드 탐색
        slot = self.fields.get(name)
        if slot is not None:
            self._check_access(
                name, slot.visibility, slot.owner, caller_class, line, slot.access_owner
            )
            return slot.cell

        # 3) 다른 클래스(상위 dom 등) 소유의 locked 필드 접근 시도 -> 경계 위반 에러
        if not ignore_foreign_locked:
            foreign_locked = self._find_any_locked_slot(name)
            if foreign_locked is not None:
                self._check_access(name, "locked", foreign_locked.owner, caller_class, line)

        if optional:
            return None
        raise LustRuntimeError(
            f"'{self.role.name}' 인스턴스에 필드 '{name}'가 없습니다.", line
        )

    def lookup_method(
        self,
        name: str,
        caller_class: Optional[LustRole],
        line: Optional[int] = None,
        optional: bool = False,
        ignore_foreign_locked: bool = False,
    ) -> Optional[RoleMethod]:
        # 1) 호출자 클래스 자신의 locked 메서드가 최우선 (비가상 완전 격리)
        if caller_class is not None and self.role.is_sub_of(caller_class):
            own_method = caller_class.methods.get(name)
            if own_method is not None and own_method.visibility == "locked":
                return own_method

        # 2) 상속 계층의 exposed / intimate 메서드 가상 탐색 (타 클래스 locked 건너뜀)
        cur: Optional[LustRole] = self.role
        foreign_locked: Optional[RoleMethod] = None
        while cur is not None:
            m = cur.methods.get(name)
            if m is not None:
                if m.visibility == "locked":
                    if foreign_locked is None:
                        foreign_locked = m
                else:
                    self._check_access(
                        name, m.visibility, m.owner_class, caller_class, line, m.access_owner
                    )
                    return m
            cur = cur.parent

        # 3) 다른 클래스 소유의 locked 메서드 접근 시도 -> 경계 위반 에러
        if not ignore_foreign_locked and foreign_locked is not None:
            self._check_access(name, "locked", foreign_locked.owner_class, caller_class, line)

        if optional:
            return None
        raise LustRuntimeError(
            f"'{self.role.name}' 인스턴스에 메서드 '{name}'가 없습니다.", line
        )

    def get_attr(
        self, name: str, caller_class: Optional[LustRole], line: Optional[int] = None
    ) -> Any:
        getter = self.lookup_getter(
            name, caller_class, line, optional=True, ignore_foreign_locked=True
        )
        if getter is not None and self._interpreter is not None:
            return self._interpreter.call_function(BoundMethod(self, getter), [], line)
        cell = self.resolve_field_cell(
            name, caller_class, line, optional=True, ignore_foreign_locked=True
        )
        if cell is not None:
            return cell.value
        method = self.lookup_method(
            name, caller_class, line, optional=True, ignore_foreign_locked=True
        )
        if method is not None:
            return BoundMethod(self, method)
        static_val = self.role.get_static_attr(
            name, caller_class, line, optional=True, ignore_foreign_locked=True
        )
        if static_val is not _MISSING_ATTR:
            return static_val
        foreign_slot = self._find_any_locked_slot(name) or self.role._find_any_locked_static_slot(name)
        if foreign_slot is not None:
            self._check_access(name, "locked", foreign_slot.owner, caller_class, line)
        foreign_method = (
            self._find_any_locked_getter(name)
            or self._find_any_locked_method(name)
            or self.role._find_any_locked_static_method(name)
        )
        if foreign_method is not None:
            self._check_access(name, "locked", foreign_method.owner_class, caller_class, line)
        raise LustRuntimeError(
            f"'{self.role.name}' 인스턴스에 속성 또는 메서드 '{name}'가 없습니다.", line
        )

    def set_field(
        self,
        name: str,
        value: Any,
        caller_class: Optional[LustRole],
        line: Optional[int] = None,
    ) -> None:
        setter = self.lookup_setter(
            name, caller_class, line, optional=True, ignore_foreign_locked=True
        )
        if setter is not None and self._interpreter is not None:
            self._interpreter.call_function(BoundMethod(self, setter), [value], line)
            return

        foreign_setter = self._find_any_locked_setter(name)
        if foreign_setter is not None:
            self._check_access(name, "locked", foreign_setter.owner_class, caller_class, line)

        getter = self.lookup_getter(
            name, caller_class, line, optional=True, ignore_foreign_locked=True
        )
        if getter is not None:
            raise ChastityViolationError(
                f"읽기 전용 @getter 속성 '{self.role.name}.{name}'에는 값을 대입할 수 없습니다.",
                line,
            )

        cell = self.resolve_field_cell(
            name, caller_class, line, optional=True, ignore_foreign_locked=True
        )
        if cell is not None:
            if cell.is_const:
                raise ChastityViolationError(
                    f"잠겨 있는 상수 필드 '{self.role.name}.{name}'에 억지로 손을 댔습니다.",
                    line,
                )
            cell.value = value
            return

        foreign_slot = self._find_any_locked_slot(name)
        if foreign_slot is not None:
            self._check_access(name, "locked", foreign_slot.owner, caller_class, line)

        static_cell = self.role.resolve_static_field_cell(
            name, caller_class, line, optional=True, ignore_foreign_locked=True
        )
        if static_cell is not None:
            if static_cell.is_const:
                raise ChastityViolationError(
                    f"잠겨 있는 freeuse 상수 필드 '{self.role.name}.{name}'에 억지로 손을 댔습니다.",
                    line,
                )
            static_cell.value = value
            return

        foreign_static = self.role._find_any_locked_static_slot(name)
        if foreign_static is not None:
            self._check_access(name, "locked", foreign_static.owner, caller_class, line)

        raise LustRuntimeError(
            f"'{self.role.name}' 인스턴스에 선언되지 않은 필드 '{name}'에 대입할 수 없습니다.",
            line,
        )

    def __repr__(self) -> str:
        return f"<{self.role.name} instance>"


# =============================================================================
# 6. 인터프리터 실행 엔진 (Evaluator)
# =============================================================================

def lust_type_name(value: Any) -> str:
    """taste(x)가 반환하는 LustScript 런타임 타입명을 계산합니다."""
    if value is None:
        return "Dry"
    if isinstance(value, bool):
        return "Bool"
    if isinstance(value, (int, float)):
        return "Number"
    if isinstance(value, str):
        return "String"
    if isinstance(value, LustBytes):
        return "Bytes"
    if isinstance(value, list):
        return "List"
    if isinstance(value, (LustDict, dict)):
        return "Dict"
    if isinstance(value, LustSet):
        return "Set"
    if isinstance(value, LustFlow):
        return "Flow"
    if isinstance(value, LustScar):
        return "Error"
    if isinstance(value, LustTabooType):
        return "Taboo"
    if isinstance(value, LustVow):
        return "Vow"
    if isinstance(value, LustVowMember):
        return value.vow.name
    if isinstance(value, LustPipe):
        return "Pipe"
    if isinstance(value, LustTrystServer):
        return "Server"
    if isinstance(value, LustInstance):
        return value.role.name
    if isinstance(value, LustRole):
        return "Role"
    if isinstance(value, LustContract):
        return "Contract"
    if isinstance(value, (LustFunction, BoundMethod, StaticMethodRef, LustBuiltin)):
        return "Position"
    if isinstance(value, LustPromise):
        return "Promise"
    if isinstance(value, LustModule):
        return "Module"
    if isinstance(value, (VarPointer, HeapPointer)):
        return "Pointer"
    if isinstance(value, LustCuffs):
        return "Cuffs"
    if isinstance(value, LustPartner):
        return "Partner"
    if isinstance(value, LustOrgy):
        return "Orgy"
    return type(value).__name__


BUILTIN_TYPE_CHECKS: Dict[str, Callable[[Any], bool]] = {
    "Dry": lambda v: v is None,
    "Bool": lambda v: isinstance(v, bool),
    "Number": _is_number,
    "String": lambda v: isinstance(v, str),
    "Bytes": lambda v: isinstance(v, LustBytes),
    "List": lambda v: isinstance(v, list),
    "Dict": lambda v: isinstance(v, (LustDict, dict)),
    "Set": lambda v: isinstance(v, LustSet),
    "Flow": lambda v: isinstance(v, LustFlow),
    "Error": lambda v: isinstance(v, LustScar),
    "Taboo": lambda v: isinstance(v, LustTabooType),
    "Vow": lambda v: isinstance(v, LustVow),
    "Pipe": lambda v: isinstance(v, LustPipe),
    "Server": lambda v: isinstance(v, LustTrystServer),
    "Position": lambda v: isinstance(v, (LustFunction, BoundMethod, StaticMethodRef, LustBuiltin)),
    "Role": lambda v: isinstance(v, LustRole),
    "Contract": lambda v: isinstance(v, LustContract),
    "Promise": lambda v: isinstance(v, LustPromise),
    "Module": lambda v: isinstance(v, LustModule),
    "Pointer": lambda v: isinstance(v, (VarPointer, HeapPointer)),
    "Cuffs": lambda v: isinstance(v, LustCuffs),
    "Partner": lambda v: isinstance(v, LustPartner),
    "Orgy": lambda v: isinstance(v, LustOrgy),
}


def format_lust_value(value: Any, _seen: Optional[set[int]] = None) -> str:
    if value is True:
        return "hard"
    if value is False:
        return "soft"
    if value is None:
        return "dry"
    if isinstance(value, LustInstance) and value._interpreter is not None:
        moan_method = value.role.find_method("moan_as")
        if moan_method is not None and moan_method.visibility == "exposed":
            fmt_ids = value._interpreter._get_formatting_ids()
            obj_id = id(value)
            if obj_id not in fmt_ids and (_seen is None or obj_id not in _seen):
                fmt_ids.add(obj_id)
                try:
                    rendered = value._interpreter.call_function(
                        BoundMethod(value, moan_method), [], None
                    )
                finally:
                    fmt_ids.discard(obj_id)
                if not isinstance(rendered, str):
                    raise LustTypeError(
                        f"'{value.role.name}.moan_as()'는 문자열(String)을 반환해야 합니다."
                    )
                return rendered
    if isinstance(value, list):
        seen = set() if _seen is None else _seen
        obj_id = id(value)
        if obj_id in seen:
            return "[...]"
        seen.add(obj_id)
        try:
            snap = list(value)
            return "[" + ", ".join(format_lust_value(v, seen) for v in snap) + "]"
        finally:
            seen.discard(obj_id)
    if isinstance(value, LustScar):
        return value.summary
    if isinstance(value, LustBytes):
        return value.format_literal()
    if isinstance(value, LustVowMember):
        return f"{value.vow.name}.{value.name}"
    if isinstance(value, LustSet):
        return "harem([" + ", ".join(format_lust_value(v, _seen) for v in value.to_list()) + "])"
    if isinstance(value, (LustDict, dict)):
        seen = set() if _seen is None else _seen
        obj_id = id(value)
        if obj_id in seen:
            return "{...}"
        seen.add(obj_id)
        try:
            items = [
                f"{repr(k) if isinstance(k, str) else format_lust_value(k, seen)}: {format_lust_value(v, seen)}"
                for k, v in value.items()
            ]
            return "{" + ", ".join(items) + "}"
        finally:
            seen.discard(obj_id)
    try:
        return str(value)
    except ValueError:
        raise LustRuntimeError("정수의 자릿수가 문자열 변환 허용 한도를 초과했습니다.")


def is_truthy(value: Any) -> bool:
    if value is None or value is False:
        return False
    if isinstance(value, (int, float)) and value == 0:
        return False
    if isinstance(value, (str, list, LustDict, dict, LustSet, LustBytes)) and len(value) == 0:
        return False
    return True


def ensure_dict_key(key: Any, line: Optional[int] = None) -> Any:
    if isinstance(key, float) and py_math.isnan(key):
        raise TabooKeyError("NaN은 딕셔너리 키로 사용할 수 없습니다.", line)
    if isinstance(key, (str, int, float, bool, LustBytes, LustVowMember)) or key is None:
        return key
    raise TabooKeyError(
        f"딕셔너리 키로 쓸 수 없는 금기 타입입니다: {lust_type_name(key)}", line
    )


class Interpreter:
    """AST를 순회하며 LustScript 코드를 실행합니다."""

    MAX_THRUST_ITERATIONS = 100_000
    MAX_RANGE_SIZE = 100_000
    MAX_CALL_DEPTH = 150
    MAX_PANT_LENGTH = 10_000_000
    MAX_POW_BITS = 100_000

    def __init__(
        self,
        debug: bool = True,
        async_workers: int = 64,
        script_args: Optional[List[str]] = None,
        max_thrust: Optional[int] = None,
        max_depth: Optional[int] = None,
        max_range: Optional[int] = None,
    ) -> None:
        self.debug = debug
        self.max_thrust_iterations = self.MAX_THRUST_ITERATIONS if max_thrust is None else max_thrust
        self.max_call_depth = self.MAX_CALL_DEPTH if max_depth is None else max_depth
        self.max_range_size = self.MAX_RANGE_SIZE if max_range is None else max_range
        if self.max_call_depth > 150:
            needed = min(20000, self.max_call_depth * 12 + 500)
            if sys.getrecursionlimit() < needed:
                try:
                    sys.setrecursionlimit(needed)
                except (ValueError, RecursionError):
                    pass
        self.script_args: List[str] = list(script_args) if script_args else []
        self.main_script_path: Optional[str] = None
        self.heap = VirtualHeap()
        self.builtins_env = Environment()
        self.global_env = Environment(
            parent=self.builtins_env, protected_parent=self.builtins_env
        )
        self._io_lock = threading.Lock()
        self._module_lock = threading.RLock()
        self._partner_lock = threading.Lock()
        self._partner_seq = 0
        self._tls = threading.local()
        self._async_pool = _DaemonThreadPool(
            max_workers=async_workers, thread_name_prefix="lust-async"
        )
        self._module_cache: Dict[str, LustModule] = {}
        self._loading_modules: Dict[str, Tuple[int, threading.Event]] = {}
        self._register_builtins()
        self._register_std_modules()

    @property
    def _file_stack(self) -> List[Path]:
        return self._get_file_stack()

    def _get_file_stack(self) -> List[Path]:
        stack = getattr(self._tls, "file_stack", None)
        if stack is None:
            stack = []
            self._tls.file_stack = stack
        return stack

    def _get_frame_stack(self) -> List[_ExecFrame]:
        stack = getattr(self._tls, "frame_stack", None)
        if stack is None:
            stack = []
            self._tls.frame_stack = stack
        return stack

    def _get_active_errors(self) -> List[LustRuntimeError]:
        stack = getattr(self._tls, "active_errors", None)
        if stack is None:
            stack = []
            self._tls.active_errors = stack
        return stack

    def _get_module_depth(self) -> int:
        return getattr(self._tls, "module_depth", 0)

    def _current_file_label(self) -> str:
        fstack = self._get_file_stack()
        if fstack:
            return fstack[-1].name
        frames = self._get_frame_stack()
        if frames:
            return frames[-1].file
        return "<main>"

    def _attach_error_context(
        self, err: LustRuntimeError, fallback_line: Optional[int] = None
    ) -> LustRuntimeError:
        if isinstance(err, BlindfoldedError) or err._is_blindfolded:
            return err
        if err.line is None and fallback_line is not None:
            err.line = fallback_line
        if err.file is None:
            err.file = self._current_file_label()
        if not err.trace:
            frames = self._get_frame_stack()
            if frames:
                snap: List[CallFrame] = []
                for idx, f in enumerate(frames):
                    fl = err.line if (idx == len(frames) - 1 and err.line is not None) else f.line
                    snap.append(CallFrame(f.name, f.file, fl))
                err.trace = snap
        return err

    def _reset_tls(
        self,
        gag_depth: int = 0,
        call_depth: int = 0,
        file_stack: Optional[List[Path]] = None,
        frame_stack: Optional[List[_ExecFrame]] = None,
        module_depth: int = 0,
    ) -> None:
        self._tls.gag_depth = gag_depth
        self._tls.raw_depth = 0
        self._tls.class_stack = []
        self._tls.call_depth = call_depth
        self._tls.formatting_ids = set()
        self._tls.eq_pairs = set()
        self._tls.method_receiver_stack = []
        self._tls.file_stack = list(file_stack) if file_stack is not None else []
        self._tls.frame_stack = (
            [_ExecFrame(f.name, f.file, f.line) for f in frame_stack]
            if frame_stack is not None
            else []
        )
        self._tls.active_errors = []
        self._tls.module_depth = module_depth

    def _get_formatting_ids(self) -> set[int]:
        ids = getattr(self._tls, "formatting_ids", None)
        if ids is None:
            ids = set()
            self._tls.formatting_ids = ids
        return ids

    def _get_eq_pairs(self) -> set[Tuple[int, int]]:
        pairs = getattr(self._tls, "eq_pairs", None)
        if pairs is None:
            pairs = set()
            self._tls.eq_pairs = pairs
        return pairs

    def _get_method_receiver_stack(self) -> List[Any]:
        stack = getattr(self._tls, "method_receiver_stack", None)
        if stack is None:
            stack = []
            self._tls.method_receiver_stack = stack
        return stack

    def _is_single_thread(self) -> bool:
        return sys.platform == "emscripten"

    def _snapshot_tls(
        self,
    ) -> Tuple[Any, ...]:
        return (
            self._get_gag_depth(),
            self._get_raw_depth(),
            list(self._get_class_stack()),
            self._get_call_depth(),
            set(self._get_formatting_ids()),
            list(self._get_file_stack()),
            [_ExecFrame(f.name, f.file, f.line) for f in self._get_frame_stack()],
            list(self._get_active_errors()),
            self._get_module_depth(),
            set(self._get_eq_pairs()),
            list(self._get_method_receiver_stack()),
        )

    def _restore_tls(self, snapshot: Tuple[Any, ...]) -> None:
        self._tls.gag_depth = snapshot[0]
        self._tls.raw_depth = snapshot[1]
        self._tls.class_stack = snapshot[2]
        self._tls.call_depth = snapshot[3]
        if len(snapshot) >= 5:
            self._tls.formatting_ids = snapshot[4]
        if len(snapshot) >= 6:
            self._tls.file_stack = snapshot[5]
        if len(snapshot) >= 7:
            self._tls.frame_stack = snapshot[6]
        if len(snapshot) >= 8:
            self._tls.active_errors = snapshot[7]
        if len(snapshot) >= 9:
            self._tls.module_depth = snapshot[8]
        if len(snapshot) >= 10:
            self._tls.eq_pairs = snapshot[9]
        if len(snapshot) >= 11:
            self._tls.method_receiver_stack = snapshot[10]

    def _track_promise(self, promise: LustPromise) -> None:
        return None

    def _next_partner_name(self) -> str:
        with self._partner_lock:
            self._partner_seq += 1
            return f"partner-{self._partner_seq}"

    def _in_async_pool_thread(self) -> bool:
        return threading.current_thread().name.startswith("lust-async")

    def _submit_async(self, fn: Callable[[], None]) -> concurrent.futures.Future[Any]:
        return self._async_pool.submit(fn)

    def _get_gag_depth(self) -> int:
        return getattr(self._tls, "gag_depth", 0)

    def _get_raw_depth(self) -> int:
        return getattr(self._tls, "raw_depth", 0)

    def _get_call_depth(self) -> int:
        return getattr(self._tls, "call_depth", 0)

    def _get_class_stack(self) -> List[Optional[LustRole]]:
        stack = getattr(self._tls, "class_stack", None)
        if stack is None:
            stack = []
            self._tls.class_stack = stack
        return stack

    def _current_class(self) -> Optional[LustRole]:
        stack = self._get_class_stack()
        return stack[-1] if stack else None

    def _require_raw(self, feature: str, line: Optional[int] = None) -> None:
        if self._get_raw_depth() <= 0:
            raise RawRequiredError(
                f"'{feature}'는 위험한 저수준 작업입니다. raw {{ ... }} 블록 안에서만 사용하세요.",
                line,
            )

    def _emit_stdout(self, text: str) -> None:
        with self._io_lock:
            try:
                print(text, flush=True)
            except UnicodeEncodeError:
                raise LustRuntimeError(
                    "출력할 수 없는 유니코드 문자(서로게이트 등)가 포함되어 있습니다."
                ) from None

    def _emit_warning(self, name: str, message: str) -> None:
        with self._io_lock:
            sys.stdout.flush()
            print(f"[WARNING] {name}: {message}", file=sys.stderr, flush=True)

    def _register_builtins(self) -> None:
        def builtin_moan(*args: Any) -> None:
            if self._get_gag_depth() > 0:
                return
            self._emit_stdout(" ".join(format_lust_value(a) for a in args))

        def builtin_whimper(*args: Any) -> None:
            msg = " ".join(format_lust_value(a) for a in args)
            with self._io_lock:
                sys.stdout.flush()
                try:
                    print(f"[whimper] {msg}", file=sys.stderr, flush=True)
                except UnicodeEncodeError:
                    raise LustRuntimeError(
                        "출력할 수 없는 유니코드 문자(서로게이트 등)가 포함되어 있습니다."
                    ) from None

        def builtin_whisper(*args: Any) -> None:
            if not self.debug:
                return
            self._emit_stdout(f"[whisper] {' '.join(format_lust_value(a) for a in args)}")

        def builtin_swallow(prompt: Any = "") -> str:
            prompt_text = "" if prompt is None else format_lust_value(prompt)
            with self._io_lock:
                return input(prompt_text)

        def builtin_refractory(ms: Any) -> None:
            if not _is_number(ms) or ms < 0 or not py_math.isfinite(ms):
                raise LustTypeError("refractory(ms)에는 0 이상의 유한한 밀리초 숫자가 필요합니다.")
            time.sleep(ms / 1000.0)

        def builtin_stretch(initial_val: Any = None) -> HeapPointer:
            self._require_raw("stretch()")
            return self.heap.stretch(initial_val)

        def builtin_drain(ptr: Any) -> None:
            self._require_raw("drain()")
            self.heap.drain(ptr)

        def builtin_maid() -> int:
            cleaned = self.heap.sweep_all()
            self._emit_stdout(f"[maid] 백그라운드 정리 완료: 미해제 메모리 {cleaned}개 회수됨.")
            return cleaned

        def builtin_cuffs() -> LustCuffs:
            return LustCuffs()

        def builtin_partner(*args: Any) -> LustPartner:
            return LustPartner(args, self)

        def builtin_orgy(partners: Any = 2) -> LustOrgy:
            return LustOrgy(partners, self)

        def builtin_taste(val: Any) -> str:
            return lust_type_name(val)

        def builtin_harem(*args: Any) -> LustSet:
            if len(args) == 0:
                return LustSet()
            if len(args) > 1:
                raise LustTypeError(
                    f"harem()은 0개 또는 1개의 이터러블 인자만 받을 수 있습니다 (전달: {len(args)}개)."
                )
            src = args[0]
            if isinstance(src, LustSet):
                return LustSet(src)
            if isinstance(src, list):
                return LustSet(src)
            if isinstance(src, (LustDict, dict)):
                return LustSet(src.keys())
            if isinstance(src, str):
                return LustSet(list(src))
            if isinstance(src, LustFlow):
                return LustSet(src.collect())
            if isinstance(src, LustBytes):
                return LustSet(src._data)
            if isinstance(src, LustVow):
                return LustSet(src._member_list)
            if isinstance(src, LustInstance):
                items = self._iter_to_list(src, "harem()", None)
                return LustSet(items)
            raise LustTypeError(
                f"harem()은 리스트, 집합, 딕셔너리, 문자열, Bytes, Vow, Flow 또는 이터러블 role에서만 생성할 수 있습니다 (전달: {lust_type_name(src)})."
            )

        def builtin_flesh(*args: Any) -> LustBytes:
            if len(args) == 0:
                return LustBytes(b"")
            if len(args) > 1:
                raise LustTypeError(
                    f"flesh()는 0개 또는 1개의 인자만 받을 수 있습니다 (전달: {len(args)}개)."
                )
            src = args[0]
            if isinstance(src, LustBytes):
                return LustBytes(src._data)
            if isinstance(src, str):
                return LustBytes(src.encode("utf-8"))
            if _is_int(src):
                if src < 0:
                    raise LustTypeError("flesh(length)의 길이는 0 이상의 정수여야 합니다.")
                if src > self.MAX_PANT_LENGTH:
                    raise LustRuntimeError(
                        f"flesh() 바이트 길이가 허용 한도({self.MAX_PANT_LENGTH}바이트)를 초과했습니다."
                    )
                return LustBytes(bytes(src))
            if isinstance(src, list):
                raw_vals: List[int] = []
                for x in src:
                    if not _is_int(x) or not (0 <= x <= 255):
                        raise LustTypeError(
                            "flesh(list)의 모든 요소는 0~255 사이의 정수여야 합니다."
                        )
                    raw_vals.append(x)
                return LustBytes(bytes(raw_vals))
            raise LustTypeError(
                f"flesh()는 Bytes, 문자열, 길이(정수) 또는 0~255 정수 리스트에서만 생성할 수 있습니다 (전달: {lust_type_name(src)})."
            )

        def builtin_pipe(capacity: Any = 0) -> LustPipe:
            if not _is_int(capacity) or capacity < 0:
                raise LustTypeError("pipe(capacity)의 용량은 0 이상의 정수여야 합니다 (0은 무제한).")
            return LustPipe(capacity=capacity)

        def builtin_race(tasks: Any, timeout: Any = None) -> Any:
            if not isinstance(tasks, list):
                raise LustTypeError("race(tasks)의 첫 번째 인자는 Promise/Partner 리스트여야 합니다.")
            if not tasks:
                raise DryCollectionError("비어 있는 리스트에서는 race()를 실행할 수 없습니다.")
            for t in tasks:
                if not isinstance(t, (LustPromise, LustPartner)):
                    raise LustTypeError(
                        f"race(tasks)의 모든 요소는 Promise 또는 Partner여야 합니다 (전달: {lust_type_name(t)})."
                    )
            wait_secs: Optional[float] = None
            if timeout is not None:
                if not _is_number(timeout) or timeout < 0 or not py_math.isfinite(timeout):
                    raise LustTypeError("race(tasks, timeout)의 timeout은 0 이상의 유한한 숫자 또는 dry여야 합니다.")
                wait_secs = float(timeout)

            for t in tasks:
                if isinstance(t, LustPromise) and t._event.is_set():
                    return t.await_result()
                if isinstance(t, LustPartner) and t.status != "active":
                    return t.finish()

            if self._is_single_thread():
                first = tasks[0]
                if isinstance(first, LustPromise):
                    first._try_run_inline()
                    return first.await_result()
                return first.finish()

            winner_evt = threading.Event()
            winner_lock = threading.Lock()
            winner_box: List[Any] = []

            def _make_cb(task_obj: Any) -> Callable[[], None]:
                def _cb() -> None:
                    with winner_lock:
                        if not winner_box:
                            winner_box.append(task_obj)
                            winner_evt.set()
                return _cb

            for t in tasks:
                t._on_settle(_make_cb(t))

            if not winner_evt.wait(timeout=wait_secs):
                raise TangledBondageError(
                    f"race()가 제한 시간({timeout}초) 내에 어느 작업도 완료하지 못해 타임아웃이 발생했습니다."
                )
            winner = winner_box[0]
            if isinstance(winner, LustPromise):
                return winner.await_result()
            return winner.finish()

        def builtin_swear(cond: Any, msg: Any = None) -> bool:
            if not is_truthy(cond):
                detail = (
                    "swear 단언(assertion) 조건이 거짓(soft)입니다."
                    if msg is None
                    else format_lust_value(msg)
                )
                raise SwearError(detail)
            return True

        builtins: Dict[str, Callable[..., Any]] = {
            "moan": builtin_moan,
            "whimper": builtin_whimper,
            "whisper": builtin_whisper,
            "swallow": builtin_swallow,
            "refractory": builtin_refractory,
            "stretch": builtin_stretch,
            "drain": builtin_drain,
            "maid": builtin_maid,
            "cuffs": builtin_cuffs,
            "partner": builtin_partner,
            "orgy": builtin_orgy,
            "taste": builtin_taste,
            "harem": builtin_harem,
            "flesh": builtin_flesh,
            "pipe": builtin_pipe,
            "race": builtin_race,
            "swear": builtin_swear,
        }
        for name, fn in builtins.items():
            self.builtins_env.define(name, LustBuiltin(name, fn), is_const=True)

    def _register_std_modules(self) -> None:
        def _require_num(val: Any, fn_name: str) -> Any:
            if not _is_number(val):
                raise LustTypeError(f"{fn_name}에는 숫자만 전달할 수 있습니다.")
            return val

        def pleasure_bare(x: Any) -> Any:
            return abs(_require_num(x, "bare()"))

        def pleasure_root(x: Any) -> float:
            val = _require_num(x, "root()")
            if val < 0:
                raise LustRuntimeError("root()에 음수를 전달할 수 없습니다.")
            return py_math.sqrt(val)

        def pleasure_escalate(x: Any, y: Any) -> float:
            bx = _require_num(x, "escalate()")
            by = _require_num(y, "escalate()")
            try:
                return py_math.pow(bx, by)
            except (ValueError, OverflowError) as err:
                raise LustRuntimeError(f"escalate() 계산 오류: {err}")

        def pleasure_floor(x: Any) -> int:
            val = _require_num(x, "floor_me()")
            try:
                return py_math.floor(val)
            except (ValueError, OverflowError) as err:
                raise LustRuntimeError(f"floor_me() 계산 오류: {err}")

        def pleasure_ceil(x: Any) -> int:
            val = _require_num(x, "ceiling()")
            try:
                return py_math.ceil(val)
            except (ValueError, OverflowError) as err:
                raise LustRuntimeError(f"ceiling() 계산 오류: {err}")

        def pleasure_smooth(x: Any, *rest: Any) -> Any:
            val = _require_num(x, "smooth()")
            if not rest:
                try:
                    return round(val)
                except (ValueError, OverflowError) as err:
                    raise LustRuntimeError(f"smooth() 계산 오류: {err}")
            if len(rest) == 1:
                nd = rest[0]
                if not _is_int(nd):
                    raise LustTypeError("smooth()의 자릿수 인자는 정수여야 합니다.")
                return round(val, nd)
            raise LustTypeError("smooth()는 최대 2개의 인자만 받을 수 있습니다.")

        def pleasure_bottom(*args: Any) -> Any:
            if not args:
                raise LustTypeError("bottom()에는 최소 1개의 숫자가 필요합니다.")
            if len(args) == 1 and isinstance(args[0], list):
                seq = args[0]
                if not seq:
                    raise DryCollectionError("비어 있는 리스트에서는 bottom()을 구할 수 없습니다.")
                for item in seq:
                    _require_num(item, "bottom()")
                return min(seq)
            for item in args:
                _require_num(item, "bottom()")
            return min(args)

        def pleasure_peak(*args: Any) -> Any:
            if not args:
                raise LustTypeError("peak()에는 최소 1개의 숫자가 필요합니다.")
            if len(args) == 1 and isinstance(args[0], list):
                seq = args[0]
                if not seq:
                    raise DryCollectionError("비어 있는 리스트에서는 peak()을 구할 수 없습니다.")
                for item in seq:
                    _require_num(item, "peak()")
                return max(seq)
            for item in args:
                _require_num(item, "peak()")
            return max(args)

        def pleasure_restrain(v: Any, lo: Any, hi: Any) -> Any:
            _require_num(v, "restrain()")
            _require_num(lo, "restrain()")
            _require_num(hi, "restrain()")
            return max(lo, min(hi, v))

        def pleasure_wave(x: Any) -> float:
            return py_math.sin(_require_num(x, "wave()"))

        def pleasure_rhythm(x: Any) -> float:
            return py_math.cos(_require_num(x, "rhythm()"))

        def pleasure_whim() -> float:
            return py_random.random()

        def pleasure_roulette(a: Any, b: Any) -> int:
            if not _is_int(a) or not _is_int(b):
                raise LustTypeError("roulette(a, b)에는 정수 2개가 필요합니다.")
            if a > b:
                raise LustRuntimeError("roulette(a, b)의 시작값은 끝값보다 클 수 없습니다.")
            return py_random.randint(a, b)

        def pleasure_pick(seq: Any) -> Any:
            if not isinstance(seq, list):
                raise LustTypeError("pick()에는 리스트를 넘겨야 합니다.")
            if not seq:
                raise DryCollectionError("비어 있는 리스트에서는 아무것도 pick()할 수 없습니다.")
            return py_random.choice(seq)

        def afterglow_elapsed_ms(start_ms: Any) -> Any:
            if not _is_number(start_ms):
                raise LustTypeError("elapsed_ms(start_ms)에는 숫자가 필요합니다.")
            return int(time.time() * 1000) - start_ms

        self._module_cache["std/pleasure"] = LustModule(
            name="pleasure",
            source="<std/pleasure>",
            exports={
                "PI": py_math.pi,
                "E": py_math.e,
                "GOLDEN_RATIO": (1.0 + py_math.sqrt(5.0)) / 2.0,
                "bare": LustBuiltin("pleasure.bare", pleasure_bare),
                "root": LustBuiltin("pleasure.root", pleasure_root),
                "escalate": LustBuiltin("pleasure.escalate", pleasure_escalate),
                "floor_me": LustBuiltin("pleasure.floor_me", pleasure_floor),
                "ceiling": LustBuiltin("pleasure.ceiling", pleasure_ceil),
                "smooth": LustBuiltin("pleasure.smooth", pleasure_smooth),
                "bottom": LustBuiltin("pleasure.bottom", pleasure_bottom),
                "peak": LustBuiltin("pleasure.peak", pleasure_peak),
                "restrain": LustBuiltin("pleasure.restrain", pleasure_restrain),
                "wave": LustBuiltin("pleasure.wave", pleasure_wave),
                "rhythm": LustBuiltin("pleasure.rhythm", pleasure_rhythm),
                "whim": LustBuiltin("pleasure.whim", pleasure_whim),
                "roulette": LustBuiltin("pleasure.roulette", pleasure_roulette),
                "pick": LustBuiltin("pleasure.pick", pleasure_pick),
            },
        )
        def _dt_to_dict(dt: datetime.datetime) -> LustDict:
            return LustDict(
                {
                    "year": dt.year,
                    "month": dt.month,
                    "day": dt.day,
                    "hour": dt.hour,
                    "minute": dt.minute,
                    "second": dt.second,
                    "weekday": dt.weekday(),
                    "iso": dt.isoformat(timespec="seconds"),
                    "epoch": dt.timestamp(),
                }
            )

        def _parse_iso_or_epoch(val: Any, fn_name: str) -> datetime.datetime:
            if _is_number(val):
                if not py_math.isfinite(val):
                    raise LustTypeError(f"{fn_name}에는 유한한 epoch 숫자 또는 ISO 문자열이 필요합니다.")
                try:
                    return datetime.datetime.fromtimestamp(float(val))
                except (OverflowError, OSError, ValueError) as err:
                    raise LustRuntimeError(f"{fn_name}: 유효하지 않은 타임스탬프입니다 ({err}).")
            if isinstance(val, str):
                text = val.strip()
                if text.endswith("Z") or text.endswith("z"):
                    text = text[:-1] + "+00:00"
                try:
                    return datetime.datetime.fromisoformat(text)
                except ValueError as err:
                    raise LustRuntimeError(f"{fn_name}: ISO 날짜/시각 문자열 파싱 실패 ({err}).")
            if isinstance(val, (LustDict, dict)) and "iso" in val and isinstance(val["iso"], str):
                return _parse_iso_or_epoch(val["iso"], fn_name)
            raise LustTypeError(f"{fn_name}에는 epoch 숫자, ISO 문자열 또는 날짜 딕셔너리가 필요합니다.")

        def afterglow_now() -> LustDict:
            return _dt_to_dict(datetime.datetime.now())

        def afterglow_utc() -> str:
            return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")

        def afterglow_format(val: Any, fmt: Any = "%Y-%m-%d %H:%M:%S") -> str:
            if not isinstance(fmt, str):
                raise LustTypeError("afterglow.format()의 서식(fmt)은 문자열이어야 합니다.")
            dt = _parse_iso_or_epoch(val, "afterglow.format()")
            try:
                return dt.strftime(fmt)
            except ValueError as err:
                raise LustRuntimeError(f"afterglow.format(): 잘못된 날짜 서식입니다 ({err}).")

        def afterglow_parse(text: Any, fmt: Any = None) -> LustDict:
            if not isinstance(text, str):
                raise LustTypeError("afterglow.parse()의 첫 번째 인자는 문자열이어야 합니다.")
            if fmt is None:
                dt = _parse_iso_or_epoch(text, "afterglow.parse()")
                return _dt_to_dict(dt)
            if not isinstance(fmt, str):
                raise LustTypeError("afterglow.parse()의 서식(fmt)은 문자열이거나 dry여야 합니다.")
            try:
                dt = datetime.datetime.strptime(text, fmt)
            except ValueError as err:
                raise LustRuntimeError(f"afterglow.parse(): 날짜 파싱 실패 ({err}).")
            return _dt_to_dict(dt)

        def afterglow_shift(val: Any, delta: Any) -> str:
            dt = _parse_iso_or_epoch(val, "afterglow.shift()")
            if not isinstance(delta, (LustDict, dict)):
                raise LustTypeError("afterglow.shift()의 두 번째 인자는 딕셔너리({days, hours, minutes, seconds})여야 합니다.")
            allowed = {"weeks", "days", "hours", "minutes", "seconds", "milliseconds"}
            kwargs: Dict[str, float] = {}
            for k, v in delta.items():
                if not isinstance(k, str) or k not in allowed:
                    raise LustTypeError(
                        f"afterglow.shift(): 지원하지 않는 시간 단위 '{k}'입니다 (weeks/days/hours/minutes/seconds/milliseconds)."
                    )
                if not _is_number(v) or not py_math.isfinite(v):
                    raise LustTypeError(f"afterglow.shift(): '{k}' 값은 유한한 숫자여야 합니다.")
                kwargs[k] = float(v)
            try:
                shifted = dt + datetime.timedelta(**kwargs)
            except OverflowError as err:
                raise LustRuntimeError(f"afterglow.shift(): 날짜 범위를 벗어났습니다 ({err}).")
            return shifted.isoformat(timespec="seconds")

        def afterglow_diff(a: Any, b: Any) -> LustDict:
            dt_a = _parse_iso_or_epoch(a, "afterglow.diff()")
            dt_b = _parse_iso_or_epoch(b, "afterglow.diff()")
            if (dt_a.tzinfo is None) != (dt_b.tzinfo is None):
                dt_a = dt_a.replace(tzinfo=None)
                dt_b = dt_b.replace(tzinfo=None)
            secs = (dt_a - dt_b).total_seconds()
            return LustDict(
                {
                    "seconds": secs,
                    "minutes": secs / 60.0,
                    "hours": secs / 3600.0,
                    "days": secs / 86400.0,
                }
            )

        def afterglow_date_of(
            year: Any,
            month: Any,
            day: Any,
            hour: Any = 0,
            minute: Any = 0,
            second: Any = 0,
        ) -> LustDict:
            for label, v in (
                ("year", year),
                ("month", month),
                ("day", day),
                ("hour", hour),
                ("minute", minute),
                ("second", second),
            ):
                if not _is_int(v):
                    raise LustTypeError(f"afterglow.date_of(): '{label}'은(는) 정수여야 합니다.")
            try:
                dt = datetime.datetime(year, month, day, hour, minute, second)
            except ValueError as err:
                raise LustRuntimeError(f"afterglow.date_of(): 유효하지 않은 날짜입니다 ({err}).")
            return _dt_to_dict(dt)

        self._module_cache["std/afterglow"] = LustModule(
            name="afterglow",
            source="<std/afterglow>",
            exports={
                "pulse": LustBuiltin("afterglow.pulse", time.time),
                "pulse_ms": LustBuiltin("afterglow.pulse_ms", lambda: int(time.time() * 1000)),
                "timestamp": LustBuiltin(
                    "afterglow.timestamp",
                    lambda: datetime.datetime.now().isoformat(timespec="seconds"),
                ),
                "is_midnight": LustBuiltin(
                    "afterglow.is_midnight",
                    lambda: datetime.datetime.now().hour >= 22 or datetime.datetime.now().hour < 5,
                ),
                "elapsed_ms": LustBuiltin("afterglow.elapsed_ms", afterglow_elapsed_ms),
                "now": LustBuiltin("afterglow.now", afterglow_now),
                "utc": LustBuiltin("afterglow.utc", afterglow_utc),
                "format": LustBuiltin("afterglow.format", afterglow_format),
                "parse": LustBuiltin("afterglow.parse", afterglow_parse),
                "shift": LustBuiltin("afterglow.shift", afterglow_shift),
                "diff": LustBuiltin("afterglow.diff", afterglow_diff),
                "date_of": LustBuiltin("afterglow.date_of", afterglow_date_of),
            },
        )

        # --- std/vault (파일 시스템 I/O & 경로) ---
        def _require_path(val: Any, fn_name: str) -> Path:
            if not isinstance(val, str) or not val:
                raise LustTypeError(f"{fn_name}에는 비어 있지 않은 경로 문자열이 필요합니다.")
            return Path(val)

        def vault_unseal(path: Any) -> str:
            p = _require_path(path, "vault.unseal()")
            try:
                return p.read_text(encoding="utf-8-sig")
            except (OSError, UnicodeDecodeError) as err:
                raise VaultError(f"파일을 열 수 없습니다 ('{path}'): {err}")

        def vault_unseal_lines(path: Any) -> LustList:
            return LustList(vault_unseal(path).splitlines())

        def vault_inscribe(path: Any, text: Any, create_dirs: Any = False) -> int:
            p = _require_path(path, "vault.inscribe()")
            if not isinstance(text, str):
                raise LustTypeError("vault.inscribe()의 내용은 문자열이어야 합니다.")
            try:
                if is_truthy(create_dirs) and p.parent and str(p.parent) not in ("", "."):
                    p.parent.mkdir(parents=True, exist_ok=True)
                data = text.encode("utf-8")
                p.write_bytes(data)
                return len(data)
            except (OSError, UnicodeEncodeError) as err:
                raise VaultError(f"파일에 기록할 수 없습니다 ('{path}'): {err}")

        def vault_linger(path: Any, text: Any, create_dirs: Any = False) -> int:
            p = _require_path(path, "vault.linger()")
            if not isinstance(text, str):
                raise LustTypeError("vault.linger()의 내용은 문자열이어야 합니다.")
            try:
                if is_truthy(create_dirs) and p.parent and str(p.parent) not in ("", "."):
                    p.parent.mkdir(parents=True, exist_ok=True)
                data = text.encode("utf-8")
                with p.open("ab") as fp:
                    fp.write(data)
                return len(data)
            except (OSError, UnicodeEncodeError) as err:
                raise VaultError(f"파일 끝에 이어 쓸 수 없습니다 ('{path}'): {err}")

        def vault_exists(path: Any) -> bool:
            p = _require_path(path, "vault.exists()")
            return p.exists()

        def vault_is_scroll(path: Any) -> bool:
            p = _require_path(path, "vault.is_scroll()")
            return p.is_file()

        def vault_is_room(path: Any) -> bool:
            p = _require_path(path, "vault.is_room()")
            return p.is_dir()

        def vault_peek_room(path: Any = ".") -> LustList:
            p = _require_path(path, "vault.peek_room()")
            try:
                if not p.is_dir():
                    raise VaultError(f"디렉터리가 아닙니다: '{path}'")
                return LustList(sorted(child.name for child in p.iterdir()))
            except VaultError:
                raise
            except OSError as err:
                raise VaultError(f"디렉터리를 읽을 수 없습니다 ('{path}'): {err}")

        def vault_measure(path: Any) -> int:
            p = _require_path(path, "vault.measure()")
            try:
                return p.stat().st_size
            except OSError as err:
                raise VaultError(f"파일 크기를 조회할 수 없습니다 ('{path}'): {err}")

        def vault_inspect(path: Any) -> LustDict:
            p = _require_path(path, "vault.inspect()")
            try:
                st = p.stat()
            except OSError as err:
                raise VaultError(f"경로 정보를 조회할 수 없습니다 ('{path}'): {err}")
            return LustDict(
                {
                    "path": str(p.resolve()),
                    "name": p.name,
                    "stem": p.stem,
                    "ext": p.suffix,
                    "size": st.st_size,
                    "is_scroll": p.is_file(),
                    "is_room": p.is_dir(),
                    "modified": st.st_mtime,
                }
            )

        def vault_carve_room(path: Any) -> str:
            p = _require_path(path, "vault.carve_room()")
            try:
                p.mkdir(parents=True, exist_ok=True)
                return str(p)
            except OSError as err:
                raise VaultError(f"디렉터리를 생성할 수 없습니다 ('{path}'): {err}")

        def vault_move_to(src: Any, dst: Any) -> str:
            p_src = _require_path(src, "vault.move_to()")
            p_dst = _require_path(dst, "vault.move_to()")
            try:
                moved = shutil.move(str(p_src), str(p_dst))
                return str(moved)
            except OSError as err:
                raise VaultError(f"이동 실패 ('{src}' -> '{dst}'): {err}")

        def vault_duplicate(src: Any, dst: Any) -> str:
            p_src = _require_path(src, "vault.duplicate()")
            p_dst = _require_path(dst, "vault.duplicate()")
            try:
                copied = shutil.copy2(str(p_src), str(p_dst))
                return str(copied)
            except OSError as err:
                raise VaultError(f"복사 실패 ('{src}' -> '{dst}'): {err}")

        def vault_erase(path: Any, recursive: Any = False) -> bool:
            p = _require_path(path, "vault.erase()")
            try:
                if not p.exists() and not p.is_symlink():
                    raise VaultError(f"삭제할 대상이 존재하지 않습니다: '{path}'")
                if p.is_dir() and not p.is_symlink():
                    if is_truthy(recursive):
                        shutil.rmtree(p)
                    else:
                        p.rmdir()
                else:
                    p.unlink()
                return True
            except VaultError:
                raise
            except OSError as err:
                raise VaultError(f"삭제 실패 ('{path}'): {err}")

        def vault_link(*parts: Any) -> str:
            if not parts:
                raise LustTypeError("vault.link()에는 최소 1개의 경로 조각이 필요합니다.")
            str_parts: List[str] = []
            for part in parts:
                if not isinstance(part, str):
                    raise LustTypeError("vault.link()의 모든 인자는 문자열이어야 합니다.")
                str_parts.append(part)
            return str(Path(*str_parts))

        def vault_here() -> str:
            return str(Path.cwd())

        def vault_resolve(path: Any) -> str:
            p = _require_path(path, "vault.resolve()")
            return str(p.resolve())

        def vault_parent(path: Any) -> str:
            p = _require_path(path, "vault.parent()")
            return str(p.parent)

        def vault_basename(path: Any) -> str:
            p = _require_path(path, "vault.basename()")
            return p.name

        def vault_stem(path: Any) -> str:
            p = _require_path(path, "vault.stem()")
            return p.stem

        def vault_ext(path: Any) -> str:
            p = _require_path(path, "vault.ext()")
            return p.suffix

        def vault_unseal_raw(path: Any) -> LustBytes:
            p = _require_path(path, "vault.unseal_raw()")
            try:
                return LustBytes(p.read_bytes())
            except OSError as err:
                raise VaultError(f"바이너리 파일을 열 수 없습니다 ('{path}'): {err}")

        def vault_inscribe_raw(path: Any, data: Any, create_dirs: Any = False) -> int:
            p = _require_path(path, "vault.inscribe_raw()")
            if not isinstance(data, LustBytes):
                raise LustTypeError("vault.inscribe_raw()의 데이터는 Bytes여야 합니다.")
            try:
                if is_truthy(create_dirs) and p.parent and str(p.parent) not in ("", "."):
                    p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(data._data)
                return len(data._data)
            except OSError as err:
                raise VaultError(f"바이너리 파일에 기록할 수 없습니다 ('{path}'): {err}")

        self._module_cache["std/vault"] = LustModule(
            name="vault",
            source="<std/vault>",
            exports={
                "unseal": LustBuiltin("vault.unseal", vault_unseal),
                "unseal_lines": LustBuiltin("vault.unseal_lines", vault_unseal_lines),
                "unseal_raw": LustBuiltin("vault.unseal_raw", vault_unseal_raw),
                "inscribe": LustBuiltin("vault.inscribe", vault_inscribe),
                "inscribe_raw": LustBuiltin("vault.inscribe_raw", vault_inscribe_raw),
                "linger": LustBuiltin("vault.linger", vault_linger),
                "exists": LustBuiltin("vault.exists", vault_exists),
                "is_scroll": LustBuiltin("vault.is_scroll", vault_is_scroll),
                "is_room": LustBuiltin("vault.is_room", vault_is_room),
                "peek_room": LustBuiltin("vault.peek_room", vault_peek_room),
                "measure": LustBuiltin("vault.measure", vault_measure),
                "inspect": LustBuiltin("vault.inspect", vault_inspect),
                "carve_room": LustBuiltin("vault.carve_room", vault_carve_room),
                "move_to": LustBuiltin("vault.move_to", vault_move_to),
                "duplicate": LustBuiltin("vault.duplicate", vault_duplicate),
                "erase": LustBuiltin("vault.erase", vault_erase),
                "link": LustBuiltin("vault.link", vault_link),
                "here": LustBuiltin("vault.here", vault_here),
                "resolve": LustBuiltin("vault.resolve", vault_resolve),
                "parent": LustBuiltin("vault.parent", vault_parent),
                "basename": LustBuiltin("vault.basename", vault_basename),
                "stem": LustBuiltin("vault.stem", vault_stem),
                "ext": LustBuiltin("vault.ext", vault_ext),
            },
        )

        # --- std/chamber (CLI 인자 · 환경변수 · 종료코드 · 엔트리포인트 · 실행 상한) ---
        def chamber_args() -> LustList:
            return LustList(self.script_args)

        def chamber_script() -> Optional[str]:
            return self.main_script_path

        def chamber_env(name: Any, default: Any = None) -> Any:
            if not isinstance(name, str) or not name:
                raise LustTypeError("chamber.env()의 환경변수 이름은 비어 있지 않은 문자열이어야 합니다.")
            return os.environ.get(name, default)

        def chamber_env_all() -> LustDict:
            return LustDict(os.environ.items())

        def chamber_set_env(name: Any, value: Any) -> str:
            if not isinstance(name, str) or not name:
                raise LustTypeError("chamber.set_env()의 환경변수 이름은 비어 있지 않은 문자열이어야 합니다.")
            if not isinstance(value, str):
                raise LustTypeError("chamber.set_env()의 값은 문자열이어야 합니다.")
            os.environ[name] = value
            return value

        def chamber_unset_env(name: Any) -> bool:
            if not isinstance(name, str) or not name:
                raise LustTypeError("chamber.unset_env()의 환경변수 이름은 비어 있지 않은 문자열이어야 합니다.")
            return os.environ.pop(name, None) is not None

        def chamber_platform() -> str:
            if sys.platform == "emscripten":
                return "web"
            sys_name = py_platform.system().lower()
            if sys_name == "darwin":
                return "macos"
            if sys_name in ("windows", "linux"):
                return sys_name
            return sys_name or sys.platform

        def chamber_version() -> str:
            return LUSTSCRIPT_VERSION

        def chamber_is_main() -> bool:
            return self._get_module_depth() == 0

        def chamber_dismiss(code: Any = 0) -> None:
            if not _is_int(code) or code < 0 or code > 255:
                raise LustTypeError("chamber.dismiss(code)에는 0~255 사이의 정수 종료 코드가 필요합니다.")
            raise _DismissSignal(code)

        def chamber_limits() -> LustDict:
            return LustDict(
                {
                    "max_thrust": self.max_thrust_iterations,
                    "max_depth": self.max_call_depth,
                    "max_range": self.max_range_size,
                }
            )

        def chamber_set_limits(cfg: Any) -> LustDict:
            if not isinstance(cfg, (LustDict, dict)):
                raise LustTypeError(
                    "chamber.set_limits()에는 딕셔너리({max_thrust, max_depth, max_range})가 필요합니다."
                )
            for k, v in cfg.items():
                if k == "max_thrust":
                    if v is None:
                        self.max_thrust_iterations = 0
                    elif _is_int(v) and v >= 0:
                        self.max_thrust_iterations = v
                    else:
                        raise LustTypeError("max_thrust는 0 이상의 정수 또는 dry(무제한)여야 합니다.")
                elif k == "max_range":
                    if v is None:
                        self.max_range_size = 0
                    elif _is_int(v) and v >= 0:
                        self.max_range_size = v
                    else:
                        raise LustTypeError("max_range는 0 이상의 정수 또는 dry(무제한)여야 합니다.")
                elif k == "max_depth":
                    if _is_int(v) and 1 <= v <= 10000:
                        self.max_call_depth = v
                        needed = min(20000, v * 12 + 500)
                        if sys.getrecursionlimit() < needed:
                            try:
                                sys.setrecursionlimit(needed)
                            except (ValueError, RecursionError):
                                pass
                    else:
                        raise LustTypeError("max_depth는 1 이상 10000 이하의 정수여야 합니다.")
                else:
                    raise LustTypeError(
                        f"알 수 없는 실행 상한 설정 키입니다: '{k}' (max_thrust, max_depth, max_range 지원)."
                    )
            return chamber_limits()

        self._module_cache["std/chamber"] = LustModule(
            name="chamber",
            source="<std/chamber>",
            exports={
                "args": LustBuiltin("chamber.args", chamber_args),
                "script": LustBuiltin("chamber.script", chamber_script),
                "env": LustBuiltin("chamber.env", chamber_env),
                "env_all": LustBuiltin("chamber.env_all", chamber_env_all),
                "set_env": LustBuiltin("chamber.set_env", chamber_set_env),
                "unset_env": LustBuiltin("chamber.unset_env", chamber_unset_env),
                "platform": LustBuiltin("chamber.platform", chamber_platform),
                "version": LustBuiltin("chamber.version", chamber_version),
                "is_main": LustBuiltin("chamber.is_main", chamber_is_main),
                "dismiss": LustBuiltin("chamber.dismiss", chamber_dismiss),
                "limits": LustBuiltin("chamber.limits", chamber_limits),
                "set_limits": LustBuiltin("chamber.set_limits", chamber_set_limits),
            },
        )

        # --- std/pillowtalk (JSON 직렬화 / 역직렬화) ---
        def _to_json_native(val: Any, seen: set[int]) -> Any:
            if val is None or isinstance(val, (bool, int, str)):
                return val
            if isinstance(val, float):
                if not py_math.isfinite(val):
                    raise PillowtalkError("NaN 또는 Infinity는 JSON으로 직렬화할 수 없습니다.")
                return val
            if isinstance(val, list):
                oid = id(val)
                if oid in seen:
                    raise PillowtalkError("순환 참조가 있는 리스트는 JSON으로 직렬화할 수 없습니다.")
                seen.add(oid)
                try:
                    return [_to_json_native(x, seen) for x in val]
                finally:
                    seen.discard(oid)
            if isinstance(val, (LustDict, dict)):
                oid = id(val)
                if oid in seen:
                    raise PillowtalkError("순환 참조가 있는 딕셔너리는 JSON으로 직렬화할 수 없습니다.")
                seen.add(oid)
                try:
                    out: Dict[str, Any] = {}
                    for k, v in val.items():
                        if not isinstance(k, str):
                            raise PillowtalkError(
                                f"JSON 객체의 키는 문자열(String)이어야 합니다 (현재 키 타입: {lust_type_name(k)})."
                            )
                        out[k] = _to_json_native(v, seen)
                    return out
                finally:
                    seen.discard(oid)
            raise PillowtalkError(
                f"JSON으로 직렬화할 수 없는 타입입니다: {lust_type_name(val)}."
            )

        def _from_json_native(val: Any) -> Any:
            if isinstance(val, dict):
                d = LustDict()
                for k, v in val.items():
                    d[k] = _from_json_native(v)
                return d
            if isinstance(val, list):
                return LustList(_from_json_native(x) for x in val)
            return val

        def pillowtalk_encode(value: Any, indent: Any = None, sort_keys: Any = False) -> str:
            if indent is not None and not (_is_int(indent) and indent >= 0):
                raise LustTypeError("pillowtalk.encode()의 indent는 0 이상의 정수이거나 dry여야 합니다.")
            native = _to_json_native(value, set())
            try:
                return py_json.dumps(
                    native,
                    ensure_ascii=False,
                    indent=indent,
                    sort_keys=is_truthy(sort_keys),
                    allow_nan=False,
                )
            except (TypeError, ValueError) as err:
                raise PillowtalkError(f"JSON 직렬화 실패: {err}")

        def pillowtalk_decode(text: Any) -> Any:
            if not isinstance(text, str):
                raise LustTypeError("pillowtalk.decode()에는 JSON 문자열이 필요합니다.")
            try:
                raw = py_json.loads(text)
            except ValueError as err:
                raise PillowtalkError(f"JSON 파싱 실패: {err}")
            return _from_json_native(raw)

        def pillowtalk_load_scroll(path: Any) -> Any:
            return pillowtalk_decode(vault_unseal(path))

        def pillowtalk_save_scroll(path: Any, value: Any, indent: Any = 2, create_dirs: Any = False) -> int:
            payload = pillowtalk_encode(value, indent=indent)
            return vault_inscribe(path, payload, create_dirs=create_dirs)

        self._module_cache["std/pillowtalk"] = LustModule(
            name="pillowtalk",
            source="<std/pillowtalk>",
            exports={
                "encode": LustBuiltin("pillowtalk.encode", pillowtalk_encode),
                "decode": LustBuiltin("pillowtalk.decode", pillowtalk_decode),
                "load_scroll": LustBuiltin("pillowtalk.load_scroll", pillowtalk_load_scroll),
                "save_scroll": LustBuiltin("pillowtalk.save_scroll", pillowtalk_save_scroll),
            },
        )

        # --- std/fetish (정규표현식) ---
        def _compile_fetish(pattern: Any, flags: Any, fn_name: str) -> py_re.Pattern[str]:
            if not isinstance(pattern, str):
                raise LustTypeError(f"{fn_name}의 패턴은 문자열이어야 합니다.")
            if not isinstance(flags, str):
                raise LustTypeError(f"{fn_name}의 flags는 문자열이어야 합니다 (예: \"im\").")
            flag_bits = 0
            flag_map = {
                "i": py_re.IGNORECASE,
                "m": py_re.MULTILINE,
                "s": py_re.DOTALL,
                "x": py_re.VERBOSE,
            }
            for ch in flags:
                if ch not in flag_map:
                    raise FetishError(f"{fn_name}: 알 수 없는 정규식 플래그 '{ch}'입니다 (i, m, s, x 지원).")
                flag_bits |= flag_map[ch]
            try:
                return py_re.compile(pattern, flag_bits)
            except py_re.error as err:
                raise FetishError(f"잘못된 정규표현식 패턴 '{pattern}': {err}")

        def _match_to_dict(m: py_re.Match[str]) -> LustDict:
            return LustDict(
                {
                    "text": m.group(0),
                    "start": m.start(),
                    "end": m.end(),
                    "groups": LustList(m.groups()),
                    "named": LustDict(m.groupdict()),
                }
            )

        def fetish_matches(pattern: Any, text: Any, flags: Any = "") -> bool:
            if not isinstance(text, str):
                raise LustTypeError("fetish.matches()의 대상 텍스트는 문자열이어야 합니다.")
            rx = _compile_fetish(pattern, flags, "fetish.matches()")
            return rx.search(text) is not None

        def fetish_exact(pattern: Any, text: Any, flags: Any = "") -> bool:
            if not isinstance(text, str):
                raise LustTypeError("fetish.exact()의 대상 텍스트는 문자열이어야 합니다.")
            rx = _compile_fetish(pattern, flags, "fetish.exact()")
            return rx.fullmatch(text) is not None

        def fetish_seek(pattern: Any, text: Any, flags: Any = "") -> Any:
            if not isinstance(text, str):
                raise LustTypeError("fetish.seek()의 대상 텍스트는 문자열이어야 합니다.")
            rx = _compile_fetish(pattern, flags, "fetish.seek()")
            m = rx.search(text)
            return None if m is None else _match_to_dict(m)

        def fetish_hunt(pattern: Any, text: Any, flags: Any = "") -> LustList:
            if not isinstance(text, str):
                raise LustTypeError("fetish.hunt()의 대상 텍스트는 문자열이어야 합니다.")
            rx = _compile_fetish(pattern, flags, "fetish.hunt()")
            return LustList(_match_to_dict(m) for m in rx.finditer(text))

        def fetish_harvest(pattern: Any, text: Any, flags: Any = "") -> LustList:
            if not isinstance(text, str):
                raise LustTypeError("fetish.harvest()의 대상 텍스트는 문자열이어야 합니다.")
            rx = _compile_fetish(pattern, flags, "fetish.harvest()")
            out = LustList()
            for item in rx.findall(text):
                if isinstance(item, tuple):
                    out.append(LustList(item))
                else:
                    out.append(item)
            return out

        def fetish_reshape(pattern: Any, repl: Any, text: Any, count: Any = 0, flags: Any = "") -> str:
            if not isinstance(text, str):
                raise LustTypeError("fetish.reshape()의 대상 텍스트는 문자열이어야 합니다.")
            if not _is_int(count) or count < 0:
                raise LustTypeError("fetish.reshape()의 count는 0 이상의 정수여야 합니다.")
            rx = _compile_fetish(pattern, flags, "fetish.reshape()")
            if isinstance(repl, str):
                try:
                    return rx.sub(repl, text, count=count)
                except py_re.error as err:
                    raise FetishError(f"정규식 치환 오류: {err}")
            if isinstance(repl, (LustFunction, BoundMethod, StaticMethodRef, LustBuiltin)):
                def _cb(m: py_re.Match[str]) -> str:
                    res = self.call_function(repl, [_match_to_dict(m)], None)
                    return format_lust_value(res)
                return rx.sub(_cb, text, count=count)
            raise LustTypeError("fetish.reshape()의 repl은 문자열 또는 콜백 함수여야 합니다.")

        def fetish_shred(pattern: Any, text: Any, maxsplit: Any = 0, flags: Any = "") -> LustList:
            if not isinstance(text, str):
                raise LustTypeError("fetish.shred()의 대상 텍스트는 문자열이어야 합니다.")
            if not _is_int(maxsplit) or maxsplit < 0:
                raise LustTypeError("fetish.shred()의 maxsplit은 0 이상의 정수여야 합니다.")
            rx = _compile_fetish(pattern, flags, "fetish.shred()")
            return LustList(rx.split(text, maxsplit=maxsplit))

        def fetish_escape(text: Any) -> str:
            if not isinstance(text, str):
                raise LustTypeError("fetish.escape()에는 문자열이 필요합니다.")
            return py_re.escape(text)

        self._module_cache["std/fetish"] = LustModule(
            name="fetish",
            source="<std/fetish>",
            exports={
                "matches": LustBuiltin("fetish.matches", fetish_matches),
                "exact": LustBuiltin("fetish.exact", fetish_exact),
                "seek": LustBuiltin("fetish.seek", fetish_seek),
                "hunt": LustBuiltin("fetish.hunt", fetish_hunt),
                "harvest": LustBuiltin("fetish.harvest", fetish_harvest),
                "reshape": LustBuiltin("fetish.reshape", fetish_reshape),
                "shred": LustBuiltin("fetish.shred", fetish_shred),
                "escape": LustBuiltin("fetish.escape", fetish_escape),
            },
        )

        # --- std/tryst (HTTP 클라이언트 · 경량 로컬 서버 · URL/쿼리) ---
        def tryst_encode_query(params: Any) -> str:
            if not isinstance(params, (LustDict, dict)):
                raise LustTypeError("tryst.encode_query()에는 딕셔너리가 필요합니다.")
            pairs: List[Tuple[str, str]] = []
            for k, v in params.items():
                ks = format_lust_value(k)
                if isinstance(v, list):
                    for item in v:
                        pairs.append((ks, format_lust_value(item)))
                elif v is not None:
                    pairs.append((ks, format_lust_value(v)))
            return urllib.parse.urlencode(pairs)

        def tryst_decode_query(text: Any) -> LustDict:
            if not isinstance(text, str):
                raise LustTypeError("tryst.decode_query()에는 쿼리 문자열이 필요합니다.")
            raw = text[1:] if text.startswith("?") else text
            out = LustDict()
            for k, vals in urllib.parse.parse_qs(raw, keep_blank_values=True).items():
                out[k] = vals[0] if len(vals) == 1 else LustList(vals)
            return out

        def tryst_parse_url(url: Any) -> LustDict:
            if not isinstance(url, str):
                raise LustTypeError("tryst.parse_url()에는 URL 문자열이 필요합니다.")
            parts = urllib.parse.urlsplit(url)
            try:
                port_val = parts.port
            except ValueError as err:
                raise TrystError(f"유효하지 않은 URL 포트입니다: {err}")
            return LustDict(
                {
                    "scheme": parts.scheme,
                    "host": parts.hostname or "",
                    "port": port_val,
                    "path": parts.path,
                    "raw_query": parts.query,
                    "query": tryst_decode_query(parts.query),
                    "fragment": parts.fragment,
                }
            )

        def _require_network_runtime(fn_name: str) -> None:
            if sys.platform == "emscripten":
                raise TrystError(
                    f"{fn_name}은(는) 웹 브라우저(Pyodide) 샌드박스에서 직접 소켓/HTTP 호출을 지원하지 않습니다."
                )

        def tryst_request(
            method: Any,
            url: Any,
            options: Any = None,
            *,
            headers: Any = None,
            query: Any = None,
            body: Any = None,
            json: Any = _MISSING_ATTR,
            timeout: Any = None,
        ) -> LustDict:
            _require_network_runtime("tryst.request()")
            if not isinstance(method, str) or not method.strip():
                raise LustTypeError("tryst.request()의 HTTP 메서드는 비어 있지 않은 문자열이어야 합니다.")
            if not isinstance(url, str) or not url.strip():
                raise LustTypeError("tryst.request()의 URL은 비어 있지 않은 문자열이어야 합니다.")
            parsed = urllib.parse.urlsplit(url)
            if parsed.scheme.lower() not in ("http", "https"):
                raise TrystError(f"지원하지 않는 URL 스킴입니다: '{parsed.scheme}' (http/https만 지원).")

            opts: Dict[str, Any] = {}
            if options is not None:
                if not isinstance(options, (LustDict, dict)):
                    raise LustTypeError("tryst.request()의 options는 딕셔너리여야 합니다.")
                for k, v in options.items():
                    if not isinstance(k, str):
                        raise LustTypeError("tryst.request() options 키는 문자열이어야 합니다.")
                    opts[k] = v
            if headers is not None:
                opts["headers"] = headers
            if query is not None:
                opts["query"] = query
            if body is not None:
                opts["body"] = body
            if json is not _MISSING_ATTR:
                opts["json"] = json
            if timeout is not None:
                opts["timeout"] = timeout

            req_url = url
            q_opt = opts.get("query", opts.get("params"))
            if q_opt is not None:
                qs = tryst_encode_query(q_opt)
                if qs:
                    sep = "&" if parsed.query else "?"
                    req_url = f"{url}{sep}{qs}"

            req_headers: Dict[str, str] = {}
            h_opt = opts.get("headers")
            if h_opt is not None:
                if not isinstance(h_opt, (LustDict, dict)):
                    raise LustTypeError("tryst.request() headers는 딕셔너리여야 합니다.")
                for hk, hv in h_opt.items():
                    req_headers[format_lust_value(hk)] = format_lust_value(hv)

            data_bytes: Optional[bytes] = None
            has_ct = any(k.lower() == "content-type" for k in req_headers)
            if "json" in opts and opts["json"] is not _MISSING_ATTR:
                data_bytes = pillowtalk_encode(opts["json"]).encode("utf-8")
                if not has_ct:
                    req_headers["Content-Type"] = "application/json; charset=utf-8"
            elif "body" in opts and opts["body"] is not None:
                bval = opts["body"]
                if isinstance(bval, LustBytes):
                    data_bytes = bval._data
                elif isinstance(bval, str):
                    data_bytes = bval.encode("utf-8")
                else:
                    data_bytes = format_lust_value(bval).encode("utf-8")

            t_val = opts.get("timeout", 15.0)
            if not _is_number(t_val) or t_val <= 0 or not py_math.isfinite(t_val):
                raise LustTypeError("tryst.request() timeout은 0보다 큰 유한한 숫자여야 합니다.")

            req = urllib.request.Request(
                req_url,
                data=data_bytes,
                headers=req_headers,
                method=method.strip().upper(),
            )
            status_code = 0
            final_url = req_url
            resp_hdrs = LustDict()
            raw_bytes = b""
            try:
                with urllib.request.urlopen(req, timeout=float(t_val)) as resp:
                    status_code = int(getattr(resp, "status", resp.getcode()))
                    final_url = str(resp.geturl())
                    for hk, hv in resp.headers.items():
                        resp_hdrs[hk] = hv
                    raw_bytes = resp.read()
            except urllib.error.HTTPError as err:
                status_code = int(err.code)
                final_url = str(err.geturl())
                if err.headers is not None:
                    for hk, hv in err.headers.items():
                        resp_hdrs[hk] = hv
                try:
                    raw_bytes = err.read()
                except Exception:
                    raw_bytes = b""
            except (urllib.error.URLError, TimeoutError, OSError) as err:
                raise TrystError(f"HTTP 요청 실패 ({method.upper()} {req_url}): {err}")

            body_text = raw_bytes.decode("utf-8", errors="replace")
            ct_lower = ""
            for hk, hv in resp_hdrs.items():
                if isinstance(hk, str) and hk.lower() == "content-type":
                    ct_lower = str(hv).lower()
                    break
            json_val: Any = None
            if "json" in ct_lower and body_text.strip():
                try:
                    json_val = _from_json_native(py_json.loads(body_text))
                except ValueError:
                    json_val = None

            return LustDict(
                {
                    "status": status_code,
                    "ok": 200 <= status_code < 300,
                    "url": final_url,
                    "headers": resp_hdrs,
                    "body": body_text,
                    "body_bytes": LustBytes(raw_bytes),
                    "json": json_val,
                }
            )

        def tryst_get(url: Any, options: Any = None, **kwargs: Any) -> LustDict:
            return tryst_request("GET", url, options, **kwargs)

        def _tryst_with_body(
            method: str, url: Any, body_or_options: Any = None, options: Any = None, **kwargs: Any
        ) -> LustDict:
            opt_keys = {"headers", "query", "params", "body", "json", "timeout"}
            if options is None and isinstance(body_or_options, (LustDict, dict)):
                keys = list(body_or_options.keys())
                if keys and all(isinstance(k, str) and k in opt_keys for k in keys):
                    return tryst_request(method, url, body_or_options, **kwargs)
                merged = dict(kwargs)
                merged.setdefault("json", body_or_options)
                return tryst_request(method, url, None, **merged)
            merged_kw = dict(kwargs)
            if body_or_options is not None and "body" not in merged_kw and "json" not in merged_kw:
                if isinstance(body_or_options, (str, LustBytes)):
                    merged_kw["body"] = body_or_options
                else:
                    merged_kw["json"] = body_or_options
            return tryst_request(method, url, options, **merged_kw)

        def tryst_post(url: Any, body_or_options: Any = None, options: Any = None, **kwargs: Any) -> LustDict:
            return _tryst_with_body("POST", url, body_or_options, options, **kwargs)

        def tryst_put(url: Any, body_or_options: Any = None, options: Any = None, **kwargs: Any) -> LustDict:
            return _tryst_with_body("PUT", url, body_or_options, options, **kwargs)

        def tryst_delete(url: Any, options: Any = None, **kwargs: Any) -> LustDict:
            return tryst_request("DELETE", url, options, **kwargs)

        def tryst_serve(host: Any, port: Any, handler: Any) -> LustTrystServer:
            _require_network_runtime("tryst.serve()")
            if not isinstance(host, str):
                raise LustTypeError("tryst.serve()의 host는 문자열이어야 합니다.")
            if not _is_int(port) or not (0 <= port <= 65535):
                raise LustTypeError("tryst.serve()의 port는 0~65535 사이의 정수여야 합니다.")
            if not isinstance(handler, (LustFunction, BoundMethod, StaticMethodRef, LustBuiltin)):
                raise LustTypeError("tryst.serve()의 handler는 호출 가능한 함수여야 합니다.")
            return LustTrystServer(host, port, handler, self, lambda v: pillowtalk_encode(v))

        self._module_cache["std/tryst"] = LustModule(
            name="tryst",
            source="<std/tryst>",
            exports={
                "request": LustBuiltin("tryst.request", tryst_request),
                "get": LustBuiltin("tryst.get", tryst_get),
                "post": LustBuiltin("tryst.post", tryst_post),
                "put": LustBuiltin("tryst.put", tryst_put),
                "delete": LustBuiltin("tryst.delete", tryst_delete),
                "encode_query": LustBuiltin("tryst.encode_query", tryst_encode_query),
                "decode_query": LustBuiltin("tryst.decode_query", tryst_decode_query),
                "parse_url": LustBuiltin("tryst.parse_url", tryst_parse_url),
                "serve": LustBuiltin("tryst.serve", tryst_serve),
            },
        )

        # --- std/trial (테스트 단언 헬퍼) ---
        def trial_equal(actual: Any, expected: Any, msg: Any = None) -> bool:
            if not _lust_equal(actual, expected):
                detail = (
                    f"값이 일치하지 않습니다: 실제={format_lust_value(actual)}, 기대={format_lust_value(expected)}"
                    if msg is None
                    else format_lust_value(msg)
                )
                raise SwearError(detail)
            return True

        def trial_not_equal(a: Any, b: Any, msg: Any = None) -> bool:
            if _lust_equal(a, b):
                detail = (
                    f"값이 서로 달라야 하지만 같습니다: {format_lust_value(a)}"
                    if msg is None
                    else format_lust_value(msg)
                )
                raise SwearError(detail)
            return True

        def trial_near(actual: Any, expected: Any, tol: Any = 1e-6, msg: Any = None) -> bool:
            if not _is_number(actual) or not _is_number(expected) or not _is_number(tol) or tol < 0:
                raise LustTypeError("trial.near(actual, expected, tol)에는 숫자와 0 이상의 오차 허용치(tol)가 필요합니다.")
            if abs(actual - expected) > tol:
                detail = (
                    f"수치가 허용 오차({tol})를 벗어났습니다: 실제={actual}, 기대={expected}"
                    if msg is None
                    else format_lust_value(msg)
                )
                raise SwearError(detail)
            return True

        def trial_holds(container: Any, item: Any, msg: Any = None) -> bool:
            if not self._eval_in(item, container, 0):
                detail = (
                    f"컨테이너({format_lust_value(container)})가 '{format_lust_value(item)}'을(를) 포함하지 않습니다."
                    if msg is None
                    else format_lust_value(msg)
                )
                raise SwearError(detail)
            return True

        def trial_spanks(fn: Any, err_type: Any = None, msg: Any = None) -> LustScar:
            if not isinstance(fn, (LustFunction, BoundMethod, StaticMethodRef, LustBuiltin)):
                raise LustTypeError("trial.spanks()의 첫 번째 인자는 호출 가능한 함수여야 합니다.")
            target_err: Any = None
            if err_type is not None:
                if isinstance(err_type, LustTabooType):
                    target_err = err_type
                elif isinstance(err_type, type) and issubclass(err_type, LustRuntimeError):
                    target_err = err_type
                elif isinstance(err_type, str) and err_type in RUNTIME_ERROR_TYPES:
                    target_err = RUNTIME_ERROR_TYPES[err_type]
                else:
                    raise LustTypeError(
                        "trial.spanks()의 err_type은 taboo 타입, 예외 타입 이름 문자열 또는 dry여야 합니다."
                    )
            try:
                self.call_function(fn, [], None)
            except LustRuntimeError as exc:
                scar = LustScar(exc)
                if target_err is not None and not scar.matches_type(target_err):
                    expected_name = (
                        target_err.name if isinstance(target_err, LustTabooType) else target_err.__name__
                    )
                    detail = (
                        f"기대한 예외({expected_name}) 대신 '{scar.kind}'가 발생했습니다."
                        if msg is None
                        else format_lust_value(msg)
                    )
                    raise SwearError(detail)
                return scar
            detail = (
                "예외가 발생할 것으로 기대했지만 정상 종료되었습니다."
                if msg is None
                else format_lust_value(msg)
            )
            raise SwearError(detail)

        self._module_cache["std/trial"] = LustModule(
            name="trial",
            source="<std/trial>",
            exports={
                "equal": LustBuiltin("trial.equal", trial_equal),
                "not_equal": LustBuiltin("trial.not_equal", trial_not_equal),
                "near": LustBuiltin("trial.near", trial_near),
                "holds": LustBuiltin("trial.holds", trial_holds),
                "spanks": LustBuiltin("trial.spanks", trial_spanks),
            },
        )

    def _resolve_builtin_member(self, obj: Any, attr: str, line: int) -> Any:
        """리스트, 딕셔너리, 문자열의 LustScript 전용 내장 메서드를 바인딩해 반환합니다."""
        if isinstance(obj, list):
            def _check_list_collar() -> None:
                if isinstance(obj, LustList):
                    obj.ensure_uncollared(line)

            fn: Optional[Callable[..., Any]] = None
            if attr == "slide_in":
                def _slide_in(*items: Any) -> int:
                    if isinstance(obj, LustList):
                        with obj._lock:
                            obj.ensure_uncollared(line)
                            obj.extend(items)
                            return len(obj)
                    obj.extend(items)
                    return len(obj)
                fn = _slide_in
            elif attr == "slip_in":
                def _slip_in(idx: Any, item: Any) -> int:
                    if not _is_int(idx):
                        raise LustTypeError("slip_in()의 첫 번째 인자(인덱스)는 정수여야 합니다.", line)
                    def _do_insert() -> int:
                        n = len(obj)
                        clamped = n if idx > n else (0 if idx < -n else idx)
                        obj.insert(clamped, item)
                        return len(obj)
                    if isinstance(obj, LustList):
                        with obj._lock:
                            obj.ensure_uncollared(line)
                            return _do_insert()
                    return _do_insert()
                fn = _slip_in
            elif attr == "pull_out":
                def _pull_out(*args: Any) -> Any:
                    if args and not (len(args) == 1 and _is_int(args[0])):
                        raise LustTypeError("pull_out()의 인자는 생략하거나 정수 인덱스 1개여야 합니다.", line)
                    def _do_pop() -> Any:
                        if not obj:
                            raise DryPullOutError(
                                "비어 있는 리스트에서 억지로 pull_out()을 시도했습니다.", line
                            )
                        if not args:
                            return obj.pop()
                        idx = args[0]
                        try:
                            return obj.pop(idx)
                        except (IndexError, OverflowError):
                            raise TooDeepError(
                                f"너무 깊게 찔러서 인덱스를 벗어났습니다: {idx} (현재 깊이: {len(obj)})",
                                line,
                            )
                    if isinstance(obj, LustList):
                        with obj._lock:
                            obj.ensure_uncollared(line)
                            return _do_pop()
                    return _do_pop()
                fn = _pull_out
            elif attr == "banish":
                def _banish(item: Any) -> Any:
                    def _do_banish() -> Any:
                        for i, x in enumerate(obj):
                            if _lust_equal(x, item):
                                return obj.pop(i)
                        raise LustRuntimeError(
                            f"리스트에서 '{format_lust_value(item)}'을(를) 찾을 수 없어 banish()에 실패했습니다.",
                            line,
                        )
                    if isinstance(obj, LustList):
                        with obj._lock:
                            obj.ensure_uncollared(line)
                            return _do_banish()
                    return _do_banish()
                fn = _banish
            elif attr == "cleanse":
                def _cleanse() -> Any:
                    if isinstance(obj, LustList):
                        with obj._lock:
                            obj.ensure_uncollared(line)
                            obj.clear()
                            return obj
                    obj.clear()
                    return obj
                fn = _cleanse
            elif attr == "tame":
                def _tame(key_fn: Any = None, reverse: Any = False) -> Any:
                    _check_list_collar()
                    if not isinstance(reverse, bool):
                        raise LustTypeError(
                            "tame()의 두 번째 인자(reverse)는 Bool(hard/soft)이어야 합니다.", line
                        )
                    if key_fn is not None and not isinstance(
                        key_fn, (LustFunction, BoundMethod, StaticMethodRef, LustBuiltin, LustRole)
                    ) and not callable(key_fn):
                        raise LustTypeError(
                            "tame()의 첫 번째 인자(key_fn)는 호출 가능한 함수이거나 dry여야 합니다.",
                            line,
                        )
                    snapshot = list(obj)
                    if not snapshot:
                        return obj
                    decorated: List[Tuple[Any, int, Any]] = []
                    key_kind: Optional[str] = None
                    for idx_i, item in enumerate(snapshot):
                        k = item if key_fn is None else self.call_function(key_fn, [item], line)
                        if _is_number(k):
                            if isinstance(k, float) and py_math.isnan(k):
                                raise LustTypeError("NaN 값은 tame()으로 정렬할 수 없습니다.", line)
                            cur_kind = "num"
                        elif isinstance(k, str):
                            cur_kind = "str"
                        else:
                            raise LustTypeError(
                                "tame() 정렬 키는 모두 숫자이거나 모두 문자열이어야 합니다.", line
                            )
                        if key_kind is None:
                            key_kind = cur_kind
                        elif key_kind != cur_kind:
                            raise LustTypeError(
                                "tame() 정렬 시 숫자와 문자열을 섞어서 비교할 수 없습니다.", line
                            )
                        decorated.append((k, idx_i, item))
                    decorated.sort(key=lambda pair: pair[0], reverse=reverse)
                    sorted_items = [pair[2] for pair in decorated]
                    if isinstance(obj, LustList):
                        with obj._lock:
                            obj.ensure_uncollared(line)
                            obj[:] = sorted_items
                    else:
                        obj[:] = sorted_items
                    return obj
                fn = _tame
            elif attr == "dress_up":
                fn = lambda f: LustList(self.call_function(f, [x], line) for x in list(obj))
            elif attr == "seduce":
                fn = lambda f: LustList(
                    x for x in list(obj) if is_truthy(self.call_function(f, [x], line))
                )
            elif attr == "melt_into":
                def _melt_into(f: Any, initial: Any) -> Any:
                    acc = initial
                    for x in list(obj):
                        acc = self.call_function(f, [acc, x], line)
                    return acc
                fn = _melt_into
            elif attr == "stroke":
                def _stroke(f: Any) -> None:
                    for x in list(obj):
                        self.call_function(f, [x], line)
                fn = _stroke
            elif attr == "holds":
                fn = lambda item: any(_lust_equal(x, item) for x in list(obj))
            elif attr == "spot":
                def _spot(item: Any) -> int:
                    for i, x in enumerate(list(obj)):
                        if _lust_equal(x, item):
                            return i
                    return -1
                fn = _spot
            elif attr == "lace":
                fn = lambda sep=", ": format_lust_value(sep).join(
                    format_lust_value(x) for x in list(obj)
                )
            elif attr == "peel":
                def _peel(start: Any = 0, end: Any = None) -> LustList:
                    if not _is_int(start):
                        raise LustTypeError("peel()의 시작 인덱스는 정수여야 합니다.", line)
                    if end is not None and not _is_int(end):
                        raise LustTypeError("peel()의 끝 인덱스는 정수이거나 dry여야 합니다.", line)
                    return LustList(obj[start:end])
                fn = _peel
            elif attr == "flip":
                def _flip() -> Any:
                    if isinstance(obj, LustList):
                        with obj._lock:
                            obj.ensure_uncollared(line)
                            obj.reverse()
                            return obj
                    obj.reverse()
                    return obj
                fn = _flip
            elif attr == "hold_back":
                def _hold_back(count: Any = 1) -> LustList:
                    if not _is_int(count) or count < 0:
                        raise LustTypeError("hold_back()에는 0 이상의 정수가 필요합니다.", line)
                    if not obj:
                        raise DryCollectionError("비어 있는 리스트에서는 hold_back()을 사용할 수 없습니다.", line)
                    if count == 0:
                        return LustList(obj)
                    if count >= len(obj):
                        return LustList()
                    return LustList(obj[:-count])
                fn = _hold_back
            elif attr == "collar":
                def _collar(*args: Any) -> Any:
                    if not isinstance(obj, LustList):
                        raise LustRuntimeError("collar를 채울 수 없는 리스트입니다.", line)
                    return obj.apply_collar(args, line)
                fn = _collar
            elif attr == "uncollar":
                def _uncollar(*args: Any) -> Any:
                    if not isinstance(obj, LustList):
                        raise LustRuntimeError("collar를 풀 수 없는 리스트입니다.", line)
                    return obj.release_collar(args, line)
                fn = _uncollar
            elif attr == "is_collared":
                fn = lambda: bool(isinstance(obj, LustList) and obj._collared)
            elif attr == "spoil":
                fn = lambda: LustList(obj)
            elif attr == "depth":
                fn = lambda: len(obj)

            if fn is not None:
                return LustBuiltin(f"List.{attr}", fn)

        if isinstance(obj, (LustDict, dict)):
            def _check_dict_collar() -> None:
                if isinstance(obj, LustDict):
                    obj.ensure_uncollared(line)

            fn = None
            if attr == "kinks":
                fn = lambda: LustList(obj.keys())
            elif attr == "desires":
                fn = lambda: LustList(obj.values())
            elif attr == "pairs":
                fn = lambda: LustList(LustList([k, v]) for k, v in obj.items())
            elif attr == "into":
                fn = lambda k: ensure_dict_key(k, line) in obj
            elif attr == "peek":
                fn = lambda k, default=None: obj.get(ensure_dict_key(k, line), default)
            elif attr == "unfasten":
                def _unfasten(k: Any) -> Any:
                    key = ensure_dict_key(k, line)
                    if isinstance(obj, LustDict):
                        with obj._lock:
                            obj.ensure_uncollared(line)
                            if key not in obj:
                                raise HardLimitError(
                                    f"존재하지 않는 키 '{format_lust_value(key)}' — 하드 리밋에 손을 댔습니다.",
                                    line,
                                )
                            return obj.pop(key)
                    if key not in obj:
                        raise HardLimitError(
                            f"존재하지 않는 키 '{format_lust_value(key)}' — 하드 리밋에 손을 댔습니다.",
                            line,
                        )
                    return obj.pop(key)
                fn = _unfasten
            elif attr == "cleanse":
                def _dict_cleanse() -> Any:
                    if isinstance(obj, LustDict):
                        with obj._lock:
                            obj.ensure_uncollared(line)
                            obj.clear()
                            return obj
                    obj.clear()
                    return obj
                fn = _dict_cleanse
            elif attr == "entangle":
                def _entangle(other: Any) -> LustDict:
                    if not isinstance(other, (LustDict, dict)):
                        raise LustTypeError("entangle()에는 딕셔너리를 넘겨야 합니다.", line)
                    merged = LustDict(obj)
                    merged.update(other)
                    return merged
                fn = _entangle
            elif attr == "claim":
                def _claim(other: Any) -> Any:
                    if not isinstance(other, (LustDict, dict)):
                        raise LustTypeError("claim()에는 딕셔너리를 넘겨야 합니다.", line)
                    other_snap = other.items() if isinstance(other, LustDict) else list(other.items())
                    if isinstance(obj, LustDict):
                        with obj._lock:
                            obj.ensure_uncollared(line)
                            obj.update(other_snap)
                            return obj
                    obj.update(other_snap)
                    return obj
                fn = _claim
            elif attr == "confess":
                def _confess(f: Any) -> LustDict:
                    filtered = LustDict()
                    for k, v in obj.items():
                        if is_truthy(self.call_function(f, [k, v], line)):
                            filtered[k] = v
                    return filtered
                fn = _confess
            elif attr == "collar":
                def _collar(*args: Any) -> Any:
                    if not isinstance(obj, LustDict):
                        raise LustRuntimeError("collar를 채울 수 없는 딕셔너리입니다.", line)
                    return obj.apply_collar(args, line)
                fn = _collar
            elif attr == "uncollar":
                def _uncollar(*args: Any) -> Any:
                    if not isinstance(obj, LustDict):
                        raise LustRuntimeError("collar를 풀 수 없는 딕셔너리입니다.", line)
                    return obj.release_collar(args, line)
                fn = _uncollar
            elif attr == "is_collared":
                fn = lambda: bool(isinstance(obj, LustDict) and obj._collared)
            elif attr == "spoil":
                fn = lambda: LustDict(obj)
            elif attr == "depth":
                fn = lambda: len(obj)

            if fn is not None:
                return LustBuiltin(f"Dict.{attr}", fn)

        if isinstance(obj, str):
            fn = None
            if attr == "scream":
                fn = obj.upper
            elif attr == "purr":
                fn = obj.lower
            elif attr == "undress":
                fn = lambda chars=None: obj.strip(
                    None if chars is None else format_lust_value(chars)
                )
            elif attr == "tear":
                def _tear(sep: Any = None) -> LustList:
                    if sep is None:
                        return LustList(obj.split())
                    sep_str = format_lust_value(sep)
                    if sep_str == "":
                        raise LustRuntimeError("tear()의 구분자는 빈 문자열일 수 없습니다.", line)
                    return LustList(obj.split(sep_str))
                fn = _tear
            elif attr == "swap":
                fn = lambda old, new: obj.replace(
                    format_lust_value(old), format_lust_value(new)
                )
            elif attr == "hides":
                fn = lambda sub: format_lust_value(sub) in obj
            elif attr == "leads_with":
                fn = lambda prefix: obj.startswith(format_lust_value(prefix))
            elif attr == "trails_with":
                fn = lambda suffix: obj.endswith(format_lust_value(suffix))
            elif attr == "peel":
                def _str_peel(start: Any = 0, end: Any = None) -> str:
                    if not _is_int(start):
                        raise LustTypeError("peel()의 시작 인덱스는 정수여야 합니다.", line)
                    if end is not None and not _is_int(end):
                        raise LustTypeError("peel()의 끝 인덱스는 정수이거나 dry여야 합니다.", line)
                    return obj[start:end]
                fn = _str_peel
            elif attr == "muffle":
                fn = lambda mask="*": "".join(
                    ch if ch.isspace() else format_lust_value(mask) for ch in obj
                )
            elif attr == "pant":
                def _pant(n: Any) -> str:
                    if not _is_int(n) or n < 0:
                        raise LustTypeError("pant()에는 0 이상의 정수가 필요합니다.", line)
                    if obj and n > self.MAX_PANT_LENGTH // len(obj):
                        raise LustRuntimeError(
                            f"pant() 결과 문자열 길이가 허용 한도({self.MAX_PANT_LENGTH}자)를 초과합니다.",
                            line,
                        )
                    return obj * n
                fn = _pant
            elif attr == "depth":
                fn = lambda: len(obj)

            if fn is not None:
                return LustBuiltin(f"String.{attr}", fn)

        if isinstance(obj, LustSet):
            fn = None
            if attr == "claim":
                def _set_claim(*items: Any) -> LustSet:
                    if not items:
                        raise LustTypeError("Set.claim()에는 최소 1개의 요소가 필요합니다.", line)
                    for item in items:
                        obj.add(item, line)
                    return obj
                fn = _set_claim
            elif attr == "dismiss":
                def _set_dismiss(item: Any) -> LustSet:
                    obj.remove(item, line)
                    return obj
                fn = _set_dismiss
            elif attr == "release":
                fn = lambda item: obj.discard(item, line)
            elif attr == "cleanse":
                def _set_cleanse() -> LustSet:
                    obj.clear(line)
                    return obj
                fn = _set_cleanse
            elif attr == "holds":
                fn = lambda item: item in obj
            elif attr == "depth":
                fn = lambda: len(obj)
            elif attr == "to_list":
                fn = lambda: obj.to_list()
            elif attr == "entangle":
                def _set_union(other: Any) -> LustSet:
                    if not isinstance(other, LustSet):
                        raise LustTypeError("Set.entangle()에는 집합(Set)을 넘겨야 합니다.", line)
                    return obj.union(other)
                fn = _set_union
            elif attr == "overlap":
                def _set_inter(other: Any) -> LustSet:
                    if not isinstance(other, LustSet):
                        raise LustTypeError("Set.overlap()에는 집합(Set)을 넘겨야 합니다.", line)
                    return obj.intersection(other)
                fn = _set_inter
            elif attr == "exclude":
                def _set_diff(other: Any) -> LustSet:
                    if not isinstance(other, LustSet):
                        raise LustTypeError("Set.exclude()에는 집합(Set)을 넘겨야 합니다.", line)
                    return obj.difference(other)
                fn = _set_diff
            elif attr == "clash":
                def _set_sym(other: Any) -> LustSet:
                    if not isinstance(other, LustSet):
                        raise LustTypeError("Set.clash()에는 집합(Set)을 넘겨야 합니다.", line)
                    return obj.symmetric_difference(other)
                fn = _set_sym
            elif attr == "bows_to":
                def _set_sub(other: Any) -> bool:
                    if not isinstance(other, LustSet):
                        raise LustTypeError("Set.bows_to()에는 집합(Set)을 넘겨야 합니다.", line)
                    return obj.issubset(other)
                fn = _set_sub
            elif attr == "dominates":
                def _set_sup(other: Any) -> bool:
                    if not isinstance(other, LustSet):
                        raise LustTypeError("Set.dominates()에는 집합(Set)을 넘겨야 합니다.", line)
                    return obj.issuperset(other)
                fn = _set_sup
            elif attr == "seduce":
                def _set_seduce(f: Any) -> LustSet:
                    return LustSet(
                        [x for x in obj.to_list() if is_truthy(self.call_function(f, [x], line))],
                        line=line,
                    )
                fn = _set_seduce
            elif attr == "dress_up":
                def _set_dress(f: Any) -> LustSet:
                    return LustSet(
                        [self.call_function(f, [x], line) for x in obj.to_list()],
                        line=line,
                    )
                fn = _set_dress
            elif attr == "stroke":
                def _set_stroke(f: Any) -> None:
                    for x in obj.to_list():
                        self.call_function(f, [x], line)
                fn = _set_stroke
            elif attr == "collar":
                fn = lambda *args: obj.apply_collar(args, line)
            elif attr == "uncollar":
                fn = lambda *args: obj.release_collar(args, line)
            elif attr == "is_collared":
                fn = lambda: bool(obj._collared)
            elif attr == "spoil":
                fn = lambda: LustSet(obj)

            if fn is not None:
                return LustBuiltin(f"Set.{attr}", fn)

        if isinstance(obj, LustFlow):
            fn = None
            if attr == "next":
                def _flow_next(*args: Any) -> Any:
                    if len(args) == 0:
                        return obj.next_item(line=line)
                    if len(args) == 1:
                        return obj.next_item(args[0], line=line)
                    raise LustTypeError(
                        f"Flow.next()는 0개 또는 1개의 기본값 인자만 받을 수 있습니다 (전달: {len(args)}개).",
                        line,
                    )
                fn = _flow_next
            elif attr == "is_spent":
                fn = obj.is_spent
            elif attr == "take":
                fn = lambda n: obj.take(n, line=line)
            elif attr == "skip":
                fn = lambda n: obj.skip(n, line=line)
            elif attr == "dress_up":
                fn = lambda f: obj.dress_up(f, line=line)
            elif attr == "seduce":
                fn = lambda f: obj.seduce(f, line=line)
            elif attr == "collect":
                fn = lambda: obj.collect(line=line)
            elif attr == "close":
                fn = obj.close

            if fn is not None:
                return LustBuiltin(f"Flow.{attr}", fn)

        if isinstance(obj, LustBytes):
            fn = None
            if attr == "depth":
                fn = lambda: len(obj._data)
            elif attr == "decode":
                def _bytes_decode(encoding: Any = "utf-8") -> str:
                    if not isinstance(encoding, str) or not encoding.strip():
                        raise LustTypeError("Bytes.decode()의 인코딩은 문자열이어야 합니다.", line)
                    try:
                        return obj._data.decode(encoding)
                    except (LookupError, UnicodeDecodeError) as err:
                        raise LustRuntimeError(f"Bytes.decode('{encoding}') 디코딩 실패: {err}", line)
                fn = _bytes_decode
            elif attr == "hex":
                fn = lambda: obj._data.hex()
            elif attr == "peel":
                def _bytes_peel(start: Any = 0, end: Any = None) -> LustBytes:
                    if not _is_int(start):
                        raise LustTypeError("Bytes.peel()의 시작 인덱스는 정수여야 합니다.", line)
                    if end is not None and not _is_int(end):
                        raise LustTypeError("Bytes.peel()의 끝 인덱스는 정수이거나 dry여야 합니다.", line)
                    return LustBytes(obj._data[start:end])
                fn = _bytes_peel
            elif attr == "holds":
                def _bytes_holds(item: Any) -> bool:
                    if _is_int(item):
                        if not (0 <= item <= 255):
                            return False
                        return item in obj._data
                    if isinstance(item, LustBytes):
                        return item._data in obj._data
                    raise LustTypeError(
                        "Bytes.holds()에는 0~255 정수 또는 Bytes를 전달해야 합니다.", line
                    )
                fn = _bytes_holds
            elif attr == "to_list":
                fn = lambda: LustList(obj._data)

            if fn is not None:
                return LustBuiltin(f"Bytes.{attr}", fn)

        return None

    def _load_module(self, raw_path: str, line: int) -> LustModule:
        if not raw_path or not raw_path.strip():
            raise ModuleInviteError("모듈 경로가 비어 있습니다.", line)

        with self._module_lock:
            if raw_path in self._module_cache:
                return self._module_cache[raw_path]

        file_stack = self._get_file_stack()
        base_dir = file_stack[-1].parent if file_stack else Path.cwd()
        candidate = Path(raw_path)
        if not candidate.is_absolute():
            candidate = base_dir / candidate
        if not candidate.is_file() and candidate.suffix != ".ah" and candidate.name:
            with_ext = candidate.parent / (candidate.name + ".ah")
            if with_ext.is_file():
                candidate = with_ext

        if not candidate.exists() or not candidate.is_file():
            raise ModuleInviteError(
                f"모듈을 찾을 수 없습니다: '{raw_path}' (탐색 경로: {candidate})", line
            )

        resolved_path = candidate.resolve()
        resolved = str(resolved_path)
        tid = threading.get_ident()

        while True:
            wait_evt: Optional[threading.Event] = None
            with self._module_lock:
                if resolved in self._module_cache:
                    return self._module_cache[resolved]
                loading_info = self._loading_modules.get(resolved)
                if loading_info is not None:
                    loader_tid, done_evt = loading_info
                    if loader_tid == tid:
                        raise CircularInviteError(
                            f"순환 모듈 invite가 감지되었습니다: '{candidate.name}'", line
                        )
                    wait_evt = done_evt
                else:
                    my_done_evt = threading.Event()
                    self._loading_modules[resolved] = (tid, my_done_evt)
                    break
            if wait_evt is not None:
                wait_evt.wait()

        file_stack.append(resolved_path)
        frames = self._get_frame_stack()
        if frames and line is not None:
            frames[-1].line = line
        frames.append(_ExecFrame(f"<module {candidate.stem}>", candidate.name, None))
        prev_mod_depth = self._get_module_depth()
        self._tls.module_depth = prev_mod_depth + 1
        try:
            source = candidate.read_text(encoding="utf-8-sig")
            tokens = Lexer(source).tokenize()
            program = Parser(tokens).parse()
            mod_env = Environment(
                parent=self.builtins_env, protected_parent=self.builtins_env
            )
            private_names: set[str] = set()
            for stmt in program.statements:
                before_keys = set(mod_env.cells.keys()) if getattr(stmt, "is_locked", False) else None
                self.exec_stmt(stmt, mod_env)
                if before_keys is not None:
                    for added in set(mod_env.cells.keys()) - before_keys:
                        private_names.add(added)
                    if isinstance(stmt, (VarDecl, PositionDecl, CravePositionDecl, RoleDecl, ContractDecl, TabooDecl, VowDecl)):
                        private_names.add(stmt.name)
                    elif isinstance(stmt, FromInviteStmt):
                        for _, bname in stmt.items:
                            private_names.add(bname)
            exports = {
                k: cell.value for k, cell in mod_env.cells.items() if k not in private_names
            }
            module_obj = LustModule(
                name=candidate.stem,
                exports=exports,
                source=str(candidate.name),
                cells=mod_env.cells,
                private_names=private_names,
            )
            with self._module_lock:
                self._module_cache[resolved] = module_obj
            return module_obj
        except (OSError, UnicodeDecodeError) as err:
            raise ModuleInviteError(f"모듈 읽기 실패 ('{raw_path}'): {err}", line)
        finally:
            self._tls.module_depth = prev_mod_depth
            frames.pop()
            file_stack.pop()
            with self._module_lock:
                self._loading_modules.pop(resolved, None)
                my_done_evt.set()

    # --- 실행 진입점 ---

    def run(
        self,
        source: str,
        check_leaks: bool = True,
        file_path: Optional[Path] = None,
    ) -> None:
        self.exit_code: Optional[int] = None
        if file_path is not None:
            resolved = file_path.resolve()
            if self.main_script_path is None:
                self.main_script_path = str(resolved)
            self._file_stack.append(resolved)
            file_label = resolved.name
        else:
            file_label = "<main>"
        frames = self._get_frame_stack()
        frames.append(_ExecFrame("<main>", file_label, None))
        try:
            tokens = Lexer(source).tokenize()
            program = Parser(tokens).parse()
            for stmt in program.statements:
                self.exec_stmt(stmt, self.global_env)
        except _DismissSignal as sig:
            self.exit_code = sig.code
        except _ClimaxSignal:
            raise self._attach_error_context(
                LustRuntimeError("'climax'는 함수(position/one_night) 내부에서만 사용할 수 있습니다.")
            ) from None
        except (_SafewordSignal, _DeeperSignal):
            raise self._attach_error_context(
                LustRuntimeError("'safeword'/'deeper'는 반복문(thrust/caress) 내부에서만 사용할 수 있습니다.")
            ) from None
        except RecursionError:
            raise self._attach_error_context(
                OverstimulatedError("호출 또는 표현식 중첩 깊이가 한도를 초과했습니다.")
            ) from None
        except LustRuntimeError as exc:
            self._attach_error_context(exc)
            raise
        finally:
            frames.pop()
            if file_path is not None:
                self._file_stack.pop()

        if check_leaks and (self.exit_code is None or self.exit_code == 0):
            leaks = self.heap.leaked_count()
            if leaks > 0:
                self._emit_warning(
                    "StickyLeakWarning",
                    f"drain이나 maid 호출 없이 방치된 힙 메모리 블록이 {leaks}개 남아 있습니다.",
                )

    def exec_block(
        self, stmts: List[Any], parent_env: Environment, reuse_env: bool = False
    ) -> None:
        env = parent_env if reuse_env else Environment(parent=parent_env)
        for idx, stmt in enumerate(stmts):
            try:
                self.exec_stmt(stmt, env)
            except _ClimaxSignal as sig:
                if isinstance(stmt, ClimaxStmt) and idx < len(stmts) - 1:
                    next_line = getattr(stmts[idx + 1], "line", stmt.line)
                    raise PrematureClimaxError(
                        f"로직이 끝나지 않았는데 너무 일찍 climax를 호출했습니다 "
                        f"(line {next_line} 이후 도달 불가).",
                        stmt.line,
                    )
                raise sig

    @staticmethod
    def _param_arity(params: List[ParamSpec]) -> Tuple[int, Optional[int]]:
        min_req = sum(
            1 for p in params if not p.has_default and not p.is_variadic and not p.is_kw_variadic
        )
        has_var = any(p.is_variadic for p in params)
        reg_count = sum(1 for p in params if not p.is_variadic and not p.is_kw_variadic)
        max_allowed = None if has_var else reg_count
        return min_req, max_allowed

    def _check_arity(
        self,
        fn_label: str,
        params: List[ParamSpec],
        args: List[Any],
        line: Optional[int],
        kwargs: Optional[Dict[str, Any]] = None,
    ) -> None:
        if not kwargs:
            min_req, max_allowed = self._param_arity(params)
            if len(args) < min_req:
                if max_allowed == min_req:
                    raise LustTypeError(
                        f"'{fn_label}'은(는) {min_req}개의 인자가 필요하지만 {len(args)}개가 전달되었습니다.",
                        line,
                    )
                raise LustTypeError(
                    f"'{fn_label}'은(는) 최소 {min_req}개의 인자가 필요하지만 {len(args)}개가 전달되었습니다.",
                    line,
                )
            if max_allowed is not None and len(args) > max_allowed:
                if max_allowed == min_req:
                    raise LustTypeError(
                        f"'{fn_label}'은(는) {max_allowed}개의 인자가 필요하지만 {len(args)}개가 전달되었습니다.",
                        line,
                    )
                raise LustTypeError(
                    f"'{fn_label}'은(는) 최대 {max_allowed}개의 인자만 받을 수 있지만 {len(args)}개가 전달되었습니다.",
                    line,
                )
            return

        regular_params = [p for p in params if not p.is_variadic and not p.is_kw_variadic]
        has_var = any(p.is_variadic for p in params)
        has_kw = any(p.is_kw_variadic for p in params)
        if not has_var and len(args) > len(regular_params):
            raise LustTypeError(
                f"'{fn_label}'은(는) 최대 {len(regular_params)}개의 위치 인자만 받을 수 있지만 {len(args)}개가 전달되었습니다.",
                line,
            )
        reg_names = {p.name for p in regular_params}
        pos_bound = {regular_params[i].name for i in range(min(len(args), len(regular_params)))}
        for k in kwargs:
            if k in reg_names:
                if k in pos_bound:
                    raise LustTypeError(
                        f"'{fn_label}'의 매개변수 '{k}'에 위치 인자와 키워드 인자가 동시에 전달되었습니다.",
                        line,
                    )
            elif not has_kw:
                raise LustTypeError(
                    f"'{fn_label}'은(는) 알 수 없는 키워드 인자 '{k}'를 받을 수 없습니다.",
                    line,
                )
        for p in regular_params:
            if p.name not in pos_bound and p.name not in kwargs and not p.has_default:
                raise LustTypeError(
                    f"'{fn_label}'의 필수 인자 '{p.name}'가 전달되지 않았습니다.",
                    line,
                )

    def _bind_param_values(
        self,
        params: List[ParamSpec],
        args: List[Any],
        call_env: Environment,
        line: Optional[int],
        kwargs: Optional[Dict[str, Any]] = None,
    ) -> None:
        kw = kwargs or {}
        regular_params = [p for p in params if not p.is_variadic and not p.is_kw_variadic]
        reg_names = {p.name for p in regular_params}
        extra_kw = LustDict()
        for k, v in kw.items():
            if k not in reg_names:
                extra_kw[k] = v

        regular_idx = 0
        for p in params:
            if p.is_variadic:
                rest_vals = LustList(args[regular_idx:])
                call_env.define(p.name, rest_vals, is_const=False, line=line)
                continue
            if p.is_kw_variadic:
                call_env.define(p.name, extra_kw, is_const=False, line=line)
                continue
            if regular_idx < len(args):
                val = args[regular_idx]
            elif p.name in kw:
                val = kw[p.name]
            else:
                val = self.eval_expr(p.default, call_env)
            call_env.define(p.name, val, is_const=False, line=line)
            regular_idx += 1

    def _bind_params(
        self,
        fn_label: str,
        params: List[ParamSpec],
        args: List[Any],
        call_env: Environment,
        line: Optional[int],
        kwargs: Optional[Dict[str, Any]] = None,
    ) -> None:
        self._check_arity(fn_label, params, args, line, kwargs=kwargs)
        self._bind_param_values(params, args, call_env, line, kwargs=kwargs)

    @staticmethod
    def _lookup_protocol_method(inst: LustInstance, name: str) -> Optional[RoleMethod]:
        m = inst.role.find_method(name)
        if (
            m is not None
            and m.visibility == "exposed"
            and not m.fn.is_async
            and not m.fn.is_generator
        ):
            return m
        return None

    def _eval_in(self, left: Any, right: Any, line: int) -> bool:
        if isinstance(right, LustInstance):
            op_m = self._lookup_protocol_method(right, "op_contains")
            if op_m is not None:
                return is_truthy(self.call_function(BoundMethod(right, op_m), [left], line))
            raise LustTypeError(
                f"'{right.role.name}' 인스턴스는 op_contains() 메서드를 구현하지 않아 'in' 연산을 사용할 수 없습니다.",
                line,
            )
        if isinstance(right, list):
            return any(_lust_equal(x, left) for x in list(right))
        if isinstance(right, (LustDict, dict)):
            try:
                k = ensure_dict_key(left, line)
            except TabooKeyError:
                return False
            return k in right
        if isinstance(right, LustSet):
            return left in right
        if isinstance(right, str):
            if not isinstance(left, str):
                raise LustTypeError(
                    "문자열 대상 'in' 연산의 왼쪽 피연산자는 문자열(String)이어야 합니다.",
                    line,
                )
            return left in right
        if isinstance(right, LustBytes):
            if _is_int(left):
                if not (0 <= left <= 255):
                    return False
                return left in right._data
            if isinstance(left, LustBytes):
                return left._data in right._data
            raise LustTypeError(
                "Bytes 대상 'in' 연산의 왼쪽 피연산자는 0~255 정수 또는 Bytes여야 합니다.",
                line,
            )
        if isinstance(right, LustVow):
            return isinstance(left, LustVowMember) and left.vow is right
        raise LustTypeError(
            f"'in' 연산은 리스트, 딕셔너리, 집합(Set), 문자열, Bytes, Vow 또는 op_contains를 구현한 role에만 사용할 수 있습니다 (전달: {lust_type_name(right)}).",
            line,
        )

    def _iter_to_list(self, seq: Any, label: str, line: Optional[int]) -> List[Any]:
        if isinstance(seq, list):
            return list(seq)
        if isinstance(seq, LustSet):
            return list(seq.to_list())
        if isinstance(seq, LustFlow):
            return list(seq.collect(line=line))
        if isinstance(seq, LustBytes):
            return list(seq._data)
        if isinstance(seq, LustVow):
            return list(seq._member_list)
        if isinstance(seq, LustInstance):
            m = self._lookup_protocol_method(seq, "caress_flow")
            if m is not None:
                res = self.call_function(BoundMethod(seq, m), [], line)
                if isinstance(res, LustInstance):
                    raise LustTypeError(
                        f"'{seq.role.name}.caress_flow()'는 Flow, List, Set, Bytes 또는 Vow를 반환해야 합니다.",
                        line,
                    )
                return self._iter_to_list(res, label, line)
        raise LustTypeError(
            f"{label} 대상은 리스트, 집합(Set), Flow, Bytes, Vow 또는 caress_flow()를 구현한 role여야 합니다.",
            line,
        )

    def _eval_call_args(
        self, arg_nodes: List[Any], env: Environment
    ) -> Tuple[List[Any], Dict[str, Any]]:
        pos_args: List[Any] = []
        kw_args: Dict[str, Any] = {}
        for arg in arg_nodes:
            if isinstance(arg, SpreadExpr):
                seq = self.eval_expr(arg.expr, env)
                pos_args.extend(self._iter_to_list(seq, "호출 스프레드(*)", arg.line))
            elif isinstance(arg, KeywordArg):
                if arg.name in kw_args:
                    raise LustTypeError(
                        f"키워드 인자 '{arg.name}'가 중복 전달되었습니다.", arg.line
                    )
                kw_args[arg.name] = self.eval_expr(arg.value, env)
            elif isinstance(arg, KwSpreadArg):
                mapping = self.eval_expr(arg.expr, env)
                if not isinstance(mapping, (LustDict, dict)):
                    raise LustTypeError(
                        "키워드 스프레드(**) 대상은 딕셔너리여야 합니다.", arg.line
                    )
                for k, v in mapping.items():
                    if not isinstance(k, str):
                        raise LustTypeError(
                            f"키워드 스프레드(**) 딕셔너리의 키는 문자열(String)이어야 합니다 (전달: {lust_type_name(k)}).",
                            arg.line,
                        )
                    if k in kw_args:
                        raise LustTypeError(
                            f"키워드 인자 '{k}'가 중복 전달되었습니다.", arg.line
                        )
                    kw_args[k] = v
            else:
                pos_args.append(self.eval_expr(arg, env))
        return pos_args, kw_args

    def _eval_fits_target(self, val: Any, target: Any, env: Environment, line: int) -> bool:
        if isinstance(target, LiteralExpr) and target.value is None:
            return val is None
        if isinstance(target, VarExpr) and target.name in BUILTIN_TYPE_CHECKS:
            try:
                shadow = env.get(target.name, line)
            except LustNameError:
                return BUILTIN_TYPE_CHECKS[target.name](val)
            if isinstance(shadow, LustRole):
                return isinstance(val, LustInstance) and val.role.is_sub_of(shadow)
            if isinstance(shadow, LustContract):
                return isinstance(val, LustInstance) and any(
                    shadow in cls.contracts for cls in val.role.lineage()
                )
            if isinstance(shadow, LustTabooType):
                return isinstance(val, LustScar) and val.matches_type(shadow)
            if isinstance(shadow, LustVow):
                return isinstance(val, LustVowMember) and val.vow is shadow
            return BUILTIN_TYPE_CHECKS[target.name](val)
        if isinstance(target, VarExpr) and target.name in RUNTIME_ERROR_TYPES:
            try:
                shadow = env.get(target.name, line)
            except LustNameError:
                return isinstance(val, LustScar) and val.matches_type(
                    RUNTIME_ERROR_TYPES[target.name]
                )
            if isinstance(shadow, LustTabooType):
                return isinstance(val, LustScar) and val.matches_type(shadow)
            if isinstance(shadow, LustRole):
                return isinstance(val, LustInstance) and val.role.is_sub_of(shadow)
            if isinstance(shadow, LustContract):
                return isinstance(val, LustInstance) and any(
                    shadow in cls.contracts for cls in val.role.lineage()
                )
            if isinstance(shadow, LustVow):
                return isinstance(val, LustVowMember) and val.vow is shadow
            return isinstance(val, LustScar) and val.matches_type(
                RUNTIME_ERROR_TYPES[target.name]
            )
        target_val = self.eval_expr(target, env)
        if isinstance(target_val, LustRole):
            return isinstance(val, LustInstance) and val.role.is_sub_of(target_val)
        if isinstance(target_val, LustContract):
            return isinstance(val, LustInstance) and any(
                target_val in cls.contracts for cls in val.role.lineage()
            )
        if isinstance(target_val, LustTabooType):
            return isinstance(val, LustScar) and val.matches_type(target_val)
        if isinstance(target_val, LustVow):
            return isinstance(val, LustVowMember) and val.vow is target_val
        raise LustTypeError(
            "fits 오른쪽에는 내장 타입명(Number, String, Bytes, Set, Flow, Vow, Error 등), 예외 타입, dry, role, contract, vow 또는 taboo만 올 수 있습니다.",
            line,
        )

    def _match_pattern(
        self, val: Any, pat: Any, bindings: Dict[str, Any], env: Environment
    ) -> bool:
        if isinstance(pat, MatchWildcard):
            return True
        if isinstance(pat, MatchBind):
            bindings[pat.name] = val
            return True
        if isinstance(pat, MatchLiteral):
            return _lust_equal(val, pat.value)
        if isinstance(pat, MatchValueExpr):
            expected = self.eval_expr(pat.expr, env)
            return _lust_equal(val, expected)
        if isinstance(pat, MatchListPattern):
            if not isinstance(val, list):
                return False
            star_idx = next(
                (i for i, item in enumerate(pat.items) if isinstance(item, MatchStar)), None
            )
            if star_idx is None:
                if len(val) != len(pat.items):
                    return False
                for sub_pat, elem in zip(pat.items, val):
                    if not self._match_pattern(elem, sub_pat, bindings, env):
                        return False
                return True
            before = star_idx
            after = len(pat.items) - star_idx - 1
            if len(val) < before + after:
                return False
            for i in range(before):
                if not self._match_pattern(val[i], pat.items[i], bindings, env):
                    return False
            mid_end = len(val) - after if after > 0 else len(val)
            star_pat: MatchStar = pat.items[star_idx]
            if star_pat.name is not None:
                bindings[star_pat.name] = LustList(val[before:mid_end])
            for offset in range(after):
                if not self._match_pattern(
                    val[mid_end + offset], pat.items[star_idx + 1 + offset], bindings, env
                ):
                    return False
            return True
        if isinstance(pat, MatchDictPattern):
            if not isinstance(val, (LustDict, dict)):
                return False
            for k, sub_pat in pat.entries:
                if k not in val:
                    return False
                if not self._match_pattern(val[k], sub_pat, bindings, env):
                    return False
            return True
        return False

    def _match_scene_branch(
        self, subject: Any, branch: SceneBranch, env: Environment
    ) -> Optional[Environment]:
        bindings: Dict[str, Any] = {}
        matched = False
        if branch.kind == "values":
            for val_expr in branch.values:
                if _lust_equal(subject, self.eval_expr(val_expr, env)):
                    matched = True
                    break
        elif branch.kind == "fits":
            if self._eval_fits_target(subject, branch.pattern, env, branch.line):
                matched = True
                if branch.bind_name is not None:
                    bindings[branch.bind_name] = subject
        elif branch.kind == "wildcard":
            matched = True
            if branch.bind_name is not None:
                bindings[branch.bind_name] = subject
        elif branch.kind in ("list", "dict"):
            matched = self._match_pattern(subject, branch.pattern, bindings, env)

        if not matched:
            return None
        branch_env = Environment(parent=env)
        for bname, bval in bindings.items():
            branch_env.define(bname, bval, is_const=False, line=branch.line)
        if branch.guard is not None:
            if not is_truthy(self.eval_expr(branch.guard, branch_env)):
                return None
        return branch_env

    def _enter_embrace(self, res: Any, line: int) -> Tuple[Any, Callable[[], None]]:
        if isinstance(res, LustCuffs):
            res.tie_up()
            def _exit_cuffs() -> None:
                res.untie()
            return res, _exit_cuffs
        if isinstance(res, HeapPointer):
            def _exit_heap() -> None:
                with res.heap._lock:
                    if res.address in res.heap._memory:
                        del res.heap._memory[res.address]
                        res.heap._freed.add(res.address)
            return res, _exit_heap
        if isinstance(res, LustFlow):
            return res, res.close
        if isinstance(res, LustPipe):
            return res, res.close
        if isinstance(res, LustTrystServer):
            return res, res.stop
        if isinstance(res, LustInstance):
            leave_m = self._lookup_protocol_method(res, "leave_embrace")
            if leave_m is None:
                raise LustTypeError(
                    f"'{res.role.name}' role은 exposed position leave_embrace() 메서드를 구현해야 embrace에서 사용할 수 있습니다.",
                    line,
                )
            enter_m = self._lookup_protocol_method(res, "enter_embrace")
            bound_val: Any = res
            if enter_m is not None:
                entered = self.call_function(BoundMethod(res, enter_m), [], line)
                if entered is not None:
                    bound_val = entered
            def _exit_inst() -> None:
                self.call_function(BoundMethod(res, leave_m), [], line)
            return bound_val, _exit_inst
        raise LustTypeError(
            f"embrace는 cuffs, 힙 포인터, Flow, Pipe, Server 또는 leave_embrace()를 구현한 role에만 사용할 수 있습니다 (전달: {lust_type_name(res)}).",
            line,
        )

    @staticmethod
    def _split_decorators(decs: List[Any]) -> Tuple[List[str], List[DecoratorSpec]]:
        builtin_names: List[str] = []
        custom_decs: List[DecoratorSpec] = []
        for d in decs:
            if isinstance(d, str):
                builtin_names.append(d)
            elif isinstance(d, DecoratorSpec):
                if d.builtin_name is not None:
                    builtin_names.append(d.builtin_name)
                else:
                    custom_decs.append(d)
        return builtin_names, custom_decs

    def _apply_custom_decorators(
        self, base_fn: Any, custom_decs: List[DecoratorSpec], env: Environment
    ) -> Any:
        result = base_fn
        for dec in reversed(custom_decs):
            dec_callable = self.eval_expr(dec.expr, env)
            result = self.call_function(dec_callable, [result], dec.line)
        return result

    def _define_destruct(
        self, pattern: Any, val: Any, is_const: bool, env: Environment, line: int
    ) -> None:
        if isinstance(pattern, str):
            env.define(pattern, val, is_const=is_const, line=line)
            return
        if isinstance(pattern, DestructListPattern):
            if not isinstance(val, list):
                raise LustTypeError("리스트 구조 분해의 우변은 리스트여야 합니다.", line)
            star_idx = next((i for i, (is_s, _) in enumerate(pattern.items) if is_s), None)
            if star_idx is None:
                if len(val) != len(pattern.items):
                    raise LustRuntimeError(
                        f"구조 분해 요소 개수가 일치하지 않습니다 (필요: {len(pattern.items)}개, 실제: {len(val)}개).",
                        line,
                    )
                for (_, sub_target), elem in zip(pattern.items, val):
                    self._define_destruct(sub_target, elem, is_const, env, line)
                return
            before = star_idx
            after = len(pattern.items) - star_idx - 1
            if len(val) < before + after:
                raise LustRuntimeError(
                    f"구조 분해 요소가 부족합니다 (최소 {before + after}개 필요, 실제: {len(val)}개).",
                    line,
                )
            for i in range(before):
                self._define_destruct(pattern.items[i][1], val[i], is_const, env, line)
            mid_end = len(val) - after if after > 0 else len(val)
            self._define_destruct(
                pattern.items[star_idx][1], LustList(val[before:mid_end]), is_const, env, line
            )
            for offset in range(after):
                self._define_destruct(
                    pattern.items[star_idx + 1 + offset][1],
                    val[mid_end + offset],
                    is_const,
                    env,
                    line,
                )
            return
        if isinstance(pattern, DestructDictPattern):
            if not isinstance(val, (LustDict, dict)):
                raise LustTypeError("딕셔너리 구조 분해의 우변은 딕셔너리여야 합니다.", line)
            for entry in pattern.entries:
                if entry.key in val:
                    elem = val[entry.key]
                elif entry.has_default:
                    elem = self.eval_expr(entry.default, env)
                else:
                    raise HardLimitError(
                        f"존재하지 않는 키 '{entry.key}' — 하드 리밋에 손을 댔습니다.",
                        entry.line,
                    )
                self._define_destruct(entry.target, elem, is_const, env, entry.line)
            return
        raise LustRuntimeError("알 수 없는 구조 분해 패턴입니다.", line)

    def _assign_single_target(self, target: Any, val: Any, env: Environment, line: int) -> None:
        if isinstance(target, VarExpr):
            env.assign(target.name, val, line)
        elif isinstance(target, YankExpr):
            self._require_raw("yank()", line)
            ptr = self.eval_expr(target.ptr_expr, env)
            if not isinstance(ptr, (VarPointer, HeapPointer)):
                raise BarebackSegfault("포인터가 아닌 값에 yank 대입을 시도했습니다.", line)
            ptr.write(val, line)
        elif isinstance(target, IndexExpr):
            container = self.eval_expr(target.obj, env)
            idx = self.eval_expr(target.index, env)
            if isinstance(container, list):
                if not _is_int(idx):
                    raise LustTypeError("리스트의 정수 인덱스에만 대입할 수 있습니다.", line)
                if isinstance(container, LustList):
                    with container._lock:
                        container.ensure_uncollared(line)
                        try:
                            container[idx] = val
                        except (IndexError, OverflowError):
                            raise TooDeepError(
                                f"너무 깊게 찔러서 인덱스를 벗어났습니다: {idx} (현재 깊이: {len(container)})",
                                line,
                            )
                else:
                    try:
                        container[idx] = val
                    except (IndexError, OverflowError):
                        raise TooDeepError(
                            f"너무 깊게 찔러서 인덱스를 벗어났습니다: {idx} (현재 깊이: {len(container)})",
                            line,
                        )
            elif isinstance(container, (LustDict, dict)):
                key = ensure_dict_key(idx, line)
                if isinstance(container, LustDict):
                    with container._lock:
                        container.ensure_uncollared(line)
                        container[key] = val
                else:
                    container[key] = val
            elif isinstance(container, LustInstance):
                op_m = self._lookup_protocol_method(container, "op_set_index")
                if op_m is not None:
                    self.call_function(BoundMethod(container, op_m), [idx, val], line)
                else:
                    raise LustTypeError(
                        f"'{container.role.name}' 인스턴스는 op_set_index()를 구현하지 않아 인덱스 대입을 할 수 없습니다.",
                        line,
                    )
            else:
                raise LustTypeError("리스트, 딕셔너리 또는 op_set_index를 구현한 role 인덱스에만 대입할 수 있습니다.", line)
        elif isinstance(target, MemberExpr):
            obj = self.eval_expr(target.obj, env)
            if isinstance(obj, LustInstance):
                obj.set_field(target.attr, val, self._current_class(), line)
            elif isinstance(obj, LustRole):
                obj.set_static_field(target.attr, val, self._current_class(), line)
            else:
                raise LustTypeError("role 또는 인스턴스의 필드에만 대입할 수 있습니다.", line)
        else:
            raise LustRuntimeError("대입할 수 없는 대상입니다.", line)

    def _assign_destruct(self, pattern: DestructListPattern, val: Any, env: Environment, line: int) -> None:
        if not isinstance(val, list):
            raise LustTypeError("구조 분해 대입의 우변은 리스트여야 합니다.", line)
        star_idx = next((i for i, (is_s, _) in enumerate(pattern.items) if is_s), None)
        if star_idx is None:
            if len(val) != len(pattern.items):
                raise LustRuntimeError(
                    f"구조 분해 요소 개수가 일치하지 않습니다 (필요: {len(pattern.items)}개, 실제: {len(val)}개).",
                    line,
                )
            for (_, sub_target), elem in zip(pattern.items, val):
                if isinstance(sub_target, DestructListPattern):
                    self._assign_destruct(sub_target, elem, env, line)
                else:
                    self._assign_single_target(sub_target, elem, env, line)
            return
        before = star_idx
        after = len(pattern.items) - star_idx - 1
        if len(val) < before + after:
            raise LustRuntimeError(
                f"구조 분해 요소가 부족합니다 (최소 {before + after}개 필요, 실제: {len(val)}개).",
                line,
            )
        for i in range(before):
            sub_target = pattern.items[i][1]
            if isinstance(sub_target, DestructListPattern):
                self._assign_destruct(sub_target, val[i], env, line)
            else:
                self._assign_single_target(sub_target, val[i], env, line)
        mid_end = len(val) - after if after > 0 else len(val)
        self._assign_single_target(
            pattern.items[star_idx][1], LustList(val[before:mid_end]), env, line
        )
        for offset in range(after):
            sub_target = pattern.items[star_idx + 1 + offset][1]
            elem = val[mid_end + offset]
            if isinstance(sub_target, DestructListPattern):
                self._assign_destruct(sub_target, elem, env, line)
            else:
                self._assign_single_target(sub_target, elem, env, line)

    def exec_stmt(self, stmt: Any, env: Environment) -> None:
        if isinstance(stmt, ForeplayStmt):
            try:
                self.exec_block(stmt.body, env)
            finally:
                if not stmt.has_aftercare:
                    self._emit_warning(
                        "NoAftercareWarning",
                        "foreplay 블록 끝에 aftercare가 누락되었습니다. 끝났으면 뒤처리까지 확실히 하세요.",
                    )
            return

        if isinstance(stmt, InviteStmt):
            mod = self._load_module(stmt.module_path, stmt.line)
            bind_name = stmt.alias or mod.name
            if not bind_name.isidentifier() or bind_name in KEYWORDS:
                raise ModuleInviteError(
                    f"모듈 이름 '{bind_name}'을(를) 식별자로 바인딩할 수 없습니다. 'as 별칭'을 지정하세요.",
                    stmt.line,
                )
            env.define(bind_name, mod, is_const=True, line=stmt.line)
            return

        if isinstance(stmt, FromInviteStmt):
            mod = self._load_module(stmt.module_path, stmt.line)
            for orig_name, bind_name in stmt.items:
                if mod.is_private(orig_name):
                    raise BoundaryViolationError(
                        f"모듈 '{mod.name}'의 비공개(locked) 멤버 '{orig_name}'는 외부에서 invite할 수 없습니다.",
                        stmt.line,
                    )
                if not mod.has_attr(orig_name):
                    raise ModuleInviteError(
                        f"모듈 '{mod.name}'에서 '{orig_name}' 멤버를 찾을 수 없습니다.",
                        stmt.line,
                    )
                env.define(bind_name, mod.get_attr(orig_name, stmt.line), is_const=True, line=stmt.line)
            return

        if isinstance(stmt, VarDecl):
            val = self.eval_expr(stmt.init, env)
            env.define(stmt.name, val, is_const=stmt.is_const, line=stmt.line)
            return

        if isinstance(stmt, DestructVarDecl):
            val = self.eval_expr(stmt.value, env)
            self._define_destruct(stmt.pattern, val, stmt.is_const, env, stmt.line)
            return

        if isinstance(stmt, AssignStmt):
            val = self.eval_expr(stmt.value, env)
            self._assign_single_target(stmt.target, val, env, stmt.line)
            return

        if isinstance(stmt, DestructAssignStmt):
            val = self.eval_expr(stmt.value, env)
            self._assign_destruct(stmt.pattern, val, env, stmt.line)
            return

        if isinstance(stmt, CompoundAssignStmt):
            if isinstance(stmt.target, VarExpr):
                prop = env.resolve_bound_property(stmt.target.name, stmt.line)
                if prop is not None:
                    inst, getter, setter = prop
                    if getter is None or inst._interpreter is None:
                        raise LustRuntimeError(
                            f"'{inst.role.name}.{stmt.target.name}'에 @getter가 없어 복합 대입을 읽을 수 없습니다.",
                            stmt.line,
                        )
                    if setter is None:
                        raise ChastityViolationError(
                            f"읽기 전용 @getter 속성 '{inst.role.name}.{stmt.target.name}'에는 값을 대입할 수 없습니다.",
                            stmt.line,
                        )
                    cur = self.call_function(BoundMethod(inst, getter), [], stmt.line)
                    if stmt.op == "??":
                        if cur is None:
                            rhs = self.eval_expr(stmt.value, env)
                            self.call_function(BoundMethod(inst, setter), [rhs], stmt.line)
                    else:
                        rhs = self.eval_expr(stmt.value, env)
                        self.call_function(
                            BoundMethod(inst, setter),
                            [self._eval_binary(stmt.op, cur, rhs, stmt.line)],
                            stmt.line,
                        )
                    return
                cell = env.resolve_cell(stmt.target.name, stmt.line)
                if cell.is_const:
                    raise ChastityViolationError(
                        f"잠겨 있는 상수 '{stmt.target.name}'에 억지로 손을 댔습니다.",
                        stmt.line,
                    )
                if stmt.op == "??":
                    if cell.value is None:
                        cell.value = self.eval_expr(stmt.value, env)
                else:
                    rhs = self.eval_expr(stmt.value, env)
                    cell.value = self._eval_binary(stmt.op, cell.value, rhs, stmt.line)
            elif isinstance(stmt.target, YankExpr):
                self._require_raw("yank()", stmt.line)
                ptr = self.eval_expr(stmt.target.ptr_expr, env)
                if not isinstance(ptr, (VarPointer, HeapPointer)):
                    raise BarebackSegfault("포인터가 아닌 값에 yank 복합 대입을 시도했습니다.", stmt.line)
                cur = ptr.read(stmt.line)
                if stmt.op == "??":
                    if cur is None:
                        ptr.write(self.eval_expr(stmt.value, env), stmt.line)
                else:
                    rhs = self.eval_expr(stmt.value, env)
                    ptr.write(self._eval_binary(stmt.op, cur, rhs, stmt.line), stmt.line)
            elif isinstance(stmt.target, IndexExpr):
                container = self.eval_expr(stmt.target.obj, env)
                idx = self.eval_expr(stmt.target.index, env)
                if isinstance(container, list):
                    if isinstance(container, LustList):
                        container.ensure_uncollared(stmt.line)
                    if not _is_int(idx):
                        raise LustTypeError("리스트의 정수 인덱스에만 대입할 수 있습니다.", stmt.line)
                    try:
                        cur = container[idx]
                    except (IndexError, OverflowError):
                        raise TooDeepError(
                            f"너무 깊게 찔러서 인덱스를 벗어났습니다: {idx} (현재 깊이: {len(container)})",
                            stmt.line,
                        )
                    if stmt.op == "??":
                        if cur is not None:
                            return
                        new_val = self.eval_expr(stmt.value, env)
                    else:
                        rhs = self.eval_expr(stmt.value, env)
                        new_val = self._eval_binary(stmt.op, cur, rhs, stmt.line)
                    if isinstance(container, LustList):
                        with container._lock:
                            container.ensure_uncollared(stmt.line)
                            try:
                                container[idx] = new_val
                            except (IndexError, OverflowError):
                                raise TooDeepError(
                                    f"너무 깊게 찔러서 인덱스를 벗어났습니다: {idx} (현재 깊이: {len(container)})",
                                    stmt.line,
                                )
                    else:
                        try:
                            container[idx] = new_val
                        except (IndexError, OverflowError):
                            raise TooDeepError(
                                f"너무 깊게 찔러서 인덱스를 벗어났습니다: {idx} (현재 깊이: {len(container)})",
                                stmt.line,
                            )
                elif isinstance(container, (LustDict, dict)):
                    if isinstance(container, LustDict):
                        container.ensure_uncollared(stmt.line)
                    key = ensure_dict_key(idx, stmt.line)
                    if key not in container:
                        raise HardLimitError(
                            f"존재하지 않는 키 '{format_lust_value(key)}' — 하드 리밋에 손을 댔습니다.",
                            stmt.line,
                        )
                    cur = container[key]
                    if stmt.op == "??":
                        if cur is not None:
                            return
                        new_val = self.eval_expr(stmt.value, env)
                    else:
                        rhs = self.eval_expr(stmt.value, env)
                        new_val = self._eval_binary(stmt.op, cur, rhs, stmt.line)
                    if isinstance(container, LustDict):
                        with container._lock:
                            container.ensure_uncollared(stmt.line)
                            if key not in container:
                                raise HardLimitError(
                                    f"존재하지 않는 키 '{format_lust_value(key)}' — 하드 리밋에 손을 댔습니다.",
                                    stmt.line,
                                )
                            container[key] = new_val
                    else:
                        if key not in container:
                            raise HardLimitError(
                                f"존재하지 않는 키 '{format_lust_value(key)}' — 하드 리밋에 손을 댔습니다.",
                                stmt.line,
                            )
                        container[key] = new_val
                elif isinstance(container, LustInstance):
                    get_m = self._lookup_protocol_method(container, "op_index")
                    set_m = self._lookup_protocol_method(container, "op_set_index")
                    if get_m is None or set_m is None:
                        raise LustTypeError(
                            f"'{container.role.name}' 인스턴스는 op_index/op_set_index를 구현해야 인덱스 복합 대입이 가능합니다.",
                            stmt.line,
                        )
                    cur = self.call_function(BoundMethod(container, get_m), [idx], stmt.line)
                    if stmt.op == "??":
                        if cur is not None:
                            return
                        new_val = self.eval_expr(stmt.value, env)
                    else:
                        rhs = self.eval_expr(stmt.value, env)
                        new_val = self._eval_binary(stmt.op, cur, rhs, stmt.line)
                    self.call_function(BoundMethod(container, set_m), [idx, new_val], stmt.line)
                else:
                    raise LustTypeError("복합 대입은 리스트 또는 딕셔너리 요소에만 가능합니다.", stmt.line)
            elif isinstance(stmt.target, MemberExpr):
                obj = self.eval_expr(stmt.target.obj, env)
                if isinstance(obj, LustInstance):
                    cur = obj.get_attr(stmt.target.attr, self._current_class(), stmt.line)
                    if stmt.op == "??":
                        if cur is None:
                            rhs = self.eval_expr(stmt.value, env)
                            obj.set_field(stmt.target.attr, rhs, self._current_class(), stmt.line)
                    else:
                        rhs = self.eval_expr(stmt.value, env)
                        obj.set_field(
                            stmt.target.attr,
                            self._eval_binary(stmt.op, cur, rhs, stmt.line),
                            self._current_class(),
                            stmt.line,
                        )
                elif isinstance(obj, LustRole):
                    cur = obj.get_static_attr(stmt.target.attr, self._current_class(), stmt.line)
                    if stmt.op == "??":
                        if cur is None:
                            rhs = self.eval_expr(stmt.value, env)
                            obj.set_static_field(
                                stmt.target.attr, rhs, self._current_class(), stmt.line
                            )
                    else:
                        rhs = self.eval_expr(stmt.value, env)
                        obj.set_static_field(
                            stmt.target.attr,
                            self._eval_binary(stmt.op, cur, rhs, stmt.line),
                            self._current_class(),
                            stmt.line,
                        )
                else:
                    raise LustTypeError("role 또는 인스턴스의 필드에만 복합 대입을 적용할 수 있습니다.", stmt.line)
            return

        if isinstance(stmt, PostfixMutateStmt):
            delta = 1 if stmt.op == "harder" else -1
            if isinstance(stmt.target, VarExpr):
                cur = env.get(stmt.target.name, stmt.line)
                if not _is_number(cur):
                    raise LustTypeError(f"'{stmt.op}'는 숫자 변수에만 사용할 수 있습니다.", stmt.line)
                env.assign(stmt.target.name, cur + delta, stmt.line)
            elif isinstance(stmt.target, YankExpr):
                self._require_raw("yank()", stmt.line)
                ptr = self.eval_expr(stmt.target.ptr_expr, env)
                if not isinstance(ptr, (VarPointer, HeapPointer)):
                    raise BarebackSegfault("포인터가 아닌 값에 yank 증감을 시도했습니다.", stmt.line)
                cur = ptr.read(stmt.line)
                if not _is_number(cur):
                    raise LustTypeError(f"'{stmt.op}'는 숫자 값에만 사용할 수 있습니다.", stmt.line)
                ptr.write(cur + delta, stmt.line)
            elif isinstance(stmt.target, MemberExpr):
                obj = self.eval_expr(stmt.target.obj, env)
                if isinstance(obj, LustInstance):
                    cur = obj.get_attr(stmt.target.attr, self._current_class(), stmt.line)
                    if not _is_number(cur):
                        raise LustTypeError(f"'{stmt.op}'는 숫자 필드에만 사용할 수 있습니다.", stmt.line)
                    obj.set_field(stmt.target.attr, cur + delta, self._current_class(), stmt.line)
                elif isinstance(obj, LustRole):
                    cur = obj.get_static_attr(stmt.target.attr, self._current_class(), stmt.line)
                    if not _is_number(cur):
                        raise LustTypeError(f"'{stmt.op}'는 숫자 필드에만 사용할 수 있습니다.", stmt.line)
                    obj.set_static_field(stmt.target.attr, cur + delta, self._current_class(), stmt.line)
                else:
                    raise LustTypeError("role 또는 인스턴스의 필드에만 증감 연산을 적용할 수 있습니다.", stmt.line)
            elif isinstance(stmt.target, IndexExpr):
                container = self.eval_expr(stmt.target.obj, env)
                idx = self.eval_expr(stmt.target.index, env)
                if isinstance(container, list) and _is_int(idx):
                    def _do_list_postfix() -> None:
                        try:
                            cur = container[idx]
                        except (IndexError, OverflowError):
                            raise TooDeepError(
                                f"너무 깊게 찔러서 인덱스를 벗어났습니다: {idx} (현재 깊이: {len(container)})",
                                stmt.line,
                            )
                        if not _is_number(cur):
                            raise LustTypeError(f"'{stmt.op}'는 숫자 요소에만 사용할 수 있습니다.", stmt.line)
                        container[idx] = cur + delta
                    if isinstance(container, LustList):
                        with container._lock:
                            container.ensure_uncollared(stmt.line)
                            _do_list_postfix()
                    else:
                        _do_list_postfix()
                elif isinstance(container, (LustDict, dict)):
                    key = ensure_dict_key(idx, stmt.line)
                    def _do_dict_postfix() -> None:
                        if key not in container:
                            raise HardLimitError(
                                f"존재하지 않는 키 '{format_lust_value(key)}' — 하드 리밋에 손을 댔습니다.",
                                stmt.line,
                            )
                        cur = container[key]
                        if not _is_number(cur):
                            raise LustTypeError(f"'{stmt.op}'는 숫자 값에만 사용할 수 있습니다.", stmt.line)
                        container[key] = cur + delta
                    if isinstance(container, LustDict):
                        with container._lock:
                            container.ensure_uncollared(stmt.line)
                            _do_dict_postfix()
                    else:
                        _do_dict_postfix()
                else:
                    raise LustTypeError("증감 연산은 리스트 또는 딕셔너리 요소에만 가능합니다.", stmt.line)
            return

        if isinstance(stmt, TeaseStmt):
            if is_truthy(self.eval_expr(stmt.condition, env)):
                self.exec_block(stmt.then_body, env)
            elif stmt.else_body is not None:
                self.exec_block(stmt.else_body, env)
            return

        if isinstance(stmt, FantasyStmt):
            subject = self.eval_expr(stmt.subject, env)
            matched = False
            for branch in stmt.scenes:
                branch_env = self._match_scene_branch(subject, branch, env)
                if branch_env is not None:
                    self.exec_block(branch.body, branch_env, reuse_env=True)
                    matched = True
                    break
            if not matched and stmt.default_body is not None:
                self.exec_block(stmt.default_body, env)
            return

        if isinstance(stmt, ThrustStmt):
            iterations = 0
            while is_truthy(self.eval_expr(stmt.condition, env)):
                iterations += 1
                if self.max_thrust_iterations > 0 and iterations > self.max_thrust_iterations:
                    raise IgnoredSafewordException(
                        f"thrust 루프가 {self.max_thrust_iterations}회를 초과하여 강제 중단되었습니다.",
                        stmt.line,
                    )
                try:
                    self.exec_block(stmt.body, env)
                except _DeeperSignal:
                    continue
                except _SafewordSignal:
                    break
            return

        if isinstance(stmt, CaressStmt):
            # RangeExpr가 직접 온 경우 리스트를 생성하지 않고 메모리 O(1) 지연 순회
            if isinstance(stmt.iterable, RangeExpr):
                rng = self._eval_range_obj(stmt.iterable, env, check_limit=False)
                for idx, val in enumerate(rng):
                    iter_env = Environment(parent=env)
                    if stmt.second_var is None:
                        iter_env.define(stmt.first_var, val, is_const=False, line=stmt.line)
                    else:
                        iter_env.define(stmt.first_var, idx, is_const=False, line=stmt.line)
                        iter_env.define(stmt.second_var, val, is_const=False, line=stmt.line)
                    try:
                        self.exec_block(stmt.body, iter_env, reuse_env=True)
                    except _DeeperSignal:
                        continue
                    except _SafewordSignal:
                        break
                return

            target = self.eval_expr(stmt.iterable, env)
            if isinstance(target, LustInstance):
                flow_m = self._lookup_protocol_method(target, "caress_flow")
                if flow_m is not None:
                    target = self.call_function(BoundMethod(target, flow_m), [], stmt.line)
            if isinstance(target, LustFlow):
                idx = 0
                while True:
                    try:
                        val = target.next_item(line=stmt.line)
                    except DryCollectionError:
                        break
                    iter_env = Environment(parent=env)
                    if stmt.second_var is None:
                        iter_env.define(stmt.first_var, val, is_const=False, line=stmt.line)
                    else:
                        iter_env.define(stmt.first_var, idx, is_const=False, line=stmt.line)
                        iter_env.define(stmt.second_var, val, is_const=False, line=stmt.line)
                    idx += 1
                    try:
                        self.exec_block(stmt.body, iter_env, reuse_env=True)
                    except _DeeperSignal:
                        continue
                    except _SafewordSignal:
                        break
                return
            if isinstance(target, LustPipe):
                idx = 0
                while True:
                    try:
                        val = target.recv(_line=stmt.line)
                    except DryCollectionError:
                        break
                    iter_env = Environment(parent=env)
                    if stmt.second_var is None:
                        iter_env.define(stmt.first_var, val, is_const=False, line=stmt.line)
                    else:
                        iter_env.define(stmt.first_var, idx, is_const=False, line=stmt.line)
                        iter_env.define(stmt.second_var, val, is_const=False, line=stmt.line)
                    idx += 1
                    try:
                        self.exec_block(stmt.body, iter_env, reuse_env=True)
                    except _DeeperSignal:
                        continue
                    except _SafewordSignal:
                        break
                return

            if isinstance(target, (LustDict, dict)):
                entries: List[Tuple[Any, ...]] = (
                    [(k,) for k in list(target.keys())]
                    if stmt.second_var is None
                    else [(k, v) for k, v in list(target.items())]
                )
            elif isinstance(target, LustSet):
                seq = target.to_list()
                entries = (
                    [(x,) for x in seq]
                    if stmt.second_var is None
                    else [(i, x) for i, x in enumerate(seq)]
                )
            elif isinstance(target, LustBytes):
                seq = list(target._data)
                entries = (
                    [(x,) for x in seq]
                    if stmt.second_var is None
                    else [(i, x) for i, x in enumerate(seq)]
                )
            elif isinstance(target, LustVow):
                seq = target._member_list
                entries = (
                    [(x,) for x in seq]
                    if stmt.second_var is None
                    else [(i, x) for i, x in enumerate(seq)]
                )
            elif isinstance(target, (list, str)):
                seq = list(target)
                entries = (
                    [(x,) for x in seq]
                    if stmt.second_var is None
                    else [(i, x) for i, x in enumerate(seq)]
                )
            else:
                raise LustTypeError(
                    "caress 순회는 리스트, 집합(Set), 딕셔너리, 문자열, Bytes, Vow, Pipe, Flow 또는 caress_flow()를 구현한 role에만 사용할 수 있습니다.",
                    stmt.line,
                )

            for entry in entries:
                iter_env = Environment(parent=env)
                iter_env.define(stmt.first_var, entry[0], is_const=False, line=stmt.line)
                if stmt.second_var is not None:
                    iter_env.define(stmt.second_var, entry[1], is_const=False, line=stmt.line)
                try:
                    self.exec_block(stmt.body, iter_env, reuse_env=True)
                except _DeeperSignal:
                    continue
                except _SafewordSignal:
                    break
            return

        if isinstance(stmt, DeeperStmt):
            raise _DeeperSignal()

        if isinstance(stmt, SafewordStmt):
            raise _SafewordSignal()

        if isinstance(stmt, PositionDecl):
            builtin_decs, custom_decs = self._split_decorators(stmt.decorators)
            fn = LustFunction(
                name=stmt.name,
                params=stmt.params,
                body=stmt.body,
                is_block=True,
                closure=env,
                decorators=builtin_decs,
                is_generator=stmt.is_generator,
                source_file=self._current_file_label(),
            )
            final_fn = self._apply_custom_decorators(fn, custom_decs, env)
            env.define(stmt.name, final_fn, is_const=False, line=stmt.line)
            return

        if isinstance(stmt, VowDecl):
            evaluated: List[Tuple[str, Any]] = []
            for mname, val_expr, _mline in stmt.members:
                mval = mname if val_expr is None else self.eval_expr(val_expr, env)
                evaluated.append((mname, mval))
            vow_obj = LustVow(
                name=stmt.name,
                entries=evaluated,
                source_file=self._current_file_label(),
            )
            env.define(stmt.name, vow_obj, is_const=False, line=stmt.line)
            return

        if isinstance(stmt, EmbraceStmt):
            res = self.eval_expr(stmt.expr, env)
            bound_val, exit_cb = self._enter_embrace(res, stmt.line)
            embrace_env = Environment(parent=env)
            if stmt.alias is not None:
                embrace_env.define(stmt.alias, bound_val, is_const=False, line=stmt.line)
            try:
                self.exec_block(stmt.body, embrace_env, reuse_env=True)
            finally:
                exit_cb()
            return

        if isinstance(stmt, TabooDecl):
            parent_type: Any = SpankError
            if stmt.parent_expr is not None:
                if isinstance(stmt.parent_expr, VarExpr):
                    try:
                        resolved_parent = env.get(stmt.parent_expr.name, stmt.line)
                    except LustNameError:
                        if stmt.parent_expr.name in RUNTIME_ERROR_TYPES:
                            resolved_parent = RUNTIME_ERROR_TYPES[stmt.parent_expr.name]
                        else:
                            raise
                else:
                    resolved_parent = self.eval_expr(stmt.parent_expr, env)
                if isinstance(resolved_parent, LustTabooType) or (
                    isinstance(resolved_parent, type) and issubclass(resolved_parent, LustRuntimeError)
                ):
                    parent_type = resolved_parent
                else:
                    raise LustTypeError(
                        f"taboo 상속 대상은 다른 taboo 또는 내장 런타임 예외 타입이어야 합니다 (전달: {lust_type_name(resolved_parent)}).",
                        stmt.line,
                    )
            taboo_obj = LustTabooType(
                name=stmt.name,
                parent=parent_type,
                source_file=self._current_file_label(),
            )
            env.define(stmt.name, taboo_obj, is_const=False, line=stmt.line)
            return

        if isinstance(stmt, ClimaxStmt):
            val = self.eval_expr(stmt.value, env) if stmt.value is not None else None
            raise _ClimaxSignal(val)

        if isinstance(stmt, TeaseOutStmt):
            raise LustRuntimeError(
                "'tease_out'은 제너레이터 함수(position/one_night) 내부에서만 사용할 수 있습니다.",
                stmt.line,
            )

        if isinstance(stmt, BegPunishStmt):
            try:
                try:
                    self.exec_block(stmt.try_body, env)
                except RecursionError:
                    raise OverstimulatedError(
                        "호출 또는 표현식 중첩 깊이가 한도를 초과했습니다.", stmt.line
                    ) from None
            except LustRuntimeError as err:
                self._attach_error_context(err, stmt.line)
                scar = LustScar(err)
                handled = False
                for clause in stmt.punish_clauses:
                    if clause.err_types is None or any(
                        scar.matches_type(self._resolve_punish_type(tname, env, clause.line))
                        for tname in clause.err_types
                    ):
                        catch_env = Environment(parent=env)
                        catch_env.define(clause.err_name, scar, is_const=False, line=clause.line)
                        active_errs = self._get_active_errors()
                        active_errs.append(err)
                        try:
                            self.exec_block(clause.body, catch_env, reuse_env=True)
                        finally:
                            active_errs.pop()
                        handled = True
                        break
                if not handled:
                    raise
            finally:
                if stmt.soothe_body is not None:
                    self.exec_block(stmt.soothe_body, env)
            return

        if isinstance(stmt, SpankStmt):
            if stmt.value is None:
                active_errs = self._get_active_errors()
                if not active_errs:
                    raise LustRuntimeError(
                        "'spank' 단독 재발생은 punish 블록 안에서만 사용할 수 있습니다.",
                        stmt.line,
                    )
                raise active_errs[-1]
            val = self.eval_expr(stmt.value, env)
            if isinstance(val, LustScar):
                exc = val._exc
                if exc.line is None:
                    exc.line = stmt.line
                self._attach_error_context(exc, stmt.line)
                raise exc
            err = SpankError(format_lust_value(val), stmt.line)
            self._attach_error_context(err, stmt.line)
            raise err

        if isinstance(stmt, RawBlockStmt):
            self._tls.raw_depth = self._get_raw_depth() + 1
            try:
                self.exec_block(stmt.body, env)
            finally:
                self._tls.raw_depth = self._get_raw_depth() - 1
            return

        if isinstance(stmt, ContractDecl):
            env.define(
                stmt.name,
                LustContract(name=stmt.name, methods=stmt.methods),
                is_const=False,
                line=stmt.line,
            )
            return

        if isinstance(stmt, CravePositionDecl):
            builtin_decs, custom_decs = self._split_decorators(stmt.decorators)
            fn = LustFunction(
                name=stmt.name,
                params=stmt.params,
                body=stmt.body,
                is_block=True,
                closure=env,
                decorators=builtin_decs,
                is_async=True,
                source_file=self._current_file_label(),
            )
            final_fn = self._apply_custom_decorators(fn, custom_decs, env)
            env.define(stmt.name, final_fn, is_const=False, line=stmt.line)
            return

        if isinstance(stmt, RoleDecl):
            parent_role: Optional[LustRole] = None
            if stmt.parent_name is not None:
                candidate = env.get(stmt.parent_name, stmt.line)
                if not isinstance(candidate, LustRole):
                    raise LustTypeError(
                        f"'{stmt.parent_name}'은(는) 상속 가능한 dom role이 아닙니다.",
                        stmt.line,
                    )
                if not candidate.is_dom:
                    raise LustTypeError(
                        f"일반 role '{stmt.parent_name}'은(는) 상속할 수 없습니다. "
                        f"상위 클래스는 'dom role'로 선언하세요.",
                        stmt.line,
                    )
                parent_role = candidate

            contracts: List[LustContract] = []
            for cname in stmt.contracts:
                c_obj = env.get(cname, stmt.line)
                if not isinstance(c_obj, LustContract):
                    raise LustTypeError(
                        f"'{cname}'은(는) 복종 가능한 contract가 아닙니다.", stmt.line
                    )
                contracts.append(c_obj)

            instance_fields = [f for f in stmt.fields if not f.is_static]
            static_field_decls = [f for f in stmt.fields if f.is_static]

            role_obj = LustRole(
                name=stmt.name,
                parent=parent_role,
                contracts=contracts,
                field_decls=instance_fields,
                closure=env,
                is_dom=stmt.is_dom,
            )

            for mdecl in stmt.methods:
                builtin_decs, custom_decs = self._split_decorators(mdecl.decorators)
                is_getter = "getter" in builtin_decs
                is_setter = "setter" in builtin_decs
                fn_builtin_decs = [d for d in builtin_decs if d in ("gag", "blindfold")]

                if is_getter and is_setter:
                    raise LustTypeError(
                        f"메서드 '{stmt.name}.{mdecl.name}'에 @getter와 @setter를 동시에 적용할 수 없습니다.",
                        mdecl.line,
                    )
                if is_getter or is_setter:
                    kind_label = "@getter" if is_getter else "@setter"
                    if mdecl.is_static:
                        raise LustTypeError(
                            f"freeuse(정적) 메서드 '{stmt.name}.{mdecl.name}'에는 {kind_label}를 사용할 수 없습니다.",
                            mdecl.line,
                        )
                    if mdecl.is_async or mdecl.is_generator:
                        raise LustTypeError(
                            f"{kind_label} 메서드 '{stmt.name}.{mdecl.name}'는 비동기(crave) 또는 제너레이터(tease_out)일 수 없습니다.",
                            mdecl.line,
                        )
                    if mdecl.name in ("init", "moan_as"):
                        raise LustTypeError(
                            f"'{mdecl.name}'에는 {kind_label}를 사용할 수 없습니다.", mdecl.line
                        )
                    pmin, pmax = self._param_arity(mdecl.params)
                    if is_getter and pmin > 0:
                        raise LustTypeError(
                            f"@getter '{stmt.name}.{mdecl.name}'는 필수 매개변수 없이 호출될 수 있어야 합니다.",
                            mdecl.line,
                        )
                    if is_setter and (pmin > 1 or (pmax is not None and pmax < 1)):
                        raise LustTypeError(
                            f"@setter '{stmt.name}.{mdecl.name}'는 대입 값 인자 1개를 받을 수 있어야 합니다.",
                            mdecl.line,
                        )

                if mdecl.name == "init" and mdecl.is_async:
                    raise LustTypeError(
                        "init() 생성자는 비동기(crave) 메서드로 선언할 수 없습니다.", mdecl.line
                    )
                if mdecl.name == "moan_as":
                    if mdecl.is_async:
                        raise LustTypeError(
                            "moan_as()는 비동기(crave) 메서드로 선언할 수 없습니다.", mdecl.line
                        )
                    if mdecl.visibility != "exposed":
                        raise LustTypeError(
                            "moan_as()는 exposed(공개) 메서드로 선언해야 합니다.", mdecl.line
                        )

                def _wrap_role_method(
                    raw_rm: RoleMethod, is_static_m: bool
                ) -> RoleMethod:
                    if not custom_decs:
                        return raw_rm
                    def _dispatch_raw(*d_args: Any, **d_kwargs: Any) -> Any:
                        rstack = self._get_method_receiver_stack()
                        if not rstack:
                            raise LustRuntimeError(
                                f"데코레이터가 적용된 메서드 '{stmt.name}.{mdecl.name}'의 수신자(self)가 바인딩되지 않았습니다."
                            )
                        recv = rstack[-1]
                        if is_static_m:
                            return self._call_role_static_raw(recv, raw_rm, list(d_args), None, d_kwargs)
                        return self._call_role_bound_raw(recv, raw_rm, list(d_args), None, d_kwargs)
                    base_callable = LustBuiltin(f"{stmt.name}.{mdecl.name}", _dispatch_raw)
                    wrapped = self._apply_custom_decorators(base_callable, custom_decs, env)
                    return RoleMethod(
                        fn=raw_rm.fn,
                        visibility=raw_rm.visibility,
                        owner_class=raw_rm.owner_class,
                        is_override=raw_rm.is_override,
                        access_owner=raw_rm.access_owner,
                        wrapper=wrapped,
                    )

                if mdecl.is_static:
                    parent_static = (
                        parent_role.find_inheritable_static_method(mdecl.name)
                        if parent_role is not None and mdecl.visibility != "locked"
                        else None
                    )
                    static_access_owner = (
                        (parent_static.access_owner or parent_static.owner_class)
                        if parent_static is not None
                        else role_obj
                    )
                    fn = LustFunction(
                        name=mdecl.name,
                        params=mdecl.params,
                        body=mdecl.body,
                        is_block=True,
                        closure=env,
                        decorators=fn_builtin_decs,
                        is_async=mdecl.is_async,
                        is_generator=mdecl.is_generator,
                        source_file=self._current_file_label(),
                    )
                    rm = RoleMethod(
                        fn=fn,
                        visibility=mdecl.visibility,
                        owner_class=role_obj,
                        is_override=False,
                        access_owner=static_access_owner,
                    )
                    role_obj.static_methods[mdecl.name] = _wrap_role_method(rm, True)
                    continue

                if is_getter or is_setter:
                    parent_acc = (
                        (
                            parent_role.find_inheritable_getter(mdecl.name)
                            if is_getter
                            else parent_role.find_inheritable_setter(mdecl.name)
                        )
                        if parent_role is not None
                        else None
                    )
                    if mdecl.is_override:
                        if mdecl.visibility == "locked":
                            raise DisobedienceError(
                                f"locked(비공개) 접근자 '{stmt.name}.{mdecl.name}'에는 obey를 사용할 수 없습니다.",
                                mdecl.line,
                            )
                        if parent_acc is None:
                            raise DisobedienceError(
                                f"'{stmt.name}.{mdecl.name}'에 obey를 선언했지만 상위 dom 클래스에 "
                                f"오버라이드할 수 있는 접근자가 없습니다.",
                                mdecl.line,
                            )
                    acc_access_owner = (
                        (parent_acc.access_owner or parent_acc.owner_class)
                        if (mdecl.visibility != "locked" and parent_acc is not None)
                        else role_obj
                    )
                    fn = LustFunction(
                        name=mdecl.name,
                        params=mdecl.params,
                        body=mdecl.body,
                        is_block=True,
                        closure=env,
                        decorators=fn_builtin_decs,
                        is_async=False,
                        is_generator=False,
                        source_file=self._current_file_label(),
                    )
                    rm = RoleMethod(
                        fn=fn,
                        visibility=mdecl.visibility,
                        owner_class=role_obj,
                        is_override=mdecl.is_override,
                        access_owner=acc_access_owner,
                    )
                    wrapped_rm = _wrap_role_method(rm, False)
                    if is_getter:
                        role_obj.getters[mdecl.name] = wrapped_rm
                    else:
                        role_obj.setters[mdecl.name] = wrapped_rm
                    continue

                parent_method = (
                    parent_role.find_inheritable_method(mdecl.name) if parent_role else None
                )
                if mdecl.is_override:
                    if mdecl.visibility == "locked":
                        raise DisobedienceError(
                            f"locked(비공개) 메서드 '{stmt.name}.{mdecl.name}'에는 obey를 사용할 수 없습니다.",
                            mdecl.line,
                        )
                    if parent_method is None:
                        raise DisobedienceError(
                            f"'{stmt.name}.{mdecl.name}'에 obey를 선언했지만 상위 dom 클래스에 "
                            f"오버라이드할 수 있는 메서드가 없습니다.",
                            mdecl.line,
                        )
                method_access_owner = (
                    (parent_method.access_owner or parent_method.owner_class)
                    if (mdecl.visibility != "locked" and parent_method is not None)
                    else role_obj
                )
                fn = LustFunction(
                    name=mdecl.name,
                    params=mdecl.params,
                    body=mdecl.body,
                    is_block=True,
                    closure=env,
                    decorators=fn_builtin_decs,
                    is_async=mdecl.is_async,
                    is_generator=mdecl.is_generator,
                    source_file=self._current_file_label(),
                )
                rm = RoleMethod(
                    fn=fn,
                    visibility=mdecl.visibility,
                    owner_class=role_obj,
                    is_override=mdecl.is_override,
                    access_owner=method_access_owner,
                )
                role_obj.methods[mdecl.name] = _wrap_role_method(rm, False)

            if static_field_decls:
                stack = self._get_class_stack()
                stack.append(role_obj)
                try:
                    static_env = Environment(parent=env, bound_class=role_obj)
                    static_env.define(stmt.name, role_obj, is_const=False, line=stmt.line)
                    for fdecl in static_field_decls:
                        val = self.eval_expr(fdecl.init, static_env)
                        parent_sfield = (
                            parent_role.find_inheritable_static_field(fdecl.name)
                            if parent_role is not None and fdecl.visibility != "locked"
                            else None
                        )
                        sf_access_owner = (
                            (parent_sfield.access_owner or parent_sfield.owner)
                            if parent_sfield is not None
                            else role_obj
                        )
                        slot = FieldSlot(
                            cell=VariableCell(value=val, is_const=fdecl.is_const),
                            visibility=fdecl.visibility,
                            owner=role_obj,
                            access_owner=sf_access_owner,
                        )
                        if fdecl.visibility == "locked":
                            role_obj.static_locked_fields[(role_obj, fdecl.name)] = slot
                        else:
                            role_obj.static_fields[fdecl.name] = slot
                finally:
                    stack.pop()

            for contract in contracts:
                for sig in contract.methods:
                    found = role_obj.find_inheritable_method(sig.name)
                    if found is None:
                        locked_found = role_obj.find_method(sig.name)
                        if locked_found is not None and locked_found.visibility == "locked":
                            raise ContractBreachError(
                                f"contract '{contract.name}'의 규약 메서드 '{sig.name}'는 "
                                f"exposed(공개)로 구현해야 합니다.",
                                stmt.line,
                            )
                        sig_str = ", ".join(_format_param_spec(p) for p in sig.params)
                        raise ContractBreachError(
                            f"role '{stmt.name}'이(가) contract '{contract.name}'의 "
                            f"필수 메서드 '{sig.name}({sig_str})'를 구현하지 않았습니다.",
                            stmt.line,
                        )
                    if found.visibility != "exposed":
                        raise ContractBreachError(
                            f"contract '{contract.name}'의 규약 메서드 '{sig.name}'는 "
                            f"exposed(공개)로 구현해야 합니다.",
                            stmt.line,
                        )
                    sig_min, sig_max = self._param_arity(sig.params)
                    impl_min, impl_max = self._param_arity(found.fn.params)
                    arity_ok = impl_min <= sig_min and (
                        impl_max is None or (sig_max is not None and impl_max >= sig_max)
                    )
                    if not arity_ok:
                        raise ContractBreachError(
                            f"contract '{contract.name}'의 '{sig.name}'은(는) 매개변수 "
                            f"{len(sig.params)}개 규약과 호환되지 않습니다 (구현: {len(found.fn.params)}개).",
                            stmt.line,
                        )
                    if sig.is_async and not found.fn.is_async:
                        raise ContractBreachError(
                            f"contract '{contract.name}'의 '{sig.name}'은(는) "
                            f"비동기(crave) 메서드로 구현해야 합니다.",
                            stmt.line,
                        )
                    if not sig.is_async and found.fn.is_async:
                        raise ContractBreachError(
                            f"contract '{contract.name}'의 '{sig.name}'은(는) "
                            f"동기(비-crave) 메서드로 구현해야 합니다.",
                            stmt.line,
                        )

            env.define(stmt.name, role_obj, is_const=False, line=stmt.line)
            return

        if isinstance(stmt, ExprStmt):
            self.eval_expr(stmt.expr, env)
            return

        raise LustRuntimeError(f"알 수 없는 문장 노드입니다: {type(stmt).__name__}")

    def _resolve_punish_type(self, tname: str, env: Environment, line: int) -> Any:
        if "." in tname:
            parts = tname.split(".")
            cur: Any = env.get(parts[0], line)
            for attr in parts[1:]:
                if isinstance(cur, LustModule):
                    cur = cur.get_attr(attr, line)
                else:
                    raise LustTypeError(
                        f"punish 예외 타입 경로 '{tname}'에서 '{attr}'을(를) 찾을 수 없습니다.", line
                    )
            if isinstance(cur, LustTabooType) or (
                isinstance(cur, type) and issubclass(cur, LustRuntimeError)
            ):
                return cur
            raise LustTypeError(
                f"punish 대상 '{tname}'은(는) 유효한 예외 타입이 아닙니다.", line
            )
        try:
            local_val = env.get(tname, line)
        except LustNameError:
            if tname in RUNTIME_ERROR_TYPES:
                return RUNTIME_ERROR_TYPES[tname]
            raise
        if isinstance(local_val, LustTabooType) or (
            isinstance(local_val, type) and issubclass(local_val, LustRuntimeError)
        ):
            return local_val
        if tname in RUNTIME_ERROR_TYPES:
            return RUNTIME_ERROR_TYPES[tname]
        raise LustTypeError(
            f"punish 대상 '{tname}'은(는) 유효한 예외 타입이 아닙니다.", line
        )

    def _eval_range_obj(
        self, expr: RangeExpr, env: Environment, *, check_limit: bool
    ) -> range:
        start = self.eval_expr(expr.start, env)
        end = self.eval_expr(expr.end, env)
        step = self.eval_expr(expr.step, env) if expr.step is not None else 1
        if isinstance(start, bool) or not isinstance(start, int):
            raise LustTypeError("범위 시작값은 정수여야 합니다.", expr.line)
        if isinstance(end, bool) or not isinstance(end, int):
            raise LustTypeError("범위 끝값은 정수여야 합니다.", expr.line)
        if isinstance(step, bool) or not isinstance(step, int):
            raise LustTypeError("범위 보폭(pace)은 정수여야 합니다.", expr.line)
        if step == 0:
            raise LustRuntimeError("범위 보폭(pace)은 0이 될 수 없습니다.", expr.line)
        stop = (end + 1 if step > 0 else end - 1) if expr.inclusive else end
        if check_limit and self.max_range_size > 0:
            if (step > 0 and start >= stop) or (step < 0 and start <= stop):
                count = 0
            else:
                count = (abs(stop - start) - 1) // abs(step) + 1
            if count > self.max_range_size:
                count_str = str(count) if count.bit_length() < 14000 else "(초대형)"
                raise RangeLimitError(
                    f"범위가 너무 깊습니다: {count_str}개 (최대 {self.max_range_size}개까지 허용).",
                    expr.line,
                )
        return range(start, stop, step)

    def _format_moan_spec(self, val: Any, fmt_spec: str, line: int) -> str:
        for digits in py_re.findall(r"\d+", fmt_spec):
            if len(digits) > 5 or int(digits) > 10_000:
                raise LustRuntimeError(
                    "moan-string 포맷 지정자의 폭/정밀도가 허용 한도(10,000)를 초과했습니다.",
                    line,
                )
        target: Any = val
        if isinstance(val, bool) or val is None or not isinstance(val, (int, float, str)):
            target = format_lust_value(val)
        try:
            return format(target, fmt_spec)
        except (ValueError, TypeError) as err:
            raise LustTypeError(
                f"moan-string 포맷 지정자 ':{fmt_spec}'을(를) {lust_type_name(val)} 값에 적용할 수 없습니다 ({err}).",
                line,
            )

    def _exec_block_gen(
        self, stmts: List[Any], parent_env: Environment, reuse_env: bool = False
    ) -> Generator[Any, None, None]:
        env = parent_env if reuse_env else Environment(parent=parent_env)
        for idx, stmt in enumerate(stmts):
            try:
                yield from self._exec_stmt_gen(stmt, env)
            except _ClimaxSignal as sig:
                if isinstance(stmt, ClimaxStmt) and idx < len(stmts) - 1:
                    next_line = getattr(stmts[idx + 1], "line", stmt.line)
                    raise PrematureClimaxError(
                        f"로직이 끝나지 않았는데 너무 일찍 climax를 호출했습니다 "
                        f"(line {next_line} 이후 도달 불가).",
                        stmt.line,
                    )
                raise sig

    def _exec_stmt_gen(self, stmt: Any, env: Environment) -> Generator[Any, None, None]:
        if isinstance(stmt, TeaseOutStmt):
            yield self.eval_expr(stmt.value, env)
            return
        if isinstance(stmt, ForeplayStmt):
            try:
                yield from self._exec_block_gen(stmt.body, env)
            finally:
                if not stmt.has_aftercare:
                    self._emit_warning(
                        "NoAftercareWarning",
                        "foreplay 블록 끝에 aftercare가 누락되었습니다. 끝났으면 뒤처리까지 확실히 하세요.",
                    )
            return
        if isinstance(stmt, TeaseStmt):
            if is_truthy(self.eval_expr(stmt.condition, env)):
                yield from self._exec_block_gen(stmt.then_body, env)
            elif stmt.else_body is not None:
                yield from self._exec_block_gen(stmt.else_body, env)
            return
        if isinstance(stmt, FantasyStmt):
            subject = self.eval_expr(stmt.subject, env)
            matched = False
            for branch in stmt.scenes:
                branch_env = self._match_scene_branch(subject, branch, env)
                if branch_env is not None:
                    yield from self._exec_block_gen(branch.body, branch_env, reuse_env=True)
                    matched = True
                    break
            if not matched and stmt.default_body is not None:
                yield from self._exec_block_gen(stmt.default_body, env)
            return
        if isinstance(stmt, EmbraceStmt):
            res = self.eval_expr(stmt.expr, env)
            bound_val, exit_cb = self._enter_embrace(res, stmt.line)
            embrace_env = Environment(parent=env)
            if stmt.alias is not None:
                embrace_env.define(stmt.alias, bound_val, is_const=False, line=stmt.line)
            try:
                yield from self._exec_block_gen(stmt.body, embrace_env, reuse_env=True)
            finally:
                exit_cb()
            return
        if isinstance(stmt, ThrustStmt):
            iterations = 0
            while is_truthy(self.eval_expr(stmt.condition, env)):
                iterations += 1
                if self.max_thrust_iterations > 0 and iterations > self.max_thrust_iterations:
                    raise IgnoredSafewordException(
                        f"thrust 루프가 {self.max_thrust_iterations}회를 초과하여 강제 중단되었습니다.",
                        stmt.line,
                    )
                try:
                    yield from self._exec_block_gen(stmt.body, env)
                except _DeeperSignal:
                    continue
                except _SafewordSignal:
                    break
            return
        if isinstance(stmt, CaressStmt):
            if isinstance(stmt.iterable, RangeExpr):
                rng = self._eval_range_obj(stmt.iterable, env, check_limit=False)
                for idx, val in enumerate(rng):
                    iter_env = Environment(parent=env)
                    if stmt.second_var is None:
                        iter_env.define(stmt.first_var, val, is_const=False, line=stmt.line)
                    else:
                        iter_env.define(stmt.first_var, idx, is_const=False, line=stmt.line)
                        iter_env.define(stmt.second_var, val, is_const=False, line=stmt.line)
                    try:
                        yield from self._exec_block_gen(stmt.body, iter_env, reuse_env=True)
                    except _DeeperSignal:
                        continue
                    except _SafewordSignal:
                        break
                return
            target = self.eval_expr(stmt.iterable, env)
            if isinstance(target, LustInstance):
                flow_m = self._lookup_protocol_method(target, "caress_flow")
                if flow_m is not None:
                    target = self.call_function(BoundMethod(target, flow_m), [], stmt.line)
            if isinstance(target, LustFlow):
                idx = 0
                while True:
                    try:
                        val = target.next_item(line=stmt.line)
                    except DryCollectionError:
                        break
                    iter_env = Environment(parent=env)
                    if stmt.second_var is None:
                        iter_env.define(stmt.first_var, val, is_const=False, line=stmt.line)
                    else:
                        iter_env.define(stmt.first_var, idx, is_const=False, line=stmt.line)
                        iter_env.define(stmt.second_var, val, is_const=False, line=stmt.line)
                    idx += 1
                    try:
                        yield from self._exec_block_gen(stmt.body, iter_env, reuse_env=True)
                    except _DeeperSignal:
                        continue
                    except _SafewordSignal:
                        break
                return
            if isinstance(target, LustPipe):
                idx = 0
                while True:
                    try:
                        val = target.recv(_line=stmt.line)
                    except DryCollectionError:
                        break
                    iter_env = Environment(parent=env)
                    if stmt.second_var is None:
                        iter_env.define(stmt.first_var, val, is_const=False, line=stmt.line)
                    else:
                        iter_env.define(stmt.first_var, idx, is_const=False, line=stmt.line)
                        iter_env.define(stmt.second_var, val, is_const=False, line=stmt.line)
                    idx += 1
                    try:
                        yield from self._exec_block_gen(stmt.body, iter_env, reuse_env=True)
                    except _DeeperSignal:
                        continue
                    except _SafewordSignal:
                        break
                return
            if isinstance(target, (LustDict, dict)):
                entries: List[Tuple[Any, ...]] = (
                    [(k,) for k in list(target.keys())]
                    if stmt.second_var is None
                    else [(k, v) for k, v in list(target.items())]
                )
            elif isinstance(target, LustSet):
                seq = target.to_list()
                entries = (
                    [(x,) for x in seq]
                    if stmt.second_var is None
                    else [(i, x) for i, x in enumerate(seq)]
                )
            elif isinstance(target, LustBytes):
                seq = list(target._data)
                entries = (
                    [(x,) for x in seq]
                    if stmt.second_var is None
                    else [(i, x) for i, x in enumerate(seq)]
                )
            elif isinstance(target, LustVow):
                seq = target._member_list
                entries = (
                    [(x,) for x in seq]
                    if stmt.second_var is None
                    else [(i, x) for i, x in enumerate(seq)]
                )
            elif isinstance(target, (list, str)):
                seq = list(target)
                entries = (
                    [(x,) for x in seq]
                    if stmt.second_var is None
                    else [(i, x) for i, x in enumerate(seq)]
                )
            else:
                raise LustTypeError(
                    "caress 순회는 리스트, 집합(Set), 딕셔너리, 문자열, Bytes, Vow, Pipe, Flow 또는 caress_flow()를 구현한 role에만 사용할 수 있습니다.",
                    stmt.line,
                )
            for entry in entries:
                iter_env = Environment(parent=env)
                iter_env.define(stmt.first_var, entry[0], is_const=False, line=stmt.line)
                if stmt.second_var is not None:
                    iter_env.define(stmt.second_var, entry[1], is_const=False, line=stmt.line)
                try:
                    yield from self._exec_block_gen(stmt.body, iter_env, reuse_env=True)
                except _DeeperSignal:
                    continue
                except _SafewordSignal:
                    break
            return
        if isinstance(stmt, BegPunishStmt):
            try:
                try:
                    yield from self._exec_block_gen(stmt.try_body, env)
                except RecursionError:
                    raise OverstimulatedError(
                        "호출 또는 표현식 중첩 깊이가 한도를 초과했습니다.", stmt.line
                    ) from None
            except LustRuntimeError as err:
                self._attach_error_context(err, stmt.line)
                scar = LustScar(err)
                handled = False
                for clause in stmt.punish_clauses:
                    if clause.err_types is None or any(
                        scar.matches_type(self._resolve_punish_type(tname, env, clause.line))
                        for tname in clause.err_types
                    ):
                        catch_env = Environment(parent=env)
                        catch_env.define(clause.err_name, scar, is_const=False, line=clause.line)
                        active_errs = self._get_active_errors()
                        active_errs.append(err)
                        try:
                            yield from self._exec_block_gen(clause.body, catch_env, reuse_env=True)
                        finally:
                            active_errs.pop()
                        handled = True
                        break
                if not handled:
                    raise
            finally:
                if stmt.soothe_body is not None:
                    self.exec_block(stmt.soothe_body, env)
            return
        if isinstance(stmt, RawBlockStmt):
            self._tls.raw_depth = self._get_raw_depth() + 1
            try:
                sub_gen = self._exec_block_gen(stmt.body, env)
                while True:
                    try:
                        val = next(sub_gen)
                    except StopIteration:
                        break
                    self._tls.raw_depth = self._get_raw_depth() - 1
                    try:
                        yield val
                    except BaseException:
                        self._tls.raw_depth = self._get_raw_depth() + 1
                        sub_gen.close()
                        raise
                    self._tls.raw_depth = self._get_raw_depth() + 1
            finally:
                self._tls.raw_depth = self._get_raw_depth() - 1
            return
        self.exec_stmt(stmt, env)

    def _create_generator_flow(
        self,
        fn_label: str,
        fn: LustFunction,
        call_env: Environment,
        class_ctx: Optional[LustRole],
        args: List[Any],
        line: Optional[int],
        kwargs: Optional[Dict[str, Any]] = None,
    ) -> LustFlow:
        is_gagged = "gag" in fn.decorators
        is_blindfolded = "blindfold" in fn.decorators
        stack = self._get_class_stack()
        stack.append(class_ctx)
        if is_gagged:
            self._tls.gag_depth = self._get_gag_depth() + 1
        try:
            self._bind_param_values(fn.params, args, call_env, line, kwargs=kwargs)
        except LustRuntimeError:
            if is_blindfolded:
                raise BlindfoldedError() from None
            raise
        finally:
            if is_gagged:
                self._tls.gag_depth = self._get_gag_depth() - 1
            stack.pop()

        def _flow_driver() -> Generator[Any, None, None]:
            inner = self._exec_block_gen(fn.body, call_env, reuse_env=True)
            while True:
                next_depth = self._get_call_depth() + 1
                if self.max_call_depth > 0 and next_depth > self.max_call_depth:
                    if is_blindfolded:
                        raise BlindfoldedError() from None
                    raise OverstimulatedError(
                        f"호출 깊이가 너무 깊어 한도({self.max_call_depth}회)를 초과했습니다.",
                        line,
                    )
                self._tls.call_depth = next_depth
                c_stack = self._get_class_stack()
                c_stack.append(class_ctx)
                f_stack = self._get_frame_stack()
                f_stack.append(_ExecFrame(fn_label, fn.source_file, line))
                if is_gagged:
                    self._tls.gag_depth = self._get_gag_depth() + 1
                try:
                    val = next(inner)
                except (StopIteration, _ClimaxSignal):
                    return
                except (_SafewordSignal, _DeeperSignal):
                    err = LustRuntimeError(
                        "'safeword'/'deeper'는 반복문(thrust/caress) 내부에서만 사용할 수 있습니다.",
                        line,
                    )
                    if is_blindfolded:
                        raise BlindfoldedError() from None
                    self._attach_error_context(err, line)
                    raise err from None
                except RecursionError:
                    if is_blindfolded:
                        raise BlindfoldedError() from None
                    raise self._attach_error_context(
                        OverstimulatedError("호출 깊이가 한도를 초과했습니다.", line), line
                    ) from None
                except LustRuntimeError as exc:
                    if is_blindfolded:
                        raise BlindfoldedError() from None
                    self._attach_error_context(exc, line)
                    raise
                finally:
                    if is_gagged:
                        self._tls.gag_depth = self._get_gag_depth() - 1
                    f_stack.pop()
                    c_stack.pop()
                    self._tls.call_depth = self._get_call_depth() - 1
                try:
                    yield val
                except GeneratorExit:
                    c_stack = self._get_class_stack()
                    c_stack.append(class_ctx)
                    f_stack = self._get_frame_stack()
                    f_stack.append(_ExecFrame(fn_label, fn.source_file, line))
                    if is_gagged:
                        self._tls.gag_depth = self._get_gag_depth() + 1
                    try:
                        inner.close()
                    finally:
                        if is_gagged:
                            self._tls.gag_depth = self._get_gag_depth() - 1
                        f_stack.pop()
                        c_stack.pop()
                    raise

        return LustFlow(fn_label, _flow_driver(), self)

    def eval_expr(self, expr: Any, env: Environment) -> Any:
        if isinstance(expr, LiteralExpr):
            return expr.value

        if isinstance(expr, MoanStringExpr):
            chunks: List[str] = []
            for is_expr, part, fmt_spec in expr.parts:
                if is_expr:
                    val = self.eval_expr(part, env)
                    if fmt_spec is not None:
                        chunks.append(self._format_moan_spec(val, fmt_spec, expr.line))
                    else:
                        chunks.append(format_lust_value(val))
                else:
                    chunks.append(part)
            return "".join(chunks)

        if isinstance(expr, ListExpr):
            items: List[Any] = []
            for el in expr.elements:
                if isinstance(el, SpreadExpr):
                    seq = self.eval_expr(el.expr, env)
                    items.extend(self._iter_to_list(seq, "리스트 스프레드(*)", el.line))
                else:
                    items.append(self.eval_expr(el, env))
            return LustList(items)

        if isinstance(expr, DictExpr):
            result = LustDict()
            for entry in expr.pairs:
                if isinstance(entry, DictSpread):
                    d_val = self.eval_expr(entry.expr, env)
                    if not isinstance(d_val, (LustDict, dict)):
                        raise LustTypeError("딕셔너리 스프레드(**) 대상은 딕셔너리여야 합니다.", entry.line)
                    for k, v in d_val.items():
                        result[ensure_dict_key(k, entry.line)] = v
                else:
                    k_expr, v_expr = entry
                    k = ensure_dict_key(self.eval_expr(k_expr, env), expr.line)
                    result[k] = self.eval_expr(v_expr, env)
            return result

        if isinstance(expr, VarExpr):
            return env.get(expr.name, expr.line)

        if isinstance(expr, UnaryExpr):
            val = self.eval_expr(expr.operand, env)
            if expr.op == "not":
                return not is_truthy(val)
            if expr.op == "~":
                if _is_int(val):
                    return ~val
                raise LustTypeError("비트 NOT('~')는 정수(Number)에만 적용할 수 있습니다.", expr.line)
            if expr.op == "-":
                if _is_number(val):
                    return -val
                if isinstance(val, LustInstance):
                    op_m = self._lookup_protocol_method(val, "op_neg")
                    if op_m is not None:
                        return self.call_function(BoundMethod(val, op_m), [], expr.line)
                raise LustTypeError("단항 '-'는 숫자 또는 op_neg를 구현한 role에만 적용할 수 있습니다.", expr.line)
            if expr.op == "+":
                if _is_number(val):
                    return +val
                raise LustTypeError("단항 '+'는 숫자에만 적용할 수 있습니다.", expr.line)

        if isinstance(expr, TernaryExpr):
            if is_truthy(self.eval_expr(expr.condition, env)):
                return self.eval_expr(expr.then_expr, env)
            return self.eval_expr(expr.else_expr, env)

        if isinstance(expr, FitsExpr):
            val = self.eval_expr(expr.expr, env)
            return self._eval_fits_target(val, expr.target, env, expr.line)

        if isinstance(expr, BinaryExpr):
            if expr.op == "??":
                left = self.eval_expr(expr.left, env)
                return left if left is not None else self.eval_expr(expr.right, env)
            if expr.op == "and":
                left = self.eval_expr(expr.left, env)
                return self.eval_expr(expr.right, env) if is_truthy(left) else left
            if expr.op == "or":
                left = self.eval_expr(expr.left, env)
                return left if is_truthy(left) else self.eval_expr(expr.right, env)
            left = self.eval_expr(expr.left, env)
            right = self.eval_expr(expr.right, env)
            if expr.op == "in":
                return self._eval_in(left, right, expr.line)
            if expr.op == "not in":
                return not self._eval_in(left, right, expr.line)
            return self._eval_binary(expr.op, left, right, expr.line)

        if isinstance(expr, RangeExpr):
            return LustList(self._eval_range_obj(expr, env, check_limit=True))

        if isinstance(expr, CastExpr):
            return self._eval_cast(self.eval_expr(expr.expr, env), expr.target_type, expr.line)

        if isinstance(expr, MemberExpr):
            obj = self.eval_expr(expr.obj, env)
            return self._eval_member_access(obj, expr.attr, expr.line)

        if isinstance(expr, OptionalChainExpr):
            cur = self.eval_expr(expr.base, env)
            for step in expr.steps:
                if step.optional and cur is None:
                    return None
                if step.kind == "member":
                    cur = self._eval_member_access(cur, step.payload, step.line)
                elif step.kind == "index":
                    idx = self.eval_expr(step.payload, env)
                    cur = self._eval_index_access(cur, idx, step.line)
                elif step.kind == "call":
                    pos_args, kw_args = self._eval_call_args(step.payload, env)
                    cur = self.call_function(cur, pos_args, step.line, kwargs=kw_args)
            return cur

        if isinstance(expr, KneelExpr):
            val = self.eval_expr(expr.expr, env)
            if isinstance(val, LustPromise):
                return val.await_result(expr.line)
            if isinstance(val, (LustPartner, LustOrgy)):
                return val.finish(_line=expr.line)
            if isinstance(val, list) and any(
                isinstance(item, (LustPromise, LustPartner, LustOrgy)) for item in val
            ):
                return LustList(
                    item.await_result(expr.line)
                    if isinstance(item, LustPromise)
                    else item.finish(_line=expr.line)
                    if isinstance(item, (LustPartner, LustOrgy))
                    else item
                    for item in val
                )
            return val

        if isinstance(expr, IndexExpr):
            obj = self.eval_expr(expr.obj, env)
            idx = self.eval_expr(expr.index, env)
            return self._eval_index_access(obj, idx, expr.line)

        if isinstance(expr, LeashExpr):
            self._require_raw("leash()", expr.line)
            if isinstance(expr.target, VarExpr):
                cell = env.resolve_cell(expr.target.name, expr.line)
                return VarPointer(expr.target.name, cell)
            if isinstance(expr.target, MemberExpr):
                obj = self.eval_expr(expr.target.obj, env)
                if isinstance(obj, LustInstance):
                    caller = self._current_class()
                    cell = obj.resolve_field_cell(
                        expr.target.attr, caller, expr.line, optional=True, ignore_foreign_locked=True
                    )
                    if cell is None:
                        foreign = obj._find_any_locked_slot(expr.target.attr)
                        if foreign is not None:
                            obj._check_access(expr.target.attr, "locked", foreign.owner, caller, expr.line)
                        cell = obj.role.resolve_static_field_cell(
                            expr.target.attr, caller, expr.line, optional=True, ignore_foreign_locked=True
                        )
                    if cell is None:
                        foreign_static = obj.role._find_any_locked_static_slot(expr.target.attr)
                        if foreign_static is not None:
                            obj._check_access(
                                expr.target.attr, "locked", foreign_static.owner, caller, expr.line
                            )
                        raise LustRuntimeError(
                            f"'{obj.role.name}' 인스턴스에 필드 '{expr.target.attr}'가 없습니다.",
                            expr.line,
                        )
                    return VarPointer(f"{obj.role.name}.{expr.target.attr}", cell)
                if isinstance(obj, LustRole):
                    cell = obj.resolve_static_field_cell(
                        expr.target.attr, self._current_class(), expr.line
                    )
                    assert cell is not None
                    return VarPointer(f"{obj.name}.{expr.target.attr}", cell)
                raise BarebackSegfault(
                    "role 또는 인스턴스 필드가 아닌 대상에는 leash()를 걸 수 없습니다.", expr.line
                )
            raise BarebackSegfault("leash() 대상이 올바르지 않습니다.", expr.line)

        if isinstance(expr, YankExpr):
            self._require_raw("yank()", expr.line)
            ptr = self.eval_expr(expr.ptr_expr, env)
            if not isinstance(ptr, (VarPointer, HeapPointer)):
                raise BarebackSegfault("포인터가 아닌 값을 yank하려 했습니다.", expr.line)
            return ptr.read(expr.line)

        if isinstance(expr, OneNightExpr):
            return LustFunction(
                name="<one_night>",
                params=expr.params,
                body=expr.body,
                is_block=expr.is_block,
                closure=env,
                decorators=[],
                is_generator=expr.is_generator,
                source_file=self._current_file_label(),
            )

        if isinstance(expr, CallExpr):
            callee = self.eval_expr(expr.callee, env)
            pos_args, kw_args = self._eval_call_args(expr.args, env)
            return self.call_function(callee, pos_args, expr.line, kwargs=kw_args)

        raise LustRuntimeError(f"알 수 없는 표현식 노드입니다: {type(expr).__name__}")

    def _eval_member_access(self, obj: Any, attr: str, line: int) -> Any:
        if isinstance(obj, LustInstance):
            return obj.get_attr(attr, self._current_class(), line)
        if isinstance(obj, LustRole):
            return obj.get_static_attr(attr, self._current_class(), line)
        if isinstance(obj, MasterProxy):
            return obj.get_attr(attr, line)
        if isinstance(obj, LustModule):
            return obj.get_attr(attr, line)
        if isinstance(obj, LustVow):
            if attr in obj._members:
                return obj._members[attr]
            if attr == "members":
                return LustBuiltin(f"{obj.name}.members", obj.members)
            if attr == "from_value":
                return LustBuiltin(f"{obj.name}.from_value", lambda v: obj.from_value(v, line))
            if attr == "from_name":
                return LustBuiltin(f"{obj.name}.from_name", lambda s: obj.from_name(s, line))
            if attr == "depth":
                return LustBuiltin(f"{obj.name}.depth", obj.depth)
            raise LustRuntimeError(f"vow '{obj.name}'에 멤버 또는 메서드 '{attr}'가 없습니다.", line)
        if isinstance(obj, LustVowMember):
            if attr == "name":
                return obj.name
            if attr == "value":
                return obj.value
            if attr == "vow":
                return obj.vow
            raise LustRuntimeError(
                f"vow 멤버 '{obj.vow.name}.{obj.name}'에 속성 '{attr}'가 없습니다.", line
            )
        if isinstance(obj, LustScar):
            if attr == "kind":
                return obj.kind
            if attr == "message":
                return obj.message
            if attr == "line":
                return obj.line
            if attr == "file":
                return obj.file
            if attr == "trace":
                return obj.trace_list()
            if attr == "trace_text":
                return obj.trace_text
            if attr == "cause":
                return obj.cause
            str_compat = self._resolve_builtin_member(obj.summary, attr, line)
            if str_compat is not None:
                return str_compat
            raise LustRuntimeError(
                f"에러 객체(Error)에 속성 '{attr}'가 없습니다.", line
            )
        if isinstance(obj, (list, LustDict, dict, str, LustSet, LustFlow, LustBytes)):
            builtin_member = self._resolve_builtin_member(obj, attr, line)
            if builtin_member is not None:
                return builtin_member
            label = (
                "리스트"
                if isinstance(obj, list)
                else "딕셔너리"
                if isinstance(obj, (LustDict, dict))
                else "집합(Set)"
                if isinstance(obj, LustSet)
                else "제너레이터(Flow)"
                if isinstance(obj, LustFlow)
                else "바이트열(Bytes)"
                if isinstance(obj, LustBytes)
                else "문자열"
            )
            raise LustRuntimeError(
                f"{label}에 '{attr}' 메서드가 없습니다. LustScript 전용 메서드를 사용하세요.",
                line,
            )
        if isinstance(obj, LustCuffs) and attr in ("tie_up", "untie"):
            return LustBuiltin(f"cuffs.{attr}", getattr(obj, attr))
        if isinstance(obj, LustPartner):
            if attr == "name":
                return obj.name
            if attr == "status":
                return obj.status
            if attr in ("is_active", "is_satisfied", "is_ruined", "finish"):
                return LustBuiltin(f"partner.{attr}", getattr(obj, attr))
        if isinstance(obj, LustOrgy):
            if attr == "partners":
                return obj.partners
            if attr in ("dispatch", "finish", "depth"):
                return LustBuiltin(f"orgy.{attr}", getattr(obj, attr))
        if isinstance(obj, LustPromise):
            if attr == "status":
                return obj.status
            if attr in (
                "is_aching",
                "is_satisfied",
                "is_ruined",
                "is_cancelled",
                "cancel",
                "await_for",
                "then",
                "on_ruin",
            ):
                return LustBuiltin(f"promise.{attr}", getattr(obj, attr))
        if isinstance(obj, LustPipe):
            if attr in ("send", "recv", "try_recv", "close", "is_closed", "depth"):
                return LustBuiltin(f"pipe.{attr}", getattr(obj, attr))
        if isinstance(obj, LustTrystServer):
            if attr == "host":
                return obj.host
            if attr == "port":
                return obj.port
            if attr == "url":
                return obj.url
            if attr in ("start", "stop", "handle_once", "is_running"):
                return LustBuiltin(f"server.{attr}", getattr(obj, attr))
        raise LustRuntimeError(
            f"객체 '{lust_type_name(obj)}'에 속성 '{attr}'가 없습니다.", line
        )

    def _eval_index_access(self, obj: Any, idx: Any, line: int) -> Any:
        if isinstance(obj, LustInstance):
            op_m = self._lookup_protocol_method(obj, "op_index")
            if op_m is not None:
                return self.call_function(BoundMethod(obj, op_m), [idx], line)
            raise LustTypeError(
                f"'{obj.role.name}' 인스턴스는 op_index()를 구현하지 않아 인덱스 접근을 할 수 없습니다.",
                line,
            )
        if isinstance(obj, (LustDict, dict)):
            key = ensure_dict_key(idx, line)
            if key not in obj:
                raise HardLimitError(
                    f"존재하지 않는 키 '{format_lust_value(key)}' — 하드 리밋에 손을 댔습니다.",
                    line,
                )
            return obj[key]
        if isinstance(obj, (list, str, LustBytes)) and _is_int(idx):
            try:
                return obj[idx]
            except (IndexError, OverflowError):
                raise TooDeepError(
                    f"너무 깊게 찔러서 인덱스를 벗어났습니다: {idx} (현재 깊이: {len(obj)})",
                    line,
                )
        raise LustTypeError(
            "인덱스 접근은 리스트/문자열/Bytes(정수), 딕셔너리(키) 또는 op_index를 구현한 role에만 가능합니다.",
            line,
        )

    def _call_role_bound_raw(
        self,
        instance: LustInstance,
        method: RoleMethod,
        args: List[Any],
        line: Optional[int],
        kwargs: Optional[Dict[str, Any]] = None,
    ) -> Any:
        fn = method.fn
        call_env = Environment(
            parent=fn.closure,
            bound_instance=instance,
            bound_class=method.owner_class,
        )
        call_env.define("self", instance, is_const=True)
        call_env.define("master", MasterProxy(instance, method.owner_class), is_const=True)
        return self._invoke_user_callable(
            f"{instance.role.name}.{fn.name}",
            fn,
            call_env,
            method.owner_class,
            args,
            line,
            kwargs=kwargs,
            async_err_label="비동기 메서드",
        )

    def _call_role_static_raw(
        self,
        role: LustRole,
        method: RoleMethod,
        args: List[Any],
        line: Optional[int],
        kwargs: Optional[Dict[str, Any]] = None,
    ) -> Any:
        fn = method.fn
        call_env = Environment(
            parent=fn.closure,
            bound_class=method.owner_class,
        )
        return self._invoke_user_callable(
            f"{role.name}.{fn.name}",
            fn,
            call_env,
            method.owner_class,
            args,
            line,
            kwargs=kwargs,
            async_err_label="비동기 메서드",
        )

    def _invoke_user_callable(
        self,
        fn_label: str,
        fn: LustFunction,
        call_env: Environment,
        class_ctx: Optional[LustRole],
        args: List[Any],
        line: Optional[int],
        *,
        kwargs: Optional[Dict[str, Any]] = None,
        async_err_label: str = "비동기 함수",
    ) -> Any:
        self._check_arity(fn_label, fn.params, args, line, kwargs=kwargs)
        is_gagged = "gag" in fn.decorators
        is_blindfolded = "blindfold" in fn.decorators
        stack = self._get_class_stack()

        if fn.is_generator:
            return self._create_generator_flow(
                fn_label, fn, call_env, class_ctx, args, line, kwargs=kwargs
            )

        if fn.is_async:
            promise = LustPromise(name=fn_label, interpreter=self)
            next_depth = self._get_call_depth() + 1
            if self.max_call_depth > 0 and next_depth > self.max_call_depth:
                err = OverstimulatedError(
                    f"비동기 호출 깊이가 한도({self.max_call_depth}회)를 초과했습니다.",
                    line,
                )
                self._track_promise(promise)
                promise._ruin(BlindfoldedError() if is_blindfolded else err)
                return promise

            self._tls.call_depth = next_depth
            stack.append(class_ctx)
            if is_gagged:
                self._tls.gag_depth = self._get_gag_depth() + 1
            try:
                self._bind_param_values(fn.params, args, call_env, line, kwargs=kwargs)
            except RecursionError:
                err = OverstimulatedError("호출 깊이가 한도를 초과했습니다.", line)
                self._track_promise(promise)
                promise._ruin(BlindfoldedError() if is_blindfolded else err)
                return promise
            except LustRuntimeError as exc:
                self._attach_error_context(exc, line)
                self._track_promise(promise)
                promise._ruin(BlindfoldedError() if is_blindfolded else exc)
                return promise
            except Exception as exc:
                self._track_promise(promise)
                promise._ruin(
                    BlindfoldedError()
                    if is_blindfolded
                    else RuinedPromiseError(f"{async_err_label} 인자 바인딩 중 오류: {exc}", line)
                )
                return promise
            finally:
                if is_gagged:
                    self._tls.gag_depth = self._get_gag_depth() - 1
                stack.pop()
                self._tls.call_depth = self._get_call_depth() - 1

            parent_gag = self._get_gag_depth()
            parent_files = list(self._get_file_stack())
            parent_frames = list(self._get_frame_stack())
            if parent_frames and line is not None:
                parent_frames[-1] = _ExecFrame(
                    parent_frames[-1].name, parent_frames[-1].file, line
                )

            def async_runner(base_call_depth: int = 0) -> None:
                a_next_depth = base_call_depth + 1
                if self.max_call_depth > 0 and a_next_depth > self.max_call_depth:
                    err = OverstimulatedError(
                        f"비동기 호출 깊이가 한도({self.max_call_depth}회)를 초과했습니다.",
                        line,
                    )
                    promise._ruin(BlindfoldedError() if is_blindfolded else err)
                    return
                self._reset_tls(
                    gag_depth=parent_gag + (1 if is_gagged else 0),
                    call_depth=a_next_depth,
                    file_stack=parent_files,
                    frame_stack=parent_frames,
                )
                a_stack = self._get_class_stack()
                a_stack.append(class_ctx)
                a_frames = self._get_frame_stack()
                a_frames.append(_ExecFrame(fn_label, fn.source_file, None))
                try:
                    if fn.is_block:
                        self.exec_block(fn.body, call_env, reuse_env=True)
                        promise._satisfy(None)
                    else:
                        promise._satisfy(self.eval_expr(fn.body, call_env))
                except _ClimaxSignal as sig:
                    promise._satisfy(sig.value)
                except (_SafewordSignal, _DeeperSignal):
                    err = LustRuntimeError(
                        "'safeword'/'deeper'는 반복문(thrust/caress) 내부에서만 사용할 수 있습니다.",
                        line,
                    )
                    self._attach_error_context(err, line)
                    promise._ruin(BlindfoldedError() if is_blindfolded else err)
                except RecursionError:
                    err = OverstimulatedError("호출 깊이가 한도를 초과했습니다.", line)
                    self._attach_error_context(err, line)
                    promise._ruin(BlindfoldedError() if is_blindfolded else err)
                except LustRuntimeError as exc:
                    self._attach_error_context(exc, line)
                    promise._ruin(BlindfoldedError() if is_blindfolded else exc)
                except Exception as exc:
                    promise._ruin(
                        BlindfoldedError()
                        if is_blindfolded
                        else RuinedPromiseError(f"{async_err_label} 실행 중 오류: {exc}", line)
                    )
                finally:
                    self._reset_tls()

            promise._schedule(async_runner)
            return promise

        next_depth = self._get_call_depth() + 1
        if self.max_call_depth > 0 and next_depth > self.max_call_depth:
            if is_blindfolded:
                raise BlindfoldedError() from None
            raise self._attach_error_context(
                OverstimulatedError(
                    f"호출 깊이가 너무 깊어 한도({self.max_call_depth}회)를 초과했습니다.",
                    line,
                ),
                line,
            )
        self._tls.call_depth = next_depth
        stack.append(class_ctx)
        frames = self._get_frame_stack()
        if frames and line is not None:
            frames[-1].line = line
        frames.append(_ExecFrame(fn_label, fn.source_file, None))
        if is_gagged:
            self._tls.gag_depth = self._get_gag_depth() + 1

        try:
            self._bind_param_values(fn.params, args, call_env, line, kwargs=kwargs)
            if fn.is_block:
                self.exec_block(fn.body, call_env, reuse_env=True)
                return None
            return self.eval_expr(fn.body, call_env)
        except _ClimaxSignal as sig:
            return sig.value
        except _DismissSignal:
            raise
        except (_SafewordSignal, _DeeperSignal):
            err = LustRuntimeError(
                "'safeword'/'deeper'는 반복문(thrust/caress) 내부에서만 사용할 수 있습니다.",
                line,
            )
            if is_blindfolded:
                raise BlindfoldedError() from None
            self._attach_error_context(err, line)
            raise err from None
        except RecursionError:
            if is_blindfolded:
                raise BlindfoldedError() from None
            raise self._attach_error_context(
                OverstimulatedError("호출 깊이가 한도를 초과했습니다.", line), line
            ) from None
        except LustRuntimeError as exc:
            if is_blindfolded:
                raise BlindfoldedError() from None
            self._attach_error_context(exc, line)
            raise
        except LustSyntaxError:
            if is_blindfolded:
                raise BlindfoldedError() from None
            raise
        finally:
            if is_gagged:
                self._tls.gag_depth = self._get_gag_depth() - 1
            frames.pop()
            stack.pop()
            self._tls.call_depth = self._get_call_depth() - 1

    def call_function(
        self,
        callee: Any,
        args: List[Any],
        line: Optional[int],
        kwargs: Optional[Dict[str, Any]] = None,
    ) -> Any:
        kw = kwargs or {}
        if isinstance(callee, LustTabooType):
            if kw:
                for k in kw:
                    if k not in ("message", "cause"):
                        raise LustTypeError(
                            f"'{callee.name}()'은(는) 알 수 없는 키워드 인자 '{k}'를 받을 수 없습니다 (message, cause 지원).",
                            line,
                        )
            if len(args) > 2:
                raise LustTypeError(
                    f"'{callee.name}()'은(는) 최대 2개의 인자(message, cause)만 받을 수 있습니다 (전달: {len(args)}개).",
                    line,
                )
            if len(args) >= 1 and "message" in kw:
                raise LustTypeError(
                    f"'{callee.name}()'의 'message' 인자가 중복 전달되었습니다.", line
                )
            if len(args) >= 2 and "cause" in kw:
                raise LustTypeError(
                    f"'{callee.name}()'의 'cause' 인자가 중복 전달되었습니다.", line
                )
            raw_msg = args[0] if len(args) >= 1 else kw.get("message")
            msg = "" if raw_msg is None and len(args) == 0 and "message" not in kw else format_lust_value(raw_msg)
            cause = args[1] if len(args) >= 2 else kw.get("cause")
            if cause is not None and not isinstance(cause, LustScar):
                raise LustTypeError(
                    f"'{callee.name}(message, cause)'의 두 번째 인자(cause)는 에러 객체(Error) 또는 dry여야 합니다.",
                    line,
                )
            exc = callee.create_error(msg, line, file=self._current_file_label(), cause=cause)
            return LustScar(exc)

        if isinstance(callee, LustRole):
            next_depth = self._get_call_depth() + 1
            if self.max_call_depth > 0 and next_depth > self.max_call_depth:
                raise self._attach_error_context(
                    OverstimulatedError(
                        f"호출 깊이가 너무 깊어 한도({self.max_call_depth}회)를 초과했습니다.",
                        line,
                    ),
                    line,
                )
            self._tls.call_depth = next_depth
            frames = self._get_frame_stack()
            if frames and line is not None:
                frames[-1].line = line
            frames.append(_ExecFrame(f"{callee.name}()", self._current_file_label(), None))
            try:
                inst = LustInstance(callee, interpreter=self)
                auto_field_slots: List[Tuple[Optional[LustRole], str, FieldSlot]] = []
                stack = self._get_class_stack()
                for role_cls in callee.lineage():
                    stack.append(role_cls)
                    try:
                        init_env = Environment(
                            parent=role_cls.closure,
                            bound_instance=inst,
                            bound_class=role_cls,
                        )
                        init_env.define("self", inst, is_const=True)
                        init_env.define("master", MasterProxy(inst, role_cls), is_const=True)
                        for fdecl in role_cls.field_decls:
                            val = self.eval_expr(fdecl.init, init_env)
                            prev_slot = (
                                None if fdecl.visibility == "locked" else inst.fields.get(fdecl.name)
                            )
                            slot_access_owner = (
                                (prev_slot.access_owner or prev_slot.owner)
                                if prev_slot is not None
                                else role_cls
                            )
                            slot = FieldSlot(
                                cell=VariableCell(value=val, is_const=fdecl.is_const),
                                visibility=fdecl.visibility,
                                owner=role_cls,
                                access_owner=slot_access_owner,
                            )
                            slot_key: Tuple[Optional[LustRole], str] = (
                                (role_cls, fdecl.name)
                                if fdecl.visibility == "locked"
                                else (None, fdecl.name)
                            )
                            if fdecl.visibility == "locked":
                                inst.locked_fields[(role_cls, fdecl.name)] = slot
                            else:
                                inst.fields[fdecl.name] = slot

                            existing_idx = next(
                                (
                                    idx
                                    for idx, (owner_k, name_k, _) in enumerate(auto_field_slots)
                                    if owner_k is slot_key[0] and name_k == slot_key[1]
                                ),
                                None,
                            )
                            if fdecl.is_const:
                                if existing_idx is not None:
                                    auto_field_slots.pop(existing_idx)
                            else:
                                entry = (slot_key[0], slot_key[1], slot)
                                if existing_idx is not None:
                                    auto_field_slots[existing_idx] = entry
                                else:
                                    auto_field_slots.append(entry)
                    finally:
                        stack.pop()

                init_method = inst.lookup_method(
                    "init", self._current_class(), line, optional=True
                )
                if init_method is not None:
                    self.call_function(BoundMethod(inst, init_method), args, line, kwargs=kw)
                elif args or kw:
                    if len(args) > len(auto_field_slots):
                        if not auto_field_slots:
                            raise LustTypeError(
                                f"role '{callee.name}'에 init 생성자 및 자동 초기화 가능한 인스턴스 touch 필드가 없지만 "
                                f"{len(args)}개의 인자가 전달되었습니다.",
                                line,
                            )
                        raise LustTypeError(
                            f"role '{callee.name}' 자동 생성자는 최대 {len(auto_field_slots)}개의 인자만 받을 수 있지만 "
                            f"{len(args)}개가 전달되었습니다.",
                            line,
                        )
                    assigned_names: set[str] = set()
                    for (_, fname, slot), arg_val in zip(auto_field_slots, args):
                        slot.cell.value = arg_val
                        assigned_names.add(fname)
                    if kw:
                        slots_by_name: Dict[str, FieldSlot] = {}
                        for _, fname, slot in auto_field_slots:
                            slots_by_name[fname] = slot
                        for k, v in kw.items():
                            if k in assigned_names:
                                raise LustTypeError(
                                    f"role '{callee.name}' 자동 생성자의 필드 '{k}'에 위치 인자와 키워드 인자가 동시에 전달되었습니다.",
                                    line,
                                )
                            if k not in slots_by_name:
                                raise LustTypeError(
                                    f"role '{callee.name}' 자동 생성자에 알 수 없는 필드 키워드 인자 '{k}'가 전달되었습니다.",
                                    line,
                                )
                            slots_by_name[k].cell.value = v
                return inst
            except LustRuntimeError as exc:
                self._attach_error_context(exc, line)
                raise
            finally:
                frames.pop()
                self._tls.call_depth = self._get_call_depth() - 1

        if isinstance(callee, StaticMethodRef):
            method = callee.method
            if method.wrapper is not None:
                rstack = self._get_method_receiver_stack()
                rstack.append(callee.role)
                try:
                    return self.call_function(method.wrapper, args, line, kwargs=kw)
                finally:
                    rstack.pop()
            return self._call_role_static_raw(callee.role, method, args, line, kw)

        if isinstance(callee, BoundMethod):
            method = callee.method
            if method.wrapper is not None:
                rstack = self._get_method_receiver_stack()
                rstack.append(callee.instance)
                try:
                    return self.call_function(method.wrapper, args, line, kwargs=kw)
                finally:
                    rstack.pop()
            return self._call_role_bound_raw(callee.instance, method, args, line, kw)

        if isinstance(callee, LustFunction):
            call_env = Environment(parent=callee.closure)
            lexical_cls = callee.closure.enclosing_class()
            return self._invoke_user_callable(
                callee.name,
                callee,
                call_env,
                lexical_cls,
                args,
                line,
                kwargs=kw,
                async_err_label="비동기 함수",
            )

        if callable(callee):
            try:
                return callee(*args, **kw) if kw else callee(*args)
            except _DismissSignal:
                raise
            except LustRuntimeError as err:
                self._attach_error_context(err, line)
                raise
            except LustError:
                raise
            except (_ClimaxSignal, _SafewordSignal, _DeeperSignal):
                raise LustRuntimeError(
                    "내장 콜백 내부에서 허용되지 않은 제어 흐름 탈출이 발생했습니다.", line
                ) from None
            except RecursionError:
                raise OverstimulatedError("호출 깊이가 한도를 초과했습니다.", line) from None
            except TypeError as err:
                if isinstance(callee, LustBuiltin):
                    try:
                        inspect.signature(callee.fn).bind(*args, **kw)
                    except (TypeError, ValueError):
                        raise LustTypeError(
                            f"'{callee.name}()' 호출 인자(개수 또는 키워드)가 올바르지 않습니다 (전달된 위치 인자: {len(args)}개).",
                            line,
                        ) from None
                    raise LustTypeError(
                        f"'{callee.name}()' 호출 중 인자 타입 오류가 발생했습니다.", line
                    ) from None
                raise LustTypeError(f"내장 함수 호출 오류: {err}", line)
            except Exception as err:
                if isinstance(callee, LustBuiltin):
                    raise LustRuntimeError(f"'{callee.name}()' 실행 중 오류 발생: {err}", line)
                raise LustRuntimeError(f"내장 호출 중 오류 발생: {err}", line)

        raise LustTypeError(f"호출할 수 없는 대상입니다: {format_lust_value(callee)}", line)

    def _eval_binary(self, op: str, left: Any, right: Any, line: int) -> Any:
        if op == "==":
            return _lust_equal(left, right)
        if op == "!=":
            return not _lust_equal(left, right)

        op_hook_map = {
            "+": "op_add",
            "-": "op_sub",
            "*": "op_mul",
            "/": "op_div",
            "~/": "op_floordiv",
            "%": "op_mod",
            "**": "op_pow",
            "<": "op_lt",
            "<=": "op_le",
            ">": "op_gt",
            ">=": "op_ge",
        }
        if isinstance(left, LustInstance) and op in op_hook_map:
            op_m = self._lookup_protocol_method(left, op_hook_map[op])
            if op_m is not None:
                return self.call_function(BoundMethod(left, op_m), [right], line)

        if op == "+":
            if isinstance(left, str) and isinstance(right, str):
                return left + right
            if isinstance(left, str) and isinstance(right, LustScar):
                return left + right.summary
            if isinstance(left, LustScar) and isinstance(right, str):
                return left.summary + right
            if isinstance(left, LustBytes) and isinstance(right, LustBytes):
                return LustBytes(left._data + right._data)
            if isinstance(left, list) and isinstance(right, list):
                return LustList(list(left) + list(right))
            if _is_number(left) and _is_number(right):
                try:
                    return left + right
                except OverflowError:
                    raise LustRuntimeError("수치 연산 결과가 허용 범위를 초과했습니다.", line)
            raise LustTypeError(
                "더하기(+)는 같은 타입(숫자/문자열/Bytes/리스트)끼리만 가능합니다. 딕셔너리 병합에는 .entangle()을 사용하세요.",
                line,
            )
        if op in ("<", "<=", ">", ">="):
            if (
                (_is_number(left) and _is_number(right))
                or (isinstance(left, str) and isinstance(right, str))
                or (isinstance(left, LustBytes) and isinstance(right, LustBytes))
            ):
                lv = left._data if isinstance(left, LustBytes) else left
                rv = right._data if isinstance(right, LustBytes) else right
                if op == "<":
                    return lv < rv
                if op == "<=":
                    return lv <= rv
                if op == ">":
                    return lv > rv
                return lv >= rv
            raise LustTypeError(
                f"연산자 '{op}'는 숫자끼리, 문자열끼리 또는 Bytes끼리만 사용할 수 있습니다.", line
            )
        if op in ("&", "|", "^", "<<", ">>"):
            if not (_is_int(left) and _is_int(right)):
                raise LustTypeError(f"비트 연산자 '{op}'는 정수(Number)끼리만 사용할 수 있습니다.", line)
            if op == "&":
                return left & right
            if op == "|":
                return left | right
            if op == "^":
                return left ^ right
            if right < 0:
                raise LustRuntimeError(f"비트 시프트('{op}') 횟수는 음수일 수 없습니다.", line)
            if op == "<<":
                if left != 0 and (right > self.MAX_POW_BITS or left.bit_length() + right > self.MAX_POW_BITS):
                    raise LustRuntimeError("비트 시프트 결과가 허용 한도를 초과했습니다.", line)
                return left << right
            return left >> right
        if op in ("-", "*", "/", "~/", "%", "**"):
            if _is_number(left) and _is_number(right):
                try:
                    if op == "-":
                        return left - right
                    if op == "*":
                        return left * right
                    if op == "/":
                        if right == 0:
                            raise LustRuntimeError("0으로 나눌 수 없습니다.", line)
                        return left / right
                    if op == "~/":
                        if right == 0:
                            raise LustRuntimeError("0으로 나눌 수 없습니다.", line)
                        return left // right
                    if op == "%":
                        if right == 0:
                            raise LustRuntimeError("0으로 나머지를 구할 수 없습니다.", line)
                        return left % right
                    if op == "**":
                        if (
                            isinstance(left, int)
                            and isinstance(right, int)
                            and right > 0
                            and abs(left) >= 2
                            and right * abs(left).bit_length() > self.MAX_POW_BITS
                        ):
                            raise LustRuntimeError("거듭제곱 결과가 허용 한도를 초과했습니다.", line)
                        try:
                            res = left ** right
                        except ZeroDivisionError:
                            raise LustRuntimeError("0을 음수 거듭제곱할 수 없습니다.", line)
                        if isinstance(res, complex):
                            raise LustRuntimeError(
                                "음수의 실수 거듭제곱(복소수)은 지원하지 않습니다.", line
                            )
                        return res
                except (OverflowError, MemoryError):
                    raise LustRuntimeError("수치 연산 결과가 허용 범위를 초과했습니다.", line)
            raise LustTypeError(f"연산자 '{op}'는 숫자끼리만 사용할 수 있습니다.", line)
        raise LustRuntimeError(f"지원하지 않는 연산자입니다: '{op}'", line)

    def _eval_cast(self, val: Any, target: str, line: int) -> Any:
        if target == "String":
            return format_lust_value(val)
        if target == "Number":
            if isinstance(val, bool):
                return 1 if val else 0
            if isinstance(val, (int, float)):
                return val
            if isinstance(val, str):
                text = val.strip()
                if not text:
                    raise LustTypeError(f"'{val}'을(를) Number로 roleplay할 수 없습니다.", line)
                is_plain_int = text.lstrip("+-").isdigit()
                try:
                    return int(text)
                except ValueError:
                    if is_plain_int:
                        raise LustRuntimeError(
                            "정수 문자열의 자릿수가 허용 한도를 초과했습니다.", line
                        )
                try:
                    return float(text)
                except (ValueError, OverflowError):
                    raise LustTypeError(f"'{val}'을(를) Number로 roleplay할 수 없습니다.", line)
            raise LustTypeError(
                f"'{format_lust_value(val)}'을(를) Number로 roleplay할 수 없습니다.", line
            )
        if target == "Bool":
            return is_truthy(val)
        if target == "Bytes":
            if isinstance(val, LustBytes):
                return LustBytes(val._data)
            if isinstance(val, str):
                return LustBytes(val.encode("utf-8"))
            if isinstance(val, list):
                raw_vals: List[int] = []
                for x in val:
                    if not _is_int(x) or not (0 <= x <= 255):
                        raise LustTypeError(
                            "리스트를 Bytes로 roleplay하려면 모든 요소가 0~255 정수여야 합니다.",
                            line,
                        )
                    raw_vals.append(x)
                return LustBytes(bytes(raw_vals))
            raise LustTypeError(
                f"'{format_lust_value(val)}'을(를) Bytes로 roleplay할 수 없습니다.", line
            )
        if target == "List":
            if isinstance(val, list):
                return LustList(val)
            if isinstance(val, LustSet):
                return val.to_list()
            if isinstance(val, LustFlow):
                return val.collect(line=line)
            if isinstance(val, LustBytes):
                return LustList(val._data)
            if isinstance(val, LustVow):
                return val.members()
            if isinstance(val, LustInstance):
                return LustList(self._iter_to_list(val, "roleplay_as List", line))
            if isinstance(val, (LustDict, dict)):
                return LustList(val.keys())
            if isinstance(val, str):
                return LustList(list(val))
            raise LustTypeError(
                f"'{format_lust_value(val)}'을(를) List로 roleplay할 수 없습니다.", line
            )
        if target == "Set":
            if isinstance(val, LustSet):
                return LustSet(val)
            if isinstance(val, list):
                return LustSet(val, line=line)
            if isinstance(val, LustFlow):
                return LustSet(val.collect(line=line), line=line)
            if isinstance(val, LustBytes):
                return LustSet(val._data, line=line)
            if isinstance(val, LustVow):
                return LustSet(val._member_list, line=line)
            if isinstance(val, LustInstance):
                return LustSet(self._iter_to_list(val, "roleplay_as Set", line), line=line)
            if isinstance(val, (LustDict, dict)):
                return LustSet(val.keys(), line=line)
            if isinstance(val, str):
                return LustSet(list(val), line=line)
            raise LustTypeError(
                f"'{format_lust_value(val)}'을(를) Set으로 roleplay할 수 없습니다.", line
            )
        raise LustTypeError(
            f"알 수 없는 roleplay_as 대상 타입입니다: '{target}' (String, Number, Bool, Bytes, List, Set 지원)", line
        )


# =============================================================================
# 7. CLI 및 대화형 REPL 실행기
# =============================================================================


REPL_HELP_TEXT = """\
LustScript (.ah) REPL 도움말
----------------------------
REPL 명령어:
  help            이 도움말 표시
  exit, quit      REPL 종료 (Ctrl+C / Ctrl+D 가능)

자주 쓰는 문법 요약:
  touch x = 10            변수 선언      chastity C = 3.14       상수 선언
  hard / soft / dry       불리언 / Null  b"raw" / flesh([65])    바이트열(Bytes)
  m"값: {x:.2f}"          문자열 보간    x ?? "기본값" / a?.b     Null 병합 · 옵셔널 체이닝
  x in arr / x not in d   포함 검사      7 ~/ 2 / (a & b)        정수 몫 · 비트 연산
  harem([1, 2, 2])        집합(Set)      vow Rank { A = 1, B }   열거형(Vow)
  taboo MyErr             커스텀 예외    swear(cond, "msg")      단언(assert)
  moan(x)                 표준 출력      whisper(x) / whimper(x) 디버그 / 에러 출력
  tease (cond) { ... }    조건문         fantasy (x) { scene ... } 구조적 패턴 매칭
  caress x in 1 all_the_way 5 { ... }    반복문 (범위: edging / all_the_way / pace)
  embrace res as r { ... }               자동 리소스 정리 (cuffs/heap/Flow/Pipe/Server/role)
  position f(a, **kw) { climax a }       함수·키워드 인자·제너레이터(tease_out)·커스텀 데코레이터
  pipe() / race([p1, p2])                채널(Pipe) · 프라미스 경주(race)
  invite "std/tryst" as tryst            표준 모듈 (pleasure, afterglow, vault, chamber, pillowtalk, fetish, tryst, trial)

팁: 중괄호 { ... } 나 블록 주석 /* ... */ 이 열려 있으면 자동으로 여러 줄 입력(... )으로 이어집니다.
CLI 실행 옵션은 터미널에서 --help 를 참고하세요."""


def _discover_test_files(paths: List[str]) -> List[Path]:
    targets = [Path(p) for p in paths] if paths else [Path.cwd()]
    found: List[Path] = []
    seen: set[str] = set()
    for target in targets:
        if not target.exists():
            raise FileNotFoundError(f"테스트 경로를 찾을 수 없습니다: '{target}'")
        if target.is_file():
            key = str(target.resolve())
            if key not in seen:
                seen.add(key)
                found.append(target)
        elif target.is_dir():
            for p in sorted(target.rglob("*.ah")):
                name = p.name
                if name.startswith("test_") or name.endswith("_test.ah"):
                    key = str(p.resolve())
                    if key not in seen:
                        seen.add(key)
                        found.append(p)
    return found


def run_tests(
    paths: List[str],
    *,
    debug: bool = True,
    max_thrust: Optional[int] = None,
    max_depth: Optional[int] = None,
    max_range: Optional[int] = None,
) -> int:
    try:
        files = _discover_test_files(paths)
    except FileNotFoundError as err:
        print(f"[에러] {err}", file=sys.stderr)
        return 1
    if not files:
        print("실행할 테스트 파일(test_*.ah / *_test.ah)을 찾지 못했습니다.", file=sys.stderr)
        return 1

    passed = 0
    failed = 0
    for fpath in files:
        interp = Interpreter(
            debug=debug,
            max_thrust=max_thrust,
            max_depth=max_depth,
            max_range=max_range,
        )
        try:
            source = fpath.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError) as err:
            print(f"[FAIL] {fpath}: 파일 읽기 실패 ({err})", file=sys.stderr)
            failed += 1
            continue
        try:
            interp.run(source, check_leaks=True, file_path=fpath)
        except LustError as err:
            print(f"[FAIL] {fpath} (로드 단계): {err}", file=sys.stderr)
            failed += 1
            continue

        test_fns = [
            (name, cell.value)
            for name, cell in interp.global_env.cells.items()
            if name.startswith("test_")
            and isinstance(cell.value, (LustFunction, BoundMethod, StaticMethodRef, LustBuiltin))
        ]
        if not test_fns:
            print(f"[PASS] {fpath.name}")
            passed += 1
            continue

        for tname, tfn in test_fns:
            try:
                interp.call_function(tfn, [], None)
                print(f"[PASS] {fpath.name}::{tname}")
                passed += 1
            except LustError as err:
                print(f"[FAIL] {fpath.name}::{tname} — {err}", file=sys.stderr)
                failed += 1

    total = passed + failed
    print(f"\n테스트 요약: 총 {total}개 중 {passed}개 통과, {failed}개 실패")
    return 0 if failed == 0 else 1


def check_syntax(source: str) -> Program:
    """코드를 실행하지 않고 렉싱과 파싱만 수행해 문법 오류를 검증합니다."""
    try:
        tokens = Lexer(source).tokenize()
        return Parser(tokens).parse()
    except RecursionError:
        raise OverstimulatedError("호출 또는 표현식 중첩 깊이가 한도를 초과했습니다.") from None


def run_repl(debug: bool = True, interp: Optional[Interpreter] = None) -> None:
    """문자열/주석을 무시하는 정확한 중괄호 카운터가 적용된 대화형 REPL."""
    if interp is None:
        interp = Interpreter(debug=debug)
    print(f"LustScript (.ah) {LUSTSCRIPT_VERSION} ({LUSTSCRIPT_EDITION}) Interactive REPL")
    print("도움말은 'help', 종료하려면 'exit' 또는 'quit'을 입력하세요.\n")

    buffer: List[str] = []

    while True:
        try:
            prompt = "... " if buffer else "ah> "
            line = input(prompt)
        except (EOFError, KeyboardInterrupt):
            print("\nREPL을 종료합니다.")
            break

        if not buffer and line.strip() == "help":
            print(REPL_HELP_TEXT)
            continue

        if not buffer and line.strip() in ("exit", "quit"):
            print("뒤처리 완료. REPL을 종료합니다.")
            break

        buffer.append(line)
        code = "\n".join(buffer)
        if count_brace_balance(code) <= 0:
            buffer.clear()
            if not code.strip():
                continue
            try:
                interp.run(code, check_leaks=False)
            except LustError as err:
                print(f"[에러] {err}", file=sys.stderr)


def _ensure_utf8_stdio() -> None:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except Exception:
                pass


def _read_source_from_stdin() -> str:
    source = sys.stdin.read()
    if source.startswith("\ufeff"):
        return source[1:]
    return source


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        add_help=False,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description=(
            f"LustScript (.ah) {LUSTSCRIPT_VERSION} ({LUSTSCRIPT_EDITION}) — "
            "단일 파일 인터프리터"
        ),
        epilog=(
            "실행 예시:\n"
            "  %(prog)s                              대화형 REPL 시작 (기본 동작)\n"
            "  %(prog)s hello.ah                     .ah 스크립트 파일 실행\n"
            "  %(prog)s script.ah arg1 arg2          스크립트에 CLI 인자(chamber.args()) 전달\n"
            '  %(prog)s -c "moan(1 + 2)"             한 줄 코드 즉시 실행\n'
            "  %(prog)s -                            표준 입력(stdin)에서 코드 실행\n"
            "  %(prog)s -i hello.ah                  파일 실행 후 상태를 유지한 채 REPL 진입\n"
            "  %(prog)s -q hello_world.ah            whisper() 디버그 로그 비활성화\n"
            "  %(prog)s --no-limits heavy.ah         thrust/range/재귀 상한 완화 실행\n"
            "  %(prog)s --check demo.ah              실행 없이 문법(렉싱·파싱)만 검사\n"
            "  %(prog)s --test [paths...]            .ah 테스트 파일(test_* 함수) 자동 실행\n"
            "  %(prog)s -V                           버전 정보 출력"
        ),
    )
    parser.add_argument(
        "file",
        nargs="?",
        help="실행할 .ah 소스 파일 경로 ('-' 지정 시 표준 입력에서 실행, 생략 시 REPL 시작)",
    )
    parser.add_argument(
        "script_args",
        nargs=argparse.REMAINDER,
        help="스크립트에 전달할 CLI 인자 (std/chamber의 args()로 조회)",
    )
    parser.add_argument(
        "-h",
        "--help",
        action="help",
        default=argparse.SUPPRESS,
        help="이 도움말 메시지를 표시하고 종료",
    )
    parser.add_argument(
        "-V",
        "--version",
        action="version",
        version=f"LustScript {LUSTSCRIPT_VERSION} ({LUSTSCRIPT_EDITION})",
        help="버전 정보를 출력하고 종료",
    )
    parser.add_argument(
        "-c",
        "--eval",
        dest="command",
        metavar="CODE",
        help="문자열로 전달된 LustScript 코드를 즉시 실행",
    )
    parser.add_argument(
        "-i",
        "--inspect",
        action="store_true",
        help="스크립트 또는 -c 코드 실행 후 현재 상태를 유지한 채 REPL 진입",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="코드를 실행하지 않고 문법(렉싱·파싱)만 검사",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="지정한 파일/디렉터리(생략 시 현재 폴더)의 test_*.ah/*_test.ah 및 test_* 함수 실행",
    )
    parser.add_argument(
        "-q",
        "--quiet",
        action="store_true",
        help="whisper() 디버그 로그 비활성화",
    )
    parser.add_argument(
        "--repl",
        action="store_true",
        help="대화형 REPL 모드 명시 시작 (파일 미지정 시 기본 동작)",
    )
    parser.add_argument(
        "--max-thrust",
        type=int,
        default=None,
        metavar="N",
        help="thrust 루프 최대 반복 횟수 (기본 100000, 0은 무제한)",
    )
    parser.add_argument(
        "--max-depth",
        type=int,
        default=None,
        metavar="N",
        help="함수/재귀 최대 호출 깊이 (기본 150, 최대 10000)",
    )
    parser.add_argument(
        "--max-range",
        type=int,
        default=None,
        metavar="N",
        help="범위 리스트/Flow.collect 최대 원소 수 (기본 100000, 0은 무제한)",
    )
    parser.add_argument(
        "--no-limits",
        action="store_true",
        help="thrust/range 상한을 무제한(0)으로, 호출 깊이를 1000으로 완화",
    )
    return parser


def main(argv: Optional[List[str]] = None) -> None:
    _ensure_utf8_stdio()
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    script_args: List[str] = list(args.script_args or [])
    if args.command is not None and args.file is not None:
        if args.file == "--":
            args.file = None
        else:
            parser.error("-c/--eval 옵션과 파일 경로는 함께 지정할 수 없습니다.")
    if script_args and script_args[0] == "--":
        script_args = script_args[1:]

    if args.max_thrust is not None and args.max_thrust < 0:
        parser.error("--max-thrust는 0 이상의 정수여야 합니다.")
    if args.max_range is not None and args.max_range < 0:
        parser.error("--max-range는 0 이상의 정수여야 합니다.")
    if args.max_depth is not None and not (1 <= args.max_depth <= 10000):
        parser.error("--max-depth는 1 이상 10000 이하의 정수여야 합니다.")

    max_thrust = 0 if args.no_limits and args.max_thrust is None else args.max_thrust
    max_range = 0 if args.no_limits and args.max_range is None else args.max_range
    max_depth = 1000 if args.no_limits and args.max_depth is None else args.max_depth

    if args.repl and (args.command is not None or args.file is not None):
        parser.error(
            "--repl 옵션은 파일 경로 또는 -c/--eval과 함께 사용할 수 없습니다. "
            "실행 후 REPL로 이어가려면 -i/--inspect를 사용하세요."
        )

    if args.test:
        if args.repl or args.inspect or args.check or args.command is not None:
            parser.error("--test 옵션은 --repl, -i/--inspect, --check, -c/--eval과 함께 사용할 수 없습니다.")
        test_paths: List[str] = []
        if args.file is not None:
            test_paths.append(args.file)
        test_paths.extend(script_args)
        exit_rc = run_tests(
            test_paths,
            debug=not args.quiet,
            max_thrust=max_thrust,
            max_depth=max_depth,
            max_range=max_range,
        )
        sys.exit(exit_rc)

    if args.check:
        if args.repl or args.inspect:
            parser.error("--check 옵션은 --repl 또는 -i/--inspect 옵션과 함께 사용할 수 없습니다.")
        if args.command is None and args.file is None:
            parser.error(
                "--check 옵션에는 검사할 파일 경로, -c/--eval 코드, 또는 '-' (표준 입력)가 필요합니다."
            )

    if args.command is None and args.file is None:
        interp_repl = Interpreter(
            debug=not args.quiet,
            script_args=script_args,
            max_thrust=max_thrust,
            max_depth=max_depth,
            max_range=max_range,
        )
        run_repl(debug=not args.quiet, interp=interp_repl)
        return

    file_path: Optional[Path] = None
    if args.command is not None:
        source = args.command
    elif args.file == "-":
        try:
            source = _read_source_from_stdin()
        except (OSError, UnicodeDecodeError) as err:
            print(f"표준 입력을 읽을 수 없습니다: {err}", file=sys.stderr)
            sys.exit(1)
    else:
        file_path = Path(args.file)
        try:
            source = file_path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError) as err:
            print(f"파일을 읽을 수 없습니다: {err}", file=sys.stderr)
            sys.exit(1)

    if args.test:
        if args.repl or args.inspect or args.check or args.command is not None:
            parser.error("--test 옵션은 --repl, -i/--inspect, --check, -c/--eval과 함께 사용할 수 없습니다.")
        test_paths: List[str] = []
        if args.file is not None:
            test_paths.append(args.file)
        test_paths.extend(script_args)
        exit_rc = run_tests(
            test_paths,
            debug=not args.quiet,
            max_thrust=max_thrust,
            max_depth=max_depth,
            max_range=max_range,
        )
        sys.exit(exit_rc)

    if args.check:
        try:
            check_syntax(source)
        except LustError as err:
            print(err, file=sys.stderr)
            sys.exit(1)
        return

    interp = Interpreter(
        debug=not args.quiet,
        script_args=script_args,
        max_thrust=max_thrust,
        max_depth=max_depth,
        max_range=max_range,
    )
    try:
        interp.run(source, check_leaks=not args.inspect, file_path=file_path)
    except LustError as err:
        print(err, file=sys.stderr)
        if not args.inspect:
            sys.exit(1)

    if interp.exit_code is not None and not args.inspect:
        sys.exit(interp.exit_code)

    if args.inspect:
        run_repl(debug=not args.quiet, interp=interp)


if __name__ == "__main__":
    main()