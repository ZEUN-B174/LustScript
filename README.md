# LustScript (`.ah`) v2.3 — Full-Immersion Edition
공식 홈페이지: https://zeun-b174.github.io/LustScript/

컴퓨터공학의 핵심 개념(렉시컬 스코프, 클로저, 데코레이터, 가상 포인터·힙 메모리, OOP·정적 멤버·인터페이스·접근 제어, 비동기 Promise, 뮤텍스·스레드 풀, 모듈 시스템)을 **LustScript** 어휘와 세계관으로 구현한 단일 파일 재귀 하강(Recursive-Descent) 인터프리터입니다. 왜 이딴걸 만들었는지 궁금하시다면 아니 원래는 걍 심심풀이로 만들려던거였는데 llm이랑 신나서 대화하다가 이지경까지 옴;

- **단일 파일 · 무의존성**: Python 표준 라이브러리만 사용하며 별도 패키지 설치가 필요 없습니다.
- **완전한 몰입(Full-Immersion)**: 파이썬 내장 메서드의 누수를 차단하고 리스트·딕셔너리·문자열 전용 메서드와 27종 커스텀 예외(`LustRuntimeError` 계열 25종)를 제공합니다.
- **실용적인 실행 환경**: `.ah` 스크립트 실행, 중괄호 자동 균형을 지원하는 대화형 REPL, 그리고 바로 실행 가능한 동봉 `.ah` 예제를 제공합니다.

---

## 빠른 시작 (Quick Start)

### 방법 1) 전역 CLI 설치 (Python 불필요 — GitHub Releases)

Windows(x64), Linux(x64 / ARM64), macOS(Apple Silicon / Intel) 단일 실행 파일을 SHA-256 검증 후 전역 설치합니다. 설치 후 어느 폴더에서나 `lustscript` 또는 짧은 별칭 `ah`로 실행할 수 있습니다.

```powershell
# Windows (PowerShell)
irm https://raw.githubusercontent.com/ZEUN-B174/LustScript/main/install.ps1 | iex
```

```sh
# macOS / Linux
curl -fsSL https://raw.githubusercontent.com/ZEUN-B174/LustScript/main/install.sh | sh
```

```bash
# 전역 설치 후 실행 예시
ah                          # 대화형 REPL 실행 (또는 lustscript / ah --repl)
lustscript hello.ah         # 또는 ah hello.ah
ah -c 'moan(1 + 2)'         # 한 줄 코드 즉시 실행 (--eval)
ah -q hello_world.ah        # whisper 디버그 로그 끄기 (--quiet)
ah -i hello.ah              # 실행 후 상태를 유지한 채 REPL 진입 (--inspect)
ah --check demo.ah          # 실행 없이 문법(렉싱·파싱)만 검사
ah -V                       # 버전 정보 출력 (--version)
ah -h                       # 도움말 출력 (--help)
```

> 특정 버전 설치는 `LUSTSCRIPT_VERSION=v2.3.0` 환경변수를 지정하고, 제거는 `LUSTSCRIPT_UNINSTALL=1`(또는 `.\install.ps1 -Uninstall` / `sh install.sh --uninstall`)을 사용하세요.

### 방법 2) Python으로 직접 실행

- 요구 사항: Python 3.9 이상 (외부 패키지 불필요)

```bash
# 1) 대화형 REPL 실행 (인자 생략 시 기본 동작, 도움말: help, 종료: exit 또는 quit)
python LustScript.py

# 2) v2.3 종합 데모 실행 (모든 핵심 기능 시연)
python LustScript.py demo.ah

# 3) .ah 스크립트 파일 / 한 줄 코드 / 표준 입력 실행
python LustScript.py hello.ah
python LustScript.py -c "moan(1 + 2)"
echo 'moan("from stdin")' | python LustScript.py -

# 4) whisper 디버그 로그 끄기 / 문법 검사 / 버전·도움말 확인
python LustScript.py -q hello_world.ah
python LustScript.py --check demo.ah
python LustScript.py -V
python LustScript.py -h

# 5) 전체 자동 회귀 테스트 실행 (표준 라이브러리 unittest)
python -m unittest discover -s tests -v
```

### 첫 번째 프로그램 (`hello.ah`)

```lustscript
foreplay {
    moan("Hello, World!")
} aftercare
```

> `foreplay { ... }` 뒤에 `aftercare`를 생략해도 실행은 되지만, 종료 시 `NoAftercareWarning` 경고가 출력됩니다.

---

## 한눈에 보는 키워드 치트시트

다른 언어(Python / JavaScript / C++)와 대응시켜 보면 문법이 바로 잡힙니다.

| 개념 | 일반 언어 | LustScript | 비고 |
| --- | --- | --- | --- |
| 프로그램 시작/마무리 | `main() { ... }` | `foreplay { ... } aftercare` | `aftercare` 생략 시 경고 |
| 변수 / 상수 / 구조 분해 | `let` / `const` / `[a, *b]` | `touch` / `chastity` / `touch [a, *b] = ...` | `chastity`는 초기화 필수, `{k: v = 0}` 지원 |
| 불리언 / Null | `true` / `false` / `null` | `hard` / `soft` / `dry` | |
| 숫자 / 이스케이프 | `1_000`, `1e5`, `0xff`, `\u2665` | 동일 지원 (`\u{...}`, `\xXX`, `\0` 포함) | |
| 문자열 보간 (f-string) | `f"안녕 {x}"` / `` `안녕 ${x}` `` | `m"안녕 {x}"` / `m'안녕 {x}'` | Moan-string (`{{`/`}}` 이스케이프) |
| 조건문 / 삼항 | `if` / `else if` / `else` / `? :` | `tease` / `rough tease` / `rough` / `c ? a : b` | |
| 다중 분기문 | `switch` / `case` / `default` | `fantasy (x) { scene v1, v2 { ... } rough { ... } }` | 자동 탈출(fall-through 없음) |
| 반복문 | `while` / `for ... in` | `thrust` / `caress ... in` | `thrust` 최대 100,000회 |
| 숫자 범위 | `0..5` / `0..=5` / `step` | `0 edging 5` / `0 all_the_way 5` / `pace` | 정수 `List` 생성 (최대 100,000개) |
| 흐름 제어 | `continue` / `break` | `deeper` / `safeword` | |
| 복합 대입 / 증감 / 거듭제곱 | `+=`, `**`, `x++` / `x--` | `+=`, `-=`, `*=`, `/=`, `%=`, `**=`, `**`, `harder`/`gentler` | `harder`/`gentler`는 같은 줄 |
| 함수 / 반환 | `def f(a=1, *r)` / `return` | `position f(a=1, *r)` / `climax` | 스프레드 `*arr`, 도달 불가 코드 시 에러 |
| 익명 함수 (람다) | `x => expr` | `one_night(x = 0) -> expr` | `{ ... }` 블록 본문 가능 |
| 데코레이터 | `@decorator` | `@gag`, `@blindfold` | 음소거 / 에러 은폐 |
| 예외 처리 / 발생 | `try` / `catch (T e)` / `finally` / `throw` | `beg` / `punish (T as e)` / `soothe` / `spank` | 다중 타입별 `punish` 지원 |
| 출력 / 에러 / 디버그 | `print` / `stderr` / `debug` | `moan` / `whimper` / `whisper` | `--quiet` 시 `whisper` 숨김 |
| 입력 / 대기 / 길이 | `input` / `sleep` / `len` | `swallow` / `refractory(ms)` / `.depth()` | 길이 조회는 메서드 전용 |
| 형변환 / 타입 검사 | `str(x)`, `typeof x`, `x is T` | `x roleplay_as String`, `taste(x)`, `x fits T` | 내장 타입·`role`·`contract` 판별 |
| 클래스 / 상속 / 정적 / `__str__` | `class` / `extends` / `static` / `__str__` | `dom role`, `role` / `sub` / `freeuse` / `position moan_as()` | `self`, `master`(super) |
| 인터페이스 / 오버라이드 | `interface` / `implements` / `@Override` | `contract` / `submits_to` / `obey` | 계약 위반 시 에러 |
| 접근 제어자 | `public` / `protected` / `private` | `exposed` / `intimate` / `locked` | `locked`는 상속 간 완전 격리 |
| 비동기 / 대기 | `async def` / `await` | `crave position` / `kneel` | 리스트 병렬 `kneel [...]` 지원 |
| 포인터 / 가상 힙 | `unsafe`, `&x`, `*p`, `malloc`/`free` | `raw { ... }`, `leash`, `yank`, `stretch`/`drain` | `maid()`로 미해제 일괄 회수 |
| 뮤텍스 / 단일 스레드 / 스레드 풀 | `Mutex` / `Thread` / `ThreadPool` | `cuffs()` / `partner([name,] fn, *args)` / `orgy(n \| [names])` | `tie_up`/`untie`, `dispatch -> Promise`, `finish`/`kneel` |
| 모듈 불러오기 | `import` / `from m import a as b` | `invite "mod" as m` / `from "mod" invite a as b` | 내장 `std/pleasure`, `std/afterglow` |

---

## 상세 가이드 목차

주제별로 정리된 공식 문서를 순서대로 읽거나 필요한 파트만 찾아보세요.

1. **[기초 문법](docs/01-basics.md)** — `foreplay`/`aftercare`, 변수·상수, 리터럴·타입, 연산자 우선순위, `roleplay_as`, 입출력 내장 함수
2. **[제어문 · 함수 · 데코레이터 · 예외 처리](docs/02-control-and-functions.md)** — `tease`/`rough`, `thrust`, `caress`, `position`/`climax`, `one_night`, `@gag`/`@blindfold`, `beg`/`punish`/`soothe`/`spank`
3. **[컬렉션 · 문자열 메서드 & `collar` 잠금](docs/03-collections-and-strings.md)** — `List`/`Dict`/`String` 전용 메서드 전체 목록, 파이썬 메서드 대체표, `collar`/`uncollar` 불변 잠금
4. **[객체지향 (Role · 상속 · Contract · 접근 제어)](docs/04-oop.md)** — `dom role`/`role`, `init` 및 자동 생성자, `sub`/`obey`/`master`, `exposed`/`intimate`/`locked` 격리, `contract`/`submits_to`
5. **[심화 런타임 (`raw` 메모리 · 비동기 · 동시성)](docs/05-advanced-runtime.md)** — 가상 힙과 포인터(`leash`/`yank`/`stretch`/`drain`/`maid`), 비동기 Promise(`crave`/`kneel`/`.then()`/`.on_ruin()`), 멀티스레드(`cuffs`/`partner`/`orgy`)
6. **[모듈 시스템(`invite`)과 표준 모듈](docs/06-modules-and-stdlib.md)** — 외부 `.ah` 파일 불러오기, 캐싱·순환 참조 감지, `std/pleasure` 및 `std/afterglow` 전체 API
7. **[에러 · 경고 사전 & CLI/REPL 가이드](docs/07-errors-and-repl.md)** — 27종 예외 계층도와 해결법, 경고 메시지, REPL 사용법, 자주 하는 실수(Gotchas)

---

## 동봉 예제 파일

저장소 루트에 바로 실행해 볼 수 있는 예제들이 포함되어 있습니다.

| 파일 | 난이도 | 주요 내용 | 실행 명령 |
| --- | --- | --- | --- |
| [`hello.ah`](hello.ah) | 입문 | 최소 구조의 Hello World | `python LustScript.py hello.ah` |
| [`hello_world.ah`](hello_world.ah) | 중급 | OOP, `contract`, `@gag`, 비동기 `crave`/`kneel`, `collar`, `raw` 포인터를 총동원한 Hello World | `python LustScript.py hello_world.ah` |
| [`demo.ah`](demo.ah) | 종합 | v2.3 핵심 기능 종합 데모 (상속·`locked` 격리, `collar`, 표준 모듈, `partner`/`orgy`, `raw` 힙, `fantasy`/`scene`) | `python LustScript.py demo.ah` |
| [`velvet_trial.ah`](velvet_trial.ah) | 종합 | 대화형 턴제 시뮬레이터 (`swallow` 입력, `orgy`/`cuffs` 결산, 가상 힙 기록, 멀티 엔딩) | `python LustScript.py velvet_trial.ah` |

---

## VS Code 확장 (에디터 지원)

저장소의 [`lustscript-vscode/`](lustscript-vscode/) 폴더에 **LustScript (`.ah`) 공식 VS Code 확장(`v1.6.0`)**이 포함되어 있습니다. 외부 패키지(`node_modules`) 없이 폴더 복사만으로 바로 동작합니다.

- **문법 하이라이팅**: LustScript v2.3 예약어(51개), 내장 함수(12개), 전용 메서드, 데코레이터(`@gag`, `@blindfold`), 주석(`//`, `/* */`), 확장 숫자/유니코드 이스케이프 지원
- **원클릭 파일 실행 (exe / Python) & 문법 검사**: 탐색기·에디터 우클릭 메뉴와 에디터 상단 재생(▶) 버튼으로 `lustscript`/`ah` 실행 파일 또는 `python LustScript.py` 기반 실행 및 `--check` 문법 검사 지원
- **스마트 자동완성 · 호버 설명 · 인자 힌트**: 마우스 호버 시 한글 문서/시그니처 표시(`init`/`moan_as`/`master.init` 포함), 경량 타입 추론 및 `invite` 모듈 별칭 인식으로 `.` 뒤 정확한 메서드 추천, 괄호 입력 시 매개변수 및 자동 생성자 힌트 팝업
- **엄격한 실시간 파서 진단 & Quick Fix**: 내장 렉서/파서(`parser.js`)로 타 언어 문법(`if`/`else`/`for`/`while`/`def`/`let`/`const`/`return`/`true`/`false`/`None`/`&&`/`||`/`!`/`#` 주석 등), 미선언 변수/대입, 차단된 파이썬/JS 메서드(`.append()`, `.split()`, `len()`, `console.log()` 등), `aftercare` 누락·`raw` 외부 호출·`climax` 뒤 도달 불가 코드·`chastity`/`obey`/`contract` 위반을 실시간 감지하고 원클릭 치환 제공
- **정의로 이동 (`F12`) & 아웃라인 (`Ctrl+Shift+O`)**: 파일 내 심볼 및 `invite` 로컬 `.ah` 모듈 탐색 지원
- **코드 스니펫 & 전용 테마**: 25종 스니펫, **Velvet Manor Dark (LustScript)** 테마 및 `.ah` 보라색 하트 아이콘 제공

### 로컬 설치 방법

`lustscript-vscode` 폴더를 아래 VS Code 확장 디렉터리로 복사한 뒤, VS Code에서 `Ctrl+Shift+P` → `Developer: Reload Window`를 실행하세요.

- **Windows**: `C:\Users\<사용자명>\.vscode\extensions\lustscript-vscode`
- **macOS / Linux**: `~/.vscode/extensions/lustscript-vscode`

> 자세한 안내는 [`lustscript-vscode/README.md`](lustscript-vscode/README.md)를 참고하세요.

---

## AI 코딩 에이전트용 가이드 (사용자 프로젝트)

전역 CLI(`ah` / `lustscript`)만 설치해 별도 디렉터리에서 `.ah` 스크립트를 작성할 때, [`docs/AGENTS-users.md`](docs/AGENTS-users.md)(또는 공식 사이트 [`llms.txt`](https://zeun-b174.github.io/LustScript/llms.txt))를 프로젝트 루트의 `AGENTS.md`(또는 `CLAUDE.md`)로 저장해 두면 AI 에이전트가 파이썬/JS 문법을 섞지 않고 LustScript v2.3 문법과 `ah` CLI 기준으로 바로 작업·검증할 수 있습니다.

```powershell
# Windows (PowerShell) — 현재 프로젝트 폴더에 AGENTS.md 저장
irm https://raw.githubusercontent.com/ZEUN-B174/LustScript/main/docs/AGENTS-users.md -OutFile AGENTS.md
```

```sh
# macOS / Linux — 현재 프로젝트 폴더에 AGENTS.md 저장
curl -fsSL https://raw.githubusercontent.com/ZEUN-B174/LustScript/main/docs/AGENTS-users.md -o AGENTS.md
```

---

## 프로젝트 구조

```text
.
├── LustScript.py        # 단일 파일 인터프리터 (렉서, 파서, 실행기, 표준 모듈, REPL)
├── LICENSE              # MIT 라이선스
├── install.ps1          # Windows 전역 설치·제거 스크립트 (lustscript / ah)
├── install.sh           # macOS / Linux 전역 설치·제거 스크립트 (lustscript / ah)
├── .github/workflows/   # GitHub Pages 배포 및 멀티 플랫폼 자동 릴리즈 워크플로우
├── README.md            # 프로젝트 소개 및 1페이지 치트시트
├── AGENTS.md            # AI 코딩 에이전트용 압축 규칙서 (인터프리터 개발·유지보수용)
├── docs/                # 주제별 상세 문법 가이드
│   ├── 01-basics.md
│   ├── 02-control-and-functions.md
│   ├── 03-collections-and-strings.md
│   ├── 04-oop.md
│   ├── 05-advanced-runtime.md
│   ├── 06-modules-and-stdlib.md
│   ├── 07-errors-and-repl.md
│   └── AGENTS-users.md  # 사용자 .ah 프로젝트용 AI 에이전트 가이드 (전역 CLI 기준)
├── lustscript-vscode/   # VS Code 확장 (문법 강조, 스니펫, Velvet Manor 테마, 아이콘)
├── web/                 # 공식 문서 정적 사이트 빌더 및 Pyodide 웹 플레이그라운드
├── tests/
│   ├── test_lustscript.py   # 표준 라이브러리 unittest 종합 회귀 테스트 스위트
│   └── test_web_runtime.py  # 웹 런타임·정적 사이트 빌드 회귀 테스트
├── hello.ah             # 최소 Hello World 예제
├── hello_world.ah       # 풀 기능 활용 Hello World 예제
├── demo.ah              # v2.3 핵심 기능 종합 데모 예제
└── velvet_trial.ah      # 대화형 턴제 게임 예제
```

---

## 라이선스

이 프로젝트는 **MIT License** 하에 배포됩니다. 자세한 내용은 [`LICENSE`](LICENSE) 파일을 참고하세요.
