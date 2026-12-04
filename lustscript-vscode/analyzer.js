'use strict';

const {
  BUILTINS,
  METHODS_BY_TYPE,
  STDLIB,
  FORBIDDEN_METHODS,
  FORBIDDEN_BUILTINS,
} = require('./languageData');

class LineIndex {
  constructor(text) {
    this.text = text;
    this.lineStarts = [0];
    for (let i = 0; i < text.length; i++) {
      if (text.charCodeAt(i) === 10) {
        this.lineStarts.push(i + 1);
      }
    }
  }

  positionAt(offset) {
    const clamped = Math.max(0, Math.min(offset, this.text.length));
    let lo = 0;
    let hi = this.lineStarts.length - 1;
    while (lo <= hi) {
      const mid = (lo + hi) >> 1;
      if (this.lineStarts[mid] <= clamped) {
        lo = mid + 1;
      } else {
        hi = mid - 1;
      }
    }
    const line = Math.max(0, hi);
    return { line, character: clamped - this.lineStarts[line] };
  }

  offsetAt(line, character) {
    const clampedLine = Math.max(0, Math.min(line, this.lineStarts.length - 1));
    const lineStart = this.lineStarts[clampedLine];
    const nextStart =
      clampedLine + 1 < this.lineStarts.length ? this.lineStarts[clampedLine + 1] : this.text.length;
    return Math.min(lineStart + Math.max(0, character), nextStart);
  }
}

/**
 * Masks comments (//, block) and string interiors with spaces while keeping
 * exact character offsets, newlines, and string delimiters (" / ').
 * For moan-strings (m"..." / m'...'), literal parts are masked while `{expr}`
 * interpolation bodies stay visible for IntelliSense & diagnostics (with braces masked
 * so brace matching is unaffected).
 */
function maskCode(text) {
  const chars = new Array(text.length);
  const stringRanges = [];
  const commentRanges = [];
  let i = 0;

  function scanPlainString(startIdx, maskDelimitersWithSpace) {
    const quote = text[startIdx];
    const start = startIdx;
    chars[startIdx] = maskDelimitersWithSpace ? ' ' : quote;
    let idx = startIdx + 1;
    let rawContent = '';
    while (idx < text.length) {
      const c = text[idx];
      if (c === '\\' && idx + 1 < text.length) {
        rawContent += c + text[idx + 1];
        chars[idx] = ' ';
        chars[idx + 1] = text[idx + 1] === '\n' || text[idx + 1] === '\r' ? text[idx + 1] : ' ';
        idx += 2;
        continue;
      }
      if (c === quote) {
        chars[idx] = maskDelimitersWithSpace ? ' ' : quote;
        idx++;
        break;
      }
      rawContent += c;
      chars[idx] = c === '\n' || c === '\r' ? c : ' ';
      idx++;
    }
    stringRanges.push({ start, end: idx, quote, content: rawContent });
    return idx;
  }

  function scanMoanString(startIdx, outerQuote) {
    const quote = text[startIdx + 1];
    const maskSelfQuotes = outerQuote !== null && quote === outerQuote;
    chars[startIdx] = maskSelfQuotes ? ' ' : 'm';
    chars[startIdx + 1] = maskSelfQuotes ? ' ' : quote;
    let idx = startIdx + 2;
    let segStart = startIdx + 1;
    let segContent = '';

    while (idx < text.length) {
      const c = text[idx];
      const nxt = text[idx + 1];
      if (c === '\\' && idx + 1 < text.length) {
        if (nxt === 'u' && text[idx + 2] === '{') {
          segContent += '\\u{';
          chars[idx] = ' ';
          chars[idx + 1] = ' ';
          chars[idx + 2] = ' ';
          idx += 3;
          while (idx < text.length && text[idx] !== '}' && text[idx] !== quote) {
            segContent += text[idx];
            chars[idx] = text[idx] === '\n' || text[idx] === '\r' ? text[idx] : ' ';
            idx++;
          }
          if (idx < text.length && text[idx] === '}') {
            segContent += '}';
            chars[idx] = ' ';
            idx++;
          }
          continue;
        }
        segContent += c + nxt;
        chars[idx] = ' ';
        chars[idx + 1] = nxt === '\n' || nxt === '\r' ? nxt : ' ';
        idx += 2;
        continue;
      }
      if (c === quote) {
        chars[idx] = maskSelfQuotes ? ' ' : quote;
        idx++;
        stringRanges.push({ start: segStart, end: idx, quote, content: segContent });
        return idx;
      }
      if (c === '{' && nxt === '{') {
        segContent += '{{';
        chars[idx] = ' ';
        chars[idx + 1] = ' ';
        idx += 2;
        continue;
      }
      if (c === '}' && nxt === '}') {
        segContent += '}}';
        chars[idx] = ' ';
        chars[idx + 1] = ' ';
        idx += 2;
        continue;
      }
      if (c === '{') {
        stringRanges.push({ start: segStart, end: idx, quote, content: segContent });
        chars[idx] = ' ';
        idx++;
        let depth = 1;
        const activeOuter = outerQuote || quote;
        while (idx < text.length && depth > 0) {
          const ic = text[idx];
          const inxt = text[idx + 1];
          const prev = idx > 0 ? text[idx - 1] : '';
          if (ic === '/' && inxt === '*') {
            const cStart = idx;
            chars[idx] = ' ';
            chars[idx + 1] = ' ';
            idx += 2;
            while (idx < text.length) {
              if (text[idx] === '*' && text[idx + 1] === '/') {
                chars[idx] = ' ';
                chars[idx + 1] = ' ';
                idx += 2;
                break;
              }
              chars[idx] = text[idx] === '\n' || text[idx] === '\r' ? text[idx] : ' ';
              idx++;
            }
            commentRanges.push({ start: cStart, end: idx });
            continue;
          }
          if (ic === '/' && inxt === '/') {
            const cStart = idx;
            while (idx < text.length && text[idx] !== '\n' && text[idx] !== '\r') {
              chars[idx] = ' ';
              idx++;
            }
            commentRanges.push({ start: cStart, end: idx });
            continue;
          }
          if (ic === 'm' && (inxt === '"' || inxt === "'") && !/[A-Za-z0-9_]/.test(prev)) {
            idx = scanMoanString(idx, activeOuter);
            continue;
          }
          if (ic === '"' || ic === "'") {
            idx = scanPlainString(idx, ic === activeOuter);
            continue;
          }
          if (ic === '{') {
            depth++;
            chars[idx] = ' ';
            idx++;
            continue;
          }
          if (ic === '}') {
            depth--;
            chars[idx] = ' ';
            idx++;
            continue;
          }
          chars[idx] = ic;
          idx++;
        }
        segStart = idx;
        segContent = '';
        continue;
      }
      segContent += c;
      chars[idx] = c === '\n' || c === '\r' ? c : ' ';
      idx++;
    }
    stringRanges.push({ start: segStart, end: idx, quote, content: segContent });
    return idx;
  }

  while (i < text.length) {
    const ch = text[i];
    const next = text[i + 1];

    // Block comment /* ... */
    if (ch === '/' && next === '*') {
      const start = i;
      chars[i] = ' ';
      chars[i + 1] = ' ';
      i += 2;
      while (i < text.length) {
        if (text[i] === '*' && text[i + 1] === '/') {
          chars[i] = ' ';
          chars[i + 1] = ' ';
          i += 2;
          break;
        }
        chars[i] = text[i] === '\n' || text[i] === '\r' ? text[i] : ' ';
        i++;
      }
      commentRanges.push({ start, end: i });
      continue;
    }

    // Line comment // ...
    if (ch === '/' && next === '/') {
      const start = i;
      while (i < text.length && text[i] !== '\n' && text[i] !== '\r') {
        chars[i] = ' ';
        i++;
      }
      commentRanges.push({ start, end: i });
      continue;
    }

    // Moan-string literal m"..." or m'...'
    const prevCh = i > 0 ? text[i - 1] : '';
    if (ch === 'm' && (next === '"' || next === "'") && !/[A-Za-z0-9_]/.test(prevCh)) {
      i = scanMoanString(i, null);
      continue;
    }

    // Plain string literal "..." or '...'
    if (ch === '"' || ch === "'") {
      i = scanPlainString(i, false);
      continue;
    }

    chars[i] = ch;
    i++;
  }

  return {
    masked: chars.join(''),
    stringRanges,
    commentRanges,
  };
}

function buildBraceMap(masked) {
  const openToClose = new Map();
  const closeToOpen = new Map();
  const blocks = [];
  const stack = [];

  for (let i = 0; i < masked.length; i++) {
    const ch = masked[i];
    if (ch === '{') {
      const block = {
        start: i,
        end: masked.length,
        depth: stack.length + 1,
        parent: stack.length > 0 ? stack[stack.length - 1] : null,
      };
      stack.push(block);
      blocks.push(block);
    } else if (ch === '}' && stack.length > 0) {
      const block = stack.pop();
      block.end = i;
      openToClose.set(block.start, i);
      closeToOpen.set(i, block.start);
    }
  }

  return { openToClose, closeToOpen, blocks };
}

function findEnclosingBlock(blocks, offset) {
  let best = null;
  for (const b of blocks) {
    if (b.start < offset && offset < b.end) {
      if (!best || b.depth > best.depth) {
        best = b;
      }
    }
  }
  return best;
}

function isInRanges(ranges, offset, strictInside) {
  for (const r of ranges) {
    if (strictInside) {
      if (offset > r.start && offset < r.end) return r;
    } else {
      if (offset >= r.start && offset < r.end) return r;
    }
  }
  return null;
}

function defaultModuleAlias(modulePath) {
  if (STDLIB[modulePath]) {
    return STDLIB[modulePath].defaultAlias;
  }
  const normalized = modulePath.replace(/\\/g, '/');
  const base = normalized.split('/').pop() || '';
  const stem = base.endsWith('.ah') ? base.slice(0, -3) : base;
  return /^[A-Za-z_][A-Za-z0-9_]*$/.test(stem) ? stem : null;
}

function splitTopLevelCommas(raw) {
  const parts = [];
  let cur = '';
  let paren = 0;
  let bracket = 0;
  let brace = 0;
  for (let i = 0; i < raw.length; i++) {
    const ch = raw[i];
    if (ch === '(') paren++;
    else if (ch === ')') paren = Math.max(0, paren - 1);
    else if (ch === '[') bracket++;
    else if (ch === ']') bracket = Math.max(0, bracket - 1);
    else if (ch === '{') brace++;
    else if (ch === '}') brace = Math.max(0, brace - 1);
    else if (ch === ',' && paren === 0 && bracket === 0 && brace === 0) {
      parts.push(cur);
      cur = '';
      continue;
    }
    cur += ch;
  }
  if (cur.trim()) parts.push(cur);
  return parts;
}

function parseParams(rawParams) {
  if (!rawParams || !rawParams.trim()) return [];
  const names = [];
  for (const seg of splitTopLevelCommas(rawParams)) {
    const trimmed = seg.trim();
    if (!trimmed) continue;
    const m = trimmed.match(/^\*?\s*([A-Za-z_][A-Za-z0-9_]*)/);
    if (m) names.push(m[1]);
  }
  return names;
}

function isValidIdent(s) {
  return /^[A-Za-z_][A-Za-z0-9_]*$/.test(s);
}

/**
 * Extracts expression immediately before a '.' at dotOffset in masked/original text.
 */
function extractReceiverExpression(text, masked, dotOffset) {
  let i = dotOffset - 1;
  while (i >= 0 && /\s/.test(masked[i])) i--;
  if (i < 0) return '';

  let paren = 0;
  let bracket = 0;
  const end = i + 1;

  while (i >= 0) {
    const ch = masked[i];
    if (ch === ')') {
      paren++;
      i--;
      continue;
    }
    if (ch === '(') {
      if (paren === 0) break;
      paren--;
      i--;
      continue;
    }
    if (ch === ']') {
      bracket++;
      i--;
      continue;
    }
    if (ch === '[') {
      if (bracket === 0) break;
      bracket--;
      i--;
      continue;
    }
    if (paren > 0 || bracket > 0) {
      i--;
      continue;
    }
    if (ch === '"' || ch === "'") {
      // Jump to opening quote of string literal
      const q = ch;
      i--;
      while (i >= 0 && masked[i] !== q) i--;
      i--;
      continue;
    }
    if (ch === '}') {
      // Could be dict literal {...}
      let brace = 1;
      i--;
      while (i >= 0 && brace > 0) {
        if (masked[i] === '}') brace++;
        else if (masked[i] === '{') brace--;
        i--;
      }
      continue;
    }
    if (/[A-Za-z0-9_.]/.test(ch)) {
      i--;
      continue;
    }
    break;
  }

  return text.slice(i + 1, end).trim();
}

function stripOuterParens(expr) {
  let s = expr.trim();
  while (s.startsWith('(') && s.endsWith(')')) {
    let depth = 0;
    let balanced = true;
    for (let i = 0; i < s.length - 1; i++) {
      if (s[i] === '(') depth++;
      else if (s[i] === ')') depth--;
      if (depth === 0) {
        balanced = false;
        break;
      }
    }
    if (!balanced) break;
    s = s.slice(1, -1).trim();
  }
  return s;
}

function splitLastMemberChain(expr) {
  let paren = 0;
  let bracket = 0;
  let brace = 0;
  let inQuote = null;

  for (let i = expr.length - 1; i >= 0; i--) {
    const ch = expr[i];
    if (inQuote) {
      if (ch === inQuote && expr[i - 1] !== '\\') inQuote = null;
      continue;
    }
    if (ch === '"' || ch === "'") {
      inQuote = ch;
      continue;
    }
    if (ch === ')') paren++;
    else if (ch === '(') paren--;
    else if (ch === ']') bracket++;
    else if (ch === '[') bracket--;
    else if (ch === '}') brace++;
    else if (ch === '{') brace--;
    else if (ch === '.' && paren === 0 && bracket === 0 && brace === 0) {
      return {
        base: expr.slice(0, i).trim(),
        member: expr.slice(i + 1).trim(),
      };
    }
  }
  return null;
}

function inferMethodReturnType(baseType, methodName, docInfo) {
  if (baseType && baseType.startsWith('module:')) {
    const modPath = baseType.slice('module:'.length);
    if (STDLIB[modPath]) {
      const m = STDLIB[modPath].members.find((x) => x.label === methodName);
      return m && m.returnType ? m.returnType : null;
    }
    return null;
  }
  if (baseType && (baseType.startsWith('role:') || baseType.startsWith('role-static:'))) {
    const roleName = baseType.slice(baseType.indexOf(':') + 1);
    const role = docInfo && docInfo.rolesByName.get(roleName);
    if (role) {
      const m = role.methods.find((x) => x.name === methodName);
      if (m && m.isAsync) return 'Promise';
      const f = role.fields.find((x) => x.name === methodName);
      if (f && f.inferredType) return f.inferredType;
    }
    return null;
  }
  const selfPreserving = new Set(['collar', 'uncollar', 'spoil', 'peel', 'cleanse', 'tame', 'flip']);
  if (baseType && METHODS_BY_TYPE[baseType]) {
    const m = METHODS_BY_TYPE[baseType].find((x) => x.label === methodName);
    if (m) return m.returnType || (selfPreserving.has(methodName) ? baseType : null);
  }
  // Methods with unique well-known return types even when base is unknown
  if (selfPreserving.has(methodName) && baseType) return baseType;

  const ambiguous = new Set(['finish']);
  for (const typeName of Object.keys(METHODS_BY_TYPE)) {
    const m = METHODS_BY_TYPE[typeName].find((x) => x.label === methodName);
    if (m && m.returnType && !selfPreserving.has(methodName) && !ambiguous.has(methodName)) {
      return m.returnType;
    }
  }
  return null;
}

function isTopLevelRangeExpr(expr) {
  let paren = 0;
  let bracket = 0;
  let brace = 0;
  let inQuote = null;
  let topLevel = '';

  for (let i = 0; i < expr.length; i++) {
    const ch = expr[i];
    if (inQuote) {
      if (ch === '\\') {
        i++;
        continue;
      }
      if (ch === inQuote) inQuote = null;
      continue;
    }
    if (ch === '"' || ch === "'") {
      inQuote = ch;
      continue;
    }
    if (ch === '(') {
      paren++;
      continue;
    }
    if (ch === ')') {
      paren = Math.max(0, paren - 1);
      continue;
    }
    if (ch === '[') {
      bracket++;
      continue;
    }
    if (ch === ']') {
      bracket = Math.max(0, bracket - 1);
      continue;
    }
    if (ch === '{') {
      brace++;
      continue;
    }
    if (ch === '}') {
      brace = Math.max(0, brace - 1);
      continue;
    }
    if (paren === 0 && bracket === 0 && brace === 0) {
      topLevel += ch;
    }
  }

  if (!/\b(edging|all_the_way)\b/.test(topLevel)) return false;
  if (/(==|!=|<=|>=|<|>)|\b(and|or)\b/.test(topLevel)) return false;
  return true;
}

function inferExpressionType(rawExpr, docInfo, offset, depth = 0) {
  if (!rawExpr || depth > 6) return null;
  const expr = stripOuterParens(rawExpr);
  if (!expr) return null;

  // Explicit cast: ... roleplay_as String|Number|Bool|List
  const castMatch = expr.match(/\broleplay_as\s+(String|Number|Bool|List)\s*$/);
  if (castMatch) return castMatch[1];

  // Runtime type/role/contract check: ... fits Target -> Bool
  if (/\bfits\s+[A-Za-z_][A-Za-z0-9_.]*\s*$/.test(expr)) return 'Bool';

  // Range expression: start edging end [pace step] | start all_the_way end [pace step] -> List
  if (isTopLevelRangeExpr(expr)) return 'List';

  // Literals (including Moan-strings m"..." / m'...')
  if (
    ((expr.startsWith('"') || expr.startsWith('m"')) && expr.endsWith('"')) ||
    ((expr.startsWith("'") || expr.startsWith("m'")) && expr.endsWith("'"))
  ) {
    return 'String';
  }
  if (expr.startsWith('[') && expr.endsWith(']')) return 'List';
  if (expr.startsWith('{') && expr.endsWith('}')) return 'Dict';
  if (
    /^[+-]?(?:0[xX][0-9A-Fa-f_]+|0[bB][01_]+|0[oO][0-7_]+|\d[\d_]*(?:\.\d[\d_]*)?(?:[eE][+-]?\d[\d_]*)?)$/.test(
      expr
    )
  ) {
    return 'Number';
  }
  if (expr === 'hard' || expr === 'soft') return 'Bool';
  if (expr === 'dry') return 'dry';

  // kneel [p1, p2] -> List
  if (/^kneel\s+\[/.test(expr)) return 'List';

  // Member chain: base.method(...) or base.prop
  const chain = splitLastMemberChain(expr);
  if (chain && chain.base && chain.member) {
    const baseType = inferExpressionType(chain.base, docInfo, offset, depth + 1);
    const callMatch = chain.member.match(/^([A-Za-z_][A-Za-z0-9_]*)\s*\(.*\)$/s);
    if (callMatch) {
      return inferMethodReturnType(baseType, callMatch[1], docInfo);
    }
    if (isValidIdent(chain.member)) {
      return inferMethodReturnType(baseType, chain.member, docInfo);
    }
  }

  // Direct function / constructor call: fn(...)
  const callMatch = expr.match(/^([A-Za-z_][A-Za-z0-9_]*)\s*\([\s\S]*\)$/);
  if (callMatch) {
    const fnName = callMatch[1];
    if (BUILTINS[fnName] && BUILTINS[fnName].returnType) {
      return BUILTINS[fnName].returnType;
    }
    if (docInfo) {
      if (docInfo.rolesByName.has(fnName)) {
        return `role:${fnName}`;
      }
      const fn = docInfo.functions.find((f) => f.name === fnName);
      if (fn && fn.isAsync) return 'Promise';
    }
    return null;
  }

  // self / master inside a role
  if (expr === 'self' && docInfo) {
    const role = findEnclosingRole(docInfo, offset);
    return role ? `role:${role.name}` : null;
  }
  if (expr === 'master' && docInfo) {
    const role = findEnclosingRole(docInfo, offset);
    return role && role.parentName ? `master:${role.parentName}` : null;
  }

  // Identifier lookup (imports, roles for static access, visible variables)
  if (isValidIdent(expr) && docInfo) {
    const imp = docInfo.imports.find((im) => im.alias === expr && !im.isFromImport);
    if (imp) return `module:${imp.modulePath}`;

    if (docInfo.rolesByName.has(expr)) {
      return `role-static:${expr}`;
    }

    const visibleVar = resolveVariableAt(docInfo, expr, offset);
    if (visibleVar && visibleVar.inferredType) {
      return visibleVar.inferredType;
    }
  }

  return null;
}

function findEnclosingRole(docInfo, offset) {
  for (const r of docInfo.roles) {
    if (r.bodyStart < offset && offset < r.bodyEnd) {
      return r;
    }
  }
  return null;
}

function resolveVariableAt(docInfo, name, offset) {
  let best = null;
  for (const v of docInfo.variables) {
    if (v.name !== name) continue;
    if (v.start <= offset && offset <= v.scopeEnd && v.scopeStart <= offset) {
      if (!best || v.scopeStart >= best.scopeStart || v.start > best.start) {
        best = v;
      }
    }
  }
  return best;
}

/**
 * Resolves all roles in the inheritance chain (child -> parent -> ...),
 * respecting `locked` isolation.
 */
function getRoleMembers(docInfo, roleName, accessMode) {
  // accessMode: 'self' (all own + non-locked ancestors), 'master' (non-locked instance from roleName & ancestors),
  // 'external' (exposed instance + freeuse static), 'static' (freeuse static only)
  const fields = [];
  const methods = [];
  const seenFields = new Set();
  const seenMethods = new Set();

  let currentName = roleName;
  let isOwner = accessMode === 'self';
  const visited = new Set();

  while (currentName && !visited.has(currentName)) {
    visited.add(currentName);
    const role = docInfo.rolesByName.get(currentName);
    if (!role) break;

    for (const f of role.fields) {
      if (accessMode === 'static' && !f.isStatic) continue;
      if (accessMode === 'master' && f.isStatic) continue;
      if (seenFields.has(f.name)) continue;
      if ((accessMode === 'external' || accessMode === 'static') && f.visibility !== 'exposed') continue;
      if (!isOwner && f.visibility === 'locked') continue;
      seenFields.add(f.name);
      fields.push({ ...f, declaredIn: role.name });
    }

    for (const m of role.methods) {
      if (m.name === 'init' && accessMode !== 'master') continue;
      if (accessMode === 'static' && !m.isStatic) continue;
      if (accessMode === 'master' && m.isStatic) continue;
      if (seenMethods.has(m.name)) continue;
      if ((accessMode === 'external' || accessMode === 'static') && m.visibility !== 'exposed') continue;
      if (!isOwner && m.visibility === 'locked') continue;
      seenMethods.add(m.name);
      methods.push({ ...m, declaredIn: role.name });
    }

    currentName = role.parentName;
    isOwner = false;
  }

  return { fields, methods };
}

/**
 * Finds the effective `init` constructor method along the inheritance chain (child -> parent).
 */
function findRoleInit(docInfo, roleName) {
  let currentName = roleName;
  const visited = new Set();
  while (currentName && !visited.has(currentName)) {
    visited.add(currentName);
    const role = docInfo.rolesByName.get(currentName);
    if (!role) break;
    const initM = role.methods.find((m) => m.name === 'init' && !m.isStatic);
    if (initM) {
      return { ...initM, declaredIn: role.name };
    }
    currentName = role.parentName;
  }
  return null;
}

/**
 * Returns the ordered mutable instance `touch` fields used by the auto-constructor
 * when no explicit `init` method is defined in the lineage.
 */
function getAutoConstructorParams(docInfo, roleName) {
  const chain = [];
  let currentName = roleName;
  const visited = new Set();
  while (currentName && !visited.has(currentName)) {
    visited.add(currentName);
    const role = docInfo.rolesByName.get(currentName);
    if (!role) break;
    chain.push(role);
    currentName = role.parentName;
  }
  chain.reverse();

  const entries = [];
  for (const role of chain) {
    for (const f of role.fields) {
      if (f.isStatic) continue;
      const ownerKey = f.visibility === 'locked' ? role.name : null;
      const existingIdx = entries.findIndex((e) => e.ownerKey === ownerKey && e.name === f.name);
      if (f.isConst) {
        if (existingIdx !== -1) entries.splice(existingIdx, 1);
      } else {
        const entry = {
          ownerKey,
          name: f.name,
          declaredIn: role.name,
          visibility: f.visibility,
          hasInit: f.hasInit,
          initExpr: f.initExpr,
        };
        if (existingIdx !== -1) {
          entries[existingIdx] = entry;
        } else {
          entries.push(entry);
        }
      }
    }
  }
  return entries;
}

function isRoleLineageComplete(docInfo, roleName) {
  let currentName = roleName;
  const visited = new Set();
  while (currentName && !visited.has(currentName)) {
    visited.add(currentName);
    const role = docInfo.rolesByName.get(currentName);
    if (!role) return false;
    currentName = role.parentName;
  }
  return true;
}

function findForeignLockedField(docInfo, roleName, fieldName) {
  const startRole = docInfo.rolesByName.get(roleName);
  if (!startRole) return null;
  let currentName = startRole.parentName;
  const visited = new Set([roleName]);
  while (currentName && !visited.has(currentName)) {
    visited.add(currentName);
    const role = docInfo.rolesByName.get(currentName);
    if (!role) break;
    const lockedF = role.fields.find((f) => f.name === fieldName && f.visibility === 'locked');
    if (lockedF) {
      return { ...lockedF, declaredIn: role.name };
    }
    currentName = role.parentName;
  }
  return null;
}

function looksLikeDictLiteral(masked, openPos, closePos) {
  const inner = masked.slice(openPos + 1, closePos);
  const trimmed = inner.trim();
  if (!trimmed) {
    // Empty `{}` is a dict literal if followed by a loop/block body `{` or dot
    const after = masked.slice(closePos + 1).trimStart();
    return after.startsWith('{') || after.startsWith('.');
  }
  if (trimmed.startsWith('**')) return true;
  if (
    /^(?:@|(?:foreplay|touch|chastity|tease|fantasy|thrust|caress|deeper|safeword|position|climax|beg|spank|raw|contract|dom|role|crave|from|invite)\b)/.test(
      trimmed
    )
  ) {
    return false;
  }
  let paren = 0;
  let bracket = 0;
  let brace = 0;
  let ternaryDepth = 0;
  for (let i = openPos + 1; i < closePos; i++) {
    const ch = masked[i];
    if (ch === '(') paren++;
    else if (ch === ')') paren = Math.max(0, paren - 1);
    else if (ch === '[') bracket++;
    else if (ch === ']') bracket = Math.max(0, bracket - 1);
    else if (ch === '{') brace++;
    else if (ch === '}') brace = Math.max(0, brace - 1);
    else if (paren === 0 && bracket === 0 && brace === 0) {
      if (ch === '?') ternaryDepth++;
      else if (ch === ':') {
        if (ternaryDepth > 0) ternaryDepth--;
        else return true;
      } else if (ch === ';') return false;
    }
  }
  return false;
}

function findStatementBodyOpen(masked, fromOffset, openToClose) {
  let paren = 0;
  let bracket = 0;
  for (let i = fromOffset; i < masked.length; i++) {
    const ch = masked[i];
    if (ch === '(') paren++;
    else if (ch === ')') paren = Math.max(0, paren - 1);
    else if (ch === '[') bracket++;
    else if (ch === ']') bracket = Math.max(0, bracket - 1);
    else if (paren === 0 && bracket === 0) {
      if (ch === ';' || ch === '}') return -1;
      if (ch === '{') {
        const closePos = openToClose.get(i);
        if (closePos !== undefined && looksLikeDictLiteral(masked, i, closePos)) {
          i = closePos;
          continue;
        }
        return i;
      }
    }
  }
  return -1;
}

/**
 * Full single-document static analysis (zero VS Code dependencies).
 */
function analyzeDocument(text) {
  const lineIndex = new LineIndex(text);
  const { masked, stringRanges, commentRanges } = maskCode(text);
  const { openToClose, closeToOpen, blocks } = buildBraceMap(masked);

  const imports = [];
  const roles = [];
  const rolesByName = new Map();
  const contracts = [];
  const contractsByName = new Map();
  const functions = [];
  const variables = [];
  const rawBlocks = [];
  const foreplayBlocks = [];
  const begBlocks = [];
  const sootheBlocks = [];
  const loopBodyBlocks = [];
  const lambdaBodyBlocks = [];

  // 1. Collect raw { ... } blocks
  const rawRe = /\braw\s*\{/g;
  let m;
  while ((m = rawRe.exec(masked)) !== null) {
    const openPos = m.index + m[0].length - 1;
    const closePos = openToClose.get(openPos) ?? masked.length;
    rawBlocks.push({ start: openPos, end: closePos });
  }

  // 2. Collect foreplay { ... } blocks & aftercare check
  const foreplayRe = /\bforeplay\s*\{/g;
  while ((m = foreplayRe.exec(masked)) !== null) {
    const openPos = m.index + m[0].length - 1;
    const closePos = openToClose.get(openPos);
    let hasAftercare = false;
    if (closePos !== undefined) {
      const afterSlice = masked.slice(closePos + 1);
      hasAftercare = /^\s*aftercare\b/.test(afterSlice);
    }
    foreplayBlocks.push({
      keywordStart: m.index,
      keywordEnd: m.index + 'foreplay'.length,
      openPos,
      closePos,
      hasAftercare,
    });
  }

  // 2b. Collect beg { ... } [punish (err) { ... }] [soothe { ... }] blocks
  const begRe = /\bbeg\s*\{/g;
  while ((m = begRe.exec(masked)) !== null) {
    const openPos = m.index + m[0].length - 1;
    const closePos = openToClose.get(openPos);
    if (closePos === undefined) continue;

    let cursor = closePos + 1;
    let hasPunish = false;
    let hasSoothe = false;

    while (true) {
      const afterBeg = masked.slice(cursor);
      if (!/^\s*punish\b/.test(afterBeg)) break;
      hasPunish = true;
      const punishMatch = afterBeg.match(/^\s*punish\s*\([^)]*\)\s*\{/);
      if (punishMatch) {
        const pOpen = cursor + punishMatch[0].length - 1;
        const pClose = openToClose.get(pOpen);
        cursor = pClose !== undefined ? pClose + 1 : masked.length;
      } else {
        cursor = masked.length;
        break;
      }
    }

    const afterCatch = masked.slice(cursor);
    if (/^\s*soothe\b/.test(afterCatch)) {
      hasSoothe = true;
      const soMatch = afterCatch.match(/^\s*soothe\s*\{/);
      if (soMatch) {
        const soOpen = cursor + soMatch[0].length - 1;
        const soClose = openToClose.get(soOpen) ?? masked.length;
        sootheBlocks.push({ start: soOpen, end: soClose });
      }
    }

    begBlocks.push({
      keywordStart: m.index,
      keywordEnd: m.index + 'beg'.length,
      openPos,
      closePos,
      hasPunish,
      hasSoothe,
    });
  }

  // 2c. Collect loop bodies (thrust / caress) and one_night block bodies
  const loopRe = /\b(?:thrust|caress)\b/g;
  while ((m = loopRe.exec(masked)) !== null) {
    const openPos = findStatementBodyOpen(masked, m.index + m[0].length, openToClose);
    if (openPos !== -1) {
      loopBodyBlocks.push({
        start: openPos,
        end: openToClose.get(openPos) ?? masked.length,
      });
    }
  }

  const lambdaRe = /\bone_night\s*\([^)]*\)\s*->\s*\{/g;
  while ((m = lambdaRe.exec(masked)) !== null) {
    const openPos = m.index + m[0].length - 1;
    const closePos = openToClose.get(openPos) ?? masked.length;
    if (!looksLikeDictLiteral(masked, openPos, closePos)) {
      lambdaBodyBlocks.push({ start: openPos, end: closePos });
    }
  }

  // 3. Collect invite & from ... invite statements
  const fromInviteRe =
    /\bfrom\s+(?:"[^"]*"|'[^']*')\s+invite\s+(?:\(([^)]*)\)|([^\r\n;]+))/g;
  const fromImportSpans = [];
  while ((m = fromInviteRe.exec(masked)) !== null) {
    const rawStmt = text.slice(m.index, m.index + m[0].length);
    const quoteMatch = rawStmt.match(/("([^"]*)"|'([^']*)')/);
    if (!quoteMatch) continue;
    const modulePath = quoteMatch[2] !== undefined ? quoteMatch[2] : quoteMatch[3];
    const pathStart = m.index + quoteMatch.index + 1;
    const pathEnd = pathStart + modulePath.length;
    fromImportSpans.push({ start: m.index, end: m.index + m[0].length });

    imports.push({
      modulePath,
      alias: null,
      isFromImport: true,
      start: m.index,
      end: m.index + m[0].length,
      pathStart,
      pathEnd,
      aliasStart: m.index,
      aliasEnd: m.index + m[0].length,
      isStdlib: Boolean(STDLIB[modulePath]),
    });

    const listText = m[1] !== undefined ? m[1] : m[2];
    const listOffset = m.index + m[0].indexOf(listText);
    const enclosing = findEnclosingBlock(blocks, m.index);
    const scopeStart = enclosing ? enclosing.start : 0;
    const scopeEnd = enclosing ? enclosing.end : text.length;
    const stdMod = STDLIB[modulePath];

    let searchFrom = 0;
    for (const seg of listText.split(',')) {
      const trimmed = seg.trim();
      if (!trimmed) continue;
      const itemMatch = trimmed.match(
        /^([A-Za-z_][A-Za-z0-9_]*)(?:\s+as\s+([A-Za-z_][A-Za-z0-9_]*))?$/
      );
      if (!itemMatch) continue;
      const origName = itemMatch[1];
      const bindName = itemMatch[2] || origName;
      const segIdx = listText.indexOf(seg, searchFrom);
      searchFrom = segIdx >= 0 ? segIdx + seg.length : searchFrom;
      const bindOffset = listOffset + (segIdx >= 0 ? segIdx : 0) + seg.lastIndexOf(bindName);
      const stdMember = stdMod ? stdMod.members.find((x) => x.label === origName) : null;

      variables.push({
        name: bindName,
        isConst: true,
        hasInit: true,
        inferredType: stdMember
          ? stdMember.isProperty
            ? stdMember.returnType || null
            : 'Position'
          : null,
        initExpr: `from "${modulePath}" invite ${origName}`,
        start: bindOffset,
        end: bindOffset + bindName.length,
        declStart: m.index,
        declEnd: m.index + m[0].length,
        scopeStart,
        scopeEnd,
      });
    }
  }

  const inviteRe = /\binvite\s+(?:"[^"]*"|'[^']*')(?:\s+as\s+([A-Za-z_][A-Za-z0-9_]*))?/g;
  while ((m = inviteRe.exec(masked)) !== null) {
    if (fromImportSpans.some((sp) => m.index >= sp.start && m.index < sp.end)) continue;
    const rawStmt = text.slice(m.index, m.index + m[0].length);
    const quoteMatch = rawStmt.match(/("([^"]*)"|'([^']*)')/);
    if (!quoteMatch) continue;
    const modulePath = quoteMatch[2] !== undefined ? quoteMatch[2] : quoteMatch[3];
    const pathStart = m.index + quoteMatch.index + 1;
    const pathEnd = pathStart + modulePath.length;
    const alias = m[1] || defaultModuleAlias(modulePath);
    const aliasStart = m[1] ? m.index + m[0].lastIndexOf(m[1]) : m.index;
    const aliasEnd = m[1] ? aliasStart + m[1].length : m.index + m[0].length;

    imports.push({
      modulePath,
      alias,
      isFromImport: false,
      start: m.index,
      end: m.index + m[0].length,
      pathStart,
      pathEnd,
      aliasStart,
      aliasEnd,
      isStdlib: Boolean(STDLIB[modulePath]),
    });
  }

  // 4. Collect roles (dom role / role)
  const roleRe =
    /\b(?:(dom)\s+)?role\s+([A-Za-z_][A-Za-z0-9_]*)(?:\s+sub\s+([A-Za-z_][A-Za-z0-9_]*))?(?:\s+submits_to\s+([A-Za-z0-9_,\s]+?))?\s*\{/g;
  while ((m = roleRe.exec(masked)) !== null) {
    const isDom = Boolean(m[1]);
    const name = m[2];
    const parentName = m[3] || null;
    const contractsList = m[4]
      ? m[4]
          .split(',')
          .map((s) => s.trim())
          .filter(Boolean)
      : [];
    const openPos = m.index + m[0].length - 1;
    const closePos = openToClose.get(openPos) ?? masked.length;
    const roleKwMatch = m[0].match(/\brole\s+([A-Za-z_][A-Za-z0-9_]*)/);
    const nameStart = roleKwMatch
      ? m.index + roleKwMatch.index + roleKwMatch[0].lastIndexOf(name)
      : m.index + m[0].indexOf(name);
    let parentNameStart = null;
    let parentNameEnd = null;
    if (parentName) {
      const subMatch = m[0].match(/\bsub\s+([A-Za-z_][A-Za-z0-9_]*)/);
      if (subMatch) {
        parentNameStart = m.index + subMatch.index + subMatch[0].lastIndexOf(parentName);
        parentNameEnd = parentNameStart + parentName.length;
      }
    }
    const roleObj = {
      name,
      isDom,
      parentName,
      parentNameStart,
      parentNameEnd,
      contracts: contractsList,
      start: m.index,
      end: closePos + 1,
      nameStart,
      nameEnd: nameStart + name.length,
      bodyStart: openPos,
      bodyEnd: closePos,
      fields: [],
      methods: [],
    };
    roles.push(roleObj);
    rolesByName.set(name, roleObj);
  }

  // 5. Collect contracts
  const contractRe = /\bcontract\s+([A-Za-z_][A-Za-z0-9_]*)\s*\{/g;
  while ((m = contractRe.exec(masked)) !== null) {
    const name = m[1];
    const openPos = m.index + m[0].length - 1;
    const closePos = openToClose.get(openPos) ?? masked.length;
    const nameStart = m.index + m[0].indexOf(name);
    const contractObj = {
      name,
      start: m.index,
      end: closePos + 1,
      nameStart,
      nameEnd: nameStart + name.length,
      bodyStart: openPos,
      bodyEnd: closePos,
      methods: [],
    };
    contracts.push(contractObj);
    contractsByName.set(name, contractObj);
  }

  // Helper to check if an offset sits directly inside a role or contract body
  function directOwnerRole(offset) {
    const block = findEnclosingBlock(blocks, offset);
    if (!block) return null;
    return roles.find((r) => r.bodyStart === block.start) || null;
  }

  function directOwnerContract(offset) {
    const block = findEnclosingBlock(blocks, offset);
    if (!block) return null;
    return contracts.find((c) => c.bodyStart === block.start) || null;
  }

  // 6. Collect functions & methods (position)
  const posRe =
    /((?:(?:\b(?:exposed|intimate|locked|obey|freeuse|crave)\b|@[A-Za-z_][A-Za-z0-9_]*)\s+)*)\bposition\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(([^)]*)\)/g;
  while ((m = posRe.exec(masked)) !== null) {
    const modifiersStr = (m[1] || '').trim();
    const mods = modifiersStr ? modifiersStr.split(/\s+/) : [];
    const visibility = mods.find((x) => x === 'exposed' || x === 'intimate' || x === 'locked') || 'exposed';
    const isAsync = mods.includes('crave');
    const isOverride = mods.includes('obey');
    const isStatic = mods.includes('freeuse');
    const name = m[2];
    const params = parseParams(m[3]);
    const posKwIdx = masked.indexOf('position', m.index + (m[1] ? m[1].length : 0));
    const nameIdx = masked.indexOf(name, posKwIdx + 'position'.length);

    // Check if followed by '{'
    const afterParen = masked.slice(m.index + m[0].length);
    const braceMatch = afterParen.match(/^\s*\{/);
    const bodyStart = braceMatch ? m.index + m[0].length + braceMatch[0].length - 1 : null;
    const bodyEnd = bodyStart !== null ? (openToClose.get(bodyStart) ?? masked.length) : m.index + m[0].length;

    const ownerRole = directOwnerRole(m.index);
    const ownerContract = directOwnerContract(m.index);

    const fnObj = {
      name,
      params,
      visibility,
      isAsync,
      isOverride,
      isStatic,
      start: m.index,
      end: bodyStart !== null ? bodyEnd + 1 : m.index + m[0].length,
      nameStart: nameIdx,
      nameEnd: nameIdx + name.length,
      bodyStart,
      bodyEnd,
      ownerRole: ownerRole ? ownerRole.name : null,
      ownerContract: ownerContract ? ownerContract.name : null,
    };

    if (ownerRole) {
      ownerRole.methods.push(fnObj);
    } else if (ownerContract) {
      ownerContract.methods.push(fnObj);
    } else {
      functions.push(fnObj);
    }

    // Register parameters as scoped variables inside function body
    if (bodyStart !== null && params.length > 0) {
      const parenStart = m.index + m[0].indexOf('(') + 1;
      let searchPos = parenStart;
      for (const p of params) {
        const pIdx = masked.indexOf(p, searchPos);
        searchPos = pIdx >= 0 ? pIdx + p.length : searchPos;
        variables.push({
          name: p,
          isConst: false,
          isParam: true,
          inferredType: null,
          initExpr: null,
          start: pIdx >= 0 ? pIdx : m.index,
          end: (pIdx >= 0 ? pIdx : m.index) + p.length,
          scopeStart: bodyStart,
          scopeEnd: bodyEnd,
        });
      }
    }
  }

  // 7. Collect variable & field declarations (touch / chastity, including freeuse & destructuring)
  const varRe =
    /((?:\b(?:exposed|intimate|locked|freeuse)\b\s+)*)\b(touch|chastity)\s+([A-Za-z_][A-Za-z0-9_]*)(?:[ \t]*=(?!=)[ \t]*([^\r\n;]*))?/g;
  const rawVarDecls = [];
  while ((m = varRe.exec(masked)) !== null) {
    const mods = (m[1] || '').trim() ? m[1].trim().split(/\s+/) : [];
    const visibility = mods.find((x) => x === 'exposed' || x === 'intimate' || x === 'locked') || 'exposed';
    const isStatic = mods.includes('freeuse');
    const keyword = m[2];
    const isConst = keyword === 'chastity';
    const name = m[3];
    // Skip multi-var declarations like `touch a, b = 1, 2` (handled by destructuring scan below)
    const afterName = masked.slice(m.index + m[0].length);
    if (m[4] === undefined && /^[ \t]*,/.test(afterName)) continue;
    const hasInit = m[4] !== undefined;
    const eqOffset = hasInit ? masked.indexOf('=', m.index + m[0].indexOf(name) + name.length) : -1;
    const initExpr = hasInit ? text.slice(eqOffset + 1, m.index + m[0].length).trim() : null;
    const nameStart = m.index + m[0].indexOf(name);
    const ownerRole = directOwnerRole(m.index);
    const enclosing = findEnclosingBlock(blocks, m.index);

    rawVarDecls.push({
      name,
      isConst,
      hasInit,
      visibility,
      isStatic,
      initExpr,
      start: nameStart,
      end: nameStart + name.length,
      declStart: m.index,
      declEnd: m.index + m[0].length,
      scopeStart: enclosing ? enclosing.start : 0,
      scopeEnd: enclosing ? enclosing.end : text.length,
      ownerRole,
    });
  }

  // 7b. Collect destructuring & multi-var declarations (`touch [a, *b] = ...`, `touch {k, k2: v = 0} = ...`, `touch a, b = ...`)
  const destructDeclRe =
    /\b(touch|chastity)[ \t]+(\[[^\r\n=]+\]|\{[^\r\n=]+\}|(?:\*?[A-Za-z_][A-Za-z0-9_]*[ \t]*,[ \t]*)+(?:\*?[A-Za-z_][A-Za-z0-9_]*))[ \t]*=(?!=)[ \t]*([^\r\n;]*)/g;
  while ((m = destructDeclRe.exec(masked)) !== null) {
    const isConst = m[1] === 'chastity';
    const lhs = m[2];
    const lhsOffset = m.index + m[0].indexOf(lhs);
    const enclosing = findEnclosingBlock(blocks, m.index);
    const scopeStart = enclosing ? enclosing.start : 0;
    const scopeEnd = enclosing ? enclosing.end : text.length;

    if (lhs.startsWith('{') && lhs.endsWith('}')) {
      const inner = lhs.slice(1, -1);
      let cursor = 0;
      for (const seg of splitTopLevelCommas(inner)) {
        const trimmed = seg.trim();
        if (!trimmed) continue;
        const segPos = inner.indexOf(seg, cursor);
        cursor = segPos >= 0 ? segPos + seg.length : cursor;
        const noDef = trimmed.split('=')[0].trim();
        const colonIdx = noDef.indexOf(':');
        const targetText = colonIdx >= 0 ? noDef.slice(colonIdx + 1).trim() : noDef;
        if (isValidIdent(targetText)) {
          const tStart = lhsOffset + 1 + (segPos >= 0 ? segPos : 0) + seg.lastIndexOf(targetText);
          variables.push({
            name: targetText,
            isConst,
            hasInit: true,
            inferredType: null,
            initExpr: null,
            start: tStart,
            end: tStart + targetText.length,
            declStart: m.index,
            declEnd: m.index + m[0].length,
            scopeStart,
            scopeEnd,
          });
        }
      }
    } else {
      const idRe = /(\*?)([A-Za-z_][A-Za-z0-9_]*)/g;
      let im;
      while ((im = idRe.exec(lhs)) !== null) {
        const isStar = Boolean(im[1]);
        const vname = im[2];
        const vStart = lhsOffset + im.index + im[1].length;
        variables.push({
          name: vname,
          isConst,
          hasInit: true,
          inferredType: isStar ? 'List' : null,
          initExpr: null,
          start: vStart,
          end: vStart + vname.length,
          declStart: m.index,
          declEnd: m.index + m[0].length,
          scopeStart,
          scopeEnd,
        });
      }
    }
  }

  // Also collect caress loop variables & punish(err) variables
  const caressRe = /\bcaress\s+([A-Za-z_][A-Za-z0-9_]*)(?:\s*,\s*([A-Za-z_][A-Za-z0-9_]*))?\s+in\s+([^\r\n{]+)\{/g;
  while ((m = caressRe.exec(masked)) !== null) {
    const openPos = m.index + m[0].length - 1;
    const closePos = openToClose.get(openPos) ?? masked.length;
    const v1 = m[1];
    const v2 = m[2];
    const isRangeIter = isTopLevelRangeExpr(m[3].trim());
    const v1Start = masked.indexOf(v1, m.index + 'caress'.length);
    variables.push({
      name: v1,
      isConst: false,
      isLoopVar: true,
      inferredType: isRangeIter ? 'Number' : null,
      initExpr: null,
      start: v1Start,
      end: v1Start + v1.length,
      scopeStart: openPos,
      scopeEnd: closePos,
    });
    if (v2) {
      const v2Start = masked.indexOf(v2, v1Start + v1.length);
      variables.push({
        name: v2,
        isConst: false,
        isLoopVar: true,
        inferredType: isRangeIter ? 'Number' : null,
        initExpr: null,
        start: v2Start,
        end: v2Start + v2.length,
        scopeStart: openPos,
        scopeEnd: closePos,
      });
    }
  }

  const punishRe =
    /\bpunish\s*\(\s*(?:(?:[A-Za-z_][A-Za-z0-9_]*\s*(?:,\s*[A-Za-z_][A-Za-z0-9_]*\s*)*)as\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*\)\s*\{/g;
  while ((m = punishRe.exec(masked)) !== null) {
    const openPos = m.index + m[0].length - 1;
    const closePos = openToClose.get(openPos) ?? masked.length;
    const errVar = m[1];
    const errStart = m.index + m[0].lastIndexOf(errVar);
    variables.push({
      name: errVar,
      isConst: false,
      inferredType: 'String',
      initExpr: null,
      start: errStart,
      end: errStart + errVar.length,
      scopeStart: openPos,
      scopeEnd: closePos,
    });
  }

  const docInfo = {
    text,
    masked,
    lineIndex,
    stringRanges,
    commentRanges,
    openToClose,
    closeToOpen,
    blocks,
    imports,
    roles,
    rolesByName,
    contracts,
    contractsByName,
    functions,
    variables,
    rawBlocks,
    foreplayBlocks,
    begBlocks,
    sootheBlocks,
    loopBodyBlocks,
    lambdaBodyBlocks,
  };

  // Populate fields & variables with inferred types
  for (const decl of rawVarDecls) {
    const inferredType = decl.initExpr
      ? inferExpressionType(decl.initExpr, docInfo, decl.declStart)
      : decl.hasInit
        ? null
        : 'dry';

    if (decl.ownerRole) {
      decl.ownerRole.fields.push({
        name: decl.name,
        isConst: decl.isConst,
        hasInit: decl.hasInit,
        visibility: decl.visibility,
        isStatic: decl.isStatic,
        inferredType,
        initExpr: decl.initExpr,
        start: decl.start,
        end: decl.end,
        declStart: decl.declStart,
        declEnd: decl.declEnd,
      });
    } else {
      variables.push({
        name: decl.name,
        isConst: decl.isConst,
        hasInit: decl.hasInit,
        inferredType,
        initExpr: decl.initExpr,
        start: decl.start,
        end: decl.end,
        declStart: decl.declStart,
        declEnd: decl.declEnd,
        scopeStart: decl.scopeStart,
        scopeEnd: decl.scopeEnd,
      });
    }
  }

  // 8. Refine inferred types for declared fields assigned via `self.field = expr` inside role methods
  const selfAssignRe = /\bself\.([A-Za-z_][A-Za-z0-9_]*)[ \t]*=(?!=)[ \t]*([^\r\n;]*)/g;
  while ((m = selfAssignRe.exec(masked)) !== null) {
    const role = findEnclosingRole(docInfo, m.index);
    if (!role) continue;
    const fieldName = m[1];
    const eqPos = masked.indexOf('=', m.index + 'self.'.length + fieldName.length);
    const expr = text.slice(eqPos + 1, m.index + m[0].length).trim();
    const existing = role.fields.find((f) => f.name === fieldName);
    if (existing && (!existing.inferredType || existing.inferredType === 'dry')) {
      const nextType = inferExpressionType(expr, docInfo, m.index);
      if (nextType) existing.inferredType = nextType;
    }
  }

  // Collect custom role method names (used to avoid false positives in forbidden method checks)
  const customRoleMethodNames = new Set();
  for (const r of roles) {
    for (const method of r.methods) {
      customRoleMethodNames.add(method.name);
    }
  }
  docInfo.customRoleMethodNames = customRoleMethodNames;

  // 9. Run diagnostics
  docInfo.diagnostics = collectDiagnostics(docInfo);

  return docInfo;
}

function isInsideRawBlock(rawBlocks, offset) {
  for (const rb of rawBlocks) {
    if (offset > rb.start && offset < rb.end) return true;
  }
  return false;
}

function collectDiagnostics(docInfo) {
  const {
    text,
    masked,
    blocks,
    roles,
    functions,
    variables,
    rawBlocks,
    foreplayBlocks,
    begBlocks,
    sootheBlocks,
    loopBodyBlocks,
    lambdaBodyBlocks,
    customRoleMethodNames,
  } = docInfo;
  const diagnostics = [];

  // A. Missing aftercare warning
  for (const fb of foreplayBlocks) {
    if (fb.closePos !== undefined && !fb.hasAftercare) {
      diagnostics.push({
        code: 'missing-aftercare',
        severity: 'warning',
        start: fb.closePos,
        end: fb.closePos + 1,
        message: 'NoAftercareWarning: foreplay { ... } 뒤에 aftercare가 누락되었습니다.',
        quickFix: {
          title: 'aftercare 키워드 추가',
          insertOffset: fb.closePos + 1,
          insertText: ' aftercare',
        },
      });
    }
  }

  // B. Python / JS forbidden method calls (.append, .split, .strip, etc.)
  const memberCallRe = /\.([A-Za-z_][A-Za-z0-9_]*)[ \t]*\(/g;
  let m;
  while ((m = memberCallRe.exec(masked)) !== null) {
    const methodName = m[1];
    const forbidden = FORBIDDEN_METHODS[methodName];
    if (!forbidden) continue;
    if (customRoleMethodNames.has(methodName)) continue;

    const receiverExpr = extractReceiverExpression(text, masked, m.index);
    const receiverType = inferExpressionType(receiverExpr, docInfo, m.index);
    // Skip if receiver is a user-defined role instance, static role, or external .ah module
    if (
      receiverType &&
      (receiverType.startsWith('role:') ||
        receiverType.startsWith('role-static:') ||
        receiverType.startsWith('module:'))
    ) {
      continue;
    }

    const replacement =
      (receiverType && forbidden.byType && forbidden.byType[receiverType]) || forbidden.replacement;
    const nameStart = m.index + 1;
    const nameEnd = nameStart + methodName.length;

    diagnostics.push({
      code: 'forbidden-method',
      severity: 'error',
      start: nameStart,
      end: nameEnd,
      message: `LustRuntimeError: 파이썬/JS 메서드 .${methodName}()는 차단되어 있습니다. ${forbidden.reason}`,
      quickFix: {
        title: `.${replacement}()로 변경`,
        replaceStart: nameStart,
        replaceEnd: nameEnd,
        replaceText: replacement,
      },
    });
  }

  // C. Python / JS forbidden or removed global builtins (len, depth, print, input, type, typeof)
  const userFuncNames = new Set(functions.map((f) => f.name));
  const forbiddenBuiltinRe = /(?<![.\w])(len|depth|print|input|type|typeof)[ \t]*\(/g;
  while ((m = forbiddenBuiltinRe.exec(masked)) !== null) {
    const name = m[1];
    if (userFuncNames.has(name)) continue;
    const before = masked.slice(Math.max(0, m.index - 20), m.index);
    if (/\bposition\s+$/.test(before)) continue;

    const info = FORBIDDEN_BUILTINS[name];
    const diag = {
      code: 'forbidden-builtin',
      severity: 'error',
      start: m.index,
      end: m.index + name.length,
      message: `LustNameError: ${info.reason}`,
    };
    if (info.replacement) {
      diag.quickFix = {
        title: `${info.replacement}()로 변경`,
        replaceStart: m.index,
        replaceEnd: m.index + name.length,
        replaceText: info.replacement,
      };
    }
    diagnostics.push(diag);
  }

  // D. RawRequiredError: leash / yank / stretch / drain outside raw { ... }
  const callableBodies = [
    ...functions.filter((f) => f.bodyStart !== null).map((f) => ({ start: f.bodyStart, end: f.bodyEnd })),
    ...roles.flatMap((r) =>
      r.methods.filter((mt) => mt.bodyStart !== null).map((mt) => ({ start: mt.bodyStart, end: mt.bodyEnd }))
    ),
    ...lambdaBodyBlocks,
  ];
  const rawOnlyRe = /(?<![.\w])(leash|yank|stretch|drain)[ \t]*\(/g;
  while ((m = rawOnlyRe.exec(masked)) !== null) {
    const name = m[1];
    const before = masked.slice(Math.max(0, m.index - 20), m.index);
    if (/\bposition\s+$/.test(before)) continue;
    if (!isInsideRawBlock(rawBlocks, m.index)) {
      const insideCallable = callableBodies.some((c) => c.start < m.index && m.index < c.end);
      diagnostics.push({
        code: 'raw-required',
        severity: insideCallable ? 'warning' : 'error',
        start: m.index,
        end: m.index + name.length,
        message: insideCallable
          ? `RawRequiredError 주의: ${name}()는 raw { ... } 동적 스코프 안에서 호출되어야 합니다 (호출 측이 raw 블록이라면 정상 동작).`
          : `RawRequiredError: ${name}()는 반드시 raw { ... } 블록 안에서만 호출할 수 있습니다.`,
      });
    }
  }

  // E. PrematureClimaxError: statements remaining in the same block after climax
  const climaxRe = /(?<![.\w])climax\b/g;
  while ((m = climaxRe.exec(masked)) !== null) {
    const block = findEnclosingBlock(blocks, m.index);
    if (!block) continue;

    // Scan to end of the climax statement (respecting nested parens/brackets/braces and multiline dot chains)
    let i = m.index + 'climax'.length;
    let paren = 0;
    let bracket = 0;
    let brace = 0;
    while (i < block.end) {
      const ch = masked[i];
      if (ch === '(') paren++;
      else if (ch === ')') paren = Math.max(0, paren - 1);
      else if (ch === '[') bracket++;
      else if (ch === ']') bracket = Math.max(0, bracket - 1);
      else if (ch === '{') brace++;
      else if (ch === '}') brace = Math.max(0, brace - 1);
      else if (paren === 0 && bracket === 0 && brace === 0) {
        if (ch === ';') {
          i++;
          break;
        }
        if (ch === '\n') {
          // Check if next non-whitespace char starts a multiline method chain ('.')
          let j = i + 1;
          while (j < block.end && /\s/.test(masked[j])) j++;
          if (j < block.end && masked[j] === '.') {
            i = j;
            continue;
          }
          i++;
          break;
        }
      }
      i++;
    }

    // Check remaining content before block.end for any executable token
    let k = i;
    while (k < block.end && (masked[k] === ' ' || masked[k] === '\t' || masked[k] === '\r' || masked[k] === '\n' || masked[k] === ';')) {
      k++;
    }
    if (k < block.end) {
      // Find end of first unreachable line/token for clear underline
      let endToken = k;
      while (endToken < block.end && masked[endToken] !== '\n' && masked[endToken] !== '\r') {
        endToken++;
      }
      diagnostics.push({
        code: 'premature-climax',
        severity: 'error',
        start: k,
        end: Math.max(k + 1, endToken),
        message: 'PrematureClimaxError: 같은 블록에서 climax 뒤에 도달할 수 없는 코드가 남아 있습니다.',
      });
    }
  }

  // F. chastity without initializer
  const chastityDecls = [
    ...variables.filter((v) => v.isConst && v.declStart !== undefined),
    ...roles.flatMap((r) => r.fields.filter((f) => f.isConst && f.declStart !== undefined)),
  ];
  for (const cd of chastityDecls) {
    if (!cd.hasInit) {
      diagnostics.push({
        code: 'chastity-no-init',
        severity: 'error',
        start: cd.start,
        end: cd.end,
        message: `LustSyntaxError: chastity 상수 '${cd.name}'는 선언 시 반드시 초기값을 지정해야 합니다.`,
      });
    }
  }

  // G. chastity reassignment (in same scope, avoiding shadowed declarations & property access)
  for (const v of variables) {
    if (!v.isConst || !v.hasInit || v.declStart === undefined) continue;
    const scopeSlice = masked.slice(v.declEnd, v.scopeEnd);
    const assignRe = new RegExp(
      `(?<![.\\w])${v.name}(?:[ \\t]*(?:\\*\\*=|\\+=|-=|\\*=|/=|%=|=(?!=))|[ \\t]+(?:harder|gentler)\\b)`,
      'g'
    );
    let am;
    while ((am = assignRe.exec(scopeSlice)) !== null) {
      const absPos = v.declEnd + am.index;
      // Ignore if inside a nested declaration like `touch NAME = ...` or `chastity NAME = ...`
      const before = masked.slice(Math.max(0, absPos - 20), absPos);
      if (/\b(touch|chastity)\s+$/.test(before)) continue;
      // Ignore if shadowed by a narrower variable declaration with the same name
      const resolved = resolveVariableAt(docInfo, v.name, absPos);
      if (resolved && resolved !== v) continue;

      diagnostics.push({
        code: 'chastity-reassign',
        severity: 'error',
        start: absPos,
        end: absPos + am[0].length,
        message: `ChastityViolationError: chastity 상수 '${v.name}'는 재할당하거나 증감할 수 없습니다.`,
      });
    }
  }

  // H. String + Number direct concatenation (LustTypeError)
  const strNumRe =
    /(?:m?"[^"]*"|m?'[^']*')[ \t]*\+[ \t]*\d+(?:\.\d+)?\b|\b\d+(?:\.\d+)?[ \t]*\+[ \t]*(?:m?"[^"]*"|m?'[^']*')/g;
  while ((m = strNumRe.exec(masked)) !== null) {
    diagnostics.push({
      code: 'string-number-concat',
      severity: 'error',
      start: m.index,
      end: m.index + m[0].length,
      message: 'LustTypeError: 문자열과 숫자를 +로 직접 결합할 수 없습니다. Moan-string(m"...{값}...") 또는 (숫자 roleplay_as String)을 사용하세요.',
    });
  }

  // I. beg { ... } missing both punish and soothe
  for (const bb of begBlocks) {
    if (!bb.hasPunish && !bb.hasSoothe) {
      diagnostics.push({
        code: 'beg-missing-handler',
        severity: 'error',
        start: bb.closePos,
        end: bb.closePos + 1,
        message: "LustSyntaxError: 'beg' 블록 뒤에는 'punish' 또는 'soothe'가 필요합니다.",
      });
    }
  }

  // J. Control flow escaping beg's soothe { ... } block (climax / safeword / deeper)
  if (sootheBlocks.length > 0) {
    const funcScopes = [
      ...functions.filter((f) => f.bodyStart !== null).map((f) => ({ start: f.bodyStart, end: f.bodyEnd })),
      ...roles.flatMap((r) =>
        r.methods.filter((mt) => mt.bodyStart !== null).map((mt) => ({ start: mt.bodyStart, end: mt.bodyEnd }))
      ),
      ...lambdaBodyBlocks,
    ];

    const findInnermostSoothe = (offset) => {
      let best = null;
      for (const so of sootheBlocks) {
        if (so.start < offset && offset < so.end) {
          if (!best || so.start > best.start) best = so;
        }
      }
      return best;
    };

    const hasInnerContainer = (containers, so, offset) => {
      for (const c of containers) {
        if (c.start > so.start && c.start < offset && offset < c.end) {
          return true;
        }
      }
      return false;
    };

    const escapeCtrlRe = /(?<![.\w])(climax|safeword|deeper)\b/g;
    while ((m = escapeCtrlRe.exec(masked)) !== null) {
      const kw = m[1];
      const so = findInnermostSoothe(m.index);
      if (!so) continue;
      if (hasInnerContainer(funcScopes, so, m.index)) continue;

      if (kw === 'climax') {
        diagnostics.push({
          code: 'soothe-control-flow',
          severity: 'error',
          start: m.index,
          end: m.index + kw.length,
          message: "LustSyntaxError: soothe 블록 내부에서는 바깥으로 탈출하는 'climax'를 사용할 수 없습니다.",
        });
      } else if (!hasInnerContainer(loopBodyBlocks, so, m.index)) {
        diagnostics.push({
          code: 'soothe-control-flow',
          severity: 'error',
          start: m.index,
          end: m.index + kw.length,
          message: `LustSyntaxError: soothe 블록 내부에서는 바깥 반복문으로 탈출하는 '${kw}'를 사용할 수 없습니다.`,
        });
      }
    }
  }

  // K. Inheriting from a non-dom role (LustTypeError)
  for (const r of roles) {
    if (!r.parentName || r.parentNameStart === null) continue;
    const parentRole = docInfo.rolesByName.get(r.parentName);
    if (parentRole && !parentRole.isDom) {
      diagnostics.push({
        code: 'non-dom-inherit',
        severity: 'error',
        start: r.parentNameStart,
        end: r.parentNameEnd,
        message: `LustTypeError: 일반 role '${parentRole.name}'은(는) 상속할 수 없습니다. 상위 클래스는 'dom role'로 선언하세요.`,
        quickFix: {
          title: `'${parentRole.name}'을(를) 'dom role'로 변경`,
          insertOffset: parentRole.start,
          insertText: 'dom ',
        },
      });
    }
  }

  // L. Assigning to an undeclared or parent-locked field via `self.field` inside a role
  const selfMutateRe =
    /\bself\.([A-Za-z_][A-Za-z0-9_]*)(?:[ \t]*(?:\*\*=|\+=|-=|\*=|\/=|%=|=(?!=))|[ \t]+(?:harder|gentler)\b)/g;
  while ((m = selfMutateRe.exec(masked)) !== null) {
    const role = findEnclosingRole(docInfo, m.index);
    if (!role || !isRoleLineageComplete(docInfo, role.name)) continue;
    const fieldName = m[1];
    const nameStart = m.index + 'self.'.length;
    const nameEnd = nameStart + fieldName.length;
    const { fields: accessibleFields } = getRoleMembers(docInfo, role.name, 'self');
    const accessible = accessibleFields.find((f) => f.name === fieldName);
    if (accessible) {
      if (accessible.isConst) {
        diagnostics.push({
          code: 'chastity-field-reassign',
          severity: 'error',
          start: nameStart,
          end: nameEnd,
          message: `ChastityViolationError: 잠겨 있는 상수 필드 '${accessible.declaredIn}.${fieldName}'에는 대입할 수 없습니다.`,
        });
      }
      continue;
    }
    const foreignLocked = findForeignLockedField(docInfo, role.name, fieldName);
    if (foreignLocked) {
      diagnostics.push({
        code: 'locked-field-assign',
        severity: 'error',
        start: nameStart,
        end: nameEnd,
        message: `BoundaryViolationError: 상위 클래스의 잠겨 있는(locked) 필드 '${foreignLocked.declaredIn}.${fieldName}'에 무단 대입했습니다.`,
      });
      continue;
    }
    diagnostics.push({
      code: 'undeclared-field-assign',
      severity: 'error',
      start: nameStart,
      end: nameEnd,
      message: `LustRuntimeError: '${role.name}' 인스턴스에 선언되지 않은 필드 '${fieldName}'에 대입할 수 없습니다. role 본문에 필드를 먼저 선언하세요.`,
    });
  }

  return diagnostics;
}

/**
 * Determines the enclosing function/method call and active parameter index at offset.
 */
function getCallContext(text, docInfo, offset) {
  const { masked } = docInfo;
  let parenDepth = 0;
  let bracketDepth = 0;
  let braceDepth = 0;
  let commaCount = 0;

  for (let i = offset - 1; i >= 0; i--) {
    const ch = masked[i];
    if (ch === ')') parenDepth++;
    else if (ch === ']') bracketDepth++;
    else if (ch === '}') braceDepth++;
    else if (ch === '[') {
      if (bracketDepth > 0) bracketDepth--;
    } else if (ch === '{') {
      if (braceDepth > 0) braceDepth--;
      else return null; // Escaped block without finding '('
    } else if (ch === ',' && parenDepth === 0 && bracketDepth === 0 && braceDepth === 0) {
      commaCount++;
    } else if (ch === '(') {
      if (parenDepth > 0) {
        parenDepth--;
      } else {
        // Found the enclosing '('! Extract callee identifier before it.
        let end = i;
        while (end > 0 && /[ \t]/.test(masked[end - 1])) end--;
        let start = end;
        while (start > 0 && /[A-Za-z0-9_]/.test(masked[start - 1])) start--;
        const calleeName = masked.slice(start, end);
        if (!calleeName) return null;

        // Check if preceded by '.'
        let dotPos = start - 1;
        while (dotPos >= 0 && /[ \t]/.test(masked[dotPos])) dotPos--;
        if (dotPos >= 0 && masked[dotPos] === '.') {
          const receiverExpr = extractReceiverExpression(text, masked, dotPos);
          const receiverType = inferExpressionType(receiverExpr, docInfo, dotPos);
          return {
            isMember: true,
            calleeName,
            receiverExpr,
            receiverType,
            activeParameter: commaCount,
            openParenOffset: i,
          };
        }

        return {
          isMember: false,
          calleeName,
          receiverExpr: null,
          receiverType: null,
          activeParameter: commaCount,
          openParenOffset: i,
        };
      }
    }
  }
  return null;
}

module.exports = {
  LineIndex,
  maskCode,
  analyzeDocument,
  inferExpressionType,
  extractReceiverExpression,
  findEnclosingRole,
  resolveVariableAt,
  getRoleMembers,
  findRoleInit,
  getAutoConstructorParams,
  getCallContext,
  isInRanges,
  defaultModuleAlias,
};
