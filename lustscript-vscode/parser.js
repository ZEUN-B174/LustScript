'use strict';

const {
  KEYWORDS,
  CAST_TYPES,
  ERROR_TYPES,
  DECORATORS,
} = require('./languageData');

const KEYWORD_TO_KIND = {};
for (const kw of Object.keys(KEYWORDS)) {
  KEYWORD_TO_KIND[kw] = kw.toUpperCase();
}

const VALID_DECORATORS = new Set(Object.keys(DECORATORS));
const VALID_CAST_TYPES = new Set(Object.keys(CAST_TYPES));
const CATCHABLE_ERROR_TYPES = new Set(
  Object.values(ERROR_TYPES)
    .filter((e) => e.catchable)
    .map((e) => e.label)
);

const THREE_CHAR_TOKENS = {
  '**=': 'STAR_STAR_ASSIGN',
  '~/=': 'TILDE_SLASH_ASSIGN',
  '??=': 'QMARK_QMARK_ASSIGN',
  '<<=': 'LSHIFT_ASSIGN',
  '>>=': 'RSHIFT_ASSIGN',
};

const TWO_CHAR_TOKENS = {
  '->': 'ARROW',
  '==': 'EQ',
  '!=': 'NEQ',
  '<=': 'LTE',
  '>=': 'GTE',
  '+=': 'PLUS_ASSIGN',
  '-=': 'MINUS_ASSIGN',
  '*=': 'STAR_ASSIGN',
  '/=': 'SLASH_ASSIGN',
  '%=': 'PERCENT_ASSIGN',
  '**': 'STAR_STAR',
  '~/': 'TILDE_SLASH',
  '??': 'QMARK_QMARK',
  '?.': 'QDOT',
  '<<': 'LSHIFT',
  '>>': 'RSHIFT',
  '&=': 'AMP_ASSIGN',
  '|=': 'PIPE_ASSIGN',
  '^=': 'CARET_ASSIGN',
};

const SINGLE_CHAR_TOKENS = {
  '(': 'LPAREN',
  ')': 'RPAREN',
  '{': 'LBRACE',
  '}': 'RBRACE',
  '[': 'LBRACKET',
  ']': 'RBRACKET',
  ',': 'COMMA',
  '.': 'DOT',
  ':': 'COLON',
  ';': 'SEMICOLON',
  '?': 'QUESTION',
  '+': 'PLUS',
  '-': 'MINUS',
  '*': 'STAR',
  '/': 'SLASH',
  '%': 'PERCENT',
  '&': 'AMP',
  '|': 'PIPE',
  '^': 'CARET',
  '~': 'TILDE',
  '@': 'AT',
  '=': 'ASSIGN',
  '<': 'LT',
  '>': 'GT',
};

const COMPOUND_ASSIGN_KINDS = new Set([
  'PLUS_ASSIGN',
  'MINUS_ASSIGN',
  'STAR_ASSIGN',
  'SLASH_ASSIGN',
  'TILDE_SLASH_ASSIGN',
  'PERCENT_ASSIGN',
  'STAR_STAR_ASSIGN',
  'AMP_ASSIGN',
  'PIPE_ASSIGN',
  'CARET_ASSIGN',
  'LSHIFT_ASSIGN',
  'RSHIFT_ASSIGN',
  'QMARK_QMARK_ASSIGN',
]);

const COMPOUND_ASSIGN_OPS = {
  PLUS_ASSIGN: '+',
  MINUS_ASSIGN: '-',
  STAR_ASSIGN: '*',
  SLASH_ASSIGN: '/',
  TILDE_SLASH_ASSIGN: '~/',
  PERCENT_ASSIGN: '%',
  STAR_STAR_ASSIGN: '**',
  AMP_ASSIGN: '&',
  PIPE_ASSIGN: '|',
  CARET_ASSIGN: '^',
  LSHIFT_ASSIGN: '<<',
  RSHIFT_ASSIGN: '>>',
  QMARK_QMARK_ASSIGN: '??',
};

const STMT_STARTER_KINDS = new Set([
  'FOREPLAY',
  'TOUCH',
  'CHASTITY',
  'TEASE',
  'FANTASY',
  'THRUST',
  'CARESS',
  'DEEPER',
  'SAFEWORD',
  'POSITION',
  'CLIMAX',
  'TEASE_OUT',
  'TABOO',
  'VOW',
  'EMBRACE',
  'BEG',
  'SPANK',
  'RAW',
  'CONTRACT',
  'DOM',
  'ROLE',
  'CRAVE',
  'LOCKED',
  'FROM',
  'INVITE',
  'AT',
]);

const EXPR_STARTER_KINDS = new Set([
  'IDENT',
  'NUMBER',
  'STRING',
  'BYTES',
  'MOAN_STRING',
  'HARD',
  'SOFT',
  'DRY',
  'LEASH',
  'YANK',
  'KNEEL',
  'ONE_NIGHT',
  'NOT',
  'TILDE',
  'LPAREN',
  'LBRACKET',
  'LBRACE',
]);

const ROLE_MODIFIER_FOREIGN = {
  public: 'exposed',
  protected: 'intimate',
  private: 'locked',
  static: 'freeuse',
  override: 'obey',
  async: 'crave',
};

const MAX_DIAGNOSTICS = 200;

function isAsciiDigit(ch) {
  return ch >= '0' && ch <= '9';
}

function isHexDigit(ch) {
  return (
    (ch >= '0' && ch <= '9') ||
    (ch >= 'a' && ch <= 'f') ||
    (ch >= 'A' && ch <= 'F')
  );
}

function isIdentStart(ch) {
  if (!ch) return false;
  if (ch === '_') return true;
  if ((ch >= 'a' && ch <= 'z') || (ch >= 'A' && ch <= 'Z')) return true;
  if (ch.charCodeAt(0) >= 128) return /\p{L}/u.test(ch);
  return false;
}

function isIdentPart(ch) {
  if (!ch) return false;
  if (ch === '_') return true;
  if (
    (ch >= 'a' && ch <= 'z') ||
    (ch >= 'A' && ch <= 'Z') ||
    (ch >= '0' && ch <= '9')
  ) {
    return true;
  }
  if (ch.charCodeAt(0) >= 128) return /[\p{L}\p{N}]/u.test(ch);
  return false;
}

function isKeywordKind(kind) {
  return Object.prototype.hasOwnProperty.call(KEYWORDS, kind.toLowerCase()) && KEYWORD_TO_KIND[kind.toLowerCase()] === kind;
}

/**
 * Tokenizes LustScript source with exact character offsets and error recovery.
 */
function tokenize(source, baseOffset = 0, startLine = 1) {
  const tokens = [];
  const diagnostics = [];
  const length = source.length;
  let pos = 0;
  let line = startLine;
  let col = 1;

  if (baseOffset === 0 && source.startsWith('\ufeff')) {
    pos = 1;
  }

  function pushDiag(diag) {
    if (diagnostics.length < MAX_DIAGNOSTICS) {
      diagnostics.push(diag);
    }
  }

  function peek(offset = 0) {
    const idx = pos + offset;
    return idx < length ? source[idx] : '\0';
  }

  function advance() {
    const ch = source[pos];
    pos++;
    if (ch === '\n') {
      line++;
      col = 1;
    } else {
      col++;
    }
    return ch;
  }

  function readEscape(escStartPos) {
    if (pos >= length) {
      pushDiag({
        code: 'syntax-error',
        severity: 'error',
        start: baseOffset + escStartPos,
        end: baseOffset + pos,
        message: 'LustSyntaxError: 문자열 이스케이프가 끝나지 않았습니다.',
      });
      return '';
    }
    const esc = advance();
    const simple = { n: '\n', t: '\t', r: '\r', '\\': '\\', '"': '"', "'": "'", '0': '\0' };
    if (Object.prototype.hasOwnProperty.call(simple, esc)) {
      return simple[esc];
    }
    if (esc === 'x') {
      let hex = '';
      for (let k = 0; k < 2; k++) {
        const ch = peek();
        if (isHexDigit(ch)) {
          hex += advance();
        } else {
          pushDiag({
            code: 'syntax-error',
            severity: 'error',
            start: baseOffset + escStartPos,
            end: baseOffset + Math.max(pos, escStartPos + 2),
            message: 'LustSyntaxError: \\x 이스케이프에는 16진수 2자리(\\xXX)가 필요합니다.',
          });
          return '';
        }
      }
      return String.fromCharCode(parseInt(hex, 16));
    }
    if (esc === 'u') {
      if (peek() === '{') {
        advance(); // '{'
        let hex = '';
        let badChar = false;
        while (pos < length && peek() !== '}' && peek() !== '\n') {
          const ch = peek();
          if (isHexDigit(ch)) {
            hex += advance();
          } else {
            badChar = true;
            advance();
          }
        }
        if (badChar) {
          if (peek() === '}') advance();
          pushDiag({
            code: 'syntax-error',
            severity: 'error',
            start: baseOffset + escStartPos,
            end: baseOffset + pos,
            message: 'LustSyntaxError: \\u{...} 유니코드 이스케이프에는 16진수만 사용할 수 있습니다.',
          });
          return '';
        }
        if (pos >= length || peek() !== '}') {
          pushDiag({
            code: 'syntax-error',
            severity: 'error',
            start: baseOffset + escStartPos,
            end: baseOffset + pos,
            message: 'LustSyntaxError: 닫히지 않은 \\u{...} 유니코드 이스케이프입니다.',
          });
          return '';
        }
        advance(); // '}'
        if (!hex || hex.length > 6) {
          pushDiag({
            code: 'syntax-error',
            severity: 'error',
            start: baseOffset + escStartPos,
            end: baseOffset + pos,
            message: 'LustSyntaxError: \\u{...} 유니코드 이스케이프에는 1~6자리 16진수가 필요합니다.',
          });
          return '';
        }
        const cp = parseInt(hex, 16);
        if (cp > 0x10ffff) {
          pushDiag({
            code: 'syntax-error',
            severity: 'error',
            start: baseOffset + escStartPos,
            end: baseOffset + pos,
            message: 'LustSyntaxError: 유효 범위를 벗어난 유니코드 코드 포인트입니다.',
          });
          return '';
        }
        return String.fromCodePoint(cp);
      }
      let hex = '';
      for (let k = 0; k < 4; k++) {
        const ch = peek();
        if (isHexDigit(ch)) {
          hex += advance();
        } else {
          pushDiag({
            code: 'syntax-error',
            severity: 'error',
            start: baseOffset + escStartPos,
            end: baseOffset + Math.max(pos, escStartPos + 2),
            message: 'LustSyntaxError: \\u 이스케이프에는 16진수 4자리(\\uXXXX) 또는 \\u{...}가 필요합니다.',
          });
          return '';
        }
      }
      return String.fromCharCode(parseInt(hex, 16));
    }
    return esc;
  }

  function readBytesString(startPos, startLineNum, startCol) {
    advance(); // 'b'
    const quote = advance();
    let chars = '';
    while (pos < length && peek() !== quote) {
      const cPos = pos;
      const ch = advance();
      if (ch === '\\') {
        chars += readEscape(cPos);
      } else {
        if (ch.charCodeAt(0) > 127) {
          pushDiag({
            code: 'syntax-error',
            severity: 'error',
            start: baseOffset + cPos,
            end: baseOffset + pos,
            message: 'LustSyntaxError: 바이트 리터럴(b"...") 안에는 ASCII 문자 또는 \\xXX 이스케이프만 사용할 수 있습니다.',
          });
        }
        chars += ch;
      }
    }
    if (pos >= length) {
      pushDiag({
        code: 'syntax-error',
        severity: 'error',
        start: baseOffset + startPos,
        end: baseOffset + Math.min(length, startPos + 2),
        message: 'LustSyntaxError: 닫히지 않은 바이트 리터럴(b"...")입니다.',
      });
    } else {
      advance(); // closing quote
    }
    return {
      kind: 'BYTES',
      value: chars,
      raw: source.slice(startPos, pos),
      start: baseOffset + startPos,
      end: baseOffset + pos,
      line: startLineNum,
      col: startCol,
    };
  }

  function readPlainString(quote, startPos, startLineNum, startCol) {
    advance(); // opening quote
    let chars = '';
    while (pos < length && peek() !== quote) {
      const cPos = pos;
      const ch = advance();
      if (ch === '\\') {
        chars += readEscape(cPos);
      } else {
        chars += ch;
      }
    }
    if (pos >= length) {
      pushDiag({
        code: 'syntax-error',
        severity: 'error',
        start: baseOffset + startPos,
        end: baseOffset + Math.min(length, startPos + 1),
        message: 'LustSyntaxError: 닫히지 않은 문자열 리터럴입니다.',
      });
    } else {
      advance(); // closing quote
    }
    return {
      kind: 'STRING',
      value: chars,
      raw: source.slice(startPos, pos),
      start: baseOffset + startPos,
      end: baseOffset + pos,
      line: startLineNum,
      col: startCol,
    };
  }

  function scanRawString(quote, strStartPos) {
    let buf = advance(); // opening quote
    while (pos < length && peek() !== quote) {
      const ch = advance();
      buf += ch;
      if (ch === '\\') {
        if (pos >= length) {
          pushDiag({
            code: 'syntax-error',
            severity: 'error',
            start: baseOffset + pos - 1,
            end: baseOffset + pos,
            message: 'LustSyntaxError: 문자열 이스케이프가 끝나지 않았습니다.',
          });
          return buf;
        }
        buf += advance();
      }
    }
    if (pos >= length) {
      pushDiag({
        code: 'syntax-error',
        severity: 'error',
        start: baseOffset + strStartPos,
        end: baseOffset + Math.min(length, strStartPos + 1),
        message: 'LustSyntaxError: 닫히지 않은 문자열 리터럴입니다.',
      });
      return buf;
    }
    buf += advance(); // closing quote
    return buf;
  }

  function scanRawMoanString(mStartPos) {
    let buf = advance(); // 'm'
    const quote = advance();
    buf += quote;
    while (pos < length && peek() !== quote) {
      const ch = peek();
      if (ch === '\\') {
        buf += advance();
        if (pos >= length) {
          pushDiag({
            code: 'syntax-error',
            severity: 'error',
            start: baseOffset + pos - 1,
            end: baseOffset + pos,
            message: 'LustSyntaxError: 문자열 이스케이프가 끝나지 않았습니다.',
          });
          return buf;
        }
        const esc = advance();
        buf += esc;
        if (esc === 'u' && peek() === '{') {
          buf += advance();
          while (pos < length && peek() !== '}' && peek() !== quote) {
            buf += advance();
          }
          if (pos < length && peek() === '}') {
            buf += advance();
          }
        }
      } else if (ch === '{') {
        if (peek(1) === '{') {
          buf += advance();
          buf += advance();
        } else {
          const openPos = pos;
          buf += advance(); // '{'
          buf += readInterpolationExpr(openPos);
          buf += '}';
        }
      } else if (ch === '}') {
        if (peek(1) === '}') {
          buf += advance();
          buf += advance();
        } else {
          const rPos = pos;
          pushDiag({
            code: 'syntax-error',
            severity: 'error',
            start: baseOffset + rPos,
            end: baseOffset + rPos + 1,
            message: "LustSyntaxError: moan-string 안에서 단독 '}'는 '}}'로 이스케이프해야 합니다.",
            quickFix: {
              title: "'}}'로 이스케이프",
              replaceStart: baseOffset + rPos,
              replaceEnd: baseOffset + rPos + 1,
              replaceText: '}}',
            },
          });
          buf += advance();
        }
      } else {
        buf += advance();
      }
    }
    if (pos >= length) {
      pushDiag({
        code: 'syntax-error',
        severity: 'error',
        start: baseOffset + mStartPos,
        end: baseOffset + Math.min(length, mStartPos + 2),
        message: 'LustSyntaxError: 닫히지 않은 moan-string 리터럴입니다.',
      });
      return buf;
    }
    buf += advance();
    return buf;
  }

  function readInterpolationExpr(openBracePos) {
    let depth = 1;
    let buf = '';
    while (pos < length) {
      const ch = peek();
      if (
        ch === 'm' &&
        (peek(1) === '"' || peek(1) === "'") &&
        (buf.length === 0 || !isIdentPart(buf[buf.length - 1]))
      ) {
        buf += scanRawMoanString(pos);
      } else if (ch === '"' || ch === "'") {
        buf += scanRawString(ch, pos);
      } else if (ch === '/' && peek(1) === '*') {
        const cStart = pos;
        buf += advance();
        buf += advance();
        let closed = false;
        while (pos < length) {
          if (peek() === '*' && peek(1) === '/') {
            buf += advance();
            buf += advance();
            closed = true;
            break;
          }
          buf += advance();
        }
        if (!closed) {
          pushDiag({
            code: 'syntax-error',
            severity: 'error',
            start: baseOffset + cStart,
            end: baseOffset + cStart + 2,
            message: 'LustSyntaxError: 닫히지 않은 블록 주석(/* ... */)입니다.',
          });
        }
      } else if (ch === '/' && peek(1) === '/') {
        while (pos < length && peek() !== '\n') {
          buf += advance();
        }
      } else if (ch === '{') {
        depth++;
        buf += advance();
      } else if (ch === '}') {
        depth--;
        advance();
        if (depth === 0) {
          return buf;
        }
        buf += '}';
      } else {
        buf += advance();
      }
    }
    pushDiag({
      code: 'syntax-error',
      severity: 'error',
      start: baseOffset + openBracePos,
      end: baseOffset + openBracePos + 1,
      message: "LustSyntaxError: 닫히지 않은 moan-string 보간('{')입니다.",
    });
    return buf;
  }

  function readMoanString(startPos, startLineNum, startCol) {
    advance(); // 'm'
    const quote = advance();
    const parts = [];
    let lit = '';
    let litLine = line;

    while (pos < length && peek() !== quote) {
      const ch = peek();
      if (ch === '\\') {
        const ePos = pos;
        advance();
        lit += readEscape(ePos);
      } else if (ch === '{') {
        if (peek(1) === '{') {
          advance();
          advance();
          lit += '{';
        } else {
          if (lit) {
            parts.push({ isExpr: false, content: lit, line: litLine });
            lit = '';
          }
          const openBracePos = pos;
          const exprLine = line;
          advance(); // '{'
          const exprStart = pos;
          const exprSrc = readInterpolationExpr(openBracePos);
          const exprEnd = pos;
          if (!exprSrc.trim()) {
            pushDiag({
              code: 'syntax-error',
              severity: 'error',
              start: baseOffset + openBracePos,
              end: baseOffset + Math.max(exprEnd, openBracePos + 1),
              message: "LustSyntaxError: moan-string 보간 '{}' 안에는 표현식이 필요합니다.",
            });
          } else {
            parts.push({
              isExpr: true,
              content: exprSrc,
              start: baseOffset + exprStart,
              end: baseOffset + exprStart + exprSrc.length,
              line: exprLine,
            });
          }
          litLine = line;
        }
      } else if (ch === '}') {
        if (peek(1) === '}') {
          advance();
          advance();
          lit += '}';
        } else {
          const rPos = pos;
          pushDiag({
            code: 'syntax-error',
            severity: 'error',
            start: baseOffset + rPos,
            end: baseOffset + rPos + 1,
            message: "LustSyntaxError: moan-string 안에서 단독 '}'는 '}}'로 이스케이프해야 합니다.",
            quickFix: {
              title: "'}}'로 이스케이프",
              replaceStart: baseOffset + rPos,
              replaceEnd: baseOffset + rPos + 1,
              replaceText: '}}',
            },
          });
          advance();
        }
      } else {
        lit += advance();
      }
    }

    if (pos >= length) {
      pushDiag({
        code: 'syntax-error',
        severity: 'error',
        start: baseOffset + startPos,
        end: baseOffset + Math.min(length, startPos + 2),
        message: 'LustSyntaxError: 닫히지 않은 moan-string 리터럴입니다.',
      });
    } else {
      advance(); // closing quote
    }
    if (lit) {
      parts.push({ isExpr: false, content: lit, line: litLine });
    }
    return {
      kind: 'MOAN_STRING',
      value: parts,
      raw: source.slice(startPos, pos),
      start: baseOffset + startPos,
      end: baseOffset + pos,
      line: startLineNum,
      col: startCol,
    };
  }

  function readDigitsWithSep(allowed, numStartPos) {
    let digits = '';
    let prevSep = false;
    let badSepReported = false;
    while (pos < length) {
      const ch = peek();
      if (allowed.indexOf(ch) !== -1) {
        digits += advance();
        prevSep = false;
      } else if (ch === '_') {
        if ((!digits || prevSep) && !badSepReported) {
          badSepReported = true;
          pushDiag({
            code: 'syntax-error',
            severity: 'error',
            start: baseOffset + numStartPos,
            end: baseOffset + pos + 1,
            message: "LustSyntaxError: 숫자 리터럴에서 '_' 구분자 위치가 잘못되었습니다.",
          });
        }
        advance();
        prevSep = true;
      } else {
        break;
      }
    }
    if (prevSep && !badSepReported) {
      pushDiag({
        code: 'syntax-error',
        severity: 'error',
        start: baseOffset + numStartPos,
        end: baseOffset + pos,
        message: "LustSyntaxError: 숫자 리터럴 끝에 '_'를 둘 수 없습니다.",
      });
    }
    return digits;
  }

  function readNumber(startPos, startLineNum, startCol) {
    // Hex / Binary / Octal
    if (peek() === '0' && 'xXbBoO'.indexOf(peek(1)) !== -1) {
      advance(); // '0'
      const prefix = advance().toLowerCase();
      const baseMap = {
        x: [16, '0123456789abcdefABCDEF'],
        b: [2, '01'],
        o: [8, '01234567'],
      };
      const [base, allowed] = baseMap[prefix];
      const digits = readDigitsWithSep(allowed, startPos);
      let hadTrailing = false;
      while (pos < length && isIdentPart(peek())) {
        hadTrailing = true;
        advance();
      }
      if (!digits || hadTrailing) {
        pushDiag({
          code: 'syntax-error',
          severity: 'error',
          start: baseOffset + startPos,
          end: baseOffset + pos,
          message: `LustSyntaxError: 잘못된 ${base}진수 리터럴입니다 ('${source.slice(startPos, pos)}').`,
        });
      }
      return {
        kind: 'NUMBER',
        value: digits ? parseInt(digits, base) : 0,
        raw: source.slice(startPos, pos),
        start: baseOffset + startPos,
        end: baseOffset + pos,
        line: startLineNum,
        col: startCol,
      };
    }

    const dec = '0123456789';
    const intPart = readDigitsWithSep(dec, startPos);
    let text = intPart;
    let isFloat = false;

    if (peek() === '.' && isAsciiDigit(peek(1))) {
      isFloat = true;
      text += advance(); // '.'
      text += readDigitsWithSep(dec, startPos);
    }

    if (peek() === 'e' || peek() === 'E') {
      isFloat = true;
      text += advance();
      if (peek() === '+' || peek() === '-') {
        text += advance();
      }
      const expPart = readDigitsWithSep(dec, startPos);
      if (!expPart) {
        pushDiag({
          code: 'syntax-error',
          severity: 'error',
          start: baseOffset + startPos,
          end: baseOffset + pos,
          message: 'LustSyntaxError: 잘못된 지수 표기 숫자 리터럴입니다.',
        });
      }
      text += expPart;
    }

    if (isIdentStart(peek())) {
      while (pos < length && isIdentPart(peek())) {
        advance();
      }
      pushDiag({
        code: 'syntax-error',
        severity: 'error',
        start: baseOffset + startPos,
        end: baseOffset + pos,
        message: `LustSyntaxError: 잘못된 숫자 리터럴입니다 ('${source.slice(startPos, pos)}').`,
      });
    }

    return {
      kind: 'NUMBER',
      value: isFloat ? parseFloat(text) : parseInt(text, 10),
      raw: source.slice(startPos, pos),
      start: baseOffset + startPos,
      end: baseOffset + pos,
      line: startLineNum,
      col: startCol,
    };
  }

  function readIdentifier(startPos, startLineNum, startCol) {
    while (pos < length && isIdentPart(peek())) {
      advance();
    }
    const word = source.slice(startPos, pos);
    const kind = Object.prototype.hasOwnProperty.call(KEYWORD_TO_KIND, word)
      ? KEYWORD_TO_KIND[word]
      : 'IDENT';
    return {
      kind,
      value: word,
      raw: word,
      start: baseOffset + startPos,
      end: baseOffset + pos,
      line: startLineNum,
      col: startCol,
    };
  }

  while (pos < length) {
    // Skip whitespace & comments
    while (pos < length) {
      const ch = peek();
      if (ch === ' ' || ch === '\t' || ch === '\r' || ch === '\n') {
        advance();
      } else if (ch === '/' && peek(1) === '/') {
        while (pos < length && peek() !== '\n') advance();
      } else if (ch === '/' && peek(1) === '*') {
        const cStart = pos;
        advance();
        advance();
        let closed = false;
        while (pos < length) {
          if (peek() === '*' && peek(1) === '/') {
            advance();
            advance();
            closed = true;
            break;
          }
          advance();
        }
        if (!closed) {
          pushDiag({
            code: 'syntax-error',
            severity: 'error',
            start: baseOffset + cStart,
            end: baseOffset + cStart + 2,
            message: 'LustSyntaxError: 닫히지 않은 블록 주석(/* ... */)입니다.',
          });
        }
      } else if (ch === '#') {
        // Foreign Python '#' comment -> diagnose + Quick Fix + skip rest of line for clean recovery
        const hashPos = pos;
        pushDiag({
          code: 'foreign-syntax',
          severity: 'error',
          start: baseOffset + hashPos,
          end: baseOffset + hashPos + 1,
          message: "LustSyntaxError: '#' 주석은 지원하지 않습니다. 한 줄 주석은 '//'를 사용하세요.",
          quickFix: {
            title: "'//' 주석으로 변경",
            replaceStart: baseOffset + hashPos,
            replaceEnd: baseOffset + hashPos + 1,
            replaceText: '//',
          },
        });
        while (pos < length && peek() !== '\n') advance();
      } else {
        break;
      }
    }

    if (pos >= length) break;

    const startPos = pos;
    const startLineNum = line;
    const startCol = col;
    const ch = peek();

    if (ch === 'm' && (peek(1) === '"' || peek(1) === "'")) {
      tokens.push(readMoanString(startPos, startLineNum, startCol));
      continue;
    }
    if (ch === 'b' && (peek(1) === '"' || peek(1) === "'")) {
      tokens.push(readBytesString(startPos, startLineNum, startCol));
      continue;
    }
    if (ch === '"' || ch === "'") {
      tokens.push(readPlainString(ch, startPos, startLineNum, startCol));
      continue;
    }
    if (isAsciiDigit(ch)) {
      tokens.push(readNumber(startPos, startLineNum, startCol));
      continue;
    }
    if (isIdentStart(ch)) {
      tokens.push(readIdentifier(startPos, startLineNum, startCol));
      continue;
    }

    const three = ch + peek(1) + peek(2);
    const two = ch + peek(1);

    // Foreign operators with clean recovery tokens + Quick Fixes
    if (three === '===') {
      advance();
      advance();
      advance();
      pushDiag({
        code: 'foreign-syntax',
        severity: 'error',
        start: baseOffset + startPos,
        end: baseOffset + pos,
        message: "LustSyntaxError: '===' 연산자는 지원하지 않습니다. 동등 비교에는 '=='를 사용하세요.",
        quickFix: {
          title: "'=='로 변경",
          replaceStart: baseOffset + startPos,
          replaceEnd: baseOffset + pos,
          replaceText: '==',
        },
      });
      tokens.push({ kind: 'EQ', value: '==', raw: '===', start: baseOffset + startPos, end: baseOffset + pos, line: startLineNum, col: startCol });
      continue;
    }
    if (three === '!==') {
      advance();
      advance();
      advance();
      pushDiag({
        code: 'foreign-syntax',
        severity: 'error',
        start: baseOffset + startPos,
        end: baseOffset + pos,
        message: "LustSyntaxError: '!==' 연산자는 지원하지 않습니다. 부등 비교에는 '!='를 사용하세요.",
        quickFix: {
          title: "'!='로 변경",
          replaceStart: baseOffset + startPos,
          replaceEnd: baseOffset + pos,
          replaceText: '!=',
        },
      });
      tokens.push({ kind: 'NEQ', value: '!=', raw: '!==', start: baseOffset + startPos, end: baseOffset + pos, line: startLineNum, col: startCol });
      continue;
    }
    if (two === '&&') {
      advance();
      advance();
      pushDiag({
        code: 'foreign-syntax',
        severity: 'error',
        start: baseOffset + startPos,
        end: baseOffset + pos,
        message: "LustSyntaxError: '&&'는 지원하지 않습니다. 논리 곱은 'and'를 사용하세요.",
        quickFix: {
          title: "'and'로 변경",
          replaceStart: baseOffset + startPos,
          replaceEnd: baseOffset + pos,
          replaceText: 'and',
        },
      });
      tokens.push({ kind: 'AND', value: 'and', raw: '&&', start: baseOffset + startPos, end: baseOffset + pos, line: startLineNum, col: startCol });
      continue;
    }
    if (two === '||') {
      advance();
      advance();
      pushDiag({
        code: 'foreign-syntax',
        severity: 'error',
        start: baseOffset + startPos,
        end: baseOffset + pos,
        message: "LustSyntaxError: '||'는 지원하지 않습니다. 논리 합은 'or'를 사용하세요.",
        quickFix: {
          title: "'or'로 변경",
          replaceStart: baseOffset + startPos,
          replaceEnd: baseOffset + pos,
          replaceText: 'or',
        },
      });
      tokens.push({ kind: 'OR', value: 'or', raw: '||', start: baseOffset + startPos, end: baseOffset + pos, line: startLineNum, col: startCol });
      continue;
    }
    if (two === '++' || two === '--') {
      const prevTok = tokens.length > 0 ? tokens[tokens.length - 1] : null;
      const isPostfix =
        prevTok &&
        prevTok.line === startLineNum &&
        (prevTok.kind === 'IDENT' || prevTok.kind === 'RBRACKET' || prevTok.kind === 'RPAREN');
      if (isPostfix) {
        const kw = two === '++' ? 'harder' : 'gentler';
        advance();
        advance();
        const needsSpace = prevTok.end === baseOffset + startPos;
        pushDiag({
          code: 'foreign-syntax',
          severity: 'error',
          start: baseOffset + startPos,
          end: baseOffset + pos,
          message: `LustSyntaxError: '${two}' 연산자는 지원하지 않습니다. 증감문은 '변수 ${kw}'를 사용하세요.`,
          quickFix: {
            title: `'${kw}'로 변경`,
            replaceStart: baseOffset + startPos,
            replaceEnd: baseOffset + pos,
            replaceText: needsSpace ? ` ${kw}` : kw,
          },
        });
        tokens.push({
          kind: two === '++' ? 'HARDER' : 'GENTLER',
          value: kw,
          raw: two,
          start: baseOffset + startPos,
          end: baseOffset + pos,
          line: startLineNum,
          col: startCol,
        });
        continue;
      }
      // Note: `--x` (double unary minus) or `+ +x` is valid unary arithmetic in LustScript (`-(-x)`),
      // so only reject `++` when not preceded by a target if followed by an identifier (prefix `++x`).
      if (two === '++' && isIdentStart(peek(2))) {
        advance();
        advance();
        pushDiag({
          code: 'foreign-syntax',
          severity: 'error',
          start: baseOffset + startPos,
          end: baseOffset + pos,
          message: "LustSyntaxError: '++' 증감 연산자는 지원하지 않습니다. '변수 harder' 문장을 사용하세요.",
        });
        continue;
      }
    }
    if (ch === '!' && peek(1) !== '=') {
      advance();
      const nextCh = peek();
      const needsSpace = nextCh !== ' ' && nextCh !== '\t' && nextCh !== '(';
      pushDiag({
        code: 'foreign-syntax',
        severity: 'error',
        start: baseOffset + startPos,
        end: baseOffset + pos,
        message: "LustSyntaxError: '!' 부정 연산자는 지원하지 않습니다. 'not'을 사용하세요.",
        quickFix: {
          title: "'not'으로 변경",
          replaceStart: baseOffset + startPos,
          replaceEnd: baseOffset + pos,
          replaceText: needsSpace ? 'not ' : 'not',
        },
      });
      tokens.push({ kind: 'NOT', value: 'not', raw: '!', start: baseOffset + startPos, end: baseOffset + pos, line: startLineNum, col: startCol });
      continue;
    }

    if (Object.prototype.hasOwnProperty.call(THREE_CHAR_TOKENS, three)) {
      advance();
      advance();
      advance();
      tokens.push({
        kind: THREE_CHAR_TOKENS[three],
        value: three,
        raw: three,
        start: baseOffset + startPos,
        end: baseOffset + pos,
        line: startLineNum,
        col: startCol,
      });
      continue;
    }
    if (Object.prototype.hasOwnProperty.call(TWO_CHAR_TOKENS, two)) {
      advance();
      advance();
      tokens.push({
        kind: TWO_CHAR_TOKENS[two],
        value: two,
        raw: two,
        start: baseOffset + startPos,
        end: baseOffset + pos,
        line: startLineNum,
        col: startCol,
      });
      continue;
    }
    if (Object.prototype.hasOwnProperty.call(SINGLE_CHAR_TOKENS, ch)) {
      advance();
      tokens.push({
        kind: SINGLE_CHAR_TOKENS[ch],
        value: ch,
        raw: ch,
        start: baseOffset + startPos,
        end: baseOffset + pos,
        line: startLineNum,
        col: startCol,
      });
      continue;
    }

    // Unknown character
    advance();
    pushDiag({
      code: 'syntax-error',
      severity: 'error',
      start: baseOffset + startPos,
      end: baseOffset + pos,
      message: `LustSyntaxError: 알 수 없는 문자입니다: '${ch}'`,
    });
  }

  tokens.push({
    kind: 'EOF',
    value: null,
    raw: '',
    start: baseOffset + length,
    end: baseOffset + length,
    line,
    col,
  });

  return { tokens, diagnostics };
}

class ParseBailout extends Error {
  constructor() {
    super('ParseBailout');
  }
}

function splitMoanExprAndSpec(src) {
  let i = 0;
  const n = src.length;
  let paren = 0;
  let bracket = 0;
  let brace = 0;
  let ternary = 0;
  const moanStack = [];
  let inStr = null;

  while (i < n) {
    const ch = src[i];
    const nxt = i + 1 < n ? src[i + 1] : '';

    if (inStr !== null) {
      if (ch === '\\') {
        i += 2;
        continue;
      }
      if (ch === inStr) inStr = null;
      i++;
      continue;
    }

    if (moanStack.length > 0 && moanStack[moanStack.length - 1][1] === 0) {
      const q = moanStack[moanStack.length - 1][0];
      if (ch === '\\') {
        i += 2;
        continue;
      }
      if (ch === q) {
        moanStack.pop();
        i++;
        continue;
      }
      if (ch === '{') {
        if (nxt === '{') {
          i += 2;
          continue;
        }
        moanStack[moanStack.length - 1][1] = 1;
        i++;
        continue;
      }
      if (ch === '}' && nxt === '}') {
        i += 2;
        continue;
      }
      i++;
      continue;
    }

    if (
      ch === 'm' &&
      (nxt === '"' || nxt === "'") &&
      (i === 0 || !/[A-Za-z0-9_]/.test(src[i - 1]))
    ) {
      moanStack.push([nxt, 0]);
      i += 2;
      continue;
    }
    if (ch === '"' || ch === "'") {
      inStr = ch;
      i++;
      continue;
    }
    if (ch === '/' && nxt === '/') {
      i += 2;
      while (i < n && src[i] !== '\n') i++;
      continue;
    }
    if (ch === '/' && nxt === '*') {
      i += 2;
      while (i + 1 < n && !(src[i] === '*' && src[i + 1] === '/')) i++;
      i += 2;
      continue;
    }

    if (moanStack.length > 0) {
      if (ch === '{') moanStack[moanStack.length - 1][1]++;
      else if (ch === '}') moanStack[moanStack.length - 1][1]--;
      i++;
      continue;
    }

    if (ch === '(') paren++;
    else if (ch === ')') paren = Math.max(0, paren - 1);
    else if (ch === '[') bracket++;
    else if (ch === ']') bracket = Math.max(0, bracket - 1);
    else if (ch === '{') brace++;
    else if (ch === '}') brace = Math.max(0, brace - 1);
    else if (paren === 0 && bracket === 0 && brace === 0) {
      if (ch === '?' && (nxt === '?' || nxt === '.')) {
        i += 2;
        continue;
      }
      if (ch === '?') {
        ternary++;
      } else if (ch === ':') {
        if (ternary > 0) {
          ternary--;
        } else {
          return { exprSrc: src.slice(0, i), fmtSpec: src.slice(i + 1) };
        }
      }
    }
    i++;
  }

  return { exprSrc: src, fmtSpec: null };
}

function stmtsContainTeaseOut(stmts) {
  if (!stmts) return false;
  for (const stmt of stmts) {
    if (!stmt) continue;
    if (stmt.type === 'TeaseOutStmt') return true;
    if (
      stmt.type === 'PositionDecl' ||
      stmt.type === 'RoleDecl' ||
      stmt.type === 'ContractDecl'
    ) {
      continue;
    }
    if (stmt.type === 'TeaseStmt') {
      if (stmt.thenBody && stmtsContainTeaseOut(stmt.thenBody.statements)) return true;
      if (stmt.elseBody) {
        if (stmt.elseBody.type === 'Block' && stmtsContainTeaseOut(stmt.elseBody.statements)) return true;
        if (stmt.elseBody.type !== 'Block' && stmtsContainTeaseOut([stmt.elseBody])) return true;
      }
    } else if (stmt.type === 'FantasyStmt') {
      for (const sc of stmt.scenes || []) {
        if (sc.body && stmtsContainTeaseOut(sc.body.statements)) return true;
      }
      if (stmt.defaultBody && stmtsContainTeaseOut(stmt.defaultBody.statements)) return true;
    } else if (
      stmt.type === 'ThrustStmt' ||
      stmt.type === 'CaressStmt' ||
      stmt.type === 'ForeplayStmt' ||
      stmt.type === 'RawBlockStmt' ||
      stmt.type === 'EmbraceStmt'
    ) {
      if (stmt.body && stmtsContainTeaseOut(stmt.body.statements)) return true;
    } else if (stmt.type === 'BegPunishStmt') {
      if (stmt.tryBody && stmtsContainTeaseOut(stmt.tryBody.statements)) return true;
      for (const c of stmt.punishClauses || []) {
        if (c.body && stmtsContainTeaseOut(c.body.statements)) return true;
      }
      if (stmt.sootheBody && stmtsContainTeaseOut(stmt.sootheBody.statements)) return true;
    }
  }
  return false;
}

class Parser {
  constructor(tokens, diagnostics, extraTabooNames = null) {
    this.tokens = tokens;
    this.diagnostics = diagnostics;
    this.pos = 0;
    this.loopDepth = 0;
    this.funcDepth = 0;
    this.blockDepth = 0;
    this.knownTabooNames = new Set(extraTabooNames || []);
    this.prescanTabooNames();
  }

  prescanTabooNames() {
    const toks = this.tokens;
    for (let i = 0; i < toks.length; i++) {
      if (toks[i].kind === 'TABOO' && i + 1 < toks.length && toks[i + 1].kind === 'IDENT') {
        this.knownTabooNames.add(toks[i + 1].value);
      } else if (
        toks[i].kind === 'FROM' &&
        i + 2 < toks.length &&
        toks[i + 1].kind === 'STRING' &&
        toks[i + 2].kind === 'INVITE'
      ) {
        let j = i + 3;
        if (j < toks.length && toks[j].kind === 'LPAREN') {
          j++;
          while (j < toks.length && toks[j].kind !== 'RPAREN' && toks[j].kind !== 'EOF') {
            if (toks[j].kind === 'IDENT') {
              let name = toks[j].value;
              if (j + 2 < toks.length && toks[j + 1].kind === 'AS' && toks[j + 2].kind === 'IDENT') {
                name = toks[j + 2].value;
                j += 3;
              } else {
                j++;
              }
              this.knownTabooNames.add(name);
            } else {
              j++;
            }
          }
        } else {
          while (j < toks.length && toks[j].kind === 'IDENT') {
            let name = toks[j].value;
            if (j + 2 < toks.length && toks[j + 1].kind === 'AS' && toks[j + 2].kind === 'IDENT') {
              name = toks[j + 2].value;
              j += 3;
            } else {
              j++;
            }
            this.knownTabooNames.add(name);
            if (j < toks.length && toks[j].kind === 'COMMA') j++;
            else break;
          }
        }
      }
    }
  }

  current() {
    return this.tokens[Math.min(this.pos, this.tokens.length - 1)];
  }

  previous() {
    return this.tokens[Math.max(0, this.pos - 1)];
  }

  peekAt(offset) {
    const idx = this.pos + offset;
    if (idx < 0) return this.tokens[0];
    if (idx >= this.tokens.length) return this.tokens[this.tokens.length - 1];
    return this.tokens[idx];
  }

  check(kind) {
    return this.current().kind === kind;
  }

  checkIdent(word) {
    const tok = this.current();
    return tok.kind === 'IDENT' && tok.value === word;
  }

  match(...kinds) {
    if (kinds.includes(this.current().kind)) {
      const tok = this.current();
      this.pos++;
      return tok;
    }
    return null;
  }

  report(tok, message, code = 'syntax-error', quickFix = null) {
    if (this.diagnostics.length >= MAX_DIAGNOSTICS) return;
    let start = tok.start;
    let end = tok.end;
    if (end <= start) {
      if (start > 0) {
        start = start - 1;
      } else {
        end = start + 1;
      }
    }
    const diag = {
      code,
      severity: 'error',
      start,
      end,
      message,
    };
    if (quickFix) diag.quickFix = quickFix;
    this.diagnostics.push(diag);
  }

  reportSpan(start, end, message, code = 'syntax-error', quickFix = null) {
    if (this.diagnostics.length >= MAX_DIAGNOSTICS) return;
    const diag = {
      code,
      severity: 'error',
      start,
      end: Math.max(start + 1, end),
      message,
    };
    if (quickFix) diag.quickFix = quickFix;
    this.diagnostics.push(diag);
  }

  expect(kind, msg) {
    if (this.check(kind)) {
      const tok = this.current();
      this.pos++;
      return tok;
    }
    const cur = this.current();
    if (kind === 'IDENT' && isKeywordKind(cur.kind)) {
      this.report(
        cur,
        `LustSyntaxError: 예약어 '${cur.value}'는 식별자로 사용할 수 없습니다. (${msg})`
      );
      throw new ParseBailout();
    }
    if (kind === 'LBRACE' && cur.kind === 'COLON') {
      this.report(
        cur,
        "LustSyntaxError: 파이썬 스타일 ':' 블록은 지원하지 않습니다. '{ ... }' 중괄호 블록을 사용하세요.",
        'foreign-syntax'
      );
      this.pos++;
      throw new ParseBailout();
    }
    const tokDesc = cur.kind === 'EOF' ? '파일 끝(EOF)' : `'${cur.value}'`;
    this.report(cur, `LustSyntaxError: ${msg} (현재 토큰: ${tokDesc})`);
    throw new ParseBailout();
  }

  skipSemicolons() {
    while (this.match('SEMICOLON')) {
      // skip
    }
  }

  /**
   * Synchronizes after a parse error so we can keep checking the rest of the document.
   */
  synchronize(stopAtRBrace) {
    const startLine = this.current().line;
    if (this.check('EOF')) return;
    if (stopAtRBrace && this.check('RBRACE')) return;
    this.pos++;
    while (!this.check('EOF')) {
      if (this.previous().kind === 'SEMICOLON') return;
      if (stopAtRBrace && this.check('RBRACE')) return;
      if (this.current().line > startLine) return;
      if (STMT_STARTER_KINDS.has(this.current().kind)) return;
      this.pos++;
    }
  }

  /**
   * Lookahead: returns token index immediately after balanced (...) starting at parenIdx, or -1.
   */
  findMatchingParenIndex(parenIdx) {
    if (parenIdx >= this.tokens.length || this.tokens[parenIdx].kind !== 'LPAREN') return -1;
    let depth = 0;
    for (let i = parenIdx; i < this.tokens.length; i++) {
      const k = this.tokens[i].kind;
      if (k === 'LPAREN') depth++;
      else if (k === 'RPAREN') {
        depth--;
        if (depth === 0) return i + 1;
      } else if (k === 'EOF') {
        return -1;
      }
    }
    return -1;
  }

  /**
   * Lookahead: checks if a header expression starting at startIdx ends with '{' or ':' on the same/next line.
   */
  hasHeaderBodyAfter(startIdx) {
    let paren = 0;
    let bracket = 0;
    let brace = 0;
    const startLine = this.tokens[startIdx] ? this.tokens[startIdx].line : 0;
    for (let i = startIdx; i < this.tokens.length; i++) {
      const tok = this.tokens[i];
      const k = tok.kind;
      if (k === 'EOF') return false;
      if (k === 'LPAREN') paren++;
      else if (k === 'RPAREN') paren = Math.max(0, paren - 1);
      else if (k === 'LBRACKET') bracket++;
      else if (k === 'RBRACKET') bracket = Math.max(0, bracket - 1);
      else if (paren === 0 && bracket === 0 && brace === 0) {
        if (k === 'LBRACE') return true;
        if (k === 'COLON' && tok.line === startLine) return true;
        if (k === 'SEMICOLON' || k === 'RBRACE') return false;
        if (tok.line > startLine + 1) return false;
      } else if (k === 'LBRACE') {
        brace++;
      } else if (k === 'RBRACE') {
        brace = Math.max(0, brace - 1);
      }
    }
    return false;
  }

  /**
   * Returns true if token at idx looks like an expression/declaration token on the same line
   * that CANNOT legally follow a bare identifier expression in LustScript.
   */
  isForeignArgOnSameLine(kwTok, nextTok) {
    if (!nextTok || nextTok.kind === 'EOF') return false;
    if (nextTok.line !== kwTok.line) return false;
    if (nextTok.kind === 'HARDER' || nextTok.kind === 'GENTLER') return false;
    return EXPR_STARTER_KINDS.has(nextTok.kind) && nextTok.kind !== 'LPAREN' && nextTok.kind !== 'LBRACKET';
  }

  looksLikeDictLiteral() {
    if (!this.check('LBRACE')) return false;
    let i = this.pos + 1;
    if (i >= this.tokens.length || this.tokens[i].kind === 'RBRACE') return false;
    if (this.tokens[i].kind === 'STAR_STAR') return true;
    if (STMT_STARTER_KINDS.has(this.tokens[i].kind)) return false;
    let depth = 0;
    let ternaryDepth = 0;
    while (i < this.tokens.length) {
      const k = this.tokens[i].kind;
      if (k === 'LPAREN' || k === 'LBRACKET' || k === 'LBRACE') {
        depth++;
      } else if (k === 'RPAREN' || k === 'RBRACKET' || k === 'RBRACE') {
        if (depth === 0) return false;
        depth--;
      } else if (depth === 0) {
        if (k === 'QUESTION') ternaryDepth++;
        else if (k === 'COLON') {
          if (ternaryDepth > 0) ternaryDepth--;
          else return true;
        } else if (k === 'SEMICOLON' || k === 'EOF') {
          return false;
        }
      }
      i++;
    }
    return false;
  }

  parse() {
    const statements = [];
    this.skipSemicolons();
    while (!this.check('EOF')) {
      const beforePos = this.pos;
      try {
        const stmt = this.parseStatement();
        if (stmt) statements.push(stmt);
      } catch (err) {
        if (!(err instanceof ParseBailout)) throw err;
        this.synchronize(false);
      }
      if (this.pos === beforePos && !this.check('EOF')) {
        const stuck = this.current();
        this.report(stuck, `LustSyntaxError: 예상치 못한 토큰입니다: '${stuck.value}'`);
        this.pos++;
      }
      this.skipSemicolons();
    }
    return { type: 'Program', statements };
  }

  parseBlock() {
    const openTok = this.expect('LBRACE', "'{' 블록 시작이 필요합니다.");
    const statements = [];
    this.blockDepth++;
    try {
      this.skipSemicolons();
      while (!this.check('RBRACE') && !this.check('EOF')) {
        const beforePos = this.pos;
        try {
          const stmt = this.parseStatement();
          if (stmt) statements.push(stmt);
        } catch (err) {
          if (!(err instanceof ParseBailout)) throw err;
          this.synchronize(true);
        }
        if (this.pos === beforePos && !this.check('RBRACE') && !this.check('EOF')) {
          const stuck = this.current();
          this.report(stuck, `LustSyntaxError: 예상치 못한 토큰입니다: '${stuck.value}'`);
          this.pos++;
        }
        this.skipSemicolons();
      }
    } finally {
      this.blockDepth--;
    }
    const closeTok = this.check('RBRACE') ? this.match('RBRACE') : null;
    if (!closeTok) {
      this.report(openTok, "LustSyntaxError: '}' 블록 닫기가 필요합니다.");
    }
    return {
      type: 'Block',
      statements,
      start: openTok.start,
      end: closeTok ? closeTok.end : this.current().end,
      line: openTok.line,
    };
  }

  parseParams() {
    this.expect('LPAREN', "'('가 필요합니다.");
    const params = [];
    const seenNames = new Set();
    let seenDefault = false;
    let seenVariadic = false;
    let seenKwVariadic = false;

    if (!this.check('RPAREN')) {
      while (true) {
        if (this.check('RPAREN')) break;
        if (seenKwVariadic) {
          this.report(
            this.current(),
            'LustSyntaxError: 키워드 가변 인자(**kwargs)는 매개변수 목록의 마지막에만 둘 수 있습니다.'
          );
        }
        const isKwVariadic = Boolean(this.match('STAR_STAR'));
        const isVariadic = !isKwVariadic && Boolean(this.match('STAR'));
        if (seenVariadic && !isKwVariadic) {
          this.report(
            this.current(),
            'LustSyntaxError: 가변 인자(*rest) 뒤에는 키워드 가변 인자(**kwargs)만 둘 수 있습니다.'
          );
        }
        const ptok = this.expect('IDENT', '매개변수 이름이 필요합니다.');
        if (seenNames.has(ptok.value)) {
          this.report(ptok, `LustSyntaxError: 매개변수 이름 '${ptok.value}'이(가) 중복되었습니다.`);
        }
        seenNames.add(ptok.value);

        let defaultExpr = null;
        let hasDefault = false;
        if (isKwVariadic) {
          if (this.check('ASSIGN')) {
            this.report(
              this.current(),
              'LustSyntaxError: 키워드 가변 인자(**kwargs)에는 기본값을 지정할 수 없습니다.'
            );
            this.pos++;
            defaultExpr = this.parseExpression();
          }
          seenKwVariadic = true;
        } else if (isVariadic) {
          if (this.check('ASSIGN')) {
            this.report(
              this.current(),
              'LustSyntaxError: 가변 인자(*rest)에는 기본값을 지정할 수 없습니다.'
            );
            this.pos++;
            defaultExpr = this.parseExpression();
          }
          seenVariadic = true;
        } else if (this.match('ASSIGN')) {
          defaultExpr = this.parseExpression();
          hasDefault = true;
          seenDefault = true;
        } else if (seenDefault) {
          this.report(
            ptok,
            `LustSyntaxError: 기본값이 있는 매개변수 뒤에 필수 매개변수 '${ptok.value}'를 둘 수 없습니다.`
          );
        }

        params.push({
          type: 'ParamSpec',
          name: ptok.value,
          defaultExpr,
          hasDefault,
          isVariadic,
          isKwVariadic,
          start: ptok.start,
          end: ptok.end,
          line: ptok.line,
        });

        if (!this.match('COMMA')) break;
      }
    }

    this.expect('RPAREN', "')'가 필요합니다.");
    return params;
  }

  parseDecorator(allowProperty) {
    const atTok = this.expect('AT', "'@'가 필요합니다.");
    const firstTok = this.expect('IDENT', '데코레이터 이름이 필요합니다.');
    let expr = { type: 'VarExpr', name: firstTok.value, start: firstTok.start, end: firstTok.end, line: firstTok.line };
    let isPlainIdent = true;
    while (this.match('DOT')) {
      isPlainIdent = false;
      const attrTok = this.expect('IDENT', '데코레이터 속성 이름이 필요합니다.');
      expr = {
        type: 'MemberExpr',
        obj: expr,
        attr: attrTok.value,
        attrTok,
        start: expr.start,
        end: attrTok.end,
        line: attrTok.line,
      };
    }
    if (this.check('LPAREN') && this.current().line === this.previous().line) {
      isPlainIdent = false;
      const lparen = this.match('LPAREN');
      const args = this.parseCallArgs();
      const rparen = this.previous();
      expr = {
        type: 'CallExpr',
        callee: expr,
        args,
        start: expr.start,
        end: rparen.end,
        line: lparen.line,
      };
    }
    let builtinName = null;
    if (isPlainIdent && VALID_DECORATORS.has(firstTok.value)) {
      if ((firstTok.value === 'getter' || firstTok.value === 'setter') && !allowProperty) {
        this.reportSpan(
          atTok.start,
          firstTok.end,
          `LustSyntaxError: '@${firstTok.value}' 데코레이터는 role 메서드에서만 사용할 수 있습니다.`
        );
      }
      builtinName = firstTok.value;
    }
    return {
      type: 'DecoratorSpec',
      expr,
      builtinName,
      name: builtinName || (isPlainIdent ? firstTok.value : null),
      start: atTok.start,
      end: expr.end,
      line: atTok.line,
    };
  }

  parseDeclListPattern() {
    const tok = this.expect('LBRACKET', "리스트 구조 분해를 여는 '['가 필요합니다.");
    const items = [];
    let seenStar = false;
    if (!this.check('RBRACKET')) {
      while (true) {
        if (this.check('RBRACKET')) break;
        const starTok = this.match('STAR');
        if (starTok) {
          if (seenStar) {
            this.report(
              starTok,
              "LustSyntaxError: 리스트 구조 분해 한 단계에는 '*' 나머지를 하나만 둘 수 있습니다."
            );
          }
          seenStar = true;
          const idTok = this.expect('IDENT', "'*' 뒤에 변수 이름이 필요합니다.");
          items.push({ isStar: true, target: { type: 'IdentBinding', name: idTok.value, start: idTok.start, end: idTok.end, line: idTok.line } });
        } else if (this.check('LBRACKET')) {
          items.push({ isStar: false, target: this.parseDeclListPattern() });
        } else if (this.check('LBRACE')) {
          items.push({ isStar: false, target: this.parseDeclDictPattern() });
        } else {
          const idTok = this.expect('IDENT', '구조 분해 변수 이름이 필요합니다.');
          items.push({ isStar: false, target: { type: 'IdentBinding', name: idTok.value, start: idTok.start, end: idTok.end, line: idTok.line } });
        }
        if (!this.match('COMMA')) break;
      }
    }
    const closeTok = this.expect('RBRACKET', "리스트 구조 분해를 닫는 ']'가 필요합니다.");
    return { type: 'DestructListPattern', items, start: tok.start, end: closeTok.end, line: tok.line };
  }

  parseDeclDictPattern() {
    const tok = this.expect('LBRACE', "딕셔너리 구조 분해를 여는 '{'가 필요합니다.");
    const entries = [];
    if (!this.check('RBRACE')) {
      while (true) {
        if (this.check('RBRACE')) break;
        const cur = this.current();
        let key;
        let target;
        if (cur.kind === 'STRING') {
          this.pos++;
          key = cur.value;
          this.expect('COLON', "문자열 키 구조 분해 뒤에는 ':'와 대상 변수가 필요합니다.");
          if (this.check('LBRACKET')) {
            target = this.parseDeclListPattern();
          } else if (this.check('LBRACE')) {
            target = this.parseDeclDictPattern();
          } else {
            const idTok = this.expect('IDENT', '구조 분해 대상 변수 이름이 필요합니다.');
            target = { type: 'IdentBinding', name: idTok.value, start: idTok.start, end: idTok.end, line: idTok.line };
          }
        } else {
          const keyTok = this.expect('IDENT', '딕셔너리 구조 분해 키 이름이 필요합니다.');
          key = keyTok.value;
          if (this.match('COLON')) {
            if (this.check('LBRACKET')) {
              target = this.parseDeclListPattern();
            } else if (this.check('LBRACE')) {
              target = this.parseDeclDictPattern();
            } else {
              const idTok = this.expect('IDENT', '구조 분해 대상 변수 이름이 필요합니다.');
              target = { type: 'IdentBinding', name: idTok.value, start: idTok.start, end: idTok.end, line: idTok.line };
            }
          } else {
            target = { type: 'IdentBinding', name: keyTok.value, start: keyTok.start, end: keyTok.end, line: keyTok.line };
          }
        }
        let defaultExpr = null;
        let hasDefault = false;
        if (this.match('ASSIGN')) {
          defaultExpr = this.parseExpression();
          hasDefault = true;
        }
        entries.push({ key, target, defaultExpr, hasDefault, line: cur.line });
        if (!this.match('COMMA')) break;
      }
    }
    const closeTok = this.expect('RBRACE', "딕셔너리 구조 분해를 닫는 '}'가 필요합니다.");
    return { type: 'DestructDictPattern', entries, start: tok.start, end: closeTok.end, line: tok.line };
  }

  isAssignableExpr(expr) {
    return (
      expr &&
      (expr.type === 'VarExpr' ||
        expr.type === 'YankExpr' ||
        expr.type === 'IndexExpr' ||
        expr.type === 'MemberExpr')
    );
  }

  exprToAssignPattern(expr, lineTok) {
    const items = [];
    let seenStar = false;
    for (const el of expr.elements) {
      if (el.type === 'SpreadExpr') {
        if (seenStar) {
          this.reportSpan(
            el.start,
            el.end,
            "LustSyntaxError: 리스트 구조 분해 한 단계에는 '*' 나머지를 하나만 둘 수 있습니다."
          );
        }
        if (!this.isAssignableExpr(el.expr)) {
          this.reportSpan(el.start, el.end, "LustSyntaxError: '*' 구조 분해 대상이 올바르지 않습니다.");
        }
        seenStar = true;
        items.push({ isStar: true, target: el.expr });
      } else if (el.type === 'ListExpr') {
        items.push({ isStar: false, target: this.exprToAssignPattern(el, lineTok) });
      } else if (this.isAssignableExpr(el)) {
        items.push({ isStar: false, target: el });
      } else {
        this.reportSpan(
          el.start ?? lineTok.start,
          el.end ?? lineTok.end,
          'LustSyntaxError: 구조 분해 대입할 수 없는 대상입니다.'
        );
      }
    }
    return { type: 'DestructAssignPattern', items, start: expr.start, end: expr.end, line: expr.line };
  }

  parseRhsMultiOrSingle(line) {
    const first = this.parseExpression();
    if (!this.check('COMMA')) return first;
    const elements = [first];
    while (this.match('COMMA')) {
      elements.push(this.parseExpression());
    }
    return {
      type: 'ListExpr',
      elements,
      start: first.start,
      end: elements[elements.length - 1].end,
      line,
    };
  }

  /**
   * Attempts to recognize and cleanly recover from common Python/JS/C statement keywords
   * (if, elif, else, while, for, def, function, let, var, const, class, try, catch, except,
   * finally, throw, raise, return, switch, match, import, async, interface, etc.).
   */
  tryParseForeignStatement() {
    const tok = this.current();
    if (tok.kind !== 'IDENT') return null;
    const word = tok.value;
    const next = this.peekAt(1);

    // 1. if (...) { ... } / if expr { ... } / if expr: / if expr ...
    if (word === 'if') {
      const afterParen = next.kind === 'LPAREN' ? this.findMatchingParenIndex(this.pos + 1) : -1;
      const parenThenBody =
        afterParen !== -1 &&
        (this.tokens[afterParen].kind === 'LBRACE' || this.tokens[afterParen].kind === 'COLON');
      const exprThenBody =
        next.line === tok.line &&
        this.isForeignArgOnSameLine(tok, next) &&
        this.hasHeaderBodyAfter(this.pos + 1);
      const bareForeignExpr = this.isForeignArgOnSameLine(tok, next);

      if (parenThenBody || exprThenBody || bareForeignExpr) {
        this.report(
          tok,
          "LustSyntaxError: LustScript에는 'if' 키워드가 없습니다. 조건문은 'tease'를 사용하세요.",
          'foreign-keyword',
          { title: "'tease'로 변경", replaceStart: tok.start, replaceEnd: tok.end, replaceText: 'tease' }
        );
        this.pos++; // consume 'if'
        return this.parseTeaseRest(tok);
      }
    }

    // 2. elif (...) { ... }
    if (word === 'elif' || word === 'elseif') {
      const afterParen = next.kind === 'LPAREN' ? this.findMatchingParenIndex(this.pos + 1) : -1;
      const parenThenBody =
        afterParen !== -1 &&
        (this.tokens[afterParen].kind === 'LBRACE' || this.tokens[afterParen].kind === 'COLON');
      if (parenThenBody || this.isForeignArgOnSameLine(tok, next)) {
        this.report(
          tok,
          `LustSyntaxError: LustScript에는 '${word}' 키워드가 없습니다. 'rough tease'를 사용하세요.`,
          'foreign-keyword',
          { title: "'rough tease'로 변경", replaceStart: tok.start, replaceEnd: tok.end, replaceText: 'rough tease' }
        );
        this.pos++;
        return this.parseTeaseRest(tok);
      }
    }

    // 3. Stray else { ... } / else if (...) { ... }
    if (word === 'else') {
      if (next.kind === 'IDENT' && next.value === 'if') {
        this.reportSpan(
          tok.start,
          next.end,
          "LustSyntaxError: LustScript에는 'else if'가 없습니다. 'rough tease'를 사용하세요.",
          'foreign-keyword',
          { title: "'rough tease'로 변경", replaceStart: tok.start, replaceEnd: next.end, replaceText: 'rough tease' }
        );
        this.pos += 2;
        return this.parseTeaseRest(tok);
      }
      if (next.kind === 'LBRACE' || next.kind === 'COLON' || next.kind === 'TEASE') {
        this.report(
          tok,
          "LustSyntaxError: LustScript에는 'else' 키워드가 없습니다. 'rough'를 사용하세요.",
          'foreign-keyword',
          { title: "'rough'로 변경", replaceStart: tok.start, replaceEnd: tok.end, replaceText: 'rough' }
        );
        this.pos++;
        if (this.check('TEASE')) return this.parseTease();
        if (this.check('COLON')) {
          this.report(
            this.current(),
            "LustSyntaxError: 파이썬 스타일 ':' 블록은 지원하지 않습니다. '{ ... }' 중괄호 블록을 사용하세요.",
            'foreign-syntax'
          );
          this.pos++;
          return null;
        }
        return this.parseBlock();
      }
    }

    // 4. while (...) { ... } / while cond { ... }
    if (word === 'while') {
      const afterParen = next.kind === 'LPAREN' ? this.findMatchingParenIndex(this.pos + 1) : -1;
      const parenThenBody =
        afterParen !== -1 &&
        (this.tokens[afterParen].kind === 'LBRACE' || this.tokens[afterParen].kind === 'COLON');
      if (parenThenBody || this.isForeignArgOnSameLine(tok, next)) {
        this.report(
          tok,
          "LustSyntaxError: LustScript에는 'while' 키워드가 없습니다. 반복문은 'thrust'를 사용하세요.",
          'foreign-keyword',
          { title: "'thrust'로 변경", replaceStart: tok.start, replaceEnd: tok.end, replaceText: 'thrust' }
        );
        this.pos++;
        return this.parseThrustRest(tok);
      }
    }

    // 5. for x in iter { ... } / for ( ... ) { ... }
    if (word === 'for') {
      const isForIn =
        next.kind === 'IDENT' &&
        next.line === tok.line &&
        (this.peekAt(2).kind === 'IN' ||
          (this.peekAt(2).kind === 'COMMA' &&
            this.peekAt(3).kind === 'IDENT' &&
            this.peekAt(4).kind === 'IN'));
      if (isForIn) {
        this.report(
          tok,
          "LustSyntaxError: LustScript에는 'for' 키워드가 없습니다. 순회 반복문은 'caress'를 사용하세요.",
          'foreign-keyword',
          { title: "'caress'로 변경", replaceStart: tok.start, replaceEnd: tok.end, replaceText: 'caress' }
        );
        this.pos++;
        return this.parseCaressRest(tok);
      }
      const afterParen = next.kind === 'LPAREN' ? this.findMatchingParenIndex(this.pos + 1) : -1;
      if (
        afterParen !== -1 &&
        (this.tokens[afterParen].kind === 'LBRACE' || this.tokens[afterParen].kind === 'COLON')
      ) {
        this.report(
          tok,
          "LustSyntaxError: C/JS 스타일 'for (...)'는 지원하지 않습니다. 'caress x in 0 edging n { ... }' 또는 'thrust'를 사용하세요.",
          'foreign-keyword'
        );
        this.pos = afterParen;
        if (this.check('LBRACE')) {
          this.loopDepth++;
          try {
            const body = this.parseBlock();
            return { type: 'ThrustStmt', condition: null, body, start: tok.start, end: body.end, line: tok.line };
          } finally {
            this.loopDepth--;
          }
        }
        return null;
      }
    }

    // 6. switch / match (...) { ... }
    if (word === 'switch' || word === 'match') {
      const afterParen = next.kind === 'LPAREN' ? this.findMatchingParenIndex(this.pos + 1) : -1;
      const parenThenBody = afterParen !== -1 && this.tokens[afterParen].kind === 'LBRACE';
      const exprThenBody =
        this.isForeignArgOnSameLine(tok, next) && this.hasHeaderBodyAfter(this.pos + 1);
      if (parenThenBody || exprThenBody) {
        this.report(
          tok,
          `LustSyntaxError: LustScript에는 '${word}' 키워드가 없습니다. 다중 분기는 'fantasy'를 사용하세요.`,
          'foreign-keyword',
          { title: "'fantasy'로 변경", replaceStart: tok.start, replaceEnd: tok.end, replaceText: 'fantasy' }
        );
        this.pos++;
        return this.parseFantasyRest(tok);
      }
    }

    // 7. def / function / fn / func name(...) { ... }
    if (word === 'def' || word === 'function' || word === 'fn' || word === 'func') {
      if (
        next.line === tok.line &&
        next.kind === 'IDENT' &&
        next.kind !== 'HARDER' &&
        next.kind !== 'GENTLER' &&
        this.peekAt(2).kind === 'LPAREN'
      ) {
        this.report(
          tok,
          `LustSyntaxError: LustScript에는 '${word}' 키워드가 없습니다. 함수 선언은 'position'을 사용하세요.`,
          'foreign-keyword',
          { title: "'position'으로 변경", replaceStart: tok.start, replaceEnd: tok.end, replaceText: 'position' }
        );
        this.pos++;
        return this.parsePositionRest(tok, []);
      }
    }

    // 8. let / var / const declarations
    if (word === 'let' || word === 'var' || word === 'const') {
      const replacement = word === 'const' ? 'chastity' : 'touch';
      const isDeclPattern =
        next.line === tok.line &&
        (next.kind === 'IDENT' ||
          next.kind === 'LBRACE' ||
          (next.kind === 'LBRACKET' && next.start > tok.end) ||
          next.kind === 'STAR');
      if (isDeclPattern) {
        this.report(
          tok,
          `LustSyntaxError: LustScript에는 '${word}' 키워드가 없습니다. ${word === 'const' ? '상수' : '변수'} 선언은 '${replacement}'를 사용하세요.`,
          'foreign-keyword',
          { title: `'${replacement}'로 변경`, replaceStart: tok.start, replaceEnd: tok.end, replaceText: replacement }
        );
        this.pos++;
        return this.parseVarDeclRest(tok, word === 'const');
      }
    }

    // 9. class / struct Name ...
    if (word === 'class' || word === 'struct') {
      if (next.line === tok.line && next.kind === 'IDENT') {
        const afterName = this.peekAt(2);
        if (
          afterName.kind === 'LBRACE' ||
          afterName.kind === 'SUB' ||
          afterName.kind === 'SUBMITS_TO' ||
          afterName.kind === 'COLON' ||
          afterName.kind === 'LPAREN' ||
          (afterName.kind === 'IDENT' && (afterName.value === 'extends' || afterName.value === 'implements'))
        ) {
          this.report(
            tok,
            `LustSyntaxError: LustScript에는 '${word}' 키워드가 없습니다. 클래스 선언은 'role' (또는 상속 가능한 'dom role')을 사용하세요.`,
            'foreign-keyword',
            { title: "'role'로 변경", replaceStart: tok.start, replaceEnd: tok.end, replaceText: 'role' }
          );
          this.pos++;
          return this.parseRoleRest(tok, false);
        }
      }
    }

    // 10. interface / trait / protocol Name { ... }
    if (word === 'interface' || word === 'trait' || word === 'protocol') {
      if (next.line === tok.line && next.kind === 'IDENT' && this.peekAt(2).kind === 'LBRACE') {
        this.report(
          tok,
          `LustSyntaxError: LustScript에는 '${word}' 키워드가 없습니다. 계약 인터페이스는 'contract'를 사용하세요.`,
          'foreign-keyword',
          { title: "'contract'로 변경", replaceStart: tok.start, replaceEnd: tok.end, replaceText: 'contract' }
        );
        this.pos++;
        return this.parseContractRest(tok);
      }
    }

    // 11. try { ... } catch / except / finally
    if (word === 'try' && (next.kind === 'LBRACE' || next.kind === 'COLON')) {
      this.report(
        tok,
        "LustSyntaxError: LustScript에는 'try' 키워드가 없습니다. 예외 처리는 'beg { ... } punish (err) { ... }'를 사용하세요.",
        'foreign-keyword',
        { title: "'beg'로 변경", replaceStart: tok.start, replaceEnd: tok.end, replaceText: 'beg' }
      );
      this.pos++;
      return this.parseBegPunishRest(tok);
    }

    if ((word === 'catch' || word === 'except') && (next.kind === 'LPAREN' || next.kind === 'LBRACE' || next.kind === 'COLON' || (next.kind === 'IDENT' && next.line === tok.line))) {
      this.report(
        tok,
        `LustSyntaxError: LustScript에는 '${word}' 키워드가 없습니다. 예외 포착은 'beg { ... } punish (err) { ... }'를 사용하세요.`,
        'foreign-keyword',
        { title: "'punish'로 변경", replaceStart: tok.start, replaceEnd: tok.end, replaceText: 'punish' }
      );
      this.pos++;
      if (this.check('LPAREN')) {
        const afterP = this.findMatchingParenIndex(this.pos);
        if (afterP !== -1) this.pos = afterP;
      } else if (this.check('IDENT')) {
        this.pos++;
      }
      if (this.check('LBRACE')) return this.parseBlock();
      return null;
    }

    if (word === 'finally' && (next.kind === 'LBRACE' || next.kind === 'COLON')) {
      this.report(
        tok,
        "LustSyntaxError: LustScript에는 'finally' 키워드가 없습니다. 정리 블록은 'soothe { ... }'를 사용하세요.",
        'foreign-keyword',
        { title: "'soothe'로 변경", replaceStart: tok.start, replaceEnd: tok.end, replaceText: 'soothe' }
      );
      this.pos++;
      if (this.check('LBRACE')) return this.parseBlock();
      return null;
    }

    // 12. throw / raise expr
    if ((word === 'throw' || word === 'raise') && this.isForeignArgOnSameLine(tok, next)) {
      this.report(
        tok,
        `LustSyntaxError: LustScript에는 '${word}' 키워드가 없습니다. 예외 발생은 'spank'를 사용하세요.`,
        'foreign-keyword',
        { title: "'spank'로 변경", replaceStart: tok.start, replaceEnd: tok.end, replaceText: 'spank' }
      );
      this.pos++;
      const value = this.parseExpression();
      return { type: 'SpankStmt', value, start: tok.start, end: value.end, line: tok.line };
    }

    // 13. return expr (when an expression follows on the same line; bare `return` is handled in semantic pass)
    if (
      word === 'return' &&
      next.line === tok.line &&
      (this.isForeignArgOnSameLine(tok, next) ||
        next.kind === 'MINUS' ||
        next.kind === 'PLUS' ||
        next.kind === 'LBRACKET')
    ) {
      this.report(
        tok,
        "LustSyntaxError: LustScript에는 'return' 키워드가 없습니다. 함수 반환은 'climax'를 사용하세요.",
        'foreign-keyword',
        { title: "'climax'로 변경", replaceStart: tok.start, replaceEnd: tok.end, replaceText: 'climax' }
      );
      this.pos++;
      const value = this.parseExpression();
      return { type: 'ClimaxStmt', value, start: tok.start, end: value.end, line: tok.line };
    }

    // 14. import "path" / import mod
    if (word === 'import' && next.line === tok.line && (next.kind === 'STRING' || next.kind === 'IDENT')) {
      this.report(
        tok,
        "LustSyntaxError: LustScript에는 'import' 키워드가 없습니다. 모듈 가져오기는 'invite \"경로\" [as 별칭]'을 사용하세요.",
        'foreign-keyword',
        { title: "'invite'로 변경", replaceStart: tok.start, replaceEnd: tok.end, replaceText: 'invite' }
      );
      this.pos++;
      if (this.check('STRING')) {
        const pathTok = this.match('STRING');
        let alias = null;
        if (this.match('AS')) {
          const aliasTok = this.expect('IDENT', "'as' 뒤에 모듈 별칭(식별자)이 필요합니다.");
          alias = aliasTok.value;
        }
        return { type: 'InviteStmt', modulePath: pathTok.value, alias, start: tok.start, end: this.previous().end, line: tok.line };
      }
      // Consume `import foo [as bar]` cleanly
      const modTok = this.match('IDENT');
      let alias = modTok ? modTok.value : null;
      if (this.match('AS') && this.check('IDENT')) {
        alias = this.match('IDENT').value;
      }
      return { type: 'InviteStmt', modulePath: modTok ? modTok.value : '', alias, start: tok.start, end: this.previous().end, line: tok.line };
    }

    // 15. async position / async def / async function
    if (
      word === 'async' &&
      next.line === tok.line &&
      (next.kind === 'POSITION' ||
        (next.kind === 'IDENT' && (next.value === 'def' || next.value === 'function' || next.value === 'fn')))
    ) {
      this.report(
        tok,
        "LustSyntaxError: LustScript에는 'async' 키워드가 없습니다. 비동기 함수는 'crave position'을 사용하세요.",
        'foreign-keyword',
        { title: "'crave'로 변경", replaceStart: tok.start, replaceEnd: tok.end, replaceText: 'crave' }
      );
      this.pos++;
      if (this.check('POSITION')) {
        const pdecl = this.parsePosition([]);
        return { ...pdecl, isAsync: true };
      }
      const fnTok = this.match('IDENT');
      this.report(
        fnTok,
        `LustSyntaxError: LustScript에는 '${fnTok.value}' 키워드가 없습니다. 함수 선언은 'position'을 사용하세요.`,
        'foreign-keyword',
        { title: "'position'으로 변경", replaceStart: fnTok.start, replaceEnd: fnTok.end, replaceText: 'position' }
      );
      const pdecl = this.parsePositionRest(fnTok, []);
      return { ...pdecl, isAsync: true };
    }

    return null;
  }

  parseStatement() {
    const startTok = this.current();
    let isLocked = false;
    if (this.match('LOCKED')) {
      const lockTok = this.previous();
      if (this.blockDepth > 0) {
        this.report(
          lockTok,
          "LustSyntaxError: 'locked' 모듈 비공개 제어자는 파일 최상위 선언에만 사용할 수 있습니다."
        );
      }
      isLocked = true;
    }

    const decorators = [];
    let isAsync = false;

    while (true) {
      if (this.check('AT')) {
        decorators.push(this.parseDecorator(false));
      } else if (this.match('CRAVE')) {
        isAsync = true;
      } else {
        break;
      }
    }

    if (decorators.length > 0 || isAsync) {
      if (!this.check('POSITION')) {
        this.report(
          this.current(),
          'LustSyntaxError: 데코레이터(@)와 crave는 position 함수 선언 앞에만 붙일 수 있습니다.'
        );
        throw new ParseBailout();
      }
      const pdecl = this.parsePosition(decorators);
      if (isAsync) {
        if (pdecl.isGenerator) {
          this.reportSpan(
            pdecl.start,
            pdecl.start + 'position'.length,
            "LustSyntaxError: 'crave position'(비동기 함수)에서는 'tease_out' 제너레이터를 사용할 수 없습니다."
          );
        }
        return { ...pdecl, isAsync: true, isLocked, start: startTok.start, line: startTok.line };
      }
      return { ...pdecl, isLocked };
    }

    const tok = this.current();

    if (isLocked) {
      if (tok.kind === 'TOUCH' || tok.kind === 'CHASTITY') return { ...this.parseVarDecl(), isLocked: true };
      if (tok.kind === 'POSITION') return { ...this.parsePosition([]), isLocked: true };
      if (tok.kind === 'DOM' || tok.kind === 'ROLE') return { ...this.parseRole(), isLocked: true };
      if (tok.kind === 'CONTRACT') return { ...this.parseContract(), isLocked: true };
      if (tok.kind === 'TABOO') return { ...this.parseTaboo(), isLocked: true };
      if (tok.kind === 'VOW') return { ...this.parseVow(), isLocked: true };
      if (tok.kind === 'INVITE') return { ...this.parseInvite(), isLocked: true };
      if (tok.kind === 'FROM') return { ...this.parseFromInvite(), isLocked: true };
      this.report(
        tok,
        "LustSyntaxError: 'locked' 뒤에는 touch/chastity, position, role, contract, taboo, vow 또는 invite 선언이 와야 합니다."
      );
      throw new ParseBailout();
    }

    if (tok.kind === 'FOREPLAY') return this.parseForeplay();
    if (tok.kind === 'TOUCH' || tok.kind === 'CHASTITY') return this.parseVarDecl();
    if (tok.kind === 'TEASE') return this.parseTease();
    if (tok.kind === 'FANTASY') return this.parseFantasy();
    if (tok.kind === 'THRUST') return this.parseThrust();
    if (tok.kind === 'CARESS') return this.parseCaress();
    if (tok.kind === 'VOW') return this.parseVow();
    if (tok.kind === 'EMBRACE') return this.parseEmbrace();
    if (tok.kind === 'DEEPER') {
      if (this.loopDepth <= 0) {
        this.report(tok, "LustSyntaxError: 'deeper'는 반복문(thrust/caress) 내부에서만 사용할 수 있습니다.");
      }
      this.pos++;
      return { type: 'DeeperStmt', start: tok.start, end: tok.end, line: tok.line };
    }
    if (tok.kind === 'SAFEWORD') {
      if (this.loopDepth <= 0) {
        this.report(tok, "LustSyntaxError: 'safeword'는 반복문(thrust/caress) 내부에서만 사용할 수 있습니다.");
      }
      this.pos++;
      return { type: 'SafewordStmt', start: tok.start, end: tok.end, line: tok.line };
    }
    if (tok.kind === 'POSITION') return this.parsePosition([]);
    if (tok.kind === 'CLIMAX') return this.parseClimax();
    if (tok.kind === 'TEASE_OUT') return this.parseTeaseOut();
    if (tok.kind === 'TABOO') return this.parseTaboo();
    if (tok.kind === 'BEG') return this.parseBegPunish();
    if (tok.kind === 'SPANK') {
      this.pos++;
      if (
        this.check('RBRACE') ||
        this.check('EOF') ||
        this.check('SEMICOLON') ||
        this.current().line > tok.line
      ) {
        return { type: 'SpankStmt', value: null, start: tok.start, end: tok.end, line: tok.line };
      }
      const value = this.parseExpression();
      return { type: 'SpankStmt', value, start: tok.start, end: value.end, line: tok.line };
    }
    if (tok.kind === 'RAW') {
      this.pos++;
      const body = this.parseBlock();
      return { type: 'RawBlockStmt', body, start: tok.start, end: body.end, line: tok.line };
    }
    if (tok.kind === 'FROM') return this.parseFromInvite();
    if (tok.kind === 'INVITE') return this.parseInvite();
    if (tok.kind === 'CONTRACT') return this.parseContract();
    if (tok.kind === 'DOM' || tok.kind === 'ROLE') return this.parseRole();

    // Recognize common foreign-language statements (if/else/while/for/def/let/const/class/try/return/...)
    const foreignStmt = this.tryParseForeignStatement();
    if (foreignStmt !== null) return foreignStmt;

    // '*a, b = ...' multi-assignment
    if (tok.kind === 'STAR') {
      const starTok = this.match('STAR');
      const firstTarget = this.parsePostfix();
      if (!this.isAssignableExpr(firstTarget)) {
        this.report(starTok, "LustSyntaxError: '*' 구조 분해 대입 대상이 올바르지 않습니다.");
      }
      const items = [{ isStar: true, target: firstTarget }];
      this.expect('COMMA', "'*' 대상 뒤에는 ','와 추가 대입 대상이 필요합니다.");
      while (true) {
        if (this.check('STAR')) {
          this.report(this.current(), "LustSyntaxError: 다중 대입에는 '*' 나머지를 하나만 둘 수 있습니다.");
          this.pos++;
        }
        const nxtExpr = this.parseExpression();
        if (nxtExpr.type === 'ListExpr') {
          items.push({ isStar: false, target: this.exprToAssignPattern(nxtExpr, tok) });
        } else if (this.isAssignableExpr(nxtExpr)) {
          items.push({ isStar: false, target: nxtExpr });
        } else {
          this.report(tok, 'LustSyntaxError: 대입할 수 없는 대상입니다.');
        }
        if (!this.match('COMMA')) break;
      }
      const assignTok = this.expect('ASSIGN', "다중 대입에는 '='가 필요합니다.");
      const value = this.parseRhsMultiOrSingle(assignTok.line);
      return {
        type: 'DestructAssignStmt',
        pattern: { type: 'DestructAssignPattern', items, start: tok.start, end: assignTok.start, line: tok.line },
        value,
        start: tok.start,
        end: value.end,
        line: assignTok.line,
      };
    }

    // Expression / assignment / compound assignment / multi-assignment / harder / gentler
    const expr = this.parseExpression();

    if (this.check('COMMA')) {
      const items = [];
      let seenStar = false;
      if (expr.type === 'ListExpr') {
        items.push({ isStar: false, target: this.exprToAssignPattern(expr, tok) });
      } else if (this.isAssignableExpr(expr)) {
        items.push({ isStar: false, target: expr });
      } else {
        this.report(tok, 'LustSyntaxError: 다중 대입할 수 없는 대상입니다.');
      }
      while (this.match('COMMA')) {
        if (this.match('STAR')) {
          const stTok = this.previous();
          if (seenStar) {
            this.report(stTok, "LustSyntaxError: 다중 대입에는 '*' 나머지를 하나만 둘 수 있습니다.");
          }
          seenStar = true;
          const stTarget = this.parsePostfix();
          if (!this.isAssignableExpr(stTarget)) {
            this.report(stTok, "LustSyntaxError: '*' 구조 분해 대입 대상이 올바르지 않습니다.");
          }
          items.push({ isStar: true, target: stTarget });
        } else {
          const nxtExpr = this.parseExpression();
          if (nxtExpr.type === 'ListExpr') {
            items.push({ isStar: false, target: this.exprToAssignPattern(nxtExpr, tok) });
          } else if (this.isAssignableExpr(nxtExpr)) {
            items.push({ isStar: false, target: nxtExpr });
          } else {
            this.report(tok, 'LustSyntaxError: 다중 대입할 수 없는 대상입니다.');
          }
        }
      }
      const assignTok = this.expect('ASSIGN', "다중 대입에는 '='가 필요합니다.");
      const value = this.parseRhsMultiOrSingle(assignTok.line);
      return {
        type: 'DestructAssignStmt',
        pattern: { type: 'DestructAssignPattern', items, start: expr.start, end: assignTok.start, line: tok.line },
        value,
        start: expr.start,
        end: value.end,
        line: assignTok.line,
      };
    }

    if (this.match('ASSIGN')) {
      const assignTok = this.previous();
      if (expr.type === 'ListExpr') {
        const pattern = this.exprToAssignPattern(expr, assignTok);
        const value = this.parseExpression();
        return {
          type: 'DestructAssignStmt',
          pattern,
          value,
          start: expr.start,
          end: value.end,
          line: assignTok.line,
        };
      }
      if (!this.isAssignableExpr(expr)) {
        this.reportSpan(expr.start, expr.end, 'LustSyntaxError: 대입할 수 없는 대상입니다.');
      }
      const value = this.parseExpression();
      return {
        type: 'AssignStmt',
        target: expr,
        value,
        start: expr.start,
        end: value.end,
        line: assignTok.line,
      };
    }

    if (COMPOUND_ASSIGN_KINDS.has(this.current().kind)) {
      const compTok = this.current();
      this.pos++;
      if (!this.isAssignableExpr(expr)) {
        this.reportSpan(
          expr.start,
          expr.end,
          `LustSyntaxError: '${compTok.value}' 복합 대입은 변수, 객체 필드, 인덱스, 또는 yank(포인터)에만 사용할 수 있습니다.`
        );
      }
      const value = this.parseExpression();
      return {
        type: 'CompoundAssignStmt',
        target: expr,
        op: COMPOUND_ASSIGN_OPS[compTok.kind],
        value,
        start: expr.start,
        end: value.end,
        line: compTok.line,
      };
    }

    if (
      (this.current().kind === 'HARDER' || this.current().kind === 'GENTLER') &&
      this.current().line === this.previous().line
    ) {
      const opTok = this.current();
      this.pos++;
      if (!this.isAssignableExpr(expr)) {
        this.reportSpan(
          expr.start,
          expr.end,
          `LustSyntaxError: '${opTok.value}' 연산은 변수, 객체 필드, 인덱스, 또는 yank(포인터)에만 사용할 수 있습니다.`
        );
      }
      return {
        type: 'PostfixMutateStmt',
        target: expr,
        op: opTok.value,
        start: expr.start,
        end: opTok.end,
        line: opTok.line,
      };
    }

    return { type: 'ExprStmt', expr, start: expr.start, end: expr.end, line: tok.line };
  }

  parseInvite() {
    const tok = this.expect('INVITE', "'invite'가 필요합니다.");
    const pathTok = this.expect('STRING', 'invite 뒤에는 모듈 경로 문자열이 필요합니다.');
    let alias = null;
    let aliasTok = null;
    if (this.match('AS')) {
      aliasTok = this.expect('IDENT', "'as' 뒤에 모듈 별칭(식별자)이 필요합니다.");
      alias = aliasTok.value;
    }
    return {
      type: 'InviteStmt',
      modulePath: pathTok.value,
      alias,
      aliasTok,
      pathTok,
      start: tok.start,
      end: this.previous().end,
      line: tok.line,
    };
  }

  parseFromInvite() {
    const tok = this.expect('FROM', "'from'이 필요합니다.");
    const pathTok = this.expect('STRING', 'from 뒤에는 모듈 경로 문자열이 필요합니다.');
    if (this.checkIdent('import')) {
      const impTok = this.match('IDENT');
      this.report(
        impTok,
        "LustSyntaxError: 'from ... import' 대신 'from \"경로\" invite ...'를 사용하세요.",
        'foreign-keyword',
        { title: "'invite'로 변경", replaceStart: impTok.start, replaceEnd: impTok.end, replaceText: 'invite' }
      );
    } else {
      this.expect('INVITE', "from 모듈 경로 뒤에 'invite'가 필요합니다.");
    }
    const hasParens = Boolean(this.match('LPAREN'));
    const items = [];
    while (true) {
      if (hasParens && this.check('RPAREN')) break;
      const origTok = this.expect('IDENT', '가져올 멤버 이름(식별자)이 필요합니다.');
      let bindTok = origTok;
      if (this.match('AS')) {
        bindTok = this.expect('IDENT', "'as' 뒤에 별칭(식별자)이 필요합니다.");
      }
      items.push({ orig: origTok.value, bind: bindTok.value, origTok, bindTok });
      if (!this.match('COMMA')) break;
    }
    if (hasParens) {
      this.expect('RPAREN', "')'가 필요합니다.");
    }
    if (items.length === 0) {
      this.report(tok, 'LustSyntaxError: from ... invite에는 최소 1개의 멤버 이름이 필요합니다.');
    }
    return {
      type: 'FromInviteStmt',
      modulePath: pathTok.value,
      pathTok,
      items,
      start: tok.start,
      end: this.previous().end,
      line: tok.line,
    };
  }

  parseForeplay() {
    const tok = this.expect('FOREPLAY', "'foreplay'가 필요합니다.");
    const body = this.parseBlock();
    const aftercareTok = this.match('AFTERCARE');
    return {
      type: 'ForeplayStmt',
      body,
      hasAftercare: Boolean(aftercareTok),
      start: tok.start,
      end: aftercareTok ? aftercareTok.end : body.end,
      line: tok.line,
    };
  }

  parseVarDecl() {
    const tok = this.current();
    this.pos++;
    return this.parseVarDeclRest(tok, tok.kind === 'CHASTITY');
  }

  parseVarDeclRest(tok, isConst) {
    if (this.check('LBRACKET')) {
      const pattern = this.parseDeclListPattern();
      this.expect('ASSIGN', "리스트 구조 분해 선언에는 '='와 초기값이 필요합니다.");
      const value = this.parseExpression();
      return {
        type: 'DestructVarDecl',
        pattern,
        value,
        isConst,
        start: tok.start,
        end: value.end,
        line: tok.line,
      };
    }

    if (this.check('LBRACE')) {
      const pattern = this.parseDeclDictPattern();
      this.expect('ASSIGN', "딕셔너리 구조 분해 선언에는 '='와 초기값이 필요합니다.");
      const value = this.parseExpression();
      return {
        type: 'DestructVarDecl',
        pattern,
        value,
        isConst,
        start: tok.start,
        end: value.end,
        line: tok.line,
      };
    }

    if (this.match('STAR')) {
      const firstTok = this.expect('IDENT', "'*' 뒤에 변수 이름이 필요합니다.");
      const items = [
        {
          isStar: true,
          target: { type: 'IdentBinding', name: firstTok.value, start: firstTok.start, end: firstTok.end, line: firstTok.line },
        },
      ];
      this.expect('COMMA', "'*' 변수 뒤에는 ','와 추가 변수 이름이 필요합니다.");
      while (true) {
        if (this.check('STAR')) {
          this.report(this.current(), "LustSyntaxError: 구조 분해 선언에는 '*' 나머지를 하나만 둘 수 있습니다.");
          this.pos++;
        }
        if (this.check('LBRACKET')) {
          items.push({ isStar: false, target: this.parseDeclListPattern() });
        } else if (this.check('LBRACE')) {
          items.push({ isStar: false, target: this.parseDeclDictPattern() });
        } else {
          const idTok = this.expect('IDENT', '변수 이름이 필요합니다.');
          items.push({ isStar: false, target: { type: 'IdentBinding', name: idTok.value, start: idTok.start, end: idTok.end, line: idTok.line } });
        }
        if (!this.match('COMMA')) break;
      }
      const assignTok = this.expect('ASSIGN', "다중 변수 선언에는 '='와 초기값이 필요합니다.");
      const value = this.parseRhsMultiOrSingle(assignTok.line);
      return {
        type: 'DestructVarDecl',
        pattern: { type: 'DestructListPattern', items, start: tok.start, end: assignTok.start, line: tok.line },
        value,
        isConst,
        start: tok.start,
        end: value.end,
        line: tok.line,
      };
    }

    const nameTok = this.expect('IDENT', '변수 이름이 필요합니다.');
    if (this.check('COMMA')) {
      const items = [
        {
          isStar: false,
          target: { type: 'IdentBinding', name: nameTok.value, start: nameTok.start, end: nameTok.end, line: nameTok.line },
        },
      ];
      let seenStar = false;
      while (this.match('COMMA')) {
        if (this.match('STAR')) {
          const stTok = this.previous();
          if (seenStar) {
            this.report(stTok, "LustSyntaxError: 구조 분해 선언에는 '*' 나머지를 하나만 둘 수 있습니다.");
          }
          seenStar = true;
          const idTok = this.expect('IDENT', "'*' 뒤에 변수 이름이 필요합니다.");
          items.push({ isStar: true, target: { type: 'IdentBinding', name: idTok.value, start: idTok.start, end: idTok.end, line: idTok.line } });
        } else if (this.check('LBRACKET')) {
          items.push({ isStar: false, target: this.parseDeclListPattern() });
        } else if (this.check('LBRACE')) {
          items.push({ isStar: false, target: this.parseDeclDictPattern() });
        } else {
          const idTok = this.expect('IDENT', '변수 이름이 필요합니다.');
          items.push({ isStar: false, target: { type: 'IdentBinding', name: idTok.value, start: idTok.start, end: idTok.end, line: idTok.line } });
        }
      }
      const assignTok = this.expect('ASSIGN', "다중 변수 선언에는 '='와 초기값이 필요합니다.");
      const value = this.parseRhsMultiOrSingle(assignTok.line);
      return {
        type: 'DestructVarDecl',
        pattern: { type: 'DestructListPattern', items, start: nameTok.start, end: assignTok.start, line: tok.line },
        value,
        isConst,
        start: tok.start,
        end: value.end,
        line: tok.line,
      };
    }

    let init = null;
    let hasInit = false;
    if (this.match('ASSIGN')) {
      hasInit = true;
      init = this.parseExpression();
    } else if (isConst) {
      this.report(
        nameTok,
        `LustSyntaxError: chastity 상수 '${nameTok.value}'는 선언과 동시에 반드시 값을 지정해야 합니다.`,
        'chastity-no-init'
      );
    }

    return {
      type: 'VarDecl',
      name: nameTok.value,
      nameTok,
      init,
      hasInit,
      isConst,
      start: tok.start,
      end: init ? init.end : nameTok.end,
      line: tok.line,
    };
  }

  parseTease() {
    const tok = this.expect('TEASE', "'tease'가 필요합니다.");
    return this.parseTeaseRest(tok);
  }

  parseTeaseRest(tok) {
    const condition = this.parseExpression();
    const thenBody = this.parseBlock();
    let elseBody = null;

    if (this.match('ROUGH')) {
      if (this.check('TEASE')) {
        elseBody = this.parseTease();
      } else if (this.checkIdent('if')) {
        const ifTok = this.match('IDENT');
        this.report(
          ifTok,
          "LustSyntaxError: 'rough if' 대신 'rough tease'를 사용하세요.",
          'foreign-keyword',
          { title: "'tease'로 변경", replaceStart: ifTok.start, replaceEnd: ifTok.end, replaceText: 'tease' }
        );
        elseBody = this.parseTeaseRest(ifTok);
      } else {
        elseBody = this.parseBlock();
      }
    } else if (this.checkIdent('elif') || this.checkIdent('elseif')) {
      const elTok = this.match('IDENT');
      this.report(
        elTok,
        `LustSyntaxError: LustScript에는 '${elTok.value}' 키워드가 없습니다. 'rough tease'를 사용하세요.`,
        'foreign-keyword',
        { title: "'rough tease'로 변경", replaceStart: elTok.start, replaceEnd: elTok.end, replaceText: 'rough tease' }
      );
      elseBody = this.parseTeaseRest(elTok);
    } else if (this.checkIdent('else')) {
      const elseTok = this.match('IDENT');
      if (this.checkIdent('if')) {
        const ifTok = this.match('IDENT');
        this.reportSpan(
          elseTok.start,
          ifTok.end,
          "LustSyntaxError: LustScript에는 'else if'가 없습니다. 'rough tease'를 사용하세요.",
          'foreign-keyword',
          { title: "'rough tease'로 변경", replaceStart: elseTok.start, replaceEnd: ifTok.end, replaceText: 'rough tease' }
        );
        elseBody = this.parseTeaseRest(elseTok);
      } else if (this.check('TEASE')) {
        this.report(
          elseTok,
          "LustSyntaxError: 'else tease' 대신 'rough tease'를 사용하세요.",
          'foreign-keyword',
          { title: "'rough'로 변경", replaceStart: elseTok.start, replaceEnd: elseTok.end, replaceText: 'rough' }
        );
        elseBody = this.parseTease();
      } else {
        this.report(
          elseTok,
          "LustSyntaxError: LustScript에는 'else' 키워드가 없습니다. 'rough'를 사용하세요.",
          'foreign-keyword',
          { title: "'rough'로 변경", replaceStart: elseTok.start, replaceEnd: elseTok.end, replaceText: 'rough' }
        );
        elseBody = this.parseBlock();
      }
    }

    return {
      type: 'TeaseStmt',
      condition,
      thenBody,
      elseBody,
      start: tok.start,
      end: elseBody ? elseBody.end : thenBody.end,
      line: tok.line,
    };
  }

  parseVow() {
    const tok = this.expect('VOW', "'vow'가 필요합니다.");
    const nameTok = this.expect('IDENT', 'vow 열거형 이름이 필요합니다.');
    const openTok = this.expect('LBRACE', "vow 본문을 여는 '{'가 필요합니다.");
    const members = [];
    const seen = new Set();
    this.skipSemicolons();
    while (!this.check('RBRACE') && !this.check('EOF')) {
      const mTok = this.expect('IDENT', 'vow 멤버 이름이 필요합니다.');
      if (seen.has(mTok.value)) {
        this.report(mTok, `LustSyntaxError: vow '${nameTok.value}'에 멤버 '${mTok.value}'가 중복 정의되었습니다.`);
      }
      seen.add(mTok.value);
      let valExpr = null;
      if (this.match('ASSIGN')) {
        valExpr = this.parseExpression();
      }
      members.push({ name: mTok.value, nameTok: mTok, value: valExpr, line: mTok.line });
      if (!this.match('COMMA')) {
        this.skipSemicolons();
      }
    }
    const closeTok = this.check('RBRACE') ? this.match('RBRACE') : null;
    if (!closeTok) {
      this.report(openTok, "LustSyntaxError: vow 본문을 닫는 '}'가 필요합니다.");
    }
    if (members.length === 0) {
      this.report(tok, `LustSyntaxError: vow '${nameTok.value}'에는 최소 1개의 멤버가 필요합니다.`);
    }
    return {
      type: 'VowDecl',
      name: nameTok.value,
      nameTok,
      members,
      start: tok.start,
      end: closeTok ? closeTok.end : this.current().end,
      line: tok.line,
    };
  }

  parseEmbrace() {
    const tok = this.expect('EMBRACE', "'embrace'가 필요합니다.");
    const expr = this.parseExpression();
    let alias = null;
    let aliasTok = null;
    if (this.match('AS')) {
      aliasTok = this.expect('IDENT', "'as' 뒤에 리소스 별칭(식별자)이 필요합니다.");
      alias = aliasTok.value;
    }
    const body = this.parseBlock();
    return {
      type: 'EmbraceStmt',
      expr,
      alias,
      aliasTok,
      body,
      start: tok.start,
      end: body.end,
      line: tok.line,
    };
  }

  parseMatchSubpattern() {
    const tok = this.current();
    if (this.match('LBRACKET')) {
      return this.parseMatchListPattern(tok);
    }
    if (this.match('LBRACE')) {
      return this.parseMatchDictPattern(tok);
    }
    if (this.match('NUMBER', 'STRING', 'BYTES', 'HARD', 'SOFT', 'DRY')) {
      return { type: 'MatchLiteral', value: tok.value, start: tok.start, end: tok.end, line: tok.line };
    }
    if (this.match('MINUS')) {
      const nTok = this.expect('NUMBER', "패턴 '-' 뒤에 숫자가 필요합니다.");
      return { type: 'MatchLiteral', value: -nTok.value, start: tok.start, end: nTok.end, line: tok.line };
    }
    if (this.match('IDENT')) {
      if (tok.value === '_') {
        return { type: 'MatchWildcard', start: tok.start, end: tok.end, line: tok.line };
      }
      if (this.check('DOT')) {
        let valExpr = { type: 'VarExpr', name: tok.value, start: tok.start, end: tok.end, line: tok.line };
        while (this.match('DOT')) {
          const aTok = this.expect('IDENT', '패턴 속성 이름이 필요합니다.');
          valExpr = { type: 'MemberExpr', obj: valExpr, attr: aTok.value, attrTok: aTok, start: valExpr.start, end: aTok.end, line: aTok.line };
        }
        return { type: 'MatchValueExpr', expr: valExpr, start: tok.start, end: valExpr.end, line: tok.line };
      }
      return { type: 'MatchBind', name: tok.value, nameTok: tok, start: tok.start, end: tok.end, line: tok.line };
    }
    this.report(tok, `LustSyntaxError: 패턴 매칭에서 사용할 수 없는 토큰입니다: '${tok.value}'`);
    throw new ParseBailout();
  }

  parseMatchListPattern(startTok) {
    const items = [];
    let seenStar = false;
    if (!this.check('RBRACKET')) {
      while (true) {
        if (this.check('RBRACKET')) break;
        if (this.match('STAR')) {
          const stTok = this.previous();
          if (seenStar) {
            this.report(stTok, "LustSyntaxError: 리스트 패턴 한 단계에는 '*' 나머지를 하나만 둘 수 있습니다.");
          }
          seenStar = true;
          const nTok = this.expect('IDENT', "'*' 뒤에 바인딩 변수 이름 또는 '_'가 필요합니다.");
          items.push({
            type: 'MatchStar',
            name: nTok.value === '_' ? null : nTok.value,
            nameTok: nTok.value === '_' ? null : nTok,
            start: stTok.start,
            end: nTok.end,
            line: stTok.line,
          });
        } else {
          items.push(this.parseMatchSubpattern());
        }
        if (!this.match('COMMA')) break;
      }
    }
    const closeTok = this.expect('RBRACKET', "리스트 패턴을 닫는 ']'가 필요합니다.");
    return { type: 'MatchListPattern', items, start: startTok.start, end: closeTok.end, line: startTok.line };
  }

  parseMatchDictPattern(startTok) {
    const entries = [];
    if (!this.check('RBRACE')) {
      while (true) {
        if (this.check('RBRACE')) break;
        const cur = this.current();
        let key;
        let subPat;
        if (this.match('STRING', 'NUMBER')) {
          key = cur.value;
          this.expect('COLON', "딕셔너리 패턴 키 뒤에 ':'가 필요합니다.");
          subPat = this.parseMatchSubpattern();
        } else if (this.match('IDENT')) {
          key = cur.value;
          if (this.match('COLON')) {
            subPat = this.parseMatchSubpattern();
          } else {
            subPat = { type: 'MatchBind', name: cur.value, nameTok: cur, start: cur.start, end: cur.end, line: cur.line };
          }
        } else {
          this.report(cur, 'LustSyntaxError: 딕셔너리 패턴 키는 문자열, 숫자 또는 식별자여야 합니다.');
          throw new ParseBailout();
        }
        entries.push({ key, pattern: subPat, line: cur.line });
        if (!this.match('COMMA')) break;
      }
    }
    const closeTok = this.expect('RBRACE', "딕셔너리 패턴을 닫는 '}'가 필요합니다.");
    return { type: 'MatchDictPattern', entries, start: startTok.start, end: closeTok.end, line: startTok.line };
  }

  parseSceneBranch(sceneTok) {
    let kind = 'values';
    let values = [];
    let pattern = null;
    let bindName = null;
    let bindTok = null;
    let guard = null;

    if (this.match('FITS')) {
      kind = 'fits';
      pattern = this.parsePostfix();
      if (this.match('AS')) {
        bindTok = this.expect('IDENT', "'as' 뒤에 바인딩 변수 이름이 필요합니다.");
        bindName = bindTok.value;
      }
    } else if (this.match('AS')) {
      kind = 'wildcard';
      bindTok = this.expect('IDENT', "'as' 뒤에 바인딩 변수 이름이 필요합니다.");
      bindName = bindTok.value;
    } else if (
      this.check('IDENT') &&
      this.current().value === '_' &&
      (this.peekAt(1).kind === 'TEASE' || this.peekAt(1).kind === 'LBRACE')
    ) {
      this.pos++;
      kind = 'wildcard';
    } else if (this.check('LBRACKET')) {
      const lbr = this.match('LBRACKET');
      kind = 'list';
      pattern = this.parseMatchListPattern(lbr);
    } else if (this.check('LBRACE')) {
      const lb = this.match('LBRACE');
      kind = 'dict';
      pattern = this.parseMatchDictPattern(lb);
    } else {
      values = [this.parseExpression()];
      while (this.match('COMMA')) {
        values.push(this.parseExpression());
      }
    }

    if (this.match('TEASE')) {
      guard = this.parseExpression();
    }
    if (this.check('COLON')) {
      const colTok = this.match('COLON');
      this.report(
        colTok,
        "LustSyntaxError: scene 분기 본문은 ':' 대신 '{ ... }' 중괄호 블록을 사용하세요.",
        'foreign-syntax'
      );
    }
    const body = this.check('LBRACE')
      ? this.parseBlock()
      : { type: 'Block', statements: [], start: this.current().start, end: this.current().end, line: this.current().line };
    return { kind, values, pattern, bindName, bindTok, guard, body, line: sceneTok.line };
  }

  parseFantasy() {
    const tok = this.expect('FANTASY', "'fantasy'가 필요합니다.");
    return this.parseFantasyRest(tok);
  }

  parseFantasyRest(tok) {
    const subject = this.parseExpression();
    const openTok = this.expect('LBRACE', "fantasy 본문을 여는 '{'가 필요합니다.");
    const scenes = [];
    let defaultBody = null;
    this.skipSemicolons();

    while (!this.check('RBRACE') && !this.check('EOF')) {
      const beforePos = this.pos;
      try {
        if (this.match('SCENE')) {
          const sceneTok = this.previous();
          if (defaultBody !== null) {
            this.report(sceneTok, "LustSyntaxError: 'rough' 기본 분기 뒤에 추가 'scene' 분기를 둘 수 없습니다.");
          }
          scenes.push(this.parseSceneBranch(sceneTok));
        } else if (this.checkIdent('case')) {
          const sceneTok = this.match('IDENT');
          this.report(
            sceneTok,
            "LustSyntaxError: fantasy 분기에는 'case' 대신 'scene'을 사용하세요.",
            'foreign-keyword',
            { title: "'scene'으로 변경", replaceStart: sceneTok.start, replaceEnd: sceneTok.end, replaceText: 'scene' }
          );
          if (defaultBody !== null) {
            this.report(sceneTok, "LustSyntaxError: 'rough' 기본 분기 뒤에 추가 'scene' 분기를 둘 수 없습니다.");
          }
          scenes.push(this.parseSceneBranch(sceneTok));
        } else if (this.match('ROUGH')) {
          const roughTok = this.previous();
          if (defaultBody !== null) {
            this.report(roughTok, "LustSyntaxError: fantasy 블록 안에 'rough' 기본 분기는 한 번만 사용할 수 있습니다.");
          }
          if (this.check('COLON')) {
            const colTok = this.match('COLON');
            this.report(
              colTok,
              "LustSyntaxError: rough 분기 본문은 ':' 대신 '{ ... }' 중괄호 블록을 사용하세요.",
              'foreign-syntax'
            );
          }
          defaultBody = this.check('LBRACE') ? this.parseBlock() : { type: 'Block', statements: [], start: this.current().start, end: this.current().end, line: this.current().line };
        } else if (this.checkIdent('default')) {
          const roughTok = this.match('IDENT');
          this.report(
            roughTok,
            "LustSyntaxError: fantasy 기본 분기에는 'default' 대신 'rough'를 사용하세요.",
            'foreign-keyword',
            { title: "'rough'로 변경", replaceStart: roughTok.start, replaceEnd: roughTok.end, replaceText: 'rough' }
          );
          if (defaultBody !== null) {
            this.report(roughTok, "LustSyntaxError: fantasy 블록 안에 'rough' 기본 분기는 한 번만 사용할 수 있습니다.");
          }
          if (this.check('COLON')) {
            const colTok = this.match('COLON');
            this.report(
              colTok,
              "LustSyntaxError: rough 분기 본문은 ':' 대신 '{ ... }' 중괄호 블록을 사용하세요.",
              'foreign-syntax'
            );
          }
          defaultBody = this.check('LBRACE') ? this.parseBlock() : { type: 'Block', statements: [], start: this.current().start, end: this.current().end, line: this.current().line };
        } else {
          const cur = this.current();
          this.report(
            cur,
            `LustSyntaxError: fantasy 본문에는 'scene' 또는 'rough' 분기만 올 수 있습니다. (현재 토큰: '${cur.value}')`
          );
          this.synchronize(true);
        }
      } catch (err) {
        if (!(err instanceof ParseBailout)) throw err;
        this.synchronize(true);
      }
      if (this.pos === beforePos && !this.check('RBRACE') && !this.check('EOF')) {
        this.pos++;
      }
      this.skipSemicolons();
    }

    const closeTok = this.check('RBRACE') ? this.match('RBRACE') : null;
    if (!closeTok) {
      this.report(openTok, "LustSyntaxError: fantasy 본문을 닫는 '}'가 필요합니다.");
    }
    return {
      type: 'FantasyStmt',
      subject,
      scenes,
      defaultBody,
      start: tok.start,
      end: closeTok ? closeTok.end : this.current().end,
      line: tok.line,
    };
  }

  parseThrust() {
    const tok = this.expect('THRUST', "'thrust'가 필요합니다.");
    return this.parseThrustRest(tok);
  }

  parseThrustRest(tok) {
    const condition = this.parseExpression();
    this.loopDepth++;
    let body;
    try {
      body = this.parseBlock();
    } finally {
      this.loopDepth--;
    }
    return {
      type: 'ThrustStmt',
      condition,
      body,
      start: tok.start,
      end: body.end,
      line: tok.line,
    };
  }

  parseCaress() {
    const tok = this.expect('CARESS', "'caress'가 필요합니다.");
    return this.parseCaressRest(tok);
  }

  parseCaressRest(tok) {
    const firstVarTok = this.expect('IDENT', '반복 변수 이름이 필요합니다.');
    let secondVarTok = null;
    if (this.match('COMMA')) {
      secondVarTok = this.expect('IDENT', '두 번째 반복 변수 이름이 필요합니다.');
    }
    this.expect('IN', "'caress' 반복 변수 뒤에 'in'이 필요합니다.");
    const iterable = this.parseExpression();
    this.loopDepth++;
    let body;
    try {
      body = this.parseBlock();
    } finally {
      this.loopDepth--;
    }
    return {
      type: 'CaressStmt',
      firstVar: firstVarTok.value,
      firstVarTok,
      secondVar: secondVarTok ? secondVarTok.value : null,
      secondVarTok,
      iterable,
      body,
      start: tok.start,
      end: body.end,
      line: tok.line,
    };
  }

  parsePosition(decorators) {
    const tok = this.expect('POSITION', "'position'이 필요합니다.");
    return this.parsePositionRest(tok, decorators);
  }

  parsePositionRest(tok, decorators) {
    const nameTok = this.expect('IDENT', '함수 이름이 필요합니다.');
    const params = this.parseParams();
    const savedLoopDepth = this.loopDepth;
    this.loopDepth = 0;
    this.funcDepth++;
    let body;
    try {
      body = this.parseBlock();
    } finally {
      this.funcDepth--;
      this.loopDepth = savedLoopDepth;
    }
    const isGenerator = stmtsContainTeaseOut(body && body.statements);
    if (isGenerator) {
      this.validateGeneratorClimax(body.statements);
    }
    return {
      type: 'PositionDecl',
      name: nameTok.value,
      nameTok,
      params,
      body,
      decorators,
      isAsync: false,
      isGenerator,
      start: tok.start,
      end: body.end,
      line: tok.line,
    };
  }

  validateGeneratorClimax(stmts) {
    if (!stmts) return;
    for (const stmt of stmts) {
      if (!stmt) continue;
      if (stmt.type === 'ClimaxStmt' && stmt.value !== null) {
        this.reportSpan(
          stmt.start,
          stmt.end,
          "LustSyntaxError: 제너레이터(tease_out) 함수에서는 값 없는 'climax'로만 조기 종료할 수 있습니다."
        );
      } else if (stmt.type === 'PositionDecl' || stmt.type === 'RoleDecl' || stmt.type === 'ContractDecl') {
        continue;
      } else if (stmt.type === 'TeaseStmt') {
        if (stmt.thenBody) this.validateGeneratorClimax(stmt.thenBody.statements);
        if (stmt.elseBody) {
          this.validateGeneratorClimax(
            stmt.elseBody.type === 'Block' ? stmt.elseBody.statements : [stmt.elseBody]
          );
        }
      } else if (stmt.type === 'FantasyStmt') {
        for (const sc of stmt.scenes || []) {
          if (sc.body) this.validateGeneratorClimax(sc.body.statements);
        }
        if (stmt.defaultBody) this.validateGeneratorClimax(stmt.defaultBody.statements);
      } else if (
        stmt.type === 'ThrustStmt' ||
        stmt.type === 'CaressStmt' ||
        stmt.type === 'ForeplayStmt' ||
        stmt.type === 'RawBlockStmt' ||
        stmt.type === 'EmbraceStmt'
      ) {
        if (stmt.body) this.validateGeneratorClimax(stmt.body.statements);
      } else if (stmt.type === 'BegPunishStmt') {
        if (stmt.tryBody) this.validateGeneratorClimax(stmt.tryBody.statements);
        for (const c of stmt.punishClauses || []) {
          if (c.body) this.validateGeneratorClimax(c.body.statements);
        }
        if (stmt.sootheBody) this.validateGeneratorClimax(stmt.sootheBody.statements);
      }
    }
  }

  parseTeaseOut() {
    const tok = this.expect('TEASE_OUT', "'tease_out'이 필요합니다.");
    if (this.funcDepth <= 0) {
      this.report(tok, "LustSyntaxError: 'tease_out'은 함수(position/one_night) 내부에서만 사용할 수 있습니다.");
    }
    if (
      this.check('RBRACE') ||
      this.check('EOF') ||
      this.check('SEMICOLON') ||
      this.current().line > tok.line
    ) {
      return { type: 'TeaseOutStmt', value: null, start: tok.start, end: tok.end, line: tok.line };
    }
    const value = this.parseExpression();
    return { type: 'TeaseOutStmt', value, start: tok.start, end: value.end, line: tok.line };
  }

  parseTaboo() {
    const tok = this.expect('TABOO', "'taboo'가 필요합니다.");
    const nameTok = this.expect('IDENT', '예외(taboo) 이름이 필요합니다.');
    this.knownTabooNames.add(nameTok.value);
    let end = nameTok.end;
    let parentName = null;
    if (this.match('SUB')) {
      const pTok = this.expect('IDENT', '상속받을 상위 예외 이름이 필요합니다.');
      parentName = pTok.value;
      end = pTok.end;
      while (this.match('DOT')) {
        const aTok = this.expect('IDENT', '상위 예외 속성 이름이 필요합니다.');
        parentName += '.' + aTok.value;
        end = aTok.end;
      }
    }
    return {
      type: 'TabooDecl',
      name: nameTok.value,
      nameTok,
      parentName,
      start: tok.start,
      end,
      line: tok.line,
    };
  }

  parseClimax() {
    const tok = this.expect('CLIMAX', "'climax'가 필요합니다.");
    if (this.funcDepth <= 0) {
      this.report(tok, "LustSyntaxError: 'climax'는 함수(position/one_night) 내부에서만 사용할 수 있습니다.");
    }
    if (
      this.check('RBRACE') ||
      this.check('EOF') ||
      this.check('SEMICOLON') ||
      this.current().line > tok.line
    ) {
      return { type: 'ClimaxStmt', value: null, start: tok.start, end: tok.end, line: tok.line };
    }
    const value = this.parseExpression();
    return { type: 'ClimaxStmt', value, start: tok.start, end: value.end, line: tok.line };
  }

  validateSootheStmts(stmts, inLoop) {
    for (const stmt of stmts) {
      if (!stmt) continue;
      if (stmt.type === 'ClimaxStmt') {
        this.reportSpan(
          stmt.start,
          stmt.start + 'climax'.length,
          "LustSyntaxError: soothe 블록 내부에서는 바깥으로 탈출하는 'climax'를 사용할 수 없습니다.",
          'soothe-control-flow'
        );
      } else if (stmt.type === 'TeaseOutStmt') {
        this.reportSpan(
          stmt.start,
          stmt.start + 'tease_out'.length,
          "LustSyntaxError: soothe 블록 내부에서는 'tease_out'을 사용할 수 없습니다.",
          'soothe-control-flow'
        );
      } else if (stmt.type === 'SafewordStmt') {
        if (!inLoop) {
          this.reportSpan(
            stmt.start,
            stmt.end,
            "LustSyntaxError: soothe 블록 내부에서는 바깥 반복문으로 탈출하는 'safeword'를 사용할 수 없습니다.",
            'soothe-control-flow'
          );
        }
      } else if (stmt.type === 'DeeperStmt') {
        if (!inLoop) {
          this.reportSpan(
            stmt.start,
            stmt.end,
            "LustSyntaxError: soothe 블록 내부에서는 바깥 반복문으로 탈출하는 'deeper'를 사용할 수 없습니다.",
            'soothe-control-flow'
          );
        }
      } else if (stmt.type === 'TeaseStmt') {
        if (stmt.thenBody && stmt.thenBody.statements) {
          this.validateSootheStmts(stmt.thenBody.statements, inLoop);
        }
        if (stmt.elseBody) {
          if (stmt.elseBody.type === 'Block') {
            this.validateSootheStmts(stmt.elseBody.statements, inLoop);
          } else {
            this.validateSootheStmts([stmt.elseBody], inLoop);
          }
        }
      } else if (stmt.type === 'FantasyStmt') {
        for (const sc of stmt.scenes) {
          if (sc.body && sc.body.statements) this.validateSootheStmts(sc.body.statements, inLoop);
        }
        if (stmt.defaultBody && stmt.defaultBody.statements) {
          this.validateSootheStmts(stmt.defaultBody.statements, inLoop);
        }
      } else if (stmt.type === 'ThrustStmt' || stmt.type === 'CaressStmt') {
        if (stmt.body && stmt.body.statements) this.validateSootheStmts(stmt.body.statements, true);
      } else if (stmt.type === 'ForeplayStmt' || stmt.type === 'RawBlockStmt' || stmt.type === 'EmbraceStmt') {
        if (stmt.body && stmt.body.statements) this.validateSootheStmts(stmt.body.statements, inLoop);
      } else if (stmt.type === 'BegPunishStmt') {
        if (stmt.tryBody && stmt.tryBody.statements) this.validateSootheStmts(stmt.tryBody.statements, inLoop);
        for (const c of stmt.punishClauses) {
          if (c.body && c.body.statements) this.validateSootheStmts(c.body.statements, inLoop);
        }
        if (stmt.sootheBody && stmt.sootheBody.statements) {
          this.validateSootheStmts(stmt.sootheBody.statements, inLoop);
        }
      }
    }
  }

  parseBegPunish() {
    const tok = this.expect('BEG', "'beg'가 필요합니다.");
    return this.parseBegPunishRest(tok);
  }

  parseBegPunishRest(tok) {
    const tryBody = this.parseBlock();
    const punishClauses = [];
    let hasCatchAll = false;

    while (this.check('PUNISH') || this.checkIdent('catch') || this.checkIdent('except')) {
      let pTok;
      if (this.check('PUNISH')) {
        pTok = this.match('PUNISH');
      } else {
        pTok = this.match('IDENT');
        this.report(
          pTok,
          `LustSyntaxError: LustScript에는 '${pTok.value}' 키워드가 없습니다. 예외 포착은 'punish'를 사용하세요.`,
          'foreign-keyword',
          { title: "'punish'로 변경", replaceStart: pTok.start, replaceEnd: pTok.end, replaceText: 'punish' }
        );
      }

      if (hasCatchAll) {
        this.report(pTok, 'LustSyntaxError: 전체 예외를 포착하는 punish (err) 뒤에 추가 punish 블록을 둘 수 없습니다.');
      }
      this.expect('LPAREN', "'punish' 뒤에 '('가 필요합니다.");
      const firstTok = this.expect('IDENT', '예외 변수 또는 예외 타입 이름이 필요합니다.');
      let firstFull = firstTok.value;
      let firstEnd = firstTok.end;
      let isDotted = false;
      while (this.match('DOT')) {
        isDotted = true;
        const aTok = this.expect('IDENT', '예외 타입 속성 이름이 필요합니다.');
        firstFull += '.' + aTok.value;
        firstEnd = aTok.end;
      }
      let errTypes = null;
      let errNameTok;

      if (isDotted || this.check('COMMA') || this.check('AS')) {
        const typeEntries = [{ value: firstFull, start: firstTok.start, end: firstEnd, tok: firstTok }];
        while (this.match('COMMA')) {
          const tTok = this.expect('IDENT', '예외 타입 이름이 필요합니다.');
          let full = tTok.value;
          let tEnd = tTok.end;
          while (this.match('DOT')) {
            const aTok = this.expect('IDENT', '예외 타입 속성 이름이 필요합니다.');
            full += '.' + aTok.value;
            tEnd = aTok.end;
          }
          typeEntries.push({ value: full, start: tTok.start, end: tEnd, tok: tTok });
        }
        this.expect('AS', "예외 타입 지정 뒤에는 'as 변수명'이 필요합니다.");
        errNameTok = this.expect('IDENT', '예외 변수 이름이 필요합니다.');
        errTypes = typeEntries.map((t) => t.value);
        for (const t of typeEntries) {
          if (
            !t.value.includes('.') &&
            !CATCHABLE_ERROR_TYPES.has(t.value) &&
            !this.knownTabooNames.has(t.value)
          ) {
            this.reportSpan(t.start, t.end, `LustSyntaxError: 알 수 없는 예외 타입입니다: '${t.value}'`);
          }
        }
      } else {
        errNameTok = firstTok;
        hasCatchAll = true;
      }

      this.expect('RPAREN', "')'가 필요합니다.");
      const catchBody = this.parseBlock();
      punishClauses.push({
        errTypes,
        errName: errNameTok.value,
        errNameTok,
        body: catchBody,
        line: pTok.line,
      });
    }

    let sootheBody = null;
    if (this.check('SOOTHE') || this.checkIdent('finally')) {
      if (this.check('SOOTHE')) {
        this.match('SOOTHE');
      } else {
        const finTok = this.match('IDENT');
        this.report(
          finTok,
          "LustSyntaxError: LustScript에는 'finally' 키워드가 없습니다. 정리 블록은 'soothe'를 사용하세요.",
          'foreign-keyword',
          { title: "'soothe'로 변경", replaceStart: finTok.start, replaceEnd: finTok.end, replaceText: 'soothe' }
        );
      }
      sootheBody = this.parseBlock();
      this.validateSootheStmts(sootheBody.statements, false);
    }

    if (punishClauses.length === 0 && sootheBody === null) {
      this.reportSpan(
        Math.max(tryBody.start, tryBody.end - 1),
        tryBody.end,
        "LustSyntaxError: 'beg' 블록 뒤에는 'punish' 또는 'soothe'가 필요합니다.",
        'beg-missing-handler'
      );
    }

    return {
      type: 'BegPunishStmt',
      tryBody,
      punishClauses,
      sootheBody,
      start: tok.start,
      end: sootheBody
        ? sootheBody.end
        : punishClauses.length > 0
          ? punishClauses[punishClauses.length - 1].body.end
          : tryBody.end,
      line: tok.line,
    };
  }

  parseContract() {
    const tok = this.expect('CONTRACT', "'contract'가 필요합니다.");
    return this.parseContractRest(tok);
  }

  parseContractRest(tok) {
    const nameTok = this.expect('IDENT', 'contract 이름이 필요합니다.');
    const openTok = this.expect('LBRACE', "contract 본문을 여는 '{'가 필요합니다.");
    const methods = [];
    this.skipSemicolons();

    while (!this.check('RBRACE') && !this.check('EOF')) {
      const beforePos = this.pos;
      try {
        let isAsync = false;
        while (true) {
          if (this.match('EXPOSED')) continue;
          if (this.match('CRAVE')) {
            isAsync = true;
            continue;
          }
          if (this.checkIdent('async')) {
            const aTok = this.match('IDENT');
            this.report(
              aTok,
              "LustSyntaxError: contract에서는 'async' 대신 'crave'를 사용하세요.",
              'foreign-keyword',
              { title: "'crave'로 변경", replaceStart: aTok.start, replaceEnd: aTok.end, replaceText: 'crave' }
            );
            isAsync = true;
            continue;
          }
          break;
        }
        const ptok = this.expect(
          'POSITION',
          "contract 내부에는 '[crave] position 이름(매개변수)' 형식의 메서드 규약만 선언할 수 있습니다."
        );
        const mnameTok = this.expect('IDENT', '규약 메서드 이름이 필요합니다.');
        const params = this.parseParams();
        methods.push({
          name: mnameTok.value,
          nameTok: mnameTok,
          params,
          isAsync,
          line: ptok.line,
        });
      } catch (err) {
        if (!(err instanceof ParseBailout)) throw err;
        this.synchronize(true);
      }
      if (this.pos === beforePos && !this.check('RBRACE') && !this.check('EOF')) {
        this.pos++;
      }
      this.skipSemicolons();
    }

    const closeTok = this.check('RBRACE') ? this.match('RBRACE') : null;
    if (!closeTok) {
      this.report(openTok, "LustSyntaxError: contract 본문을 닫는 '}'가 필요합니다.");
    }
    return {
      type: 'ContractDecl',
      name: nameTok.value,
      nameTok,
      methods,
      start: tok.start,
      end: closeTok ? closeTok.end : this.current().end,
      line: tok.line,
    };
  }

  parseRole() {
    const startTok = this.current();
    const isDom = Boolean(this.match('DOM'));
    this.expect('ROLE', "'role' 키워드가 필요합니다.");
    return this.parseRoleRest(startTok, isDom);
  }

  parseRoleRest(startTok, isDom) {
    const nameTok = this.expect('IDENT', 'role 이름이 필요합니다.');
    let parentName = null;
    let parentNameTok = null;

    if (this.check('SUB') || this.checkIdent('extends')) {
      if (this.check('SUB')) {
        this.match('SUB');
      } else {
        const extTok = this.match('IDENT');
        this.report(
          extTok,
          "LustSyntaxError: 상속에는 'extends' 대신 'sub'를 사용하세요.",
          'foreign-keyword',
          { title: "'sub'로 변경", replaceStart: extTok.start, replaceEnd: extTok.end, replaceText: 'sub' }
        );
      }
      parentNameTok = this.expect('IDENT', '상속받을 상위 dom role 이름이 필요합니다.');
      parentName = parentNameTok.value;
    }

    const contracts = [];
    if (this.check('SUBMITS_TO') || this.checkIdent('implements')) {
      if (this.check('SUBMITS_TO')) {
        this.match('SUBMITS_TO');
      } else {
        const impTok = this.match('IDENT');
        this.report(
          impTok,
          "LustSyntaxError: 계약 구현에는 'implements' 대신 'submits_to'를 사용하세요.",
          'foreign-keyword',
          { title: "'submits_to'로 변경", replaceStart: impTok.start, replaceEnd: impTok.end, replaceText: 'submits_to' }
        );
      }
      contracts.push(this.expect('IDENT', '이행할 contract 이름이 필요합니다.'));
      while (this.match('COMMA')) {
        contracts.push(this.expect('IDENT', 'contract 이름이 필요합니다.'));
      }
    }

    const openTok = this.expect('LBRACE', "role 본문을 여는 '{'가 필요합니다.");
    const fields = [];
    const methods = [];
    this.skipSemicolons();

    while (!this.check('RBRACE') && !this.check('EOF')) {
      const beforePos = this.pos;
      try {
        const decorators = [];
        let visibility = 'exposed';
        let visSpecified = false;
        let isOverride = false;
        let isAsync = false;
        let isStatic = false;
        let obeyTok = null;

        while (true) {
          if (this.check('AT')) {
            decorators.push(this.parseDecorator(true));
          } else if (this.match('EXPOSED', 'INTIMATE', 'LOCKED')) {
            const vTok = this.previous();
            if (visSpecified) {
              this.report(vTok, 'LustSyntaxError: 접근 제어자는 멤버당 한 번만 지정할 수 있습니다.');
            }
            visibility = vTok.value;
            visSpecified = true;
          } else if (this.match('OBEY')) {
            isOverride = true;
            obeyTok = this.previous();
          } else if (this.match('CRAVE')) {
            isAsync = true;
          } else if (this.match('FREEUSE')) {
            isStatic = true;
          } else if (
            this.current().kind === 'IDENT' &&
            Object.prototype.hasOwnProperty.call(ROLE_MODIFIER_FOREIGN, this.current().value)
          ) {
            const fTok = this.match('IDENT');
            const rep = ROLE_MODIFIER_FOREIGN[fTok.value];
            this.report(
              fTok,
              `LustSyntaxError: role 멤버 수식어 '${fTok.value}'는 지원하지 않습니다. '${rep}'를 사용하세요.`,
              'foreign-keyword',
              { title: `'${rep}'로 변경`, replaceStart: fTok.start, replaceEnd: fTok.end, replaceText: rep }
            );
            if (rep === 'exposed' || rep === 'intimate' || rep === 'locked') {
              visibility = rep;
              visSpecified = true;
            } else if (rep === 'freeuse') {
              isStatic = true;
            } else if (rep === 'obey') {
              isOverride = true;
              obeyTok = fTok;
            } else if (rep === 'crave') {
              isAsync = true;
            }
          } else {
            break;
          }
        }

        const cur = this.current();
        const isForeignFieldDecl =
          cur.kind === 'IDENT' && (cur.value === 'let' || cur.value === 'var' || cur.value === 'const');
        const isForeignMethodDecl =
          cur.kind === 'IDENT' && (cur.value === 'def' || cur.value === 'function' || cur.value === 'fn');

        if (cur.kind === 'TOUCH' || cur.kind === 'CHASTITY' || isForeignFieldDecl) {
          if (decorators.length > 0 || isOverride || isAsync) {
            this.report(cur, 'LustSyntaxError: 데코레이터(@), obey, crave는 position 메서드 선언에만 붙일 수 있습니다.');
          }
          let vdecl;
          if (isForeignFieldDecl) {
            const rep = cur.value === 'const' ? 'chastity' : 'touch';
            this.report(
              cur,
              `LustSyntaxError: role 필드 선언에 '${cur.value}' 대신 '${rep}'를 사용하세요.`,
              'foreign-keyword',
              { title: `'${rep}'로 변경`, replaceStart: cur.start, replaceEnd: cur.end, replaceText: rep }
            );
            this.pos++;
            vdecl = this.parseVarDeclRest(cur, cur.value === 'const');
          } else {
            vdecl = this.parseVarDecl();
          }
          if (vdecl.type !== 'VarDecl') {
            this.reportSpan(vdecl.start, vdecl.end, 'LustSyntaxError: role 필드 선언에는 구조 분해를 사용할 수 없습니다.');
          } else {
            fields.push({
              ...vdecl,
              visibility,
              isStatic,
            });
          }
        } else if (cur.kind === 'POSITION' || isForeignMethodDecl) {
          if (isStatic && isOverride) {
            this.report(obeyTok || cur, 'LustSyntaxError: freeuse(정적) 메서드는 obey로 오버라이드할 수 없습니다.');
          }
          let pdecl;
          if (isForeignMethodDecl) {
            this.report(
              cur,
              `LustSyntaxError: role 메서드 선언에 '${cur.value}' 대신 'position'을 사용하세요.`,
              'foreign-keyword',
              { title: "'position'으로 변경", replaceStart: cur.start, replaceEnd: cur.end, replaceText: 'position' }
            );
            this.pos++;
            pdecl = this.parsePositionRest(cur, decorators);
          } else {
            pdecl = this.parsePosition(decorators);
          }
          if (isStatic && (pdecl.name === 'init' || pdecl.name === 'moan_as')) {
            this.report(
              pdecl.nameTok,
              `LustSyntaxError: 특수 메서드 '${pdecl.name}'는 freeuse(정적)로 선언할 수 없습니다.`
            );
          }
          methods.push({
            ...pdecl,
            visibility,
            isOverride,
            obeyTok,
            isAsync,
            isStatic,
          });
        } else {
          this.report(
            cur,
            `LustSyntaxError: role 본문에는 필드(touch/chastity) 또는 메서드(position)만 올 수 있습니다. (현재 토큰: '${cur.value}')`
          );
          this.synchronize(true);
        }
      } catch (err) {
        if (!(err instanceof ParseBailout)) throw err;
        this.synchronize(true);
      }
      if (this.pos === beforePos && !this.check('RBRACE') && !this.check('EOF')) {
        this.pos++;
      }
      this.skipSemicolons();
    }

    const closeTok = this.check('RBRACE') ? this.match('RBRACE') : null;
    if (!closeTok) {
      this.report(openTok, "LustSyntaxError: role 본문을 닫는 '}'가 필요합니다.");
    }
    return {
      type: 'RoleDecl',
      name: nameTok.value,
      nameTok,
      isDom,
      parentName,
      parentNameTok,
      contracts,
      fields,
      methods,
      start: startTok.start,
      end: closeTok ? closeTok.end : this.current().end,
      bodyStart: openTok.start,
      bodyEnd: closeTok ? closeTok.start : this.current().start,
      line: startTok.line,
    };
  }

  // --- Expressions (precedence order matching LustScript.py) ---

  parseExpression() {
    return this.parseTernary();
  }

  parseTernary() {
    const expr = this.parseNullish();
    if (this.match('QUESTION')) {
      const qTok = this.previous();
      const thenExpr = this.parseExpression();
      this.expect('COLON', "삼항 조건 표현식('?')에는 ':'가 필요합니다.");
      const elseExpr = this.parseTernary();
      return {
        type: 'TernaryExpr',
        condition: expr,
        thenExpr,
        elseExpr,
        start: expr.start,
        end: elseExpr.end,
        line: qTok.line,
      };
    }
    return expr;
  }

  parseNullish() {
    let expr = this.parseOr();
    while (this.match('QMARK_QMARK')) {
      const opTok = this.previous();
      const right = this.parseOr();
      expr = { type: 'BinaryExpr', op: '??', left: expr, right, start: expr.start, end: right.end, line: opTok.line };
    }
    return expr;
  }

  parseOr() {
    let expr = this.parseAnd();
    while (this.match('OR')) {
      const opTok = this.previous();
      const right = this.parseAnd();
      expr = { type: 'BinaryExpr', op: 'or', left: expr, right, start: expr.start, end: right.end, line: opTok.line };
    }
    return expr;
  }

  parseAnd() {
    let expr = this.parseBitOr();
    while (this.match('AND')) {
      const opTok = this.previous();
      const right = this.parseBitOr();
      expr = { type: 'BinaryExpr', op: 'and', left: expr, right, start: expr.start, end: right.end, line: opTok.line };
    }
    return expr;
  }

  parseBitOr() {
    let expr = this.parseBitXor();
    while (this.match('PIPE')) {
      const opTok = this.previous();
      const right = this.parseBitXor();
      expr = { type: 'BinaryExpr', op: '|', left: expr, right, start: expr.start, end: right.end, line: opTok.line };
    }
    return expr;
  }

  parseBitXor() {
    let expr = this.parseBitAnd();
    while (this.match('CARET')) {
      const opTok = this.previous();
      const right = this.parseBitAnd();
      expr = { type: 'BinaryExpr', op: '^', left: expr, right, start: expr.start, end: right.end, line: opTok.line };
    }
    return expr;
  }

  parseBitAnd() {
    let expr = this.parseEquality();
    while (this.match('AMP')) {
      const opTok = this.previous();
      const right = this.parseEquality();
      expr = { type: 'BinaryExpr', op: '&', left: expr, right, start: expr.start, end: right.end, line: opTok.line };
    }
    return expr;
  }

  parseEquality() {
    let expr = this.parseComparison();
    while (this.match('EQ', 'NEQ')) {
      const opTok = this.previous();
      const right = this.parseComparison();
      expr = { type: 'BinaryExpr', op: opTok.value, left: expr, right, start: expr.start, end: right.end, line: opTok.line };
    }
    return expr;
  }

  parseComparison() {
    let expr = this.parseRange();
    while (true) {
      if (this.match('LT', 'LTE', 'GT', 'GTE')) {
        const opTok = this.previous();
        const right = this.parseRange();
        expr = { type: 'BinaryExpr', op: opTok.value, left: expr, right, start: expr.start, end: right.end, line: opTok.line };
      } else if (this.match('FITS')) {
        const opTok = this.previous();
        const target = this.parsePostfix();
        expr = { type: 'FitsExpr', expr, target, start: expr.start, end: target.end, line: opTok.line };
      } else if (this.match('IN')) {
        const opTok = this.previous();
        const right = this.parseRange();
        expr = { type: 'BinaryExpr', op: 'in', left: expr, right, start: expr.start, end: right.end, line: opTok.line };
      } else if (this.check('NOT') && this.peekAt(1).kind === 'IN') {
        const opTok = this.current();
        this.pos += 2;
        const right = this.parseRange();
        expr = { type: 'BinaryExpr', op: 'not in', left: expr, right, start: expr.start, end: right.end, line: opTok.line };
      } else {
        break;
      }
    }
    return expr;
  }

  parseRange() {
    const expr = this.parseShift();
    if (this.match('EDGING', 'ALL_THE_WAY')) {
      const opTok = this.previous();
      const inclusive = opTok.kind === 'ALL_THE_WAY';
      const endExpr = this.parseShift();
      let stepExpr = null;
      if (this.match('PACE')) {
        stepExpr = this.parseShift();
      }
      return {
        type: 'RangeExpr',
        startExpr: expr,
        endExpr,
        stepExpr,
        inclusive,
        start: expr.start,
        end: (stepExpr || endExpr).end,
        line: opTok.line,
      };
    }
    return expr;
  }

  parseShift() {
    let expr = this.parseTerm();
    while (this.match('LSHIFT', 'RSHIFT')) {
      const opTok = this.previous();
      const right = this.parseTerm();
      expr = { type: 'BinaryExpr', op: opTok.value, left: expr, right, start: expr.start, end: right.end, line: opTok.line };
    }
    return expr;
  }

  parseTerm() {
    let expr = this.parseFactor();
    while (this.match('PLUS', 'MINUS')) {
      const opTok = this.previous();
      const right = this.parseFactor();
      expr = { type: 'BinaryExpr', op: opTok.value, left: expr, right, start: expr.start, end: right.end, line: opTok.line };
    }
    return expr;
  }

  parseFactor() {
    let expr = this.parseUnary();
    while (this.match('STAR', 'SLASH', 'TILDE_SLASH', 'PERCENT')) {
      const opTok = this.previous();
      const right = this.parseUnary();
      expr = { type: 'BinaryExpr', op: opTok.value, left: expr, right, start: expr.start, end: right.end, line: opTok.line };
    }
    return expr;
  }

  parseUnary() {
    if (this.match('NOT', 'MINUS', 'PLUS', 'TILDE')) {
      const opTok = this.previous();
      const operand = this.parseUnary();
      const op = opTok.kind === 'NOT' ? 'not' : opTok.value;
      return { type: 'UnaryExpr', op, operand, start: opTok.start, end: operand.end, line: opTok.line };
    }
    return this.parsePower();
  }

  parsePower() {
    const expr = this.parseCast();
    if (this.match('STAR_STAR')) {
      const opTok = this.previous();
      const right = this.parseUnary();
      return { type: 'BinaryExpr', op: '**', left: expr, right, start: expr.start, end: right.end, line: opTok.line };
    }
    return expr;
  }

  parseCast() {
    let expr = this.parsePostfix();
    while (this.match('ROLEPLAY_AS')) {
      const castTok = this.previous();
      const typeTok = this.expect('IDENT', '형변환 타입명(String, Number, Bool, Bytes, List, Set)이 필요합니다.');
      if (!VALID_CAST_TYPES.has(typeTok.value)) {
        this.report(
          typeTok,
          `LustTypeError: 알 수 없는 roleplay_as 대상 타입입니다: '${typeTok.value}' (String, Number, Bool, Bytes, List, Set만 지원).`
        );
      }
      expr = {
        type: 'CastExpr',
        expr,
        targetType: typeTok.value,
        typeTok,
        start: expr.start,
        end: typeTok.end,
        line: castTok.line,
      };
    }
    return expr;
  }

  parseCallArgs() {
    const args = [];
    let seenKw = false;
    if (!this.check('RPAREN')) {
      while (true) {
        if (this.check('RPAREN')) break;
        if (this.match('STAR_STAR')) {
          const spTok = this.previous();
          const spExpr = this.parseExpression();
          args.push({ type: 'KwSpreadArg', expr: spExpr, start: spTok.start, end: spExpr.end, line: spTok.line });
          seenKw = true;
        } else if (this.match('STAR')) {
          const starTok = this.previous();
          if (seenKw) {
            this.report(starTok, 'LustSyntaxError: 위치 스프레드(*)는 키워드 인자 뒤에 올 수 없습니다.');
          }
          const spExpr = this.parseExpression();
          args.push({ type: 'SpreadExpr', expr: spExpr, start: starTok.start, end: spExpr.end, line: starTok.line });
        } else if (this.check('IDENT') && this.peekAt(1).kind === 'ASSIGN') {
          const kTok = this.match('IDENT');
          this.pos++; // '='
          const valExpr = this.parseExpression();
          args.push({ type: 'KeywordArg', name: kTok.value, nameTok: kTok, value: valExpr, start: kTok.start, end: valExpr.end, line: kTok.line });
          seenKw = true;
        } else {
          if (seenKw) {
            this.report(this.current(), 'LustSyntaxError: 위치 인자는 키워드 인자 뒤에 올 수 없습니다.');
          }
          args.push(this.parseExpression());
        }
        if (!this.match('COMMA')) break;
      }
    }
    this.expect('RPAREN', "함수 호출을 닫는 ')'가 필요합니다.");
    return args;
  }

  parsePostfix() {
    let expr = this.parsePrimary();
    let optSteps = null;
    let optBase = null;
    let optStart = expr.start;
    let optLine = expr.line;

    while (true) {
      if (this.match('QDOT')) {
        const qTok = this.previous();
        if (optSteps === null) {
          optBase = expr;
          optSteps = [];
          optStart = expr.start;
          optLine = qTok.line;
        }
        if (this.match('LBRACKET')) {
          const index = this.parseExpression();
          const rbr = this.expect('RBRACKET', "옵셔널 인덱스 접근을 닫는 ']'가 필요합니다.");
          optSteps.push({ kind: 'index', optional: true, index, start: qTok.start, end: rbr.end, line: qTok.line });
        } else if (this.match('LPAREN')) {
          const args = this.parseCallArgs();
          const rparen = this.previous();
          optSteps.push({ kind: 'call', optional: true, args, start: qTok.start, end: rparen.end, line: qTok.line });
        } else {
          const attrTok = this.expect('IDENT', "옵셔널 체이닝('?.') 뒤에 속성 이름이 필요합니다.");
          optSteps.push({ kind: 'member', optional: true, attr: attrTok.value, attrTok, start: qTok.start, end: attrTok.end, line: attrTok.line });
        }
      } else if (this.match('DOT')) {
        const attrTok = this.expect('IDENT', '속성 또는 메서드 이름이 필요합니다.');
        if (optSteps !== null) {
          optSteps.push({ kind: 'member', optional: false, attr: attrTok.value, attrTok, start: attrTok.start, end: attrTok.end, line: attrTok.line });
        } else {
          expr = {
            type: 'MemberExpr',
            obj: expr,
            attr: attrTok.value,
            attrTok,
            start: expr.start,
            end: attrTok.end,
            line: attrTok.line,
          };
        }
      } else if (this.check('LPAREN') && this.current().line === this.previous().line) {
        const lparen = this.match('LPAREN');
        const args = this.parseCallArgs();
        const rparen = this.previous();
        if (optSteps !== null) {
          optSteps.push({ kind: 'call', optional: false, args, start: lparen.start, end: rparen.end, line: lparen.line });
        } else {
          expr = {
            type: 'CallExpr',
            callee: expr,
            args,
            start: expr.start,
            end: rparen.end,
            line: lparen.line,
          };
        }
      } else if (this.check('LBRACKET') && this.current().line === this.previous().line) {
        const lbr = this.match('LBRACKET');
        const index = this.parseExpression();
        const rbr = this.expect('RBRACKET', "인덱스 접근을 닫는 ']'가 필요합니다.");
        if (optSteps !== null) {
          optSteps.push({ kind: 'index', optional: false, index, start: lbr.start, end: rbr.end, line: lbr.line });
        } else {
          expr = {
            type: 'IndexExpr',
            obj: expr,
            index,
            start: expr.start,
            end: rbr.end,
            line: lbr.line,
          };
        }
      } else {
        break;
      }
    }
    if (optSteps !== null) {
      const last = optSteps[optSteps.length - 1];
      return {
        type: 'OptionalChainExpr',
        base: optBase,
        steps: optSteps,
        start: optStart,
        end: last ? last.end : optBase.end,
        line: optLine,
      };
    }
    return expr;
  }

  parseDict() {
    const tok = this.expect('LBRACE', "딕셔너리를 여는 '{'가 필요합니다.");
    const entries = [];
    if (!this.check('RBRACE')) {
      while (true) {
        if (this.check('RBRACE')) break;
        if (this.match('STAR_STAR')) {
          const spTok = this.previous();
          const spExpr = this.parseExpression();
          entries.push({ type: 'DictSpread', expr: spExpr, start: spTok.start, end: spExpr.end, line: spTok.line });
        } else {
          const key = this.parseExpression();
          this.expect('COLON', "딕셔너리 키 뒤에 ':'가 필요합니다.");
          const value = this.parseExpression();
          entries.push({ type: 'DictPair', key, value });
        }
        if (!this.match('COMMA')) break;
      }
    }
    const closeTok = this.expect('RBRACE', "딕셔너리를 닫는 '}'가 필요합니다.");
    return { type: 'DictExpr', entries, start: tok.start, end: closeTok.end, line: tok.line };
  }

  parsePrimary() {
    const tok = this.current();

    if (this.match('NUMBER')) {
      return { type: 'LiteralExpr', valueType: 'Number', value: tok.value, start: tok.start, end: tok.end, line: tok.line };
    }
    if (this.match('STRING')) {
      return { type: 'LiteralExpr', valueType: 'String', value: tok.value, start: tok.start, end: tok.end, line: tok.line };
    }
    if (this.match('BYTES')) {
      return { type: 'LiteralExpr', valueType: 'Bytes', value: tok.value, start: tok.start, end: tok.end, line: tok.line };
    }
    if (this.match('MOAN_STRING')) {
      const exprNodes = [];
      for (const part of tok.value) {
        if (!part.isExpr) continue;
        const { exprSrc } = splitMoanExprAndSpec(part.content);
        const subLex = tokenize(exprSrc, part.start, part.line);
        for (const d of subLex.diagnostics) {
          if (this.diagnostics.length < MAX_DIAGNOSTICS) this.diagnostics.push(d);
        }
        const subParser = new Parser(subLex.tokens, this.diagnostics, this.knownTabooNames);
        try {
          const subExpr = subParser.parseExpression();
          exprNodes.push(subExpr);
          if (!subParser.check('EOF')) {
            subParser.report(
              subParser.current(),
              "LustSyntaxError: moan-string 보간('{...}') 안에는 단일 표현식만 넣을 수 있습니다."
            );
          }
        } catch (err) {
          if (!(err instanceof ParseBailout)) throw err;
        }
      }
      return {
        type: 'MoanStringExpr',
        exprNodes,
        start: tok.start,
        end: tok.end,
        line: tok.line,
      };
    }
    if (this.match('HARD')) {
      return { type: 'LiteralExpr', valueType: 'Bool', value: true, start: tok.start, end: tok.end, line: tok.line };
    }
    if (this.match('SOFT')) {
      return { type: 'LiteralExpr', valueType: 'Bool', value: false, start: tok.start, end: tok.end, line: tok.line };
    }
    if (this.match('DRY')) {
      return { type: 'LiteralExpr', valueType: 'dry', value: null, start: tok.start, end: tok.end, line: tok.line };
    }

    if (this.match('LEASH')) {
      this.expect('LPAREN', "leash 뒤에는 '('가 필요합니다.");
      const target = this.parsePostfix();
      if (target.type !== 'VarExpr' && target.type !== 'MemberExpr') {
        this.reportSpan(
          target.start,
          target.end,
          'LustSyntaxError: leash() 안에는 변수 이름 또는 객체 필드(obj.field)만 올 수 있습니다.'
        );
      }
      const closeTok = this.expect('RPAREN', "leash()를 닫는 ')'가 필요합니다.");
      return { type: 'LeashExpr', target, start: tok.start, end: closeTok.end, line: tok.line };
    }

    if (this.match('KNEEL')) {
      const target = this.parsePostfix();
      return { type: 'KneelExpr', target, start: tok.start, end: target.end, line: tok.line };
    }

    if (this.match('YANK')) {
      this.expect('LPAREN', "yank 뒤에는 '('가 필요합니다.");
      const ptrExpr = this.parseExpression();
      const closeTok = this.expect('RPAREN', "yank()를 닫는 ')'가 필요합니다.");
      return { type: 'YankExpr', ptrExpr, start: tok.start, end: closeTok.end, line: tok.line };
    }

    if (this.match('ONE_NIGHT')) {
      const params = this.parseParams();
      this.expect('ARROW', "one_night 매개변수 뒤에 '->'가 필요합니다.");
      if (this.check('LBRACE') && !this.looksLikeDictLiteral()) {
        const savedLoopDepth = this.loopDepth;
        this.loopDepth = 0;
        this.funcDepth++;
        let body;
        try {
          body = this.parseBlock();
        } finally {
          this.funcDepth--;
          this.loopDepth = savedLoopDepth;
        }
        return { type: 'OneNightExpr', params, body, isBlock: true, start: tok.start, end: body.end, line: tok.line };
      }
      const body = this.parseExpression();
      return { type: 'OneNightExpr', params, body, isBlock: false, start: tok.start, end: body.end, line: tok.line };
    }

    // Foreign expression keywords: await expr / lambda ...
    if (tok.kind === 'IDENT' && tok.value === 'await' && this.isForeignArgOnSameLine(tok, this.peekAt(1))) {
      this.report(
        tok,
        "LustSyntaxError: LustScript에는 'await' 키워드가 없습니다. 비동기 대기는 'kneel'을 사용하세요.",
        'foreign-keyword',
        { title: "'kneel'로 변경", replaceStart: tok.start, replaceEnd: tok.end, replaceText: 'kneel' }
      );
      this.pos++;
      const target = this.parsePostfix();
      return { type: 'KneelExpr', target, start: tok.start, end: target.end, line: tok.line };
    }

    if (
      tok.kind === 'IDENT' &&
      tok.value === 'lambda' &&
      this.peekAt(1).line === tok.line &&
      (this.peekAt(1).kind === 'IDENT' || this.peekAt(1).kind === 'COLON')
    ) {
      this.report(
        tok,
        "LustSyntaxError: 파이썬 'lambda'는 지원하지 않습니다. 익명 함수는 'one_night(x) -> expr'를 사용하세요.",
        'foreign-keyword'
      );
      throw new ParseBailout();
    }

    if (this.check('LBRACE')) {
      return this.parseDict();
    }

    if (this.match('LBRACKET')) {
      const elements = [];
      if (!this.check('RBRACKET')) {
        while (true) {
          if (this.check('RBRACKET')) break;
          if (this.match('STAR')) {
            const starTok = this.previous();
            const spExpr = this.parseExpression();
            elements.push({ type: 'SpreadExpr', expr: spExpr, start: starTok.start, end: spExpr.end, line: starTok.line });
          } else {
            elements.push(this.parseExpression());
          }
          if (!this.match('COMMA')) break;
        }
      }
      const closeTok = this.expect('RBRACKET', "리스트를 닫는 ']'가 필요합니다.");
      return { type: 'ListExpr', elements, start: tok.start, end: closeTok.end, line: tok.line };
    }

    if (this.match('LPAREN')) {
      const expr = this.parseExpression();
      const closeTok = this.expect('RPAREN', "괄호를 닫는 ')'가 필요합니다.");
      return { type: 'ParenExpr', expr, start: tok.start, end: closeTok.end, line: tok.line };
    }

    if (this.match('IDENT')) {
      return { type: 'VarExpr', name: tok.value, start: tok.start, end: tok.end, line: tok.line };
    }

    if (tok.kind === 'HARDER' || tok.kind === 'GENTLER') {
      this.report(
        tok,
        `LustSyntaxError: '${tok.value}'는 대상과 반드시 같은 줄에 이어 써야 합니다.`
      );
      throw new ParseBailout();
    }

    const tokDesc = tok.kind === 'EOF' ? '파일 끝(EOF)' : `'${tok.value}'`;
    this.report(tok, `LustSyntaxError: 예상치 못한 토큰입니다: ${tokDesc}`);
    throw new ParseBailout();
  }
}

function parseLustScript(source) {
  const { tokens, diagnostics } = tokenize(source, 0, 1);
  const parser = new Parser(tokens, diagnostics);
  const ast = parser.parse();
  return { ast, tokens, diagnostics };
}

module.exports = {
  tokenize,
  parseLustScript,
};
