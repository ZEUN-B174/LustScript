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

// 1. Language spec counts & metadata sync
assert.strictEqual(Object.keys(lang.KEYWORDS).length, 55, 'Expected 55 keywords');
assert.strictEqual(
  Object.keys(lang.BUILTINS).length,
  19,
  'Expected 19 builtin entries (17 global builtins + leash/yank keyword operators)'
);
assert.ok(lang.BUILTINS.leash && lang.BUILTINS.yank && lang.BUILTINS.harem && lang.BUILTINS.flesh && lang.BUILTINS.pipe && lang.BUILTINS.race && lang.BUILTINS.swear, 'Expected v2.4 entries in BUILTINS');
assert.strictEqual(Object.keys(lang.FITS_TYPES).length, 23, 'Expected 23 fits types');
assert.strictEqual(Object.keys(lang.ERROR_TYPES).length, 32, 'Expected 32 error types');
assert.strictEqual(
  Object.values(lang.ERROR_TYPES).filter((e) => e.catchable).length,
  30,
  'Expected 30 catchable LustRuntimeError types'
);
assert.strictEqual(lang.METHODS_BY_TYPE.List.length, 21, 'Expected 21 List methods');
assert.strictEqual(lang.METHODS_BY_TYPE.Dict.length, 15, 'Expected 15 Dict methods');
assert.strictEqual(lang.METHODS_BY_TYPE.String.length, 12, 'Expected 12 String methods');
assert.strictEqual(lang.METHODS_BY_TYPE.Set.length, 20, 'Expected 20 Set methods');
assert.strictEqual(lang.METHODS_BY_TYPE.Flow.length, 8, 'Expected 8 Flow methods');
assert.strictEqual(lang.METHODS_BY_TYPE.Bytes.length, 6, 'Expected 6 Bytes methods');
assert.strictEqual(lang.METHODS_BY_TYPE.Vow.length, 4, 'Expected 4 Vow methods');
assert.strictEqual(lang.METHODS_BY_TYPE.Pipe.length, 6, 'Expected 6 Pipe methods');
assert.strictEqual(lang.METHODS_BY_TYPE.Server.length, 7, 'Expected 7 Server members');
assert.strictEqual(lang.METHODS_BY_TYPE.Error.length, 7, 'Expected 7 Error properties');
assert.strictEqual(lang.STDLIB['std/pleasure'].members.length, 17, 'Expected 17 std/pleasure members');
assert.strictEqual(lang.STDLIB['std/afterglow'].members.length, 12, 'Expected 12 std/afterglow members');
assert.strictEqual(lang.STDLIB['std/vault'].members.length, 23, 'Expected 23 std/vault members');
assert.strictEqual(lang.STDLIB['std/chamber'].members.length, 12, 'Expected 12 std/chamber members');
assert.strictEqual(lang.STDLIB['std/pillowtalk'].members.length, 4, 'Expected 4 std/pillowtalk members');
assert.strictEqual(lang.STDLIB['std/fetish'].members.length, 8, 'Expected 8 std/fetish members');
assert.strictEqual(lang.STDLIB['std/tryst'].members.length, 9, 'Expected 9 std/tryst members');
assert.strictEqual(lang.STDLIB['std/trial'].members.length, 5, 'Expected 5 std/trial members');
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

// 5. Strict syntax & foreign-language diagnostics (Issue #10)
{
  // if / elif / else / && / || / ! / === / !== / ++ / # / return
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
  const byFix = (rep) => res.diagnostics.find((d) => d.quickFix && d.quickFix.replaceText.trim() === rep);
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
  // while / for / try / catch / finally / throw / class / extends / implements / public / private / static / this / super
  const oopForeign = [
    'interface Greeter { position hi() }',
    'dom role Base { exposed position hi() {} }',
    'class Child extends Base implements Greeter {',
    '  public touch x = 1',
    '  private touch secret = 2',
    '  static touch count = 0',
    '  override exposed position hi() {',
    '    moan(this.x)',
    '    super.hi()',
    '    try { throw "boom" } catch (e) { whimper(e) } finally { moan("done") }',
    '  }',
    '}',
  ].join('\n');
  const res = analyzer.analyzeDocument(oopForeign);
  const fixes = new Set(res.diagnostics.filter((d) => d.quickFix).map((d) => d.quickFix.replaceText));
  for (const expected of ['contract', 'role', 'sub', 'submits_to', 'exposed', 'locked', 'freeuse', 'obey', 'self', 'master', 'beg', 'spank', 'punish', 'soothe']) {
    assert.ok(fixes.has(expected), `Expected quick fix '${expected}', got: ${[...fixes].join(', ')}`);
  }
}

{
  // Foreign literals (true/False/None), console.log, undeclared assign, undefined typo
  const semCode = [
    'foreplay {',
    '  touch a = true',
    '  touch b = False',
    '  touch c = None',
    '  console.log(a, b, c)',
    '  x = 42',
    '  touch count = 1',
    '  moan(coutn)',
    '} aftercare',
  ].join('\n');
  const res = analyzer.analyzeDocument(semCode);
  assert.ok(res.diagnostics.some((d) => d.quickFix && d.quickFix.replaceText === 'hard'), 'true -> hard');
  assert.ok(res.diagnostics.some((d) => d.quickFix && d.quickFix.replaceText === 'soft'), 'False -> soft');
  assert.ok(res.diagnostics.some((d) => d.quickFix && d.quickFix.replaceText === 'dry'), 'None -> dry');
  assert.ok(res.diagnostics.some((d) => d.quickFix && d.quickFix.replaceText === 'moan'), 'console.log -> moan');
  assert.ok(
    res.diagnostics.some((d) => d.code === 'undeclared-assign' && d.quickFix && d.quickFix.insertText === 'touch '),
    'x = 42 should trigger undeclared-assign with touch quick fix'
  );
  assert.ok(
    res.diagnostics.some((d) => d.code === 'undefined-identifier' && d.message.includes('coutn')),
    'coutn should trigger undefined-identifier'
  );

  // checkUndefined: false disables undefined-identifier and undeclared-assign
  const relaxed = analyzer.analyzeDocument('foreplay { x = 1; moan(coutn) } aftercare', { checkUndefined: false });
  assert.strictEqual(relaxed.diagnostics.filter((d) => d.code === 'undefined-identifier' || d.code === 'undeclared-assign').length, 0);
}

{
  // Core syntax & semantic violations
  const syntaxCases = [
    ['climax outside fn', 'foreplay { climax 1 } aftercare', 'syntax-error'],
    ['safeword outside loop', 'foreplay { safeword } aftercare', 'syntax-error'],
    ['undefined decorator', '@unknown\nposition f() {}', 'undefined-identifier'],
    ['getter outside role', '@getter\nposition f() {}', 'syntax-error'],
    ['invalid roleplay_as', 'touch x = 1 roleplay_as Int', 'syntax-error'],
    ['invalid punish error', 'beg { moan(1) } punish (ValueError as e) { moan(e) }', 'syntax-error'],
    ['reserved keyword var', 'touch hard = 1', 'syntax-error'],
    ['unclosed string', 'touch s = "abc', 'syntax-error'],
    ['unclosed block comment', '/* unclosed', 'syntax-error'],
    ['bad hex number', 'touch n = 0xGG', 'syntax-error'],
    ['empty moan interp', 'touch s = m"{}"', 'syntax-error'],
    ['builtin shadow', 'touch moan = 1', 'chastity-redeclare'],
    ['chastity redeclare', 'foreplay { chastity A = 1; touch A = 2 } aftercare', 'chastity-redeclare'],
    ['bool arithmetic', 'foreplay { moan(hard + 1) } aftercare', 'invalid-operator-types'],
    ['dict concat', 'foreplay { moan({"a": 1} + {"b": 2}) } aftercare', 'invalid-operator-types'],
    ['self in freeuse', 'role R { freeuse position f() { moan(self) } }', 'invalid-self-in-freeuse'],
    ['disobedience', 'dom role P { locked position f() {} }\nrole C sub P { obey exposed position f() {} }', 'disobedience'],
    ['contract breach', 'contract C { crave position run(a, b) }\nrole R submits_to C { exposed position run(a) {} }', 'contract-breach'],
    ['unknown stdlib member', 'from "std/pleasure" invite PI, nonexistent', 'unknown-stdlib-member'],
  ];
  for (const [label, code, expectedCode] of syntaxCases) {
    const res = analyzer.analyzeDocument(code);
    assert.ok(
      res.diagnostics.some((d) => d.code === expectedCode),
      `Case '${label}' expected diagnostic code '${expectedCode}', got: ${JSON.stringify(res.diagnostics.map((d) => d.code))}`
    );
  }
}

{
  // Zero false positives on valid LustScript edge cases
  const validEdgeCases = [
    'foreplay { touch default = 1; touch match = 2; moan(default + match) } aftercare',
    'foreplay { touch x; x = 1; moan(x + 2) } aftercare',
    'position dep(a, b = a * 2) { climax a + b }\nforeplay { moan(dep(3)) } aftercare',
    'foreplay { touch n = 10; moan(n fits Number, n fits dry) } aftercare',
  ];
  for (const code of validEdgeCases) {
    const res = analyzer.analyzeDocument(code);
    assert.strictEqual(
      res.diagnostics.length,
      0,
      `Valid edge case should have 0 diagnostics, got: ${JSON.stringify(res.diagnostics)}`
    );
  }
}

// 6. Runner helper & package.json checks (Issue #8)
{
  assert.strictEqual(runner.detectShellKind('C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe', 'win32'), 'powershell');
  assert.strictEqual(runner.detectShellKind('C:\\Program Files\\PowerShell\\7\\pwsh.exe', 'win32'), 'powershell');
  assert.strictEqual(runner.detectShellKind('C:\\Windows\\System32\\cmd.exe', 'win32'), 'cmd');
  assert.strictEqual(runner.detectShellKind('C:\\Program Files\\Git\\bin\\bash.exe', 'win32'), 'posix');
  assert.strictEqual(runner.detectShellKind('/bin/zsh', 'darwin'), 'posix');

  const psCmd = runner.formatTerminalCommand(['C:\\My Dir\\lustscript.exe', "C:\\O'Reilly\\test.ah"], 'powershell', {
    cwd: 'C:\\My Dir',
    clear: true,
  });
  assert.strictEqual(
    psCmd,
    "Clear-Host; Set-Location -LiteralPath 'C:\\My Dir'; & 'C:\\My Dir\\lustscript.exe' 'C:\\O''Reilly\\test.ah'"
  );

  const cmdCmd = runner.formatTerminalCommand(['C:\\My Dir\\lustscript.exe', 'C:\\test.ah'], 'cmd', {
    cwd: 'C:\\My Dir',
    clear: false,
  });
  assert.strictEqual(cmdCmd, 'cd /d "C:\\My Dir" && "C:\\My Dir\\lustscript.exe" C:\\test.ah');

  const posixCmd = runner.formatTerminalCommand(['/usr/local/bin/lustscript', "/tmp/it's.ah"], 'posix', {
    cwd: '/tmp',
    clear: true,
  });
  assert.strictEqual(posixCmd, "clear && cd '/tmp' && '/usr/local/bin/lustscript' '/tmp/it'\\''s.ah'");

  // Repo Python runtime detection
  const pyResolved = runner.resolvePythonRuntime({
    targetFile: path.join(REPO_ROOT, 'hello.ah'),
    workspaceFolders: [REPO_ROOT],
    extensionPath: VSCODE_DIR,
  });
  assert.strictEqual(pyResolved.ok, true, `Expected Python runtime to resolve: ${pyResolved.reason}`);
  assert.strictEqual(pyResolved.mode, 'python');
  assert.strictEqual(path.resolve(pyResolved.scriptPath), path.resolve(path.join(REPO_ROOT, 'LustScript.py')));

  const parts = runner.buildRunCommandParts(pyResolved, path.join(REPO_ROOT, 'hello.ah'), {
    quiet: true,
    extraArgs: ['-i'],
  });
  assert.ok(parts.includes('-q') && parts.includes('-i'), 'buildRunCommandParts should include -q and extraArgs');

  const checkParts = runner.buildRunCommandParts(pyResolved, path.join(REPO_ROOT, 'hello.ah'), { check: true });
  assert.ok(checkParts.includes('--check'), 'buildRunCommandParts should include --check');

  // Auto mode inside repo prefers workspace LustScript.py
  const autoRepo = runner.resolveRuntime('auto', {
    targetFile: path.join(REPO_ROOT, 'hello.ah'),
    workspaceFolders: [REPO_ROOT],
    extensionPath: VSCODE_DIR,
  });
  assert.strictEqual(autoRepo.ok, true);
  assert.strictEqual(autoRepo.mode, 'python');

  // Explicit executable resolution with temporary mock binary
  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), 'lust-runner-test-'));
  try {
    const fakeBin = path.join(tmpDir, process.platform === 'win32' ? 'lustscript.exe' : 'lustscript');
    fs.writeFileSync(fakeBin, 'stub', 'utf8');
    const exeResolved = runner.resolveExecutableRuntime({
      executablePath: fakeBin,
      workspaceFolders: [tmpDir],
    });
    assert.strictEqual(exeResolved.ok, true);
    assert.strictEqual(exeResolved.mode, 'executable');
    assert.strictEqual(exeResolved.executable, fakeBin);

    const missingExe = runner.resolveExecutableRuntime({
      executablePath: path.join(tmpDir, 'does_not_exist.exe'),
      workspaceFolders: [tmpDir],
    });
    assert.strictEqual(missingExe.ok, false);

    // PATH executable must take precedence over stale workspace dist/ binary
    const pathBinDir = path.join(tmpDir, 'global-bin');
    const wsDistDir = path.join(tmpDir, 'ws', 'dist');
    fs.mkdirSync(pathBinDir, { recursive: true });
    fs.mkdirSync(wsDistDir, { recursive: true });
    const binFileName = process.platform === 'win32' ? 'lustscript.exe' : 'lustscript';
    const globalBin = path.join(pathBinDir, binFileName);
    const staleDistBin = path.join(wsDistDir, binFileName);
    fs.writeFileSync(globalBin, 'global', 'utf8');
    fs.writeFileSync(staleDistBin, 'stale', 'utf8');
    const pathPreferred = runner.resolveExecutableRuntime({
      workspaceFolders: [path.join(tmpDir, 'ws')],
      env: { PATH: pathBinDir },
    });
    assert.strictEqual(pathPreferred.ok, true);
    assert.strictEqual(pathPreferred.source, 'path');
    assert.strictEqual(pathPreferred.executable, globalBin);

    // Real python.exe in later PATH entry must take precedence over py.exe in earlier entry
    if (process.platform === 'win32') {
      const winDir = path.join(tmpDir, 'win');
      const pyDir = path.join(tmpDir, 'py313');
      fs.mkdirSync(winDir, { recursive: true });
      fs.mkdirSync(pyDir, { recursive: true });
      fs.writeFileSync(path.join(winDir, 'py.exe'), 'stub', 'utf8');
      fs.writeFileSync(path.join(pyDir, 'python.exe'), 'stub', 'utf8');
      const pyPref = runner.resolvePythonRuntime({
        interpreterPath: path.join(REPO_ROOT, 'LustScript.py'),
        workspaceFolders: [REPO_ROOT],
        env: { PATH: `${winDir};${pyDir}` },
      });
      assert.strictEqual(pyPref.ok, true);
      assert.strictEqual(pyPref.executable, path.join(pyDir, 'python.exe'));
      assert.strictEqual(pyPref.argsPrefix.length, 1);
    }
  } finally {
    fs.rmSync(tmpDir, { recursive: true, force: true });
  }

  // Verify package.json commands & right-click menus
  const pkg = JSON.parse(fs.readFileSync(path.join(VSCODE_DIR, 'package.json'), 'utf8'));
  const cmdIds = new Set((pkg.contributes.commands || []).map((c) => c.command));
  assert.ok(cmdIds.has('lustscript.runFile'), 'Missing lustscript.runFile command');
  assert.ok(cmdIds.has('lustscript.runFileExecutable'), 'Missing lustscript.runFileExecutable command');
  assert.ok(cmdIds.has('lustscript.runFilePython'), 'Missing lustscript.runFilePython command');
  assert.ok(cmdIds.has('lustscript.checkFile'), 'Missing lustscript.checkFile command');
  assert.ok(
    (pkg.contributes.menus['explorer/context'] || []).some((m) => m.command === 'lustscript.runFileExecutable') &&
      (pkg.contributes.menus['explorer/context'] || []).some((m) => m.command === 'lustscript.runFilePython'),
    'explorer/context must include both exe and Python run commands'
  );
  assert.ok(
    (pkg.contributes.menus['editor/context'] || []).some((m) => m.command === 'lustscript.runFileExecutable') &&
      (pkg.contributes.menus['editor/context'] || []).some((m) => m.command === 'lustscript.runFilePython'),
    'editor/context must include both exe and Python run commands'
  );
}

// 7. v2.4 syntax & analyzer checks (taboo, tease_out, locked module decl, moan format spec, harem)
{
  const v24Code = [
    'invite "std/vault" as vault',
    'invite "std/chamber" as chamber',
    'invite "std/pillowtalk" as pt',
    'invite "std/fetish" as rx',
    'locked chastity _SECRET = "x"',
    'taboo MyErr',
    'taboo SubErr sub MyErr',
    'position counter(n) {',
    '    caress i in 0 edging n {',
    '        tease_out i',
    '    }',
    '}',
    'foreplay {',
    '    touch s = harem([1, 2, 2])',
    '    touch f = counter(3)',
    '    touch txt = m"{3.14159:.2f}"',
    '    beg {',
    '        spank SubErr("boom")',
    '    } punish (MyErr as e) {',
    '        tease (e fits SubErr) { spank }',
    '    }',
    '} aftercare',
  ].join('\n');
  const v24Parsed = parser.parseLustScript(v24Code);
  assert.strictEqual(
    v24Parsed.diagnostics.length,
    0,
    `v2.4 valid code should have 0 parser diagnostics, got: ${JSON.stringify(v24Parsed.diagnostics)}`
  );
  const v24Analyzed = analyzer.analyzeDocument(v24Code);
  const v24Errors = v24Analyzed.diagnostics.filter((d) => d.severity === 'error');
  assert.strictEqual(
    v24Errors.length,
    0,
    `v2.4 valid code should have 0 analyzer errors, got: ${JSON.stringify(v24Errors)}`
  );

  // Invalid v2.4 cases
  const badGen = parser.parseLustScript('crave position g() { tease_out 1 }');
  assert.ok(badGen.diagnostics.length > 0, 'crave + tease_out must be rejected by JS parser');
  const badLocked = parser.parseLustScript('foreplay { locked touch x = 1 } aftercare');
  assert.ok(badLocked.diagnostics.length > 0, 'locked inside block must be rejected by JS parser');
}

// 8. Check built browser bundle if web/dist exists
const bundlePath = path.join(REPO_ROOT, 'web', 'dist', 'playground', 'vendor', 'lustscript-lang.js');
if (fs.existsSync(bundlePath)) {
  const bundleCode = fs.readFileSync(bundlePath, 'utf8');
  const sandbox = { window: {} };
  vm.runInNewContext(bundleCode, sandbox);
  const browserLang = sandbox.window.LustScriptLang;
  assert.ok(browserLang && browserLang.ERROR_TYPES, 'Browser bundle must expose ERROR_TYPES');
  assert.ok(typeof browserLang.parseLustScript === 'function', 'Browser bundle must expose parseLustScript');
  assert.strictEqual(Object.keys(browserLang.ERROR_TYPES).length, 32);
  const bInfo = browserLang.analyzeDocument(sampleDoc);
  const bCtx = browserLang.getCallContext(sampleDoc, bInfo, pingCallIdx);
  assert.strictEqual(bCtx.calleeName, 'ping');
  assert.strictEqual(bCtx.activeParameter, 1);

  const bBad = browserLang.analyzeDocument('foreplay { touch x = 1; if (x > 0) { moan(x) } } aftercare');
  assert.ok(
    bBad.diagnostics.some((d) => d.code === 'foreign-keyword' && d.quickFix && d.quickFix.replaceText === 'tease'),
    'Browser bundle must catch foreign if keyword and offer tease Quick Fix'
  );
}

console.log('[OK] All LustScript JS parser, analyzer, runner & languageData assertions passed.');
