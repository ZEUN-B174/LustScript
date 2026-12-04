r"""
LustScript (.ah) Interpreter v2.2 (Full-Immersion Edition)
==========================================================
컴퓨터공학의 핵심 개념과 심화 문법을 LustScript 어휘와 세계관으로 완벽 구현한
단일 파일 재귀 하강(Recursive-Descent) 인터프리터입니다.

지원 기능:
- 프로그램 구조: foreplay { ... } aftercare (누락 시 NoAftercareWarning)
- 변수/상수/구조 분해: touch / chastity (재할당 시 ChastityViolationError),
  리스트·딕셔너리 구조 분해(touch [a, *rest] = ..., touch {k, k2: v = 0} = ...), 다중 대입(a, b = b, a)
- 리터럴/컬렉션/형변환/타입 검사: hard, soft, dry, 숫자(1_000, 1e5, 0xff, 0b1010, 0o77),
  문자열("..."/'...', \uXXXX/\u{...}/\xXX/\0), Moan-string(m"...{expr}..."),
  리스트([..., *xs]), 딕셔너리({k: v, **d}), roleplay_as, taste(x), x fits Type|Role|Contract
- 연산자: 산술(+, -, *, /, %, **), 단항(+, -, not), 복합 대입(+=, -=, *=, /=, %=, **=),
  비교(==, !=, 숫자/문자열 < <= > >=), 삼항 조건(cond ? a : b), 논리(and, or, not), 증감(harder, gentler)
- 컬렉션/문자열 전용 메서드 & collar 락 (파이썬 내장 메서드 누수 완전 차단):
  - 공통 길이: .depth()
  - List: slide_in, slip_in, pull_out, banish, cleanse, tame, dress_up, seduce, melt_into, stroke,
          holds, spot, lace, peel, flip, hold_back, collar, uncollar, is_collared, spoil, depth
  - Dict: kinks, desires, pairs, into, peek, unfasten, cleanse, entangle, claim, confess,
          collar, uncollar, is_collared, spoil, depth
  - String: scream, purr, undress, tear, swap, hides, leads_with, trails_with,
            peel, muffle, pant, depth
  - 전용 예외: TooDeepError, OverstimulatedError, RangeLimitError, DryCollectionError,
              DryPullOutError, HardLimitError, TabooKeyError, ChastityViolationError,
              CollarViolationError
- 제어문: tease / rough, fantasy / scene / rough (다중 분기), thrust (무한루프 시 IgnoredSafewordException),
          caress [i,] x in iterable { ... }, 범위 표현식(edging / all_the_way / pace), deeper, safeword
- 함수/클로저: position (기본값 매개변수, *rest 가변 인자, 호출 스프레드 *arr, 후행 쉼표),
               climax (도달 불가 코드 감지 시 PrematureClimaxError), one_night (람다)
- 데코레이터: @gag (moan 음소거), @blindfold (에러 위치 및 원인 은폐)
- 예외 처리: beg / punish (타입별 다중 분기 punish (ErrType as err) 지원) / soothe / spank
- 입출력/유틸: moan, whimper, whisper, swallow, refractory(ms), taste(x)
- 가상 raw 메모리: raw { ... }, leash(var), yank(ptr), stretch(val), drain(ptr), maid()
  (해제된 메모리 접근 시 BarebackSegfault, 미해제 종료 시 StickyLeakWarning)
- 동시성/동기화: cuffs (tie_up / untie, 데드락 시 TangledBondageError), partner (단일 스레드), orgy (워커 파트너 스레드 풀)
- 객체지향/상속: dom role / role / sub, contract / submits_to, obey, master, self,
  freeuse (정적 필드·메서드), position moan_as() (문자열화 훅),
  접근 제어자 exposed / intimate / locked (상속 간 locked 필드·메서드 완전 격리 지원,
  위반 시 BoundaryViolationError, ContractBreachError, DisobedienceError)
- 비동기/프라미스: crave position (공용 스레드 풀 기반), kneel expr (단일/리스트 병렬 대기),
  Promise 상태(aching / satisfied / ruined), .then() / .on_ruin() 체이닝
- 모듈 시스템: invite "module.ah" [as alias], from "module.ah" invite a, b [as c],
  내장 표준 모듈("std/pleasure", "std/afterglow"), 모듈 캐싱 및 순환 참조 감지(CircularInviteError)

사용법:
  python LustScript.py                # 내장 종합 데모 실행
  python LustScript.py script.ah      # .ah 파일 실행
  python LustScript.py --repl         # 대화형 REPL 모드 실행
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime
import inspect
import math as py_math
import queue
import random as py_random
import sys
import weakref
import tempfile
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple


# =============================================================================
# 1. 커스텀 에러 및 내부 제어 시그널 정의
# =============================================================================

class LustError(Exception):
    """LustScript 모든 예외의 최상위 클래스."""

    def __init__(self, message: str, line: Optional[int] = None) -> None:
        self.raw_message = message
        self.line = line
        loc = f" [line {line}]" if line is not None else ""
        super().__init__(f"{self.__class__.__name__}{loc}: {message}")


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
}


# 내부 제어 흐름용 시그널 (일반 예외로 잡히지 않도록 Exception 직접 상속)
class _ClimaxSignal(Exception):
    def __init__(self, value: Any) -> None:
        self.value = value


class _SafewordSignal(Exception):
    pass


class _DeeperSignal(Exception):
    pass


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
}

COMPOUND_ASSIGN_OPS = {
    "PLUS_ASSIGN": "+",
    "MINUS_ASSIGN": "-",
    "STAR_ASSIGN": "*",
    "SLASH_ASSIGN": "/",
    "PERCENT_ASSIGN": "%",
    "STAR_STAR_ASSIGN": "**",
}


VALID_DECORATORS = frozenset({"gag", "blindfold"})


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
    line: int = 0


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


@dataclass
class DestructVarDecl:
    pattern: Any  # DestructListPattern | DestructDictPattern
    value: Any
    is_const: bool
    line: int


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
class SceneBranch:
    values: List[Any]
    body: List[Any]
    line: int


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


@dataclass
class ClimaxStmt:
    value: Optional[Any]
    line: int


@dataclass
class PunishClause:
    err_types: Optional[List[str]]  # None이면 전체 LustRuntimeError 포착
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
    value: Any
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


@dataclass
class FromInviteStmt:
    module_path: str
    items: List[Tuple[str, str]]  # (orig_name, bind_name)
    line: int


@dataclass
class CravePositionDecl:
    name: str
    params: List[ParamSpec]
    body: List[Any]
    decorators: List[str]
    line: int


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


@dataclass
class RoleDecl:
    name: str
    parent_name: Optional[str]
    contracts: List[str]
    fields: List[RoleFieldDecl]
    methods: List[RoleMethodDecl]
    is_dom: bool
    line: int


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
    parts: List[Tuple[bool, Any]]  # (is_expr, str | Expr)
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


# =============================================================================
# 4. 파서 (Recursive-Descent Parser)
# =============================================================================

class Parser:
    """토큰 스트림을 LustScript AST로 변환합니다."""

    def __init__(self, tokens: List[Token]) -> None:
        self.tokens = tokens
        self.pos = 0
        self._loop_depth = 0
        self._func_depth = 0

    def _current(self) -> Token:
        return self.tokens[self.pos]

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
        """매개변수 목록(기본값, *rest 가변 인자, 후행 쉼표, 중복 검사 포함)을 파싱합니다."""
        self._expect("LPAREN", "'('가 필요합니다.")
        params: List[ParamSpec] = []
        seen_names: set[str] = set()
        seen_default = False
        seen_variadic = False

        if not self._check("RPAREN"):
            while True:
                if self._check("RPAREN"):
                    break
                if seen_variadic:
                    raise LustSyntaxError(
                        "가변 인자(*rest)는 매개변수 목록의 마지막에만 둘 수 있습니다.",
                        self._current().line,
                    )
                is_variadic = bool(self._match("STAR"))
                ptok = self._expect("IDENT", "매개변수 이름이 필요합니다.")
                if ptok.value in seen_names:
                    raise LustSyntaxError(
                        f"매개변수 이름 '{ptok.value}'이(가) 중복되었습니다.", ptok.line
                    )
                seen_names.add(ptok.value)

                default_expr: Optional[Any] = None
                has_default = False
                if is_variadic:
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
        self._skip_semicolons()
        while not self._check("RBRACE") and not self._check("EOF"):
            stmts.append(self._parse_statement())
            self._skip_semicolons()
        self._expect("RBRACE", "'}' 블록 닫기가 필요합니다.")
        return stmts

    def _parse_statement(self) -> Any:
        start_line = self._current().line
        decorators: List[str] = []
        is_async = False
        while True:
            if self._match("AT"):
                dec_tok = self._expect("IDENT", "데코레이터 이름이 필요합니다.")
                if dec_tok.value not in VALID_DECORATORS:
                    raise LustSyntaxError(
                        f"알 수 없는 데코레이터입니다: '@{dec_tok.value}' (@gag, @blindfold만 지원).",
                        dec_tok.line,
                    )
                decorators.append(dec_tok.value)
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
                return CravePositionDecl(
                    name=pdecl.name,
                    params=pdecl.params,
                    body=pdecl.body,
                    decorators=pdecl.decorators,
                    line=start_line,
                )
            return pdecl

        tok = self._current()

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
        if tok.kind == "BEG":
            return self._parse_beg_punish()
        if tok.kind == "SPANK":
            self.pos += 1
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
                values: List[Any] = [self._parse_expression()]
                while self._match("COMMA"):
                    values.append(self._parse_expression())
                body = self._parse_block()
                scenes.append(SceneBranch(values, body, scene_tok.line))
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
        return PositionDecl(name_tok.value, params, body, decorators, tok.line)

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
            elif isinstance(stmt, (ForeplayStmt, RawBlockStmt)):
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
            err_types: Optional[List[str]] = None
            if self._check("COMMA") or self._check("AS"):
                err_types = [first_tok.value]
                while self._match("COMMA"):
                    err_types.append(self._expect("IDENT", "예외 타입 이름이 필요합니다.").value)
                self._expect("AS", "예외 타입 지정 뒤에는 'as 변수명'이 필요합니다.")
                err_name = self._expect("IDENT", "예외 변수 이름이 필요합니다.").value
                for tname in err_types:
                    if tname not in RUNTIME_ERROR_TYPES:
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
            decorators: List[str] = []
            visibility = "exposed"
            vis_specified = False
            is_override = False
            is_async = False
            is_static = False

            while True:
                if self._match("AT"):
                    dec_tok = self._expect("IDENT", "데코레이터 이름이 필요합니다.")
                    if dec_tok.value not in VALID_DECORATORS:
                        raise LustSyntaxError(
                            f"알 수 없는 데코레이터입니다: '@{dec_tok.value}' (@gag, @blindfold만 지원).",
                            dec_tok.line,
                        )
                    decorators.append(dec_tok.value)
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
        expr = self._parse_or()
        if self._match("QUESTION"):
            q_tok = self._previous()
            then_expr = self._parse_expression()
            self._expect("COLON", "삼항 조건 표현식('?')에는 ':'가 필요합니다.")
            else_expr = self._parse_ternary()
            return TernaryExpr(expr, then_expr, else_expr, q_tok.line)
        return expr

    def _parse_or(self) -> Any:
        expr = self._parse_and()
        while self._match("OR"):
            op_tok = self._previous()
            right = self._parse_and()
            expr = BinaryExpr("or", expr, right, op_tok.line)
        return expr

    def _parse_and(self) -> Any:
        expr = self._parse_equality()
        while self._match("AND"):
            op_tok = self._previous()
            right = self._parse_equality()
            expr = BinaryExpr("and", expr, right, op_tok.line)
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
            else:
                break
        return expr

    def _parse_range(self) -> Any:
        expr = self._parse_term()
        if self._match("EDGING", "ALL_THE_WAY"):
            op_tok = self._previous()
            inclusive = op_tok.kind == "ALL_THE_WAY"
            end = self._parse_term()
            step: Optional[Any] = None
            if self._match("PACE"):
                step = self._parse_term()
            return RangeExpr(expr, end, step, inclusive, op_tok.line)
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
        while self._match("STAR", "SLASH", "PERCENT"):
            op_tok = self._previous()
            right = self._parse_unary()
            expr = BinaryExpr(op_tok.value, expr, right, op_tok.line)
        return expr

    def _parse_unary(self) -> Any:
        if self._match("NOT", "MINUS", "PLUS"):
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
            type_tok = self._expect("IDENT", "형변환 타입명(String, Number, Bool, List)이 필요합니다.")
            expr = CastExpr(expr, type_tok.value, cast_tok.line)
        return expr

    def _parse_postfix(self) -> Any:
        expr = self._parse_primary()
        while True:
            if self._match("DOT"):
                attr_tok = self._expect("IDENT", "속성 또는 메서드 이름이 필요합니다.")
                expr = MemberExpr(expr, attr_tok.value, attr_tok.line)
            elif self._check("LPAREN") and self._current().line == self._previous().line:
                lparen = self._current()
                self.pos += 1
                args: List[Any] = []
                if not self._check("RPAREN"):
                    while True:
                        if self._check("RPAREN"):
                            break
                        if self._match("STAR"):
                            star_line = self._previous().line
                            args.append(SpreadExpr(self._parse_expression(), star_line))
                        else:
                            args.append(self._parse_expression())
                        if not self._match("COMMA"):
                            break
                self._expect("RPAREN", "함수 호출을 닫는 ')'가 필요합니다.")
                expr = CallExpr(expr, args, lparen.line)
            elif self._check("LBRACKET") and self._current().line == self._previous().line:
                lbr = self._current()
                self.pos += 1
                idx_expr = self._parse_expression()
                self._expect("RBRACKET", "인덱스 접근을 닫는 ']'가 필요합니다.")
                expr = IndexExpr(expr, idx_expr, lbr.line)
            else:
                break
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
        if self._match("MOAN_STRING"):
            parsed_parts: List[Tuple[bool, Any]] = []
            for is_expr, content, part_line in tok.value:
                if not is_expr:
                    parsed_parts.append((False, content))
                else:
                    sub_tokens = Lexer(content, start_line=part_line).tokenize()
                    sub_parser = Parser(sub_tokens)
                    sub_expr = sub_parser._parse_expression()
                    sub_parser._expect(
                        "EOF",
                        "moan-string 보간('{...}') 안에는 단일 표현식만 넣을 수 있습니다.",
                    )
                    parsed_parts.append((True, sub_expr))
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
                return OneNightExpr(params, body, True, tok.line)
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
    if isinstance(a, (list, LustDict)) or isinstance(b, (list, LustDict)):
        return False
    return bool(a == b)


class LustBuiltin:
    """파이썬 함수/메서드 내부 구현 노출을 막는 LustScript 내장 호출 래퍼."""

    __slots__ = ("name", "fn")

    def __init__(self, name: str, fn: Callable[..., Any]) -> None:
        self.name = name
        self.fn = fn

    def __call__(self, *args: Any) -> Any:
        return self.fn(*args)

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
                            env.bound_instance._find_any_locked_method(name)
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

    def assign(self, name: str, value: Any, line: Optional[int] = None) -> None:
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
    ) -> None:
        self.name = name
        self.exports = exports
        self.source = source
        self._cells = cells

    def has_attr(self, attr: str) -> bool:
        if self._cells is not None:
            return attr in self._cells
        return attr in self.exports

    def get_attr(self, attr: str, line: Optional[int] = None) -> Any:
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
                self._interpreter._reset_tls()
                self._done.set()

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
            if next_depth > self._interpreter.MAX_CALL_DEPTH:
                promise._ruin(
                    OverstimulatedError(
                        f"호출 깊이가 너무 깊어 한도({self._interpreter.MAX_CALL_DEPTH}회)를 초과했습니다."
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
            if next_depth > self._interpreter.MAX_CALL_DEPTH:
                chained._ruin(
                    OverstimulatedError(
                        f"비동기 체이닝 깊이가 한도({self._interpreter.MAX_CALL_DEPTH}회)를 초과했습니다."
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
            if next_depth > self._interpreter.MAX_CALL_DEPTH:
                chained._ruin(
                    OverstimulatedError(
                        f"비동기 체이닝 깊이가 한도({self._interpreter.MAX_CALL_DEPTH}회)를 초과했습니다."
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
                    res = self._interpreter.call_function(callback, [str(err)], None)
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
            self._find_any_locked_method(name) or self.role._find_any_locked_static_method(name)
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
    if isinstance(value, list):
        return "List"
    if isinstance(value, (LustDict, dict)):
        return "Dict"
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
    "List": lambda v: isinstance(v, list),
    "Dict": lambda v: isinstance(v, (LustDict, dict)),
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
    if isinstance(value, (str, list, LustDict, dict)) and len(value) == 0:
        return False
    return True


def ensure_dict_key(key: Any, line: Optional[int] = None) -> Any:
    if isinstance(key, float) and py_math.isnan(key):
        raise TabooKeyError("NaN은 딕셔너리 키로 사용할 수 없습니다.", line)
    if isinstance(key, (str, int, float, bool)) or key is None:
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

    def __init__(self, debug: bool = True, async_workers: int = 64) -> None:
        self.debug = debug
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

    def _reset_tls(
        self,
        gag_depth: int = 0,
        call_depth: int = 0,
        file_stack: Optional[List[Path]] = None,
    ) -> None:
        self._tls.gag_depth = gag_depth
        self._tls.raw_depth = 0
        self._tls.class_stack = []
        self._tls.call_depth = call_depth
        self._tls.formatting_ids = set()
        self._tls.file_stack = list(file_stack) if file_stack is not None else []

    def _get_formatting_ids(self) -> set[int]:
        ids = getattr(self._tls, "formatting_ids", None)
        if ids is None:
            ids = set()
            self._tls.formatting_ids = ids
        return ids

    def _snapshot_tls(
        self,
    ) -> Tuple[int, int, List[Optional[LustRole]], int, set[int], List[Path]]:
        return (
            self._get_gag_depth(),
            self._get_raw_depth(),
            list(self._get_class_stack()),
            self._get_call_depth(),
            set(self._get_formatting_ids()),
            list(self._get_file_stack()),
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
        try:
            source = candidate.read_text(encoding="utf-8-sig")
            tokens = Lexer(source).tokenize()
            program = Parser(tokens).parse()
            mod_env = Environment(
                parent=self.builtins_env, protected_parent=self.builtins_env
            )
            for stmt in program.statements:
                self.exec_stmt(stmt, mod_env)
            exports = {k: cell.value for k, cell in mod_env.cells.items()}
            module_obj = LustModule(
                name=candidate.stem,
                exports=exports,
                source=str(candidate.name),
                cells=mod_env.cells,
            )
            with self._module_lock:
                self._module_cache[resolved] = module_obj
            return module_obj
        except (OSError, UnicodeDecodeError) as err:
            raise ModuleInviteError(f"모듈 읽기 실패 ('{raw_path}'): {err}", line)
        finally:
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
        if file_path is not None:
            self._file_stack.append(file_path.resolve())
        try:
            tokens = Lexer(source).tokenize()
            program = Parser(tokens).parse()
            for stmt in program.statements:
                self.exec_stmt(stmt, self.global_env)
        except _ClimaxSignal:
            raise LustRuntimeError("'climax'는 함수(position/one_night) 내부에서만 사용할 수 있습니다.") from None
        except (_SafewordSignal, _DeeperSignal):
            raise LustRuntimeError("'safeword'/'deeper'는 반복문(thrust/caress) 내부에서만 사용할 수 있습니다.") from None
        except RecursionError:
            raise OverstimulatedError("호출 또는 표현식 중첩 깊이가 한도를 초과했습니다.") from None
        finally:
            if file_path is not None:
                self._file_stack.pop()

        if check_leaks:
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
        min_req = sum(1 for p in params if not p.has_default and not p.is_variadic)
        has_var = any(p.is_variadic for p in params)
        max_allowed = None if has_var else len(params)
        return min_req, max_allowed

    def _check_arity(
        self,
        fn_label: str,
        params: List[ParamSpec],
        args: List[Any],
        line: Optional[int],
    ) -> None:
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

    def _bind_param_values(
        self,
        params: List[ParamSpec],
        args: List[Any],
        call_env: Environment,
        line: Optional[int],
    ) -> None:
        regular_idx = 0
        for p in params:
            if p.is_variadic:
                rest_vals = LustList(args[regular_idx:])
                call_env.define(p.name, rest_vals, is_const=False, line=line)
                break
            if regular_idx < len(args):
                val = args[regular_idx]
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
    ) -> None:
        self._check_arity(fn_label, params, args, line)
        self._bind_param_values(params, args, call_env, line)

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
            else:
                raise LustTypeError("리스트 또는 딕셔너리 인덱스에만 대입할 수 있습니다.", line)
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
                cell = env.resolve_cell(stmt.target.name, stmt.line)
                if cell.is_const:
                    raise ChastityViolationError(
                        f"잠겨 있는 상수 '{stmt.target.name}'에 억지로 손을 댔습니다.",
                        stmt.line,
                    )
                rhs = self.eval_expr(stmt.value, env)
                cell.value = self._eval_binary(stmt.op, cell.value, rhs, stmt.line)
            elif isinstance(stmt.target, YankExpr):
                self._require_raw("yank()", stmt.line)
                ptr = self.eval_expr(stmt.target.ptr_expr, env)
                if not isinstance(ptr, (VarPointer, HeapPointer)):
                    raise BarebackSegfault("포인터가 아닌 값에 yank 복합 대입을 시도했습니다.", stmt.line)
                cur = ptr.read(stmt.line)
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
                else:
                    raise LustTypeError("복합 대입은 리스트 또는 딕셔너리 요소에만 가능합니다.", stmt.line)
            elif isinstance(stmt.target, MemberExpr):
                obj = self.eval_expr(stmt.target.obj, env)
                if isinstance(obj, LustInstance):
                    cur = obj.get_attr(stmt.target.attr, self._current_class(), stmt.line)
                    rhs = self.eval_expr(stmt.value, env)
                    obj.set_field(
                        stmt.target.attr,
                        self._eval_binary(stmt.op, cur, rhs, stmt.line),
                        self._current_class(),
                        stmt.line,
                    )
                elif isinstance(obj, LustRole):
                    cur = obj.get_static_attr(stmt.target.attr, self._current_class(), stmt.line)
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
                for val_expr in branch.values:
                    if _lust_equal(subject, self.eval_expr(val_expr, env)):
                        self.exec_block(branch.body, env)
                        matched = True
                        break
                if matched:
                    break
            if not matched and stmt.default_body is not None:
                self.exec_block(stmt.default_body, env)
            return

        if isinstance(stmt, ThrustStmt):
            iterations = 0
            while is_truthy(self.eval_expr(stmt.condition, env)):
                iterations += 1
                if iterations > self.MAX_THRUST_ITERATIONS:
                    raise IgnoredSafewordException(
                        f"thrust 루프가 {self.MAX_THRUST_ITERATIONS}회를 초과하여 강제 중단되었습니다.",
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
            target = self.eval_expr(stmt.iterable, env)
            if isinstance(target, (LustDict, dict)):
                entries: List[Tuple[Any, ...]] = (
                    [(k,) for k in list(target.keys())]
                    if stmt.second_var is None
                    else [(k, v) for k, v in list(target.items())]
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
                    "caress 순회는 리스트, 딕셔너리, 문자열에만 사용할 수 있습니다.",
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
            fn = LustFunction(
                name=stmt.name,
                params=stmt.params,
                body=stmt.body,
                is_block=True,
                closure=env,
                decorators=stmt.decorators,
            )
            env.define(stmt.name, fn, is_const=False, line=stmt.line)
            return

        if isinstance(stmt, ClimaxStmt):
            val = self.eval_expr(stmt.value, env) if stmt.value is not None else None
            raise _ClimaxSignal(val)

        if isinstance(stmt, BegPunishStmt):
            try:
                try:
                    self.exec_block(stmt.try_body, env)
                except RecursionError:
                    raise OverstimulatedError(
                        "호출 또는 표현식 중첩 깊이가 한도를 초과했습니다.", stmt.line
                    ) from None
            except LustRuntimeError as err:
                handled = False
                for clause in stmt.punish_clauses:
                    if clause.err_types is None or any(
                        isinstance(err, RUNTIME_ERROR_TYPES[tname]) for tname in clause.err_types
                    ):
                        catch_env = Environment(parent=env)
                        catch_env.define(clause.err_name, str(err), is_const=False, line=clause.line)
                        self.exec_block(clause.body, catch_env, reuse_env=True)
                        handled = True
                        break
                if not handled:
                    raise
            finally:
                if stmt.soothe_body is not None:
                    self.exec_block(stmt.soothe_body, env)
            return

        if isinstance(stmt, SpankStmt):
            val = self.eval_expr(stmt.value, env)
            raise SpankError(format_lust_value(val), stmt.line)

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
            fn = LustFunction(
                name=stmt.name,
                params=stmt.params,
                body=stmt.body,
                is_block=True,
                closure=env,
                decorators=stmt.decorators,
                is_async=True,
            )
            env.define(stmt.name, fn, is_const=False, line=stmt.line)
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
                        decorators=mdecl.decorators,
                        is_async=mdecl.is_async,
                    )
                    role_obj.static_methods[mdecl.name] = RoleMethod(
                        fn=fn,
                        visibility=mdecl.visibility,
                        owner_class=role_obj,
                        is_override=False,
                        access_owner=static_access_owner,
                    )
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
                    decorators=mdecl.decorators,
                    is_async=mdecl.is_async,
                )
                role_obj.methods[mdecl.name] = RoleMethod(
                    fn=fn,
                    visibility=mdecl.visibility,
                    owner_class=role_obj,
                    is_override=mdecl.is_override,
                    access_owner=method_access_owner,
                )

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

    def eval_expr(self, expr: Any, env: Environment) -> Any:
        if isinstance(expr, LiteralExpr):
            return expr.value

        if isinstance(expr, MoanStringExpr):
            chunks: List[str] = []
            for is_expr, part in expr.parts:
                if is_expr:
                    chunks.append(format_lust_value(self.eval_expr(part, env)))
                else:
                    chunks.append(part)
            return "".join(chunks)

        if isinstance(expr, ListExpr):
            items: List[Any] = []
            for el in expr.elements:
                if isinstance(el, SpreadExpr):
                    seq = self.eval_expr(el.expr, env)
                    if not isinstance(seq, list):
                        raise LustTypeError("리스트 스프레드(*) 대상은 리스트여야 합니다.", el.line)
                    items.extend(seq)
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
            if expr.op == "-":
                if _is_number(val):
                    return -val
                raise LustTypeError("단항 '-'는 숫자에만 적용할 수 있습니다.", expr.line)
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
            if isinstance(expr.target, LiteralExpr) and expr.target.value is None:
                return val is None
            if isinstance(expr.target, VarExpr) and expr.target.name in BUILTIN_TYPE_CHECKS:
                try:
                    shadow = env.get(expr.target.name, expr.line)
                except LustNameError:
                    return BUILTIN_TYPE_CHECKS[expr.target.name](val)
                if isinstance(shadow, LustRole):
                    return isinstance(val, LustInstance) and val.role.is_sub_of(shadow)
                if isinstance(shadow, LustContract):
                    return isinstance(val, LustInstance) and any(
                        shadow in cls.contracts for cls in val.role.lineage()
                    )
                return BUILTIN_TYPE_CHECKS[expr.target.name](val)
            target_val = self.eval_expr(expr.target, env)
            if isinstance(target_val, LustRole):
                return isinstance(val, LustInstance) and val.role.is_sub_of(target_val)
            if isinstance(target_val, LustContract):
                return isinstance(val, LustInstance) and any(
                    target_val in cls.contracts for cls in val.role.lineage()
                )
            raise LustTypeError(
                "fits 오른쪽에는 내장 타입명(Number, String 등), dry, role 또는 contract만 올 수 있습니다.",
                expr.line,
            )

        if isinstance(expr, BinaryExpr):
            if expr.op == "and":
                left = self.eval_expr(expr.left, env)
                return self.eval_expr(expr.right, env) if is_truthy(left) else left
            if expr.op == "or":
                left = self.eval_expr(expr.left, env)
                return left if is_truthy(left) else self.eval_expr(expr.right, env)
            left = self.eval_expr(expr.left, env)
            right = self.eval_expr(expr.right, env)
            return self._eval_binary(expr.op, left, right, expr.line)

        if isinstance(expr, RangeExpr):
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
            if (step > 0 and start >= stop) or (step < 0 and start <= stop):
                count = 0
            else:
                count = (abs(stop - start) - 1) // abs(step) + 1
            if count > self.MAX_RANGE_SIZE:
                count_str = str(count) if count.bit_length() < 14000 else "(초대형)"
                raise RangeLimitError(
                    f"범위가 너무 깊습니다: {count_str}개 (최대 {self.MAX_RANGE_SIZE}개까지 허용).",
                    expr.line,
                )
            return LustList(range(start, stop, step))

        if isinstance(expr, CastExpr):
            return self._eval_cast(self.eval_expr(expr.expr, env), expr.target_type, expr.line)

        if isinstance(expr, MemberExpr):
            obj = self.eval_expr(expr.obj, env)
            if isinstance(obj, LustInstance):
                return obj.get_attr(expr.attr, self._current_class(), expr.line)
            if isinstance(obj, LustRole):
                return obj.get_static_attr(expr.attr, self._current_class(), expr.line)
            if isinstance(obj, MasterProxy):
                return obj.get_attr(expr.attr, expr.line)
            if isinstance(obj, LustModule):
                return obj.get_attr(expr.attr, expr.line)
            if isinstance(obj, (list, LustDict, dict, str)):
                builtin_member = self._resolve_builtin_member(obj, expr.attr, expr.line)
                if builtin_member is not None:
                    return builtin_member
                label = (
                    "리스트"
                    if isinstance(obj, list)
                    else "딕셔너리"
                    if isinstance(obj, (LustDict, dict))
                    else "문자열"
                )
                raise LustRuntimeError(
                    f"{label}에 '{expr.attr}' 메서드가 없습니다. LustScript 전용 메서드를 사용하세요.",
                    expr.line,
                )
            if isinstance(obj, LustCuffs) and expr.attr in ("tie_up", "untie"):
                return LustBuiltin(f"cuffs.{expr.attr}", getattr(obj, expr.attr))
            if isinstance(obj, LustPartner):
                if expr.attr == "name":
                    return obj.name
                if expr.attr == "status":
                    return obj.status
                if expr.attr in ("is_active", "is_satisfied", "is_ruined", "finish"):
                    return LustBuiltin(f"partner.{expr.attr}", getattr(obj, expr.attr))
            if isinstance(obj, LustOrgy):
                if expr.attr == "partners":
                    return obj.partners
                if expr.attr in ("dispatch", "finish", "depth"):
                    return LustBuiltin(f"orgy.{expr.attr}", getattr(obj, expr.attr))
            if isinstance(obj, LustPromise):
                if expr.attr == "status":
                    return obj.status
                if expr.attr in ("is_aching", "is_satisfied", "is_ruined", "then", "on_ruin"):
                    return LustBuiltin(f"promise.{expr.attr}", getattr(obj, expr.attr))
            raise LustRuntimeError(
                f"객체 '{lust_type_name(obj)}'에 속성 '{expr.attr}'가 없습니다.", expr.line
            )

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
            if isinstance(obj, (LustDict, dict)):
                key = ensure_dict_key(idx, expr.line)
                if key not in obj:
                    raise HardLimitError(
                        f"존재하지 않는 키 '{format_lust_value(key)}' — 하드 리밋에 손을 댔습니다.",
                        expr.line,
                    )
                return obj[key]
            if isinstance(obj, (list, str)) and _is_int(idx):
                try:
                    return obj[idx]
                except (IndexError, OverflowError):
                    raise TooDeepError(
                        f"너무 깊게 찔러서 인덱스를 벗어났습니다: {idx} (현재 깊이: {len(obj)})",
                        expr.line,
                    )
            raise LustTypeError("인덱스 접근은 리스트/문자열(정수) 또는 딕셔너리(키)에만 가능합니다.", expr.line)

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
            )

        if isinstance(expr, CallExpr):
            callee = self.eval_expr(expr.callee, env)
            args: List[Any] = []
            for arg in expr.args:
                if isinstance(arg, SpreadExpr):
                    seq = self.eval_expr(arg.expr, env)
                    if not isinstance(seq, list):
                        raise LustTypeError("호출 스프레드(*) 대상은 리스트여야 합니다.", arg.line)
                    args.extend(seq)
                else:
                    args.append(self.eval_expr(arg, env))
            return self.call_function(callee, args, expr.line)

        raise LustRuntimeError(f"알 수 없는 표현식 노드입니다: {type(expr).__name__}")

    def _invoke_user_callable(
        self,
        fn_label: str,
        fn: LustFunction,
        call_env: Environment,
        class_ctx: Optional[LustRole],
        args: List[Any],
        line: Optional[int],
        *,
        async_err_label: str = "비동기 함수",
    ) -> Any:
        self._check_arity(fn_label, fn.params, args, line)
        is_gagged = "gag" in fn.decorators
        is_blindfolded = "blindfold" in fn.decorators
        stack = self._get_class_stack()

        if fn.is_async:
            promise = LustPromise(name=fn_label, interpreter=self)
            next_depth = self._get_call_depth() + 1
            if next_depth > self.MAX_CALL_DEPTH:
                err = OverstimulatedError(
                    f"비동기 호출 깊이가 한도({self.MAX_CALL_DEPTH}회)를 초과했습니다.",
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
                self._bind_param_values(fn.params, args, call_env, line)
            except RecursionError:
                err = OverstimulatedError("호출 깊이가 한도를 초과했습니다.", line)
                self._track_promise(promise)
                promise._ruin(BlindfoldedError() if is_blindfolded else err)
                return promise
            except LustRuntimeError as exc:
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

            def async_runner(base_call_depth: int = 0) -> None:
                a_next_depth = base_call_depth + 1
                if a_next_depth > self.MAX_CALL_DEPTH:
                    err = OverstimulatedError(
                        f"비동기 호출 깊이가 한도({self.MAX_CALL_DEPTH}회)를 초과했습니다.",
                        line,
                    )
                    promise._ruin(BlindfoldedError() if is_blindfolded else err)
                    return
                self._reset_tls(
                    gag_depth=parent_gag + (1 if is_gagged else 0),
                    call_depth=a_next_depth,
                    file_stack=parent_files,
                )
                a_stack = self._get_class_stack()
                a_stack.append(class_ctx)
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
                    promise._ruin(BlindfoldedError() if is_blindfolded else err)
                except RecursionError:
                    err = OverstimulatedError("호출 깊이가 한도를 초과했습니다.", line)
                    promise._ruin(BlindfoldedError() if is_blindfolded else err)
                except LustRuntimeError as exc:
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
        if next_depth > self.MAX_CALL_DEPTH:
            if is_blindfolded:
                raise BlindfoldedError() from None
            raise OverstimulatedError(
                f"호출 깊이가 너무 깊어 한도({self.MAX_CALL_DEPTH}회)를 초과했습니다.",
                line,
            )
        self._tls.call_depth = next_depth
        stack.append(class_ctx)
        if is_gagged:
            self._tls.gag_depth = self._get_gag_depth() + 1

        try:
            self._bind_param_values(fn.params, args, call_env, line)
            if fn.is_block:
                self.exec_block(fn.body, call_env, reuse_env=True)
                return None
            return self.eval_expr(fn.body, call_env)
        except _ClimaxSignal as sig:
            return sig.value
        except (_SafewordSignal, _DeeperSignal):
            err = LustRuntimeError(
                "'safeword'/'deeper'는 반복문(thrust/caress) 내부에서만 사용할 수 있습니다.",
                line,
            )
            if is_blindfolded:
                raise BlindfoldedError() from None
            raise err from None
        except RecursionError:
            if is_blindfolded:
                raise BlindfoldedError() from None
            raise OverstimulatedError("호출 깊이가 한도를 초과했습니다.", line) from None
        except (LustRuntimeError, LustSyntaxError):
            if is_blindfolded:
                raise BlindfoldedError() from None
            raise
        finally:
            if is_gagged:
                self._tls.gag_depth = self._get_gag_depth() - 1
            stack.pop()
            self._tls.call_depth = self._get_call_depth() - 1

    def call_function(self, callee: Any, args: List[Any], line: Optional[int]) -> Any:
        if isinstance(callee, LustRole):
            next_depth = self._get_call_depth() + 1
            if next_depth > self.MAX_CALL_DEPTH:
                raise OverstimulatedError(
                    f"호출 깊이가 너무 깊어 한도({self.MAX_CALL_DEPTH}회)를 초과했습니다.",
                    line,
                )
            self._tls.call_depth = next_depth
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
                    self.call_function(BoundMethod(inst, init_method), args, line)
                elif args:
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
                    for (_, _, slot), arg_val in zip(auto_field_slots, args):
                        slot.cell.value = arg_val
                return inst
            finally:
                self._tls.call_depth = self._get_call_depth() - 1

        if isinstance(callee, StaticMethodRef):
            method = callee.method
            fn = method.fn
            call_env = Environment(
                parent=fn.closure,
                bound_class=method.owner_class,
            )
            return self._invoke_user_callable(
                f"{callee.role.name}.{fn.name}",
                fn,
                call_env,
                method.owner_class,
                args,
                line,
                async_err_label="비동기 메서드",
            )

        if isinstance(callee, BoundMethod):
            method = callee.method
            fn = method.fn
            call_env = Environment(
                parent=fn.closure,
                bound_instance=callee.instance,
                bound_class=method.owner_class,
            )
            call_env.define("self", callee.instance, is_const=True)
            call_env.define("master", MasterProxy(callee.instance, method.owner_class), is_const=True)
            return self._invoke_user_callable(
                f"{callee.instance.role.name}.{fn.name}",
                fn,
                call_env,
                method.owner_class,
                args,
                line,
                async_err_label="비동기 메서드",
            )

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
                async_err_label="비동기 함수",
            )

        if callable(callee):
            try:
                return callee(*args)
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
                        inspect.signature(callee.fn).bind(*args)
                    except (TypeError, ValueError):
                        raise LustTypeError(
                            f"'{callee.name}()' 호출 인자 개수가 올바르지 않습니다 (전달된 인자: {len(args)}개).",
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
        if op == "+":
            if isinstance(left, str) and isinstance(right, str):
                return left + right
            if isinstance(left, list) and isinstance(right, list):
                return LustList(list(left) + list(right))
            if _is_number(left) and _is_number(right):
                try:
                    return left + right
                except OverflowError:
                    raise LustRuntimeError("수치 연산 결과가 허용 범위를 초과했습니다.", line)
            raise LustTypeError(
                "더하기(+)는 같은 타입(숫자/문자열/리스트)끼리만 가능합니다. 딕셔너리 병합에는 .entangle()을 사용하세요.",
                line,
            )
        if op in ("<", "<=", ">", ">="):
            if (_is_number(left) and _is_number(right)) or (
                isinstance(left, str) and isinstance(right, str)
            ):
                if op == "<":
                    return left < right
                if op == "<=":
                    return left <= right
                if op == ">":
                    return left > right
                return left >= right
            raise LustTypeError(
                f"연산자 '{op}'는 숫자끼리 또는 문자열끼리만 사용할 수 있습니다.", line
            )
        if op in ("-", "*", "/", "%", "**"):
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
        if target == "List":
            if isinstance(val, list):
                return LustList(val)
            if isinstance(val, (LustDict, dict)):
                return LustList(val.keys())
            if isinstance(val, str):
                return LustList(list(val))
            raise LustTypeError(
                f"'{format_lust_value(val)}'을(를) List로 roleplay할 수 없습니다.", line
            )
        raise LustTypeError(
            f"알 수 없는 roleplay_as 대상 타입입니다: '{target}' (String, Number, Bool, List 지원)", line
        )


# =============================================================================
# 7. v2.2 Full-Immersion 종합 데모 및 CLI / REPL 실행기
# =============================================================================

DEMO_CODE = r"""
invite "std/pleasure" as pleasure
invite "std/afterglow" as glow
from "std/pleasure" invite PI as CIRCLE_PI, smooth

dom role DomVault {
    freeuse chastity MANOR_TAG = "Velvet Manor"
    freeuse touch opened_count = 0
    locked touch secret = "상위 Dom의 진짜 비밀"

    freeuse exposed position bump_opened(step = 1) {
        DomVault.opened_count += step
        climax DomVault.opened_count
    }

    exposed position read_dom_secret() {
        climax secret
    }
}

role SubVault sub DomVault {
    locked touch secret = "하위 Sub만의 독립 비밀"
    exposed position read_sub_secret() {
        climax secret
    }
    exposed position moan_as() {
        climax m"<SubVault @ {DomVault.MANOR_TAG}>"
    }
}

crave position async_double(n) {
    refractory(40)
    climax n * 2
}

position sum_all(base = 0, *nums) {
    touch total = base
    caress n in nums {
        total += n
    }
    climax total
}

foreplay {
    moan("=== [1] OOP: 상속 간 locked 필드 완전 격리 & freeuse / moan_as ===")
    touch v = SubVault()
    DomVault.bump_opened(2)
    moan("인스턴스 출력(moan_as):", v, "/ freeuse 카운트:", DomVault.opened_count)
    moan("부모 locked secret:", v.read_dom_secret())
    moan("자식 locked secret:", v.read_sub_secret())
    beg {
        moan(v.secret)
    } punish (BoundaryViolationError as err) {
        whimper("외부 locked 접근 차단 ->", err)
    }

    moan("\n=== [2] Full-Immersion 딕셔너리/리스트/문자열 & caress 순회 ===")
    touch profile = {"name": "  luna  ", "score": 10, "tags": ["dom", "async"]}
    profile["score"] harder
    profile["name"] = profile["name"].undress().scream()
    profile["tags"].slide_in("velvet", "collar")
    moan("프로필 딕셔너리:", profile)
    moan("kinks:", profile.kinks(), "/ 깊이(depth):", profile.depth(), "/ into('score'):", profile.into("score"))
    moan("muffle:", "velvet secret".muffle("읍"))
    moan("entangle 병합:", profile.entangle({"active": hard}))

    touch nums = 1 all_the_way 5
    touch held = nums.hold_back()
    touch evens_sq = nums.seduce(one_night(x) -> x % 2 == 0).dress_up(one_night(x) -> x ** 2)
    touch total = nums.melt_into(one_night(acc, x) -> acc + x, 0)
    moan("원본(1 all_the_way 5):", nums, "/ hold_back():", held, "/ 짝수 제곱:", evens_sq, "/ 합계:", total, "/ 묶기:", evens_sq.lace(" + "))
    moan("범위 표현식 -> 0 edging 5:", 0 edging 5, "/ 역순 pace -1:", 5 all_the_way 1 pace -1)

    touch range_sum = 0
    caress n in 1 edging 10 pace 2 {
        range_sum += n
    }
    moan("1 edging 10 pace 2 홀수 합:", range_sum)
    moan(m"Moan-string 보간 -> {profile['name']} 점수={profile['score']}, 합계={range_sum}, 상태={hard}")

    moan("caress 딕셔너리 순회:")
    caress k, val in profile.confess(one_night(k, val) -> k != "tags") {
        moan("  *", k, "=>", val)
    }

    moan("\n=== [3] 컬렉션 collar, tame/slip_in/banish/cleanse & 타입별 punish ===")
    touch toybox = ["whip", "silk"].collar("master_key")
    moan("collar 상태:", toybox.is_collared(), "/ spoil 복제본:", toybox.spoil())
    beg {
        toybox.slide_in("candle")
    } punish (CollarViolationError as err) {
        whimper("collar 위반 ->", err)
    }
    toybox.uncollar("master_key")
    toybox.slide_in("candle")
    toybox.slip_in(0, "ribbon")
    toybox.tame()
    moan("정렬 후(tame):", toybox)
    moan("banish('silk'):", toybox.banish("silk"), "/ pull_out:", toybox.pull_out(), "/ 남은 목록:", toybox)

    beg {
        moan(toybox[99])
    } punish (TooDeepError as err) {
        whimper("인덱스 초과 ->", err)
    }
    beg {
        touch empty_box = []
        empty_box.pull_out()
    } punish (DryPullOutError as err) {
        whimper("빈 리스트 추출 ->", err)
    }
    beg {
        moan(profile["forbidden_kink"])
    } punish (HardLimitError as err) {
        whimper("없는 키 접근 ->", err)
    }
    beg {
        "  hello  ".strip()
    } punish (err) {
        whimper("파이썬 내장 메서드 누수 차단 ->", err)
    }

    moan("\n=== [4] 표준 모듈 invite / from invite & 비동기 ===")
    moan("PI 반올림(from invite):", smooth(CIRCLE_PI, 4), "/ restrain(150, 0, 100):", pleasure.restrain(150, 0, 100))
    moan("현재 시각:", glow.timestamp(), "/ 심야 여부:", glow.is_midnight())

    touch jobs = [async_double(10), async_double(20), async_double(30)]
    touch results = kneel jobs
    moan("공용 풀 병렬 비동기 결과:", results)

    touch solo_lock = cuffs()
    touch shared_log = []
    touch p_a = partner("Luna", one_night(tag, delay_ms) -> {
        refractory(delay_ms)
        solo_lock.tie_up()
        beg {
            shared_log.slide_in(tag)
        } soothe {
            solo_lock.untie()
        }
        climax m"{tag} 완료"
    }, "Luna", 20)
    touch p_b = partner(one_night(x) -> x * 3, 14)
    touch solo_res = kneel [p_a, p_b]
    moan(m"단일 스레드 partner({p_a.name}/{p_b.name}) 결과:", solo_res, "/ fits Partner:", p_a fits Partner)

    touch pool = orgy(["Aria", "Sera"])
    touch j1 = pool.dispatch(one_night(x) -> x + 5, 10)
    touch j2 = pool.dispatch(one_night(x) -> x * 2, 12)
    touch j1_chained = j1.then(one_night(v) -> m"job1={v}")
    touch pool_res = kneel pool
    moan(m"partner 기반 orgy({pool.partners}, {pool.depth()}명) 결과:", pool_res, "/ 체이닝:", kneel j1_chained)

    moan("\n=== [5] raw 메모리 + 포인터 + beg/soothe(finally) 정리 ===")
    touch hp = 50
    raw {
        touch p = leash(hp)
        yank(p) gentler
        yank(p) += 1
        touch h = stretch({"msg": "힙 속 딕셔너리"})
        beg {
            moan("포인터 hp:", hp, "/ 힙 데이터:", yank(h))
        } soothe {
            drain(h)
            moan("soothe 블록으로 힙 안전 해제 완료")
        }
    }

    moan("\n=== [6] v2.2 신기능: fantasy/scene, taste/fits, 구조 분해, 삼항, 리터럴 ===")
    touch [head, *tail] = [10, 20, 30, 40]
    touch {name: guest_name, rank = "S"} = profile
    touch x, y = 1_000, 0x10
    x, y = y, x
    touch verdict = (sum_all(100, *tail) >= 190) ? "완벽" : "아쉬움"
    moan(m"head={head}, tail={tail}, guest={guest_name}({rank}), swap=({x}, {y}), verdict={verdict}")
    moan("taste/fits:", taste(v), v fits DomVault, 3.14 fits Number, "a" < "b", +42, "\u2665")
    fantasy (rank) {
        scene "S" {
            moan("fantasy 분기 -> S 등급 라운지 입장")
        }
        scene "A", "B" {
            moan("fantasy 분기 -> 일반 라운지 입장")
        }
        rough {
            moan("fantasy 분기 -> 대기실")
        }
    }
} aftercare
"""


def run_module_file_demo(interp: Interpreter) -> None:
    """임시 .ah 파일을 만들어 파일 모듈 invite 및 순환 참조 감지를 시연합니다."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        (tmp_path / "helper.ah").write_text(
            'chastity GREETING = "외부 모듈에서 초대됨"\n'
            'position fancy(name) { climax GREETING + " -> " + name.scream() }\n',
            encoding="utf-8",
        )
        (tmp_path / "cycle_a.ah").write_text('invite "cycle_b.ah"\n', encoding="utf-8")
        (tmp_path / "cycle_b.ah").write_text('invite "cycle_a.ah"\n', encoding="utf-8")
        main_ah = tmp_path / "main.ah"
        main_ah.write_text(
            'from "helper" invite fancy\n'
            'foreplay {\n'
            '    moan("\\n=== [7] 외부 .ah 파일 모듈 from ... invite & 순환 참조 감지 ===")\n'
            '    moan(fancy("velvet"))\n'
            '    beg {\n'
            '        invite "cycle_a"\n'
            '    } punish (CircularInviteError as err) {\n'
            '        whimper("순환 invite 차단 ->", err)\n'
            '    }\n'
            '} aftercare\n',
            encoding="utf-8",
        )
        interp.run(main_ah.read_text(encoding="utf-8"), file_path=main_ah)


def run_repl(debug: bool = True) -> None:
    """문자열/주석을 무시하는 정확한 중괄호 카운터가 적용된 대화형 REPL."""
    interp = Interpreter(debug=debug)
    print("LustScript (.ah) v2.2 Full-Immersion Interactive REPL")
    print("종료하려면 'exit' 또는 'quit'을 입력하세요.\n")

    buffer: List[str] = []

    while True:
        try:
            prompt = "... " if buffer else "ah> "
            line = input(prompt)
        except (EOFError, KeyboardInterrupt):
            print("\nREPL을 종료합니다.")
            break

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


def main() -> None:
    _ensure_utf8_stdio()
    parser = argparse.ArgumentParser(description="LustScript (.ah) v2.2 파이썬 인터프리터")
    parser.add_argument("file", nargs="?", help="실행할 .ah 소스 파일 경로")
    parser.add_argument("--repl", action="store_true", help="대화형 REPL 모드 시작")
    parser.add_argument("--quiet", action="store_true", help="whisper 디버그 로그 비활성화")
    args = parser.parse_args()

    if args.repl:
        run_repl(debug=not args.quiet)
        return

    if args.file:
        path = Path(args.file)
        try:
            source = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError) as err:
            print(f"파일을 읽을 수 없습니다: {err}", file=sys.stderr)
            sys.exit(1)

        interp = Interpreter(debug=not args.quiet)
        try:
            interp.run(source, file_path=path)
        except LustError as err:
            print(err, file=sys.stderr)
            sys.exit(1)
        return

    print("인자가 지정되지 않아 LustScript v2.2 Full-Immersion 종합 데모를 실행합니다.\n")
    interp = Interpreter(debug=not args.quiet)
    try:
        interp.run(DEMO_CODE)
        run_module_file_demo(interp)
    except LustError as err:
        print(err, file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()