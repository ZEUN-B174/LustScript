'use strict';

const assert = require('assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const vm = require('vm');

const REPO_ROOT = path.resolve(__dirname, '..');
const VSCODE_DIR = path.join(REPO_ROOT, 'lustscript-vscode');
const lang = require(path.join(VSCODE_DIR, 'languageData.js'));
const parser = require(path.join(VSCODE_DIR, 'parser.js'));
const analyzer = require(path.join(VSCODE_DIR, 'analyzer.js'));
const runner = require(path.join(VSCODE_DIR, 'runner.js'));

// 1. Language spec counts & metadata sync (v3.0.0)
assert.strictEqual(Object.keys(lang.KEYWORDS).length, 48, 'Expected 48 keywords');
assert.strictEqual(Object.keys(lang.BUILTINS).length, 11, 'Expected 11 global builtins');
assert.strictEqual(Object.keys(lang.CAST_TYPES).length, 5, 'Expected 5 roleplay_as types');
assert.strictEqual(Object.keys(lang.FITS_TYPES).length, 17, 'Expected 17 fits types');
assert.strictEqual(Object.keys(lang.ERROR_TYPES).length, 26, 'Expected 26 error types');
assert.strictEqual(
  Object.values(lang.ERROR_TYPES).filter((e) => e.catchable).length,
  24,
  'Expected 24 catchable LustRuntimeError types'
);
assert.strictEqual(lang.METHODS_BY_TYPE.List.length, 21, 'Expected 21 List methods');
assert.strictEqual(lang.METHODS_BY_TYPE.Dict.length, 15, 'Expected 15 Dict methods');
assert.strictEqual(lang.METHODS_BY_TYPE.Harem.length, 20, 'Expected 20 Harem methods');
assert.strictEqual(lang.METHODS_BY_TYPE.String.length, 12, 'Expected 12 String methods');
assert.strictEqual(lang.METHODS_BY_TYPE.Scar.length, 6, 'Expected 6 Scar properties');
assert.strictEqual(lang.METHODS_BY_TYPE.Cuffs.length, 2, 'Expected 2 Cuffs methods');
assert.strictEqual(lang.METHODS_BY_TYPE.Partner.length, 6, 'Expected 6 Partner members');
assert.strictEqual(lang.METHODS_BY_TYPE.Orgy.length, 4, 'Expected 4 Orgy members');
assert.strictEqual(Object.keys(lang.STDLIB).length, 4, 'Expected 4 standard modules');
assert.strictEqual(lang.STDLIB['std/pleasure'].members.length, 17, 'Expected 17 std/pleasure members');
assert.strictEqual(lang.STDLIB['std/afterglow'].members.length, 12, 'Expected 12 std/afterglow members');
assert.strictEqual(lang.STDLIB['std/pillowtalk'].members.length, 2, 'Expected 2 std/pillowtalk members');
assert.strictEqual(lang.STDLIB['std/chamber'].members.length, 12, 'Expected 12 std/chamber members');
assert.strictEqual(lang.FORBIDDEN_METHODS.join.byType.Partner, 'finish');
assert.strictEqual(lang.FORBIDDEN_METHODS.join.byType.Orgy, 'finish');
assert.strictEqual(lang.FORBIDDEN_METHODS.join.byType.List, 'lace');

// 2. maskCode: multiline strings, raw strings, and comments inside moan-string interpolation
const multilineCode = 'touch s = "hello\nclimax 123"\ntouch rs = r"raw\\climax"\nforeplay { moan(s) } aftercare\n';
const masked1 = analyzer.maskCode(multilineCode);
assert.strictEqual(masked1.masked.length, multilineCode.length);
assert.ok(!masked1.masked.includes('climax'), 'Plain/raw string interior must be masked');

const moanCommentCode = 'touch x = 1\ntouch s = m"val={x /* climax */ + 2 // safeword\n}"\n';
const masked2 = analyzer.maskCode(moanCommentCode);
assert.strictEqual(masked2.masked.length, moanCommentCode.length);
assert.ok(!masked2.masked.includes('climax'), 'Block comment inside moan interpolation must be masked');
assert.ok(!masked2.masked.includes('safeword'), 'Line comment inside moan interpolation must be masked');
assert.ok(masked2.masked.includes('+ 2'), 'Expression inside moan interpolation must stay visible');

// 3. analyzeDocument, getCallContext, getRoleMembers, getAutoConstructorParams
const sampleDoc = [
  'from "std/pleasure" invite PI, smooth',
  'invite "std/afterglow" as glow',
  'dom role Vault {',
  '    freeuse chastity TAG = "V"',
  '    exposed touch hp = 10',
  '    intimate touch note = "hidden"',
  '    chastity kind = "vault"',
  '    exposed position ping(a, b) { climax a + b }',
  '}',
  'foreplay {',
  '    touch v = Vault(25)',
  '    touch t = glow.pulse_ms()',
  '    touch r = v.ping(1, 2)',
  '} aftercare',
].join('\n');

const info = analyzer.analyzeDocument(sampleDoc);
const piVar = info.variables.find((v) => v.name === 'PI');
const smoothVar = info.variables.find((v) => v.name === 'smooth');
assert.ok(piVar && piVar.inferredType === 'Number', 'PI should infer as Number');
assert.ok(smoothVar && smoothVar.inferredType === 'Position', 'smooth should infer as Position');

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

const autoParams = analyzer.getAutoConstructorParams(info, 'Vault');
assert.deepStrictEqual(
  autoParams.map((p) => p.name),
  ['hp'],
  'Auto constructor must include only exposed mutable touch fields'
);

// 4. Parser 1:1 validation on all repo .ah files (0 parser syntax errors)
for (const ahFile of ['hello.ah', 'hello_world.ah', 'demo.ah', 'velvet_trial.ah']) {
  const src = fs.readFileSync(path.join(REPO_ROOT, ahFile), 'utf8');
  const parsed = parser.parseLustScript(src);
  assert.strictEqual(
    parsed.diagnostics.length,
    0,
    `${ahFile} should parse with 0 syntax diagnostics, got: ${JSON.stringify(parsed.diagnostics)}`
  );
}

// 5. Foreign-language, forbidden methods, aftercare, and premature climax diagnostics
{
  const foreignCode = [
    'def check(x) {',
    '  let n = 1',
    '  const MAX = 10',
    '  # python comment',
    '  if (!x && n === 1) {',
    '    n++',
    '  } elif (n !== 2 || x) {',
    '    return n',
    '  } else {',
    '    return MAX',
    '  }',
    '}',
  ].join('\n');
  const res = analyzer.analyzeDocument(foreignCode);
  const byFix = (rep) => res.diagnostics.find((d) => d.quickFix && d.quickFix.replaceText && d.quickFix.replaceText.trim() === rep);
  assert.ok(byFix('position'), 'def should suggest position');
  assert.ok(byFix('touch'), 'let should suggest touch');
  assert.ok(byFix('chastity'), 'const should suggest chastity');
  assert.ok(byFix('//'), '# should suggest //');
  assert.ok(byFix('tease'), 'if should suggest tease');
  assert.ok(byFix('not'), '! should suggest not');
  assert.ok(byFix('and'), '&& should suggest and');
  assert.ok(byFix('=='), '=== should suggest ==');
  assert.ok(byFix('harder'), '++ should suggest harder');
  assert.ok(byFix('rough tease'), 'elif should suggest rough tease');
  assert.ok(byFix('!='), '!== should suggest !=');
  assert.ok(byFix('or'), '|| should suggest or');
  assert.ok(byFix('climax'), 'return should suggest climax');
  assert.ok(byFix('rough'), 'else should suggest rough');
}

{
  const diagCode = [
    'foreplay {',
    '  touch arr = [1, 2]',
    '  arr.append(3)',
    '  position bad() {',
    '    climax 1',
    '    moan(2)',
    '  }',
    '}',
  ].join('\n');
  const res = analyzer.analyzeDocument(diagCode);
  assert.ok(res.diagnostics.some((d) => d.code === 'no-aftercare' && d.severity === 'warning'), 'Missing aftercare warning');
  assert.ok(res.diagnostics.some((d) => d.code === 'forbidden-method' && d.quickFix.replaceText === 'slide_in'), '.append -> .slide_in');
  assert.ok(res.diagnostics.some((d) => d.code === 'premature-climax'), 'Code after climax must be flagged');
}

// 6. runner.js package resolution and terminal quoting
{
  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), 'lust-runner-'));
  try {
    const pkgDir = path.join(tmpDir, 'lustscript');
    fs.mkdirSync(pkgDir);
    fs.writeFileSync(path.join(pkgDir, '__init__.py'), '__version__ = "3.0.0"\n', 'utf8');
    fs.writeFileSync(path.join(pkgDir, '__main__.py'), 'from lustscript.cli import main\n', 'utf8');
    const scriptFile = path.join(tmpDir, 'test.ah');
    fs.writeFileSync(scriptFile, 'moan(1)\n', 'utf8');

    const pyName = process.platform === 'win32' ? 'python.exe' : 'python3';
    const fakePy = path.join(tmpDir, pyName);
    fs.writeFileSync(fakePy, '', 'utf8');

    const resolved = runner.resolvePythonRuntime({
      workspaceFolders: [tmpDir],
      targetFile: scriptFile,
      pythonPath: fakePy,
    });
    assert.strictEqual(resolved.ok, true);
    assert.deepStrictEqual(resolved.argsPrefix, ['-m', 'lustscript']);
    assert.strictEqual(resolved.packageRoot, tmpDir);

    const parts = runner.buildRunCommandParts(resolved, scriptFile, { quiet: true });
    assert.deepStrictEqual(parts, [fakePy, '-m', 'lustscript', '-q', scriptFile]);

    const psCmd = runner.formatTerminalCommand(parts, 'powershell', { pythonPath: resolved.packageRoot });
    assert.ok(psCmd.includes('$env:PYTHONPATH'), 'PowerShell command must set PYTHONPATH');

    const posixCmd = runner.formatTerminalCommand(parts, 'posix', { pythonPath: resolved.packageRoot });
    assert.ok(posixCmd.includes('PYTHONPATH='), 'POSIX command must set PYTHONPATH');
  } finally {
    fs.rmSync(tmpDir, { recursive: true, force: true });
  }
}

// 7. Browser bundle (web/dist/playground/vendor/lustscript-lang.js) load check if built
const bundlePath = path.join(REPO_ROOT, 'web', 'dist', 'playground', 'vendor', 'lustscript-lang.js');
if (fs.existsSync(bundlePath)) {
  const bundleSrc = fs.readFileSync(bundlePath, 'utf8');
  const sandbox = { window: {} };
  vm.runInNewContext(bundleSrc, sandbox);
  assert.ok(sandbox.window.LustScriptLang, 'Browser bundle must attach window.LustScriptLang');
  assert.strictEqual(Object.keys(sandbox.window.LustScriptLang.KEYWORDS).length, 48);
  const bRes = sandbox.window.LustScriptLang.analyzeDocument('foreplay { moan(1) } aftercare');
  assert.strictEqual(bRes.diagnostics.length, 0);
}

console.log('test_js_analyzer.js: ALL v3.0.0 CHECKS PASSED');
