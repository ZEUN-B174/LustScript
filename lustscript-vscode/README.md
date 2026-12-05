# LustScript (.ah) VS Code Extension (v1.7.0)

LustScript v2.4 (Full-Immersion Edition) 전용 VS Code 확장 패키지입니다. 외부 의존성(`node_modules`) 없이 순수 JavaScript로 동작합니다.

## 제공 기능

- **문법 하이라이팅 & 괄호/주석 지원**: 55개 예약어(`vow`, `embrace` 포함), 17개 전역 내장 함수(`flesh`, `pipe`, `race`, `swear` 포함), 전용 메서드(`Bytes`/`Vow`/`Pipe`/`Server`/`Flow`/`Set` 포함), `~/`·`??`·`?.`·비트 연산자, `b"..."` 바이트 리터럴, 확장 숫자(`1_000`, `1e5`, `0xff`)·유니코드 이스케이프(`\u{...}`), Moan-string(`m"...{expr:spec}..."`) 보간 하이라이팅, `@gag`/`@blindfold`/`@getter`/`@setter`/사용자 정의 `@expr`, 2종 주석(`//`, `/* */`)
- **원클릭 파일 실행 (exe / Python) & 문법 검사 (`--check`)**:
  - 탐색기(`.ah` 파일 우클릭), 에디터 본문 우클릭, 탭 우클릭 메뉴에서 **exe (`lustscript`/`ah`) 기반 실행** 및 **Python (`LustScript.py`) 기반 실행**, **`--check` 문법 검사**를 바로 실행
  - 에디터 우측 상단 재생(▶) 버튼(`LustScript: 파일 실행`)은 기본 모드(`auto` / `executable` / `python`)에 따라 통합 터미널에서 실행하며, `swallow()` 표준 입력과 UTF-8 출력을 완벽 지원
  - 실행기 미탐지 시 파일 선택/다른 런타임 전환/설정 열기 안내 제공
- **스마트 자동완성 (IntelliSense)**:
  - 키워드, 전역 함수, `@` 데코레이터, `roleplay_as` / `fits` 타입, `invite "..."` 및 `from "..." invite ...` 표준·로컬 모듈 경로 자동완성
  - 경량 타입 추론을 통한 `.` 뒤 컨텍스트별 메서드 추천 (`List`/`Dict`/`Set`/`String`/`Bytes`/`Vow`/`Flow`/`Promise`/`Cuffs`/`Partner`/`Orgy`/`Pipe`/`Server`, 8개 표준 모듈 `std/*`, `self`/`master`/`role` 인스턴스·프로퍼티 및 `freeuse` 정적 멤버, 외부 `.ah` 모듈 export)
- **호버 문서 (Hover)**: 키워드·함수·메서드·특수 메서드(`init`, `moan_as`, `master.init`)·표준 모듈·사용자 정의 심볼에 마우스를 올리면 시그니처, 한글 설명, 예제 표시
- **함수 인자 힌트 (Signature Help)**: `(` 또는 `,` 입력 시 내장 함수·전용 메서드·표준 모듈·사용자 `position` 및 `role` 생성자(`init` / 자동 생성자) 매개변수 팝업
- **엄격한 실시간 파서 진단 & Quick Fix (전구 버튼)**:
  - `LustScript.py`와 1:1 호환되는 내장 렉서/재귀 하강 파서(`parser.js`)로 닫히지 않은 문자열/주석/괄호, 잘못된 이스케이프·숫자·데코레이터·`punish` 예외 타입·`roleplay_as` 타입, 함수 밖 `climax`, 루프 밖 `safeword`/`deeper`, 예약어 식별자 오용, 매개변수 중복·순서 오류 등을 실시간 감지
  - 타 언어 습관(`if`/`elif`/`else`, `for`/`while`, `def`/`function`, `let`/`var`/`const`, `class`/`extends`/`implements`, `return`/`break`/`continue`, `try`/`catch`/`except`/`finally`, `throw`/`raise`, `true`/`false`/`None`/`null`, `this`/`super`, `&&`/`||`/`!`/`===`/`!==`/`++`/`--`/`#` 주석, `console.log()`)을 즉시 잡아내고 원클릭 LustScript 치환 Quick Fix 제공
  - 선언되지 않은 변수 대입(`x = 1` → `touch x = 1` 원클릭 추가), 미선언 식별자, `chastity`/내장 함수 재선언, 불리언 산술/비교·딕셔너리 `+`·문자열+숫자 결합, `obey`/`contract` 위반, 표준 모듈 미존재 멤버(`from "std/..." invite ...`) 검사
  - `.append()`, `.sort()`, `.insert()`, `.remove()`, `.clear()`, `.split()`, `.strip()`, `len()`, `typeof()` 등 차단된 파이썬/JS 메서드·함수 감지 및 원클릭 치환
  - `foreplay` 뒤 `aftercare` 누락 경고 및 원클릭 추가, `raw { ... }` 밖 저수준 호출, `climax` 뒤 도달 불가 코드, `beg`/`soothe` 오류, 일반 `role` 상속, `role` 내 미선언·상위 `locked` 필드 대입 및 `freeuse` 내 `self`/`master` 사용 감지
- **정의로 이동 (`Ctrl+클릭` / `F12`) & 아웃라인 (`Ctrl+Shift+O`)**: 파일 내 변수·함수·`role`·`contract` 및 `invite` 로컬 `.ah` 파일로 이동
- **코드 스니펫 25종, 보라색 하트 아이콘, Velvet Manor Dark 전용 테마**

## 설치 / 업데이트 방법

### 1) 로컬 폴더 복사 (가장 간편)

이 `lustscript-vscode` 폴더를 아래 VS Code 확장 경로에 복사(또는 덮어쓰기)한 뒤, VS Code에서 `Ctrl+Shift+P` -> `Developer: Reload Window`를 실행하세요.

- **Windows:** `C:\Users\<사용자명>\.vscode\extensions\lustscript-vscode`
- **macOS / Linux:** `~/.vscode/extensions/lustscript-vscode`

### 2) `.vsix` 패키지로 빌드해 설치 (배포용)

```bash
cd lustscript-vscode
npx @vscode/vsce package
code --install-extension lustscript-lang-1.7.0.vsix
```

## 설정

- `lustscript.diagnostics.enable` (기본값 `true`): `.ah` 파일 실시간 정적 진단 및 Quick Fix 활성화 여부
- `lustscript.diagnostics.checkUndefined` (기본값 `true`): 선언되지 않은 식별자 및 `touch` 없는 변수 대입 검사 활성화 여부
- `lustscript.runner.mode` (기본값 `"auto"`): 상단 재생 버튼(`LustScript: 파일 실행`) 기본 런타임 (`"auto"` / `"executable"` / `"python"`)
- `lustscript.runner.executablePath` (기본값 `""`): `lustscript` / `ah` 실행 파일 경로 (비워 두면 PATH 및 기본 설치 경로에서 자동 탐색)
- `lustscript.runner.pythonPath` (기본값 `""`): Python 실행 파일 경로 (비워 두면 자동 탐색)
- `lustscript.runner.interpreterPath` (기본값 `""`): `LustScript.py` 경로 (`${workspaceFolder}` 지원, 비워 두면 파일 상위 폴더/워크스페이스에서 자동 탐색)
- `lustscript.runner.quiet` (기본값 `false`): 실행 시 `-q` (`--quiet`) 옵션을 전달해 `whisper()` 출력 숨김
- `lustscript.runner.saveBeforeRun` (기본값 `true`): 실행·검사 전 변경된 `.ah` 파일 자동 저장
- `lustscript.runner.clearTerminal` (기본값 `false`): 매 실행 전 LustScript 통합 터미널 화면 지우기
- `lustscript.runner.extraArgs` (기본값 `[]`): 실행 시 파일 경로 앞에 추가로 전달할 CLI 인자 (예: `["-i"]`)

## 라이선스

이 확장은 **MIT License** 하에 배포됩니다. 자세한 내용은 [`LICENSE`](LICENSE) 파일을 참고하세요.
