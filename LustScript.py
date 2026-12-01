#!/usr/bin/env python3
"""
LustScript (.ah) Interpreter
============================
컴퓨터공학의 핵심 개념과 심화 문법을 LustScript 어휘로 구현한
단일 파일 재귀 하강(Recursive-Descent) 인터프리터입니다.

지원 기능:
- 프로그램 구조: foreplay { ... } aftercare (누락 시 NoAftercareWarning)
- 변수/상수: touch / chastity (재할당 시 ChastityViolationError)
- 리터럴/형변환: hard, soft, dry, roleplay_as (String / Number / Bool)
- 제어문: tease / rough, thrust (무한루프 감지 시 IgnoredSafewordException), deeper, safeword
- 증감 연산: harder (++), gentler (--)
- 함수/클로저: position, climax (도달 불가 코드 감지 시 PrematureClimaxError), one_night (람다)
- 데코레이터: @gag (moan 음소거), @blindfold (에러 위치 및 원인 은폐)
- 예외 처리: beg / punish / spank
- 입출력/유틸: moan, whimper, whisper, swallow, refractory(ms)
- 가상 raw 메모리: raw { ... }, leash(var), yank(ptr), stretch(val), drain(ptr), maid()
  (해제된 메모리 접근 시 BarebackSegfault, 미해제 종료 시 StickyLeakWarning)
- 동시성/동기화: cuffs (tie_up / untie, 데드락 시 TangledBondageError), orgy (스레드 풀)
- 객체지향/상속: dom role / role / sub, contract / submits_to, obey, master, self,
  접근 제어자 exposed / intimate / locked (위반 시 BoundaryViolationError, ContractBreachError, DisobedienceError)
- 비동기/프라미스: crave position, kneel expr (단일/리스트 병렬 대기),
  Promise 상태(aching / satisfied / ruined), .then() / .on_ruin() 체이닝

사용법:
  python lustscript.py                # 내장 종합 데모 실행
  python lustscript.py script.ah      # .ah 파일 실행
  python lustscript.py --repl         # 대화형 REPL 모드 실행
"""

from __future__ import annotations

import argparse
import concurrent.futures
import sys
import threading
import time
from dataclasses import dataclass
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


class ChastityViolationError(LustRuntimeError):
    """chastity 상수에 값을 덮어쓰려 할 때 발생."""


class PrematureClimaxError(LustRuntimeError):
    """블록 내에 도달할 수 없는 코드가 남아있는데 climax를 호출했을 때 발생."""


class IgnoredSafewordException(LustRuntimeError):
    """thrust 루프가 한계 횟수를 초과해 무한 루프에 빠졌을 때 발생."""


class BarebackSegfault(LustRuntimeError):
    """해제되었거나 잘못된 메모리 포인터를 yank/drain하려 할 때 발생."""


class RawRequiredError(LustRuntimeError):
    """raw { ... } 블록 바깥에서 포인터나 힙 메모리를 조작하려 할 때 발생."""


class TangledBondageError(LustRuntimeError):
    """cuffs 락의 데드락, 타임아웃 또는 잘못된 해제 시 발생."""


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


class BlindfoldedError(LustRuntimeError):
    """@blindfold 데코레이터가 적용된 함수에서 예외가 탈출할 때 스택/원인을 가림."""

    def __init__(self) -> None:
        super().__init__(
            "??? (blindfolded: 눈이 가려져 에러 발생 위치와 상세 원인을 알 수 없습니다.)",
            line=None,
        )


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
    "thrust": "THRUST",
    "deeper": "DEEPER",
    "safeword": "SAFEWORD",
    "harder": "HARDER",
    "gentler": "GENTLER",
    "position": "POSITION",
    "climax": "CLIMAX",
    "one_night": "ONE_NIGHT",
    "beg": "BEG",
    "punish": "PUNISH",
    "spank": "SPANK",
    "raw": "RAW",
    "leash": "LEASH",
    "yank": "YANK",
    "roleplay_as": "ROLEPLAY_AS",
    "role": "ROLE",
    "dom": "DOM",
    "sub": "SUB",
    "contract": "CONTRACT",
    "submits_to": "SUBMITS_TO",
    "obey": "OBEY",
    "exposed": "EXPOSED",
    "intimate": "INTIMATE",
    "locked": "LOCKED",
    "crave": "CRAVE",
    "kneel": "KNEEL",
    "and": "AND",
    "or": "OR",
    "not": "NOT",
}

TWO_CHAR_TOKENS = {
    "->": "ARROW",
    "==": "EQ",
    "!=": "NEQ",
    "<=": "LTE",
    ">=": "GTE",
    "&&": "AND",
    "||": "OR",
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
    ";": "SEMICOLON",
    "+": "PLUS",
    "-": "MINUS",
    "*": "STAR",
    "/": "SLASH",
    "%": "PERCENT",
    "@": "AT",
    "=": "ASSIGN",
    "!": "NOT",
    "<": "LT",
    ">": "GT",
}


@dataclass(frozen=True)
class Token:
    kind: str
    value: Any
    line: int
    col: int


class Lexer:
    """LustScript 소스 코드를 토큰 스트림으로 분해합니다."""

    def __init__(self, source: str) -> None:
        self.source = source
        self.pos = 0
        self.line = 1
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
                # 한 줄 주석 (// ...)
                while self.pos < self.length and self._peek() != "\n":
                    self._advance()
            elif ch == "#":
                # 한 줄 주석 (# ...)
                while self.pos < self.length and self._peek() != "\n":
                    self._advance()
            elif ch == "/" and self._peek(1) == "*":
                # 블록 주석 (/* ... */)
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

    def _read_string(self, quote: str, start_line: int, start_col: int) -> Token:
        self._advance()  # 여는 따옴표 소비
        chars: List[str] = []
        escapes = {"n": "\n", "t": "\t", "r": "\r", "\\": "\\", '"': '"', "'": "'"}
        while self.pos < self.length and self._peek() != quote:
            ch = self._advance()
            if ch == "\\":
                if self.pos >= self.length:
                    raise LustSyntaxError("문자열 이스케이프가 끝나지 않았습니다.", start_line)
                esc = self._advance()
                chars.append(escapes.get(esc, esc))
            else:
                chars.append(ch)
        if self.pos >= self.length:
            raise LustSyntaxError("닫히지 않은 문자열 리터럴입니다.", start_line)
        self._advance()  # 닫는 따옴표 소비
        return Token("STRING", "".join(chars), start_line, start_col)

    def _read_number(self, start_line: int, start_col: int) -> Token:
        chars: List[str] = []
        is_float = False
        while self.pos < self.length and (self._peek().isdigit() or self._peek() == "."):
            if self._peek() == ".":
                if is_float or not self._peek(1).isdigit():
                    break
                is_float = True
            chars.append(self._advance())
        text = "".join(chars)
        value: Any = float(text) if is_float else int(text)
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

            if ch in ('"', "'"):
                tokens.append(self._read_string(ch, start_line, start_col))
            elif ch.isdigit():
                tokens.append(self._read_number(start_line, start_col))
            elif ch.isalpha() or ch == "_":
                tokens.append(self._read_identifier(start_line, start_col))
            else:
                two = ch + self._peek(1)
                if two in TWO_CHAR_TOKENS:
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
class VarDecl:
    name: str
    init: Any
    is_const: bool
    line: int


@dataclass
class AssignStmt:
    target: Any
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
class ThrustStmt:
    condition: Any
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
    params: List[str]
    body: List[Any]
    decorators: List[str]
    line: int


@dataclass
class ClimaxStmt:
    value: Optional[Any]
    line: int


@dataclass
class BegPunishStmt:
    try_body: List[Any]
    err_name: str
    catch_body: List[Any]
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
class CravePositionDecl:
    name: str
    params: List[str]
    body: List[Any]
    decorators: List[str]
    line: int


@dataclass
class ContractMethodSig:
    name: str
    params: List[str]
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


@dataclass
class RoleMethodDecl:
    name: str
    params: List[str]
    body: List[Any]
    decorators: List[str]
    visibility: str  # "exposed" | "intimate" | "locked"
    is_override: bool
    line: int
    is_async: bool = False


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
class ListExpr:
    elements: List[Any]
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
    params: List[str]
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
        # 데코레이터(@gag, @blindfold 등)와 crave(비동기)를 순서 무관하게 수집
        start_line = self._current().line
        decorators: List[str] = []
        is_async = False
        while True:
            if self._match("AT"):
                dec_tok = self._expect("IDENT", "데코레이터 이름이 필요합니다.")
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
        if tok.kind == "THRUST":
            return self._parse_thrust()
        if tok.kind == "DEEPER":
            self.pos += 1
            return DeeperStmt(tok.line)
        if tok.kind == "SAFEWORD":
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
        if tok.kind == "CONTRACT":
            return self._parse_contract()
        if tok.kind in ("DOM", "ROLE"):
            return self._parse_role()

        # 표현식, 대입문, 또는 증감문 (harder / gentler)
        expr = self._parse_expression()

        if self._match("ASSIGN"):
            assign_line = self._previous().line
            if not isinstance(expr, (VarExpr, YankExpr, IndexExpr, MemberExpr)):
                raise LustSyntaxError("대입할 수 없는 대상입니다.", assign_line)
            val = self._parse_expression()
            return AssignStmt(expr, val, assign_line)

        if self._current().kind in ("HARDER", "GENTLER") and self._current().line == self._previous().line:
            op_tok = self._current()
            self.pos += 1
            if not isinstance(expr, (VarExpr, YankExpr, MemberExpr)):
                raise LustSyntaxError(
                    f"'{op_tok.value}' 연산은 변수, 객체 필드, 또는 yank(포인터)에만 사용할 수 있습니다.",
                    op_tok.line,
                )
            return PostfixMutateStmt(expr, op_tok.value, op_tok.line)

        return ExprStmt(expr, tok.line)

    def _parse_foreplay(self) -> ForeplayStmt:
        tok = self._expect("FOREPLAY", "'foreplay'가 필요합니다.")
        body = self._parse_block()
        has_aftercare = bool(self._match("AFTERCARE"))
        return ForeplayStmt(body, has_aftercare, tok.line)

    def _parse_var_decl(self) -> VarDecl:
        tok = self._current()
        self.pos += 1
        is_const = tok.kind == "CHASTITY"
        name_tok = self._expect("IDENT", "변수 이름이 필요합니다.")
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

    def _parse_thrust(self) -> ThrustStmt:
        tok = self._expect("THRUST", "'thrust'가 필요합니다.")
        cond = self._parse_expression()
        body = self._parse_block()
        return ThrustStmt(cond, body, tok.line)

    def _parse_position(self, decorators: List[str]) -> PositionDecl:
        tok = self._expect("POSITION", "'position'이 필요합니다.")
        name_tok = self._expect("IDENT", "함수 이름이 필요합니다.")
        self._expect("LPAREN", "'('가 필요합니다.")
        params: List[str] = []
        if not self._check("RPAREN"):
            params.append(self._expect("IDENT", "매개변수 이름이 필요합니다.").value)
            while self._match("COMMA"):
                params.append(self._expect("IDENT", "매개변수 이름이 필요합니다.").value)
        self._expect("RPAREN", "')'가 필요합니다.")
        body = self._parse_block()
        return PositionDecl(name_tok.value, params, body, decorators, tok.line)

    def _parse_climax(self) -> ClimaxStmt:
        tok = self._expect("CLIMAX", "'climax'가 필요합니다.")
        # 같은 줄에 반환할 표현식이 있으면 파싱, 없으면 dry(None) 반환
        if (
            self._check("RBRACE")
            or self._check("EOF")
            or self._check("SEMICOLON")
            or self._current().line > tok.line
        ):
            return ClimaxStmt(None, tok.line)
        val = self._parse_expression()
        return ClimaxStmt(val, tok.line)

    def _parse_beg_punish(self) -> BegPunishStmt:
        tok = self._expect("BEG", "'beg'가 필요합니다.")
        try_body = self._parse_block()
        self._expect("PUNISH", "'beg' 블록 뒤에는 'punish'가 필요합니다.")
        self._expect("LPAREN", "'punish' 뒤에 '('가 필요합니다.")
        err_tok = self._expect("IDENT", "예외 변수 이름이 필요합니다.")
        self._expect("RPAREN", "')'가 필요합니다.")
        catch_body = self._parse_block()
        return BegPunishStmt(try_body, err_tok.value, catch_body, tok.line)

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
            self._expect("LPAREN", "'('가 필요합니다.")
            params: List[str] = []
            if not self._check("RPAREN"):
                params.append(self._expect("IDENT", "매개변수 이름이 필요합니다.").value)
                while self._match("COMMA"):
                    params.append(self._expect("IDENT", "매개변수 이름이 필요합니다.").value)
            self._expect("RPAREN", "')'가 필요합니다.")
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

            # @데코레이터, 접근 제어자(exposed/intimate/locked), obey, crave를 유연한 순서로 수집
            while True:
                if self._match("AT"):
                    decorators.append(self._expect("IDENT", "데코레이터 이름이 필요합니다.").value)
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
                fields.append(
                    RoleFieldDecl(
                        name=vdecl.name,
                        init=vdecl.init,
                        is_const=vdecl.is_const,
                        visibility=visibility,
                        line=vdecl.line,
                    )
                )
            elif cur.kind == "POSITION":
                pdecl = self._parse_position(decorators)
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
        return self._parse_or()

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
        expr = self._parse_term()
        while self._match("LT", "LTE", "GT", "GTE"):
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
        while self._match("STAR", "SLASH", "PERCENT"):
            op_tok = self._previous()
            right = self._parse_unary()
            expr = BinaryExpr(op_tok.value, expr, right, op_tok.line)
        return expr

    def _parse_unary(self) -> Any:
        if self._match("NOT", "MINUS"):
            op_tok = self._previous()
            operand = self._parse_unary()
            op = "not" if op_tok.kind == "NOT" else "-"
            return UnaryExpr(op, operand, op_tok.line)
        return self._parse_cast()

    def _parse_cast(self) -> Any:
        expr = self._parse_postfix()
        while self._match("ROLEPLAY_AS"):
            cast_tok = self._previous()
            type_tok = self._expect("IDENT", "형변환 타입명(String, Number, Bool)이 필요합니다.")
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
                    args.append(self._parse_expression())
                    while self._match("COMMA"):
                        args.append(self._parse_expression())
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

    def _parse_primary(self) -> Any:
        tok = self._current()

        if self._match("NUMBER", "STRING"):
            return LiteralExpr(tok.value, tok.line)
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
            self._expect("LPAREN", "one_night 뒤에는 '('가 필요합니다.")
            params: List[str] = []
            if not self._check("RPAREN"):
                params.append(self._expect("IDENT", "매개변수 이름이 필요합니다.").value)
                while self._match("COMMA"):
                    params.append(self._expect("IDENT", "매개변수 이름이 필요합니다.").value)
            self._expect("RPAREN", "')'가 필요합니다.")
            self._expect("ARROW", "one_night 매개변수 뒤에 '->'가 필요합니다.")
            if self._check("LBRACE"):
                return OneNightExpr(params, self._parse_block(), True, tok.line)
            return OneNightExpr(params, self._parse_expression(), False, tok.line)

        if self._match("LBRACKET"):
            elements: List[Any] = []
            if not self._check("RBRACKET"):
                elements.append(self._parse_expression())
                while self._match("COMMA"):
                    if self._check("RBRACKET"):
                        break
                    elements.append(self._parse_expression())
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
# 5. 런타임 객체 (환경, 가상 힙/포인터, 함수, 수갑, 스레드풀)
# =============================================================================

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
    ) -> None:
        self.parent = parent
        self.cells: Dict[str, VariableCell] = {}
        self.bound_instance = bound_instance
        self.bound_class = bound_class
        self._lock = threading.RLock()

    def define(self, name: str, value: Any, is_const: bool = False) -> None:
        with self._lock:
            self.cells[name] = VariableCell(value=value, is_const=is_const)

    def enclosing_class(self) -> Optional[LustRole]:
        """현재 스코프를 감싸는 가장 가까운 role 클래스를 반환합니다."""
        env: Optional[Environment] = self
        while env is not None:
            if env.bound_class is not None:
                return env.bound_class
            env = env.parent
        return None

    def resolve_cell(self, name: str, line: Optional[int] = None) -> VariableCell:
        env: Optional[Environment] = self
        while env is not None:
            with env._lock:
                if name in env.cells:
                    return env.cells[name]
            if env.bound_instance is not None:
                cell = env.bound_instance.resolve_field_cell(
                    name, env.bound_class, line, optional=True
                )
                if cell is not None:
                    return cell
            env = env.parent
        raise LustNameError(f"정의되지 않은 이름입니다: '{name}'", line)

    def get(self, name: str, line: Optional[int] = None) -> Any:
        env: Optional[Environment] = self
        while env is not None:
            with env._lock:
                if name in env.cells:
                    return env.cells[name].value
            if env.bound_instance is not None:
                cell = env.bound_instance.resolve_field_cell(
                    name, env.bound_class, line, optional=True
                )
                if cell is not None:
                    return cell.value
                method = env.bound_instance.lookup_method(
                    name, env.bound_class, line, optional=True
                )
                if method is not None:
                    return BoundMethod(env.bound_instance, method)
            env = env.parent
        raise LustNameError(f"정의되지 않은 이름입니다: '{name}'", line)

    def assign(self, name: str, value: Any, line: Optional[int] = None) -> None:
        cell = self.resolve_cell(name, line)
        if cell.is_const:
            raise ChastityViolationError(
                f"잠겨 있는 상수 '{name}'에 억지로 손을 댔습니다.", line
            )
        cell.value = value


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


class LustCuffs:
    """데드락/타임아웃 감지가 가능한 뮤텍스(cuffs)."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._owner: Optional[int] = None

    def tie_up(self, timeout: float = 2.0) -> None:
        tid = threading.get_ident()
        if self._owner == tid:
            raise TangledBondageError(
                "이미 본인이 채워둔 수갑(cuffs)을 또 잠그려다 스스로 얽혔습니다 (Self-Deadlock)."
            )
        acquired = self._lock.acquire(timeout=timeout)
        if not acquired:
            raise TangledBondageError(
                "다른 partner가 수갑(cuffs)을 풀어주지 않아 데드락 타임아웃이 발생했습니다."
            )
        self._owner = tid

    def untie(self) -> None:
        tid = threading.get_ident()
        if self._owner is None:
            raise TangledBondageError("묶여 있지도 않은 수갑(cuffs)을 풀려고 했습니다.")
        if self._owner != tid:
            raise TangledBondageError("다른 partner가 채운 수갑을 무단으로 풀 수 없습니다.")
        self._owner = None
        self._lock.release()


class LustOrgy:
    """스레드 풀(orgy) 래퍼."""

    def __init__(self, workers: int, interpreter: Interpreter) -> None:
        if not isinstance(workers, int) or workers < 1:
            raise LustRuntimeError("orgy(n)의 파트너 수는 1 이상의 정수여야 합니다.")
        self._executor = concurrent.futures.ThreadPoolExecutor(max_workers=workers)
        self._futures: List[concurrent.futures.Future[Any]] = []
        self._interpreter = interpreter

    def dispatch(self, fn: Any, *args: Any) -> None:
        if not isinstance(fn, (LustFunction, BoundMethod)):
            raise LustTypeError(
                "orgy.dispatch()에는 position, one_night 또는 role 메서드를 넘겨야 합니다."
            )
        future = self._executor.submit(self._interpreter.call_function, fn, list(args), None)
        self._futures.append(future)

    def finish(self) -> List[Any]:
        results: List[Any] = []
        try:
            for fut in self._futures:
                results.append(fut.result())
        finally:
            self._futures.clear()
            self._executor.shutdown(wait=True)
        return results


@dataclass
class LustFunction:
    name: str
    params: List[str]
    body: Any
    is_block: bool
    closure: Environment
    decorators: List[str]
    is_async: bool = False

    def __repr__(self) -> str:
        prefix = "crave position" if self.is_async else "position"
        return f"<{prefix} {self.name}({', '.join(self.params)})>"


class LustPromise:
    """crave 비동기 함수가 반환하는 프라미스 객체 (상태: aching / satisfied / ruined)."""

    def __init__(self, name: str, interpreter: Any) -> None:
        self.name = name
        self._interpreter = interpreter
        self._lock = threading.Lock()
        self._event = threading.Event()
        self._status: str = "aching"
        self._value: Any = None
        self._error: Optional[BaseException] = None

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

    def _ruin(self, err: BaseException) -> None:
        with self._lock:
            if self._status != "aching":
                return
            self._status = "ruined"
            self._error = err
            self._event.set()

    def await_result(self, line: Optional[int] = None) -> Any:
        """kneel 연산자가 호출하여 프라미스가 완료될 때까지 대기합니다."""
        self._event.wait()
        with self._lock:
            if self._status == "satisfied":
                return self._value
            err = self._error
        if isinstance(err, LustRuntimeError):
            raise err
        raise RuinedPromiseError(f"비동기 작업 '{self.name}'이(가) 망쳐졌습니다: {err}", line)

    def then(self, callback: Any) -> LustPromise:
        """프라미스가 satisfied 상태가 되면 후속 콜백을 실행하는 새 프라미스를 반환합니다."""
        chained = LustPromise(name=f"{self.name}.then", interpreter=self._interpreter)
        parent_gag = self._interpreter._get_gag_depth()

        def runner() -> None:
            self._interpreter._tls.gag_depth = parent_gag
            self._interpreter._tls.raw_depth = 0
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

        threading.Thread(target=runner, daemon=True).start()
        return chained

    def on_ruin(self, callback: Any) -> LustPromise:
        """프라미스가 ruined 상태가 되었을 때 복구 콜백을 실행하는 새 프라미스를 반환합니다."""
        chained = LustPromise(name=f"{self.name}.on_ruin", interpreter=self._interpreter)
        parent_gag = self._interpreter._get_gag_depth()

        def runner() -> None:
            self._interpreter._tls.gag_depth = parent_gag
            self._interpreter._tls.raw_depth = 0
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

        threading.Thread(target=runner, daemon=True).start()
        return chained

    def __repr__(self) -> str:
        return f"<promise {self.name} [{self.status}]>"


@dataclass
class FieldSlot:
    cell: VariableCell
    visibility: str  # "exposed" | "intimate" | "locked"
    owner: LustRole


@dataclass
class RoleMethod:
    fn: LustFunction
    visibility: str  # "exposed" | "intimate" | "locked"
    owner_class: LustRole
    is_override: bool


@dataclass
class LustContract:
    """role이 반드시 이행해야 하는 규약(interface)."""

    name: str
    methods: List[ContractMethodSig]

    def __repr__(self) -> str:
        return f"<contract {self.name}>"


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

    def is_sub_of(self, target: LustRole) -> bool:
        cur: Optional[LustRole] = self
        while cur is not None:
            if cur is target:
                return True
            cur = cur.parent
        return False

    def lineage(self) -> List[LustRole]:
        """최상위 dom부터 현재 role까지의 상속 계보를 순서대로 반환합니다."""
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

    def __repr__(self) -> str:
        prefix = "dom role" if self.is_dom else "role"
        return f"<{prefix} {self.name}>"


class BoundMethod:
    """인스턴스에 바인딩된 role 메서드."""

    def __init__(self, instance: LustInstance, method: RoleMethod) -> None:
        self.instance = instance
        self.method = method

    def __repr__(self) -> str:
        return f"<bound position {self.instance.role.name}.{self.method.fn.name}>"


class MasterProxy:
    """자식 role 메서드 안에서 상위 dom 메서드를 호출하기 위한 master(super) 프록시."""

    def __init__(self, instance: LustInstance, current_role: LustRole) -> None:
        self.instance = instance
        self.current_role = current_role

    def get_attr(self, name: str, line: Optional[int] = None) -> BoundMethod:
        if self.current_role.parent is None:
            raise LustRuntimeError(
                f"'{self.current_role.name}'에는 상위 dom 클래스가 없어 master.{name}에 접근할 수 없습니다.",
                line,
            )
        method = self.current_role.parent.find_method(name)
        if method is None:
            raise LustNameError(
                f"상위 dom 클래스 '{self.current_role.parent.name}'에 메서드 '{name}'가 없습니다.",
                line,
            )
        if method.visibility == "locked":
            raise BoundaryViolationError(
                f"상위 dom의 잠겨 있는(locked) 메서드 '{method.owner_class.name}.{name}'에는 master로도 접근할 수 없습니다.",
                line,
            )
        return BoundMethod(self.instance, method)

    def __repr__(self) -> str:
        parent_name = self.current_role.parent.name if self.current_role.parent else "dry"
        return f"<master -> {parent_name}>"


class LustInstance:
    """role로부터 생성된 인스턴스 객체."""

    def __init__(self, role: LustRole) -> None:
        self.role = role
        self.fields: Dict[str, FieldSlot] = {}

    def _check_access(
        self,
        member_name: str,
        visibility: str,
        owner: LustRole,
        caller_class: Optional[LustRole],
        line: Optional[int],
    ) -> None:
        if visibility == "exposed":
            return
        if visibility == "intimate":
            if caller_class is not None and caller_class.is_sub_of(owner):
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

    def resolve_field_cell(
        self,
        name: str,
        caller_class: Optional[LustRole],
        line: Optional[int] = None,
        optional: bool = False,
    ) -> Optional[VariableCell]:
        slot = self.fields.get(name)
        if slot is None:
            if optional:
                return None
            raise LustRuntimeError(
                f"'{self.role.name}' 인스턴스에 필드 '{name}'가 없습니다.", line
            )
        self._check_access(name, slot.visibility, slot.owner, caller_class, line)
        return slot.cell

    def lookup_method(
        self,
        name: str,
        caller_class: Optional[LustRole],
        line: Optional[int] = None,
        optional: bool = False,
    ) -> Optional[RoleMethod]:
        method = self.role.find_method(name)
        if method is None:
            if optional:
                return None
            raise LustRuntimeError(
                f"'{self.role.name}' 인스턴스에 메서드 '{name}'가 없습니다.", line
            )
        self._check_access(name, method.visibility, method.owner_class, caller_class, line)
        return method

    def get_attr(
        self, name: str, caller_class: Optional[LustRole], line: Optional[int] = None
    ) -> Any:
        if name in self.fields:
            cell = self.resolve_field_cell(name, caller_class, line)
            assert cell is not None
            return cell.value
        method = self.lookup_method(name, caller_class, line, optional=True)
        if method is not None:
            return BoundMethod(self, method)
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
        if name in self.fields:
            cell = self.resolve_field_cell(name, caller_class, line)
            assert cell is not None
            if cell.is_const:
                raise ChastityViolationError(
                    f"잠겨 있는 상수 필드 '{self.role.name}.{name}'에 억지로 손을 댔습니다.",
                    line,
                )
            cell.value = value
            return
        # 클래스 메서드 내부에서는 self.새필드 = 값 형태의 동적 필드 생성 허용
        if caller_class is not None and self.role.is_sub_of(caller_class):
            self.fields[name] = FieldSlot(
                cell=VariableCell(value=value, is_const=False),
                visibility="exposed",
                owner=caller_class,
            )
            return
        raise LustRuntimeError(
            f"'{self.role.name}' 인스턴스에 존재하지 않는 필드 '{name}'에 외부에서 대입할 수 없습니다.",
            line,
        )

    def __repr__(self) -> str:
        return f"<{self.role.name} instance>"


# =============================================================================
# 6. 인터프리터 실행 엔진 (Evaluator)
# =============================================================================

def format_lust_value(value: Any) -> str:
    """파이썬 값을 LustScript 표현 문자열로 변환합니다."""
    if value is True:
        return "hard"
    if value is False:
        return "soft"
    if value is None:
        return "dry"
    if isinstance(value, list):
        return "[" + ", ".join(format_lust_value(v) for v in value) + "]"
    return str(value)


def is_truthy(value: Any) -> bool:
    if value is None or value is False:
        return False
    if isinstance(value, (int, float)) and value == 0:
        return False
    if isinstance(value, (str, list)) and len(value) == 0:
        return False
    return True


class Interpreter:
    """AST를 순회하며 LustScript 코드를 실제로 실행합니다."""

    MAX_THRUST_ITERATIONS = 10_000

    def __init__(self, debug: bool = True) -> None:
        self.debug = debug
        self.heap = VirtualHeap()
        self.global_env = Environment()
        self._io_lock = threading.Lock()
        self._tls = threading.local()  # 스레드별 @gag 깊이 및 raw 블록 깊이 관리
        self._register_builtins()

    def _get_gag_depth(self) -> int:
        return getattr(self._tls, "gag_depth", 0)

    def _get_raw_depth(self) -> int:
        return getattr(self._tls, "raw_depth", 0)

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
            print(text, flush=True)

    def _emit_warning(self, name: str, message: str) -> None:
        with self._io_lock:
            sys.stdout.flush()
            print(f"[WARNING] {name}: {message}", file=sys.stderr, flush=True)

    def _register_builtins(self) -> None:
        def builtin_moan(*args: Any) -> None:
            if self._get_gag_depth() > 0:
                return  # @gag 데코레이터가 적용되어 음소거됨
            self._emit_stdout(" ".join(format_lust_value(a) for a in args))

        def builtin_whimper(*args: Any) -> None:
            msg = " ".join(format_lust_value(a) for a in args)
            with self._io_lock:
                sys.stdout.flush()
                print(f"[whimper] {msg}", file=sys.stderr, flush=True)

        def builtin_whisper(*args: Any) -> None:
            if not self.debug:
                return
            msg = " ".join(format_lust_value(a) for a in args)
            self._emit_stdout(f"[whisper] {msg}")

        def builtin_swallow(prompt: str = "") -> str:
            with self._io_lock:
                return input(format_lust_value(prompt) if prompt else "")

        def builtin_refractory(ms: Any) -> None:
            if not isinstance(ms, (int, float)) or ms < 0:
                raise LustTypeError("refractory(ms)에는 0 이상의 밀리초 숫자가 필요합니다.")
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

        def builtin_orgy(workers: int = 2) -> LustOrgy:
            return LustOrgy(workers, self)

        def builtin_len(target: Any) -> int:
            if isinstance(target, (str, list)):
                return len(target)
            raise LustTypeError("len()은 문자열이나 리스트에만 사용할 수 있습니다.")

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
            "orgy": builtin_orgy,
            "len": builtin_len,
        }
        for name, fn in builtins.items():
            self.global_env.define(name, fn, is_const=True)

    # --- 실행 진입점 ---

    def run(self, source: str, check_leaks: bool = True) -> None:
        tokens = Lexer(source).tokenize()
        program = Parser(tokens).parse()
        for stmt in program.statements:
            self.exec_stmt(stmt, self.global_env)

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
                # 현재 블록에서 직접 호출된 climax 뒤에 문장이 더 남아 있다면 PrematureClimaxError!
                if isinstance(stmt, ClimaxStmt) and idx < len(stmts) - 1:
                    next_line = getattr(stmts[idx + 1], "line", stmt.line)
                    raise PrematureClimaxError(
                        f"로직이 끝나지 않았는데 너무 일찍 climax를 호출했습니다 "
                        f"(line {next_line} 이후 도달 불가).",
                        stmt.line,
                    )
                raise sig

    def exec_stmt(self, stmt: Any, env: Environment) -> None:
        if isinstance(stmt, ForeplayStmt):
            self.exec_block(stmt.body, env)
            if not stmt.has_aftercare:
                self._emit_warning(
                    "NoAftercareWarning",
                    "foreplay 블록 끝에 aftercare가 누락되었습니다. 끝났으면 뒤처리까지 확실히 하세요.",
                )
            return

        if isinstance(stmt, VarDecl):
            val = self.eval_expr(stmt.init, env)
            env.define(stmt.name, val, is_const=stmt.is_const)
            return

        if isinstance(stmt, AssignStmt):
            val = self.eval_expr(stmt.value, env)
            if isinstance(stmt.target, VarExpr):
                env.assign(stmt.target.name, val, stmt.line)
            elif isinstance(stmt.target, YankExpr):
                self._require_raw("yank()", stmt.line)
                ptr = self.eval_expr(stmt.target.ptr_expr, env)
                if not isinstance(ptr, (VarPointer, HeapPointer)):
                    raise BarebackSegfault("포인터가 아닌 값에 yank 대입을 시도했습니다.", stmt.line)
                ptr.write(val, stmt.line)
            elif isinstance(stmt.target, IndexExpr):
                container = self.eval_expr(stmt.target.obj, env)
                idx = self.eval_expr(stmt.target.index, env)
                if not isinstance(container, list) or not isinstance(idx, int):
                    raise LustTypeError("리스트의 정수 인덱스에만 대입할 수 있습니다.", stmt.line)
                try:
                    container[idx] = val
                except IndexError:
                    raise LustRuntimeError(f"인덱스 범위를 벗어났습니다: {idx}", stmt.line)
            elif isinstance(stmt.target, MemberExpr):
                obj = self.eval_expr(stmt.target.obj, env)
                if not isinstance(obj, LustInstance):
                    raise LustTypeError("role 인스턴스의 필드에만 대입할 수 있습니다.", stmt.line)
                obj.set_field(stmt.target.attr, val, self._current_class(), stmt.line)
            return

        if isinstance(stmt, PostfixMutateStmt):
            delta = 1 if stmt.op == "harder" else -1
            if isinstance(stmt.target, VarExpr):
                cur = env.get(stmt.target.name, stmt.line)
                if not isinstance(cur, (int, float)) or isinstance(cur, bool):
                    raise LustTypeError(f"'{stmt.op}'는 숫자 변수에만 사용할 수 있습니다.", stmt.line)
                env.assign(stmt.target.name, cur + delta, stmt.line)
            elif isinstance(stmt.target, YankExpr):
                self._require_raw("yank()", stmt.line)
                ptr = self.eval_expr(stmt.target.ptr_expr, env)
                if not isinstance(ptr, (VarPointer, HeapPointer)):
                    raise BarebackSegfault("포인터가 아닌 값에 yank 증감을 시도했습니다.", stmt.line)
                cur = ptr.read(stmt.line)
                if not isinstance(cur, (int, float)) or isinstance(cur, bool):
                    raise LustTypeError(f"'{stmt.op}'는 숫자 값에만 사용할 수 있습니다.", stmt.line)
                ptr.write(cur + delta, stmt.line)
            elif isinstance(stmt.target, MemberExpr):
                obj = self.eval_expr(stmt.target.obj, env)
                if not isinstance(obj, LustInstance):
                    raise LustTypeError("role 인스턴스의 필드에만 증감 연산을 적용할 수 있습니다.", stmt.line)
                cur = obj.get_attr(stmt.target.attr, self._current_class(), stmt.line)
                if not isinstance(cur, (int, float)) or isinstance(cur, bool):
                    raise LustTypeError(f"'{stmt.op}'는 숫자 필드에만 사용할 수 있습니다.", stmt.line)
                obj.set_field(stmt.target.attr, cur + delta, self._current_class(), stmt.line)
            return

        if isinstance(stmt, TeaseStmt):
            if is_truthy(self.eval_expr(stmt.condition, env)):
                self.exec_block(stmt.then_body, env)
            elif stmt.else_body is not None:
                self.exec_block(stmt.else_body, env)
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
            env.define(stmt.name, fn, is_const=False)
            return

        if isinstance(stmt, ClimaxStmt):
            val = self.eval_expr(stmt.value, env) if stmt.value is not None else None
            raise _ClimaxSignal(val)

        if isinstance(stmt, BegPunishStmt):
            try:
                self.exec_block(stmt.try_body, env)
            except LustRuntimeError as err:
                catch_env = Environment(parent=env)
                catch_env.define(stmt.err_name, str(err), is_const=False)
                self.exec_block(stmt.catch_body, catch_env, reuse_env=True)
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
            contract = LustContract(name=stmt.name, methods=stmt.methods)
            env.define(stmt.name, contract, is_const=False)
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
            env.define(stmt.name, fn, is_const=False)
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
                parent_role = candidate

            contracts: List[LustContract] = []
            for cname in stmt.contracts:
                c_obj = env.get(cname, stmt.line)
                if not isinstance(c_obj, LustContract):
                    raise LustTypeError(
                        f"'{cname}'은(는) 복종 가능한 contract가 아닙니다.",
                        stmt.line,
                    )
                contracts.append(c_obj)

            role_obj = LustRole(
                name=stmt.name,
                parent=parent_role,
                contracts=contracts,
                field_decls=stmt.fields,
                closure=env,
                is_dom=stmt.is_dom,
            )

            # 메서드 등록 및 obey(오버라이드) 검증
            for mdecl in stmt.methods:
                if mdecl.is_override:
                    parent_method = parent_role.find_method(mdecl.name) if parent_role else None
                    if parent_method is None or parent_method.visibility == "locked":
                        raise DisobedienceError(
                            f"'{stmt.name}.{mdecl.name}'에 obey를 선언했지만 상위 dom 클래스에 "
                            f"오버라이드할 수 있는 메서드가 없습니다.",
                            mdecl.line,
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
                )

            # submits_to로 지정한 contract 규약 이행 여부 검증
            for contract in contracts:
                for sig in contract.methods:
                    found = role_obj.find_method(sig.name)
                    if found is None:
                        raise ContractBreachError(
                            f"role '{stmt.name}'이(가) contract '{contract.name}'의 "
                            f"필수 메서드 '{sig.name}({', '.join(sig.params)})'를 구현하지 않았습니다.",
                            stmt.line,
                        )
                    if found.visibility != "exposed":
                        raise ContractBreachError(
                            f"contract '{contract.name}'의 규약 메서드 '{sig.name}'는 "
                            f"exposed(공개)로 구현해야 합니다.",
                            stmt.line,
                        )
                    if len(found.fn.params) != len(sig.params):
                        raise ContractBreachError(
                            f"contract '{contract.name}'의 '{sig.name}'은(는) 매개변수 "
                            f"{len(sig.params)}개가 필요하지만 {len(found.fn.params)}개로 구현되었습니다.",
                            stmt.line,
                        )
                    if sig.is_async and not found.fn.is_async:
                        raise ContractBreachError(
                            f"contract '{contract.name}'의 '{sig.name}'은(는) "
                            f"비동기(crave) 메서드로 구현해야 합니다.",
                            stmt.line,
                        )

            env.define(stmt.name, role_obj, is_const=False)
            return

        if isinstance(stmt, ExprStmt):
            self.eval_expr(stmt.expr, env)
            return

        raise LustRuntimeError(f"알 수 없는 문장 노드입니다: {type(stmt).__name__}")

    def eval_expr(self, expr: Any, env: Environment) -> Any:
        if isinstance(expr, LiteralExpr):
            return expr.value

        if isinstance(expr, ListExpr):
            return [self.eval_expr(el, env) for el in expr.elements]

        if isinstance(expr, VarExpr):
            return env.get(expr.name, expr.line)

        if isinstance(expr, UnaryExpr):
            val = self.eval_expr(expr.operand, env)
            if expr.op == "not":
                return not is_truthy(val)
            if expr.op == "-":
                if isinstance(val, (int, float)) and not isinstance(val, bool):
                    return -val
                raise LustTypeError("단항 '-'는 숫자에만 적용할 수 있습니다.", expr.line)

        if isinstance(expr, BinaryExpr):
            # 단락 평가 (Short-circuit)
            if expr.op == "and":
                left = self.eval_expr(expr.left, env)
                return self.eval_expr(expr.right, env) if is_truthy(left) else left
            if expr.op == "or":
                left = self.eval_expr(expr.left, env)
                return left if is_truthy(left) else self.eval_expr(expr.right, env)

            left = self.eval_expr(expr.left, env)
            right = self.eval_expr(expr.right, env)
            return self._eval_binary(expr.op, left, right, expr.line)

        if isinstance(expr, CastExpr):
            val = self.eval_expr(expr.expr, env)
            return self._eval_cast(val, expr.target_type, expr.line)

        if isinstance(expr, MemberExpr):
            obj = self.eval_expr(expr.obj, env)
            if isinstance(obj, LustInstance):
                return obj.get_attr(expr.attr, self._current_class(), expr.line)
            if isinstance(obj, MasterProxy):
                return obj.get_attr(expr.attr, expr.line)
            if hasattr(obj, expr.attr) and not expr.attr.startswith("_"):
                return getattr(obj, expr.attr)
            raise LustRuntimeError(
                f"객체 '{type(obj).__name__}'에 속성 '{expr.attr}'가 없습니다.", expr.line
            )

        if isinstance(expr, KneelExpr):
            val = self.eval_expr(expr.expr, env)
            if isinstance(val, LustPromise):
                return val.await_result(expr.line)
            # 프라미스 리스트를 kneel하면 모두 완료될 때까지 병렬 대기 (Promise.all 동작)
            if isinstance(val, list) and val and all(isinstance(item, LustPromise) for item in val):
                return [item.await_result(expr.line) for item in val]
            return val

        if isinstance(expr, IndexExpr):
            obj = self.eval_expr(expr.obj, env)
            idx = self.eval_expr(expr.index, env)
            if not isinstance(obj, (list, str)) or not isinstance(idx, int):
                raise LustTypeError("인덱스 접근은 리스트/문자열과 정수 조합만 가능합니다.", expr.line)
            try:
                return obj[idx]
            except IndexError:
                raise LustRuntimeError(f"인덱스 범위를 벗어났습니다: {idx}", expr.line)

        if isinstance(expr, LeashExpr):
            self._require_raw("leash()", expr.line)
            if isinstance(expr.target, VarExpr):
                cell = env.resolve_cell(expr.target.name, expr.line)
                return VarPointer(expr.target.name, cell)
            if isinstance(expr.target, MemberExpr):
                obj = self.eval_expr(expr.target.obj, env)
                if not isinstance(obj, LustInstance):
                    raise BarebackSegfault(
                        "role 인스턴스 필드가 아닌 대상에는 leash()를 걸 수 없습니다.", expr.line
                    )
                cell = obj.resolve_field_cell(expr.target.attr, self._current_class(), expr.line)
                assert cell is not None
                return VarPointer(f"{obj.role.name}.{expr.target.attr}", cell)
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
            args = [self.eval_expr(arg, env) for arg in expr.args]
            return self.call_function(callee, args, expr.line)

        raise LustRuntimeError(f"알 수 없는 표현식 노드입니다: {type(expr).__name__}")

    def call_function(self, callee: Any, args: List[Any], line: Optional[int]) -> Any:
        if isinstance(callee, LustRole):
            inst = LustInstance(callee)
            stack = self._get_class_stack()
            # 상위 dom부터 하위 sub 순서대로 필드 초기값 평가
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
                        inst.fields[fdecl.name] = FieldSlot(
                            cell=VariableCell(value=val, is_const=fdecl.is_const),
                            visibility=fdecl.visibility,
                            owner=role_cls,
                        )
                finally:
                    stack.pop()

            init_method = callee.find_method("init")
            if init_method is not None:
                self.call_function(BoundMethod(inst, init_method), args, line)
            elif args:
                raise LustTypeError(
                    f"role '{callee.name}'에 init 생성자가 없지만 {len(args)}개의 인자가 전달되었습니다.",
                    line,
                )
            return inst

        if isinstance(callee, BoundMethod):
            method = callee.method
            fn = method.fn
            if len(args) != len(fn.params):
                raise LustTypeError(
                    f"'{callee.instance.role.name}.{fn.name}'은(는) {len(fn.params)}개의 인자가 "
                    f"필요하지만 {len(args)}개가 전달되었습니다.",
                    line,
                )
            call_env = Environment(
                parent=fn.closure,
                bound_instance=callee.instance,
                bound_class=method.owner_class,
            )
            call_env.define("self", callee.instance, is_const=True)
            call_env.define("master", MasterProxy(callee.instance, method.owner_class), is_const=True)
            for pname, aval in zip(fn.params, args):
                call_env.define(pname, aval, is_const=False)

            is_gagged = "gag" in fn.decorators
            is_blindfolded = "blindfold" in fn.decorators

            if fn.is_async:
                promise = LustPromise(
                    name=f"{callee.instance.role.name}.{fn.name}", interpreter=self
                )
                parent_gag = self._get_gag_depth()

                def async_method_runner() -> None:
                    self._tls.gag_depth = parent_gag + (1 if is_gagged else 0)
                    self._tls.raw_depth = 0
                    stack = self._get_class_stack()
                    stack.append(method.owner_class)
                    try:
                        self.exec_block(fn.body, call_env, reuse_env=True)
                        promise._satisfy(None)
                    except _ClimaxSignal as sig:
                        promise._satisfy(sig.value)
                    except LustRuntimeError as exc:
                        if is_blindfolded:
                            promise._ruin(BlindfoldedError())
                        else:
                            promise._ruin(exc)
                    except Exception as exc:
                        promise._ruin(RuinedPromiseError(f"비동기 메서드 실행 중 오류: {exc}", line))
                    finally:
                        stack.pop()

                threading.Thread(target=async_method_runner, daemon=True).start()
                return promise

            stack = self._get_class_stack()
            stack.append(method.owner_class)
            if is_gagged:
                self._tls.gag_depth = self._get_gag_depth() + 1

            try:
                self.exec_block(fn.body, call_env, reuse_env=True)
                return None
            except _ClimaxSignal as sig:
                return sig.value
            except LustRuntimeError:
                if is_blindfolded:
                    raise BlindfoldedError() from None
                raise
            finally:
                if is_gagged:
                    self._tls.gag_depth = self._get_gag_depth() - 1
                stack.pop()

        if isinstance(callee, LustFunction):
            if len(args) != len(callee.params):
                raise LustTypeError(
                    f"'{callee.name}'은(는) {len(callee.params)}개의 인자가 필요하지만 {len(args)}개가 전달되었습니다.",
                    line,
                )
            call_env = Environment(parent=callee.closure)
            for pname, aval in zip(callee.params, args):
                call_env.define(pname, aval, is_const=False)

            is_gagged = "gag" in callee.decorators
            is_blindfolded = "blindfold" in callee.decorators
            # 접근 권한(locked/intimate)은 "누가 호출했는가"가 아니라
            # "이 함수가 어디서 선언되었는가"(렉시컬 role)를 기준으로 판정한다.
            # (전역 함수가 role 메서드 안에서 호출되었다고 해서 권한을 물려받으면 안 된다.)
            lexical_cls = callee.closure.enclosing_class()

            if callee.is_async:
                promise = LustPromise(name=callee.name, interpreter=self)
                parent_gag = self._get_gag_depth()

                def async_fn_runner() -> None:
                    self._tls.gag_depth = parent_gag + (1 if is_gagged else 0)
                    self._tls.raw_depth = 0
                    stack = self._get_class_stack()
                    stack.append(lexical_cls)
                    try:
                        if callee.is_block:
                            self.exec_block(callee.body, call_env, reuse_env=True)
                            promise._satisfy(None)
                        else:
                            promise._satisfy(self.eval_expr(callee.body, call_env))
                    except _ClimaxSignal as sig:
                        promise._satisfy(sig.value)
                    except LustRuntimeError as exc:
                        if is_blindfolded:
                            promise._ruin(BlindfoldedError())
                        else:
                            promise._ruin(exc)
                    except Exception as exc:
                        promise._ruin(RuinedPromiseError(f"비동기 함수 실행 중 오류: {exc}", line))
                    finally:
                        stack.pop()

                threading.Thread(target=async_fn_runner, daemon=True).start()
                return promise

            stack = self._get_class_stack()
            stack.append(lexical_cls)

            if is_gagged:
                self._tls.gag_depth = self._get_gag_depth() + 1

            try:
                if callee.is_block:
                    self.exec_block(callee.body, call_env, reuse_env=True)
                    return None
                return self.eval_expr(callee.body, call_env)
            except _ClimaxSignal as sig:
                return sig.value
            except LustRuntimeError:
                if is_blindfolded:
                    raise BlindfoldedError() from None
                raise
            finally:
                if is_gagged:
                    self._tls.gag_depth = self._get_gag_depth() - 1
                stack.pop()

        if callable(callee):
            try:
                return callee(*args)
            except LustError:
                raise
            except TypeError as err:
                raise LustTypeError(f"내장 함수 호출 오류: {err}", line)
            except Exception as err:
                raise LustRuntimeError(f"내장 호출 중 오류 발생: {err}", line)

        raise LustTypeError(f"호출할 수 없는 대상입니다: {format_lust_value(callee)}", line)

    def _eval_binary(self, op: str, left: Any, right: Any, line: int) -> Any:
        if op == "==":
            return left == right
        if op == "!=":
            return left != right

        if op == "+":
            if isinstance(left, str) and isinstance(right, str):
                return left + right
            if isinstance(left, list) and isinstance(right, list):
                return left + right
            if (
                isinstance(left, (int, float))
                and isinstance(right, (int, float))
                and not isinstance(left, bool)
                and not isinstance(right, bool)
            ):
                return left + right
            raise LustTypeError(
                "더하기(+)는 같은 타입(숫자/문자열/리스트)끼리만 가능합니다. roleplay_as를 사용해 보세요.",
                line,
            )

        if op in ("-", "*", "/", "%", "<", "<=", ">", ">="):
            if (
                isinstance(left, (int, float))
                and isinstance(right, (int, float))
                and not isinstance(left, bool)
                and not isinstance(right, bool)
            ):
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
                if op == "<":
                    return left < right
                if op == "<=":
                    return left <= right
                if op == ">":
                    return left > right
                if op == ">=":
                    return left >= right
            raise LustTypeError(f"연산자 '{op}'는 숫자끼리만 사용할 수 있습니다.", line)

        raise LustRuntimeError(f"지원하지 않는 연산자입니다: '{op}'", line)

    def _eval_cast(self, val: Any, target: str, line: int) -> Any:
        if target == "String":
            return format_lust_value(val)
        if target == "Number":
            if isinstance(val, bool):
                return 1 if val else 0
            try:
                return float(val) if "." in str(val) else int(val)
            except (ValueError, TypeError):
                raise LustTypeError(f"'{val}'을(를) Number로 roleplay할 수 없습니다.", line)
        if target == "Bool":
            return is_truthy(val)
        raise LustTypeError(
            f"알 수 없는 roleplay_as 대상 타입입니다: '{target}' (String, Number, Bool 지원)",
            line,
        )


# =============================================================================
# 7. 내장 데모 코드 및 CLI / REPL 실행기
# =============================================================================

DEMO_CODE = r"""
// ============================================================
// LustScript (.ah) 종합 시연 스크립트
// ============================================================

@gag
position silent_confession(msg) {
    moan("이 로그는 재갈(@gag)이 물려 있어서 절대 출력되지 않습니다:", msg)
    climax "음소거 상태 정상 완료"
}

@blindfold
position secret_punishment() {
    spank "절대 노출되면 안 되는 내부 오류"
}

position premature_test() {
    climax "너무 일찍 끝남"
    moan("이 줄은 도달할 수 없으므로 PrematureClimaxError가 발생합니다.")
}

foreplay {
    moan("=== [1] 기본 문법, thrust 루프, safeword 탈출 ===")
    chastity limit = 3
    touch count = 1
    touch active = hard

    thrust (active) {
        moan("현재 강도:", count)
        count harder

        tease (count > limit) {
            moan("한계 도달! safeword로 루프를 중단합니다.")
            safeword
        }
    }

    moan("\n=== [2] chastity 상수 위반 감지 ===")
    beg {
        limit = 999
    } punish (err) {
        whimper("포착됨 ->", err)
    }

    moan("\n=== [3] 데코레이터(@gag, @blindfold) & PrematureClimaxError ===")
    touch gag_result = silent_confession("들리나요?")
    moan("@gag 함수 반환값:", gag_result)

    beg {
        secret_punishment()
    } punish (err) {
        whimper("@blindfold 포착 ->", err)
    }

    beg {
        premature_test()
    } punish (err) {
        whimper("조기 종료 포착 ->", err)
    }

    moan("\n=== [4] 가상 raw 메모리, leash/yank 포인터, BarebackSegfault ===")
    touch stamina = 100
    raw {
        touch ptr = leash(stamina)
        yank(ptr) gentler
        yank(ptr) gentler
        moan("포인터로 직접 깎은 stamina:", stamina)

        touch heap_ptr = stretch("뜨거운 힙 데이터")
        moan("stretch 후 yank 결과:", yank(heap_ptr))
        drain(heap_ptr)

        beg {
            moan(yank(heap_ptr))
        } punish (err) {
            whimper("Use-After-Free 포착 ->", err)
        }

        // maid() 시연을 위해 일부러 미해제 블록 1개 생성
        touch temp_leak = stretch("치워야 할 흔적")
    }
    maid()

    moan("\n=== [5] 멀티스레드 풀(orgy), 수갑(cuffs), 일회용 함수(one_night) ===")
    touch guard = cuffs()
    touch pool = orgy(3)
    touch done_count = 0

    touch i = 1
    thrust (i <= 3) {
        touch partner_id = i
        pool.dispatch(one_night() -> {
            guard.tie_up()
            done_count harder
            touch badge = partner_id roleplay_as String
            moan("파트너 #" + badge + " 작업 완료 (누적 완료:", done_count, ")")
            refractory(30)
            guard.untie()
        })
        i harder
    }
    pool.finish()

    whisper("디버그 로그: 메인 시연이 깔끔하게 종료되었습니다.")
} aftercare

// ============================================================
// [6] 객체지향(dom role / sub / contract / submits_to / obey / master) 시연
// ============================================================

contract Obedience {
    position serve(order)
}

dom role DomBase {
    exposed touch house = "Velvet Manor"
    intimate touch discipline_level = 10
    locked touch dom_secret = "상위 dom만의 비밀"

    position init(title) {
        self.title = title
    }

    exposed position issue(order) {
        moan("[DomBase:" + house + "] 명령 하달 ->", order)
        climax "완료(" + order + ")"
    }

    exposed position reveal_dom_secret() {
        climax dom_secret
    }
}

role Servant sub DomBase submits_to Obedience {
    locked touch stamina = 100
    intimate touch guard = cuffs()

    obey position init(title, code_name) {
        master.init(title)
        self.code_name = code_name
    }

    @gag
    exposed position silent_check() {
        moan("재갈(@gag) 때문에 이 메서드 출력은 음소거됩니다.")
        climax "음소거 메서드 완료"
    }

    obey position issue(order) {
        moan("[Servant:" + self.code_name + "] 지시를 받듭니다 (규율 강도:", discipline_level, ")")
        climax master.issue(order)
    }

    exposed position serve(order) {
        guard.tie_up()
        touch res = self.issue(order)
        raw {
            touch ptr = leash(stamina)
            yank(ptr) gentler
        }
        moan("[Servant:" + self.code_name + "] 처리 결과:", res, "/ 남은 stamina:", stamina)
        guard.untie()
        climax res
    }

    exposed position peek_parent_secret() {
        climax dom_secret
    }
}

foreplay {
    moan("\n=== [6] 객체지향: dom/sub 상속, contract, obey, master, 접근 제어 ===")
    touch worker = Servant("수습", "Luna")
    worker.serve("차 준비")
    moan("Servant @gag 메서드 반환:", worker.silent_check())
    moan("DomBase 공개 메서드로 비밀 확인:", worker.reveal_dom_secret())

    // 외부에서 locked / intimate 멤버 접근 시 BoundaryViolationError
    beg {
        moan(worker.stamina)
    } punish (err) {
        whimper("외부 locked 접근 차단 ->", err)
    }

    beg {
        moan(worker.discipline_level)
    } punish (err) {
        whimper("외부 intimate 접근 차단 ->", err)
    }

    // 자식(sub)에서 부모(dom)의 locked 필드 접근 시 BoundaryViolationError
    beg {
        worker.peek_parent_secret()
    } punish (err) {
        whimper("자식의 부모 locked 접근 차단 ->", err)
    }

    // contract 규약 미이행 시 ContractBreachError
    beg {
        role Rebel sub DomBase submits_to Obedience {
            exposed position ignore() {
                moan("계약 따위 무시한다")
            }
        }
    } punish (err) {
        whimper("계약 위반 포착 ->", err)
    }

    // 부모에 없는 메서드에 obey 선언 시 DisobedienceError
    beg {
        role Confused sub DomBase {
            obey position nonexistent() {
                moan("없는 메서드 오버라이드")
            }
        }
    } punish (err) {
        whimper("잘못된 obey 포착 ->", err)
    }
} aftercare

// ============================================================
// [7] 비동기(crave / kneel) 및 Promise(aching / satisfied / ruined) 시연
// ============================================================

contract AsyncObedience {
    crave position serve(order)
}

dom role AsyncDomBase {
    crave exposed position issue(order) {
        refractory(100)
        climax "승인완료(" + order + ")"
    }
}

role AsyncServant sub AsyncDomBase submits_to AsyncObedience {
    locked touch stamina = 100
    intimate touch guard = cuffs()

    position init(code_name) {
        self.code_name = code_name
    }

    @gag
    crave exposed position silent_async() {
        refractory(40)
        moan("재갈(@gag)이 물려 있어 비동기 작업 중에도 이 로그는 숨겨집니다.")
        climax "조용히 충족됨"
    }

    crave exposed position serve(order) {
        guard.tie_up()
        beg {
            tease (order == "금지된 명령") {
                spank "규율 위반 명령은 수행할 수 없습니다"
            }
            touch res = kneel master.issue(order)
            raw {
                touch ptr = leash(stamina)
                yank(ptr) gentler
            }
            moan("[AsyncServant:" + self.code_name + "] 비동기 처리 완료:", res, "/ 남은 stamina:", stamina)
            guard.untie()
            climax res
        } punish (err) {
            guard.untie()
            spank err
        }
    }
}

crave position brew_elixir(label, delay_ms) {
    refractory(delay_ms)
    climax label + " 준비 완료"
}

foreplay {
    moan("\n=== [7] 비동기: crave / kneel / aching·satisfied·ruined ===")

    // 1) 병렬 실행과 aching -> satisfied 상태 전이
    touch p1 = brew_elixir("벨벳 와인", 120)
    touch p2 = brew_elixir("다크 에스프레소", 80)
    moan("호출 직후 프라미스 상태:", p1.status, "/", p2.status)

    // 프라미스 리스트를 kneel하면 동시에 모두 완료될 때까지 대기
    touch drinks = kneel [p1, p2]
    moan("병렬 kneel 결과:", drinks)
    moan("완료 후 프라미스 상태:", p1.status, "/", p2.status)

    // 2) .then() 체이닝
    touch chained = brew_elixir("시그니처 칵테일", 60).then(one_night(msg) -> msg + " -> 서빙됨")
    moan("then 체이닝 결과:", kneel chained)

    // 3) 객체지향 + 비동기 + cuffs + raw 포인터 + @gag 통합
    touch maid_bot = AsyncServant("Noir")
    touch job_a = maid_bot.serve("촛불 점화")
    touch job_b = maid_bot.serve("음악 재생")
    moan("AsyncServant 병렬 완료:", kneel [job_a, job_b])
    moan("AsyncServant @gag 비동기 반환:", kneel maid_bot.silent_async())

    // 4) 실패 시 ruined 상태 전이 및 beg/punish·on_ruin 처리
    touch bad_job = maid_bot.serve("금지된 명령")
    beg {
        kneel bad_job
    } punish (err) {
        whimper("ruined 프라미스 포착 ->", err, "/ 상태:", bad_job.status)
    }

    touch recovered = maid_bot.serve("금지된 명령").on_ruin(one_night(e) -> "복구됨(" + e + ")")
    moan("on_ruin 복구 결과:", kneel recovered)

    // 5) contract의 crave 비동기 규약을 일반 동기 메서드로 구현 시 ContractBreachError
    beg {
        role LazyServant sub AsyncDomBase submits_to AsyncObedience {
            exposed position serve(order) {
                climax "동기 메서드라 규약 위반"
            }
        }
    } punish (err) {
        whimper("비동기 계약 위반 포착 ->", err)
    }
} aftercare
"""

WARNING_DEMO_CODE = r"""
// aftercare 누락 및 메모리 미해제 경고 시연
foreplay {
    moan("\n=== [8] 경고(NoAftercareWarning / StickyLeakWarning) 시연 ===")
    raw {
        touch forgotten = stretch("drain하지 않고 방치한 메모리")
    }
}
"""


def run_repl() -> None:
    """대화형 LustScript REPL을 실행합니다."""
    interp = Interpreter(debug=True)
    print("LustScript (.ah) Interactive REPL")
    print("종료하려면 'exit' 또는 'quit'을 입력하세요.\n")

    buffer: List[str] = []
    brace_depth = 0

    while True:
        try:
            prompt = "... " if brace_depth > 0 else "ah> "
            line = input(prompt)
        except (EOFError, KeyboardInterrupt):
            print("\nREPL을 종료합니다.")
            break

        stripped = line.strip()
        if brace_depth == 0 and stripped in ("exit", "quit"):
            print("뒤처리 완료. REPL을 종료합니다.")
            break

        buffer.append(line)
        brace_depth += line.count("{") - line.count("}")

        if brace_depth <= 0:
            code = "\n".join(buffer)
            buffer.clear()
            brace_depth = 0
            if not code.strip():
                continue
            try:
                interp.run(code, check_leaks=False)
            except LustError as err:
                print(f"[에러] {err}", file=sys.stderr)


def main() -> None:
    parser = argparse.ArgumentParser(description="LustScript (.ah) 파이썬 인터프리터")
    parser.add_argument("file", nargs="?", help="실행할 .ah 소스 파일 경로")
    parser.add_argument("--repl", action="store_true", help="대화형 REPL 모드 시작")
    parser.add_argument("--quiet", action="store_true", help="whisper 디버그 로그 비활성화")
    args = parser.parse_args()

    if args.repl:
        run_repl()
        return

    if args.file:
        try:
            with open(args.file, "r", encoding="utf-8") as f:
                source = f.read()
        except OSError as err:
            print(f"파일을 읽을 수 없습니다: {err}", file=sys.stderr)
            sys.exit(1)

        interp = Interpreter(debug=not args.quiet)
        try:
            interp.run(source)
        except LustError as err:
            print(err, file=sys.stderr)
            sys.exit(1)
        return

    # 인자가 없으면 내장 종합 데모 실행
    print("인자가 지정되지 않아 LustScript 내장 종합 데모를 실행합니다.\n")
    interp = Interpreter(debug=not args.quiet)
    try:
        interp.run(DEMO_CODE)
        interp.run(WARNING_DEMO_CODE)
    except LustError as err:
        print(err, file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()