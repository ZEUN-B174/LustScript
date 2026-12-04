'use strict';

const assert = require('assert');
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const REPO_ROOT = path.resolve(__dirname, '..');
const lang = require(path.join(REPO_ROOT, 'lustscript-vscode', 'languageData.js'));
const analyzer = require(path.join(REPO_ROOT, 'lustscript-vscode', 'analyzer.js'));

// 1. Language spec counts & metadata sync
assert.strictEqual(Object.keys(lang.KEYWORDS).length, 51, 'Expected 51 keywords');
assert.strictEqual(
  Object.keys(lang.BUILTINS).length,
  14,
  'Expected 14 builtin entries (12 global builtins + leash/yank keyword operators)'
);
assert.ok(lang.BUILTINS.leash && lang.BUILTINS.yank, 'Expected leash/yank signature entries in BUILTINS');
assert.strictEqual(Object.keys(lang.FITS_TYPES).length, 15, 'Expected 15 fits types');
assert.strictEqual(Object.keys(lang.ERROR_TYPES).length, 27, 'Expected 27 error types');
assert.strictEqual(
  Object.values(lang.ERROR_TYPES).filter((e) => e.catchable).length,
  25,
  'Expected 25 catchable LustRuntimeError types'
);
assert.strictEqual(lang.METHODS_BY_TYPE.List.length, 21, 'Expected 21 List methods');
assert.strictEqual(lang.METHODS_BY_TYPE.Dict.length, 15, 'Expected 15 Dict methods');
assert.strictEqual(lang.METHODS_BY_TYPE.String.length, 12, 'Expected 12 String methods');
assert.strictEqual(lang.STDLIB['std/pleasure'].members.length, 17, 'Expected 17 std/pleasure members');
assert.strictEqual(lang.STDLIB['std/afterglow'].members.length, 5, 'Expected 5 std/afterglow members');
assert.strictEqual(lang.FORBIDDEN_METHODS.join.byType.Partner, 'finish');
assert.strictEqual(lang.FORBIDDEN_METHODS.join.byType.Orgy, 'finish');
assert.strictEqual(lang.FORBIDDEN_METHODS.join.byType.List, 'lace');

// 2. maskCode: multiline plain strings and comments inside moan-string interpolation
const multilineCode = 'touch s = "hello\nclimax 123"\nforeplay { moan(s) } aftercare\n';
const masked1 = analyzer.maskCode(multilineCode);
assert.strictEqual(masked1.masked.length, multilineCode.length);
assert.ok(!masked1.masked.includes('climax'), 'Plain multiline string interior must be masked');

const moanCommentCode = 'touch x = 1\ntouch s = m"val={x /* climax */ + 2 // safeword\n}"\n';
const masked2 = analyzer.maskCode(moanCommentCode);
assert.strictEqual(masked2.masked.length, moanCommentCode.length);
assert.ok(!masked2.masked.includes('climax'), 'Block comment inside moan interpolation must be masked');
assert.ok(!masked2.masked.includes('safeword'), 'Line comment inside moan interpolation must be masked');
assert.ok(masked2.masked.includes('+ 2'), 'Expression inside moan interpolation must stay visible');

// 3. analyzeDocument: from-import typing, raw dynamic scope severity, roles, getCallContext
const sampleDoc = [
  'from "std/pleasure" invite PI, smooth',
  'invite "std/afterglow" as glow',
  'position raw_helper() {',
  '    touch h = stretch(1)',
  '    drain(h)',
  '}',
  'dom role Vault {',
  '    freeuse chastity TAG = "V"',
  '    exposed touch hp = 10',
  '    exposed position ping(a, b) { climax a + b }',
  '}',
  'foreplay {',
  '    touch v = Vault()',
  '    touch t = glow.pulse_ms()',
  '    touch r = v.ping(1, 2)',
  '    touch leaked = stretch(2)',
  '} aftercare',
].join('\n');

const info = analyzer.analyzeDocument(sampleDoc);
const piVar = info.variables.find((v) => v.name === 'PI');
const smoothVar = info.variables.find((v) => v.name === 'smooth');
assert.ok(piVar && piVar.inferredType === 'Number', 'PI should infer as Number');
assert.ok(smoothVar && smoothVar.inferredType === 'Position', 'smooth should infer as Position');

const rawDiags = info.diagnostics.filter((d) => d.code === 'raw-required');
assert.ok(
  rawDiags.some((d) => d.severity === 'warning'),
  'raw op inside helper position should be downgraded to warning'
);
assert.ok(
  rawDiags.some((d) => d.severity === 'error'),
  'raw op directly inside foreplay outside raw block should be error'
);

const pingCallIdx = sampleDoc.indexOf('v.ping(1, 2)') + 'v.ping(1, '.length;
const ctx = analyzer.getCallContext(sampleDoc, info, pingCallIdx);
assert.ok(ctx, 'getCallContext should resolve member call');
assert.strictEqual(ctx.isMember, true);
assert.strictEqual(ctx.calleeName, 'ping');
assert.strictEqual(ctx.receiverType, 'role:Vault');
assert.strictEqual(ctx.activeParameter, 1);

const staticMembers = analyzer.getRoleMembers(info, 'Vault', 'static');
assert.ok(
  staticMembers.fields.some((f) => f.name === 'TAG' && f.isConst === true),
  'getRoleMembers static mode should expose freeuse chastity field with isConst'
);

// 4. Optional check of built browser bundle if web/dist exists
const bundlePath = path.join(REPO_ROOT, 'web', 'dist', 'playground', 'vendor', 'lustscript-lang.js');
if (fs.existsSync(bundlePath)) {
  const bundleCode = fs.readFileSync(bundlePath, 'utf8');
  const sandbox = { window: {} };
  vm.runInNewContext(bundleCode, sandbox);
  const browserLang = sandbox.window.LustScriptLang;
  assert.ok(browserLang && browserLang.ERROR_TYPES, 'Browser bundle must expose ERROR_TYPES');
  assert.strictEqual(Object.keys(browserLang.ERROR_TYPES).length, 27);
  const bInfo = browserLang.analyzeDocument(sampleDoc);
  const bCtx = browserLang.getCallContext(sampleDoc, bInfo, pingCallIdx);
  assert.strictEqual(bCtx.calleeName, 'ping');
  assert.strictEqual(bCtx.activeParameter, 1);
}

console.log('[OK] All LustScript JS analyzer & languageData assertions passed.');
