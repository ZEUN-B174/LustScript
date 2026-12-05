# AGENTS.md — LustScript (`.ah`) AI 에이전트 작업 가이드

이 저장소는 단일 파일 파이썬 인터프리터 `LustScript.py`로 실행되는 커스텀 언어 **LustScript (`.ah`) v2.4 Full-Immersion Edition** 프로젝트입니다.
`.ah` 스크립트를 작성하거나 `LustScript.py`를 수정할 때, **파이썬/JS 문법을 섞어 쓰지 말고 반드시 아래 규칙을 준수**하세요.

---

## 1. 저장소 구조 및 실행·검증 명령

```text
LustScript.py          # 단일 파일 인터프리터 (표준 라이브러리 전용, 외부 의존성 없음)
AGENTS.md              # AI 에이전트용 압축 규칙서 (본 파일 — 인터프리터 개발·유지보수용)
README.md              # 사람용 프로젝트 소개 및 치트시트
docs/01~07-*.md        # 주제별 상세 문법 레퍼런스
docs/AGENTS-users.md   # 사용자 .ah 프로젝트용 AI 에이전트 가이드 (전역 CLI ah/lustscript 기준)
lustscript-vscode/     # VS Code 확장 (문법 강조, 스니펫, Velvet Manor 테마, 아이콘)
web/                   # 공식 문서 정적 사이트 빌더 및 Pyodide 웹 플레이그라운드
tests/                 # 표준 라이브러리 unittest 회귀 테스트 스위트 (test_lustscript.py, test_web_runtime.py)
install.ps1 / .sh      # GitHub Releases 단일 실행 파일(lustscript / ah) 전역 설치·제거 스크립트
hello.ah               # 최소 Hello World
hello_world.ah         # 풀 기능 Hello World
demo.ah                # v2.4 핵심 기능 종합 데모
velvet_trial.ah        # 대화형 턴제 시뮬레이터 (swallow 표준입력 사용)
```

```bash
python LustScript.py                       # 대화형 REPL (파일 미지정 시 기본 동작)
python LustScript.py <script.ah> [args..]  # .ah 파일 실행 및 CLI 인자 전달 (chamber.args())
python LustScript.py --no-limits <file.ah> # thrust/range 무제한, 호출 깊이 1000으로 완화 (--max-thrust/--max-depth/--max-range)
python LustScript.py -c "moan(1 + 2)"      # 한 줄 코드 즉시 실행 (--eval)
python LustScript.py -                     # 표준 입력(stdin)에서 코드 실행
python LustScript.py -i <script.ah>        # 실행 후 상태 유지한 채 REPL 진입 (--inspect)
python LustScript.py --check <script.ah>   # 실행 없이 문법(렉싱·파싱)만 검사
python LustScript.py --test [paths...]     # test_*.ah / *_test.ah 테스트 자동 탐색·실행
python LustScript.py -q <file.ah>          # whisper() 디버그 로그 비활성화 (--quiet)
python LustScript.py --repl                # 대화형 REPL 명시 실행
python LustScript.py -V                    # 버전 정보 출력 (--version)
python LustScript.py -h                    # 도움말 출력 (--help)
python -m unittest discover -s tests -v    # 전체 회귀 테스트 스위트 실행
```

### 전역 실행 파일 (`lustscript` / `ah`)
- `install.ps1`(Windows PowerShell) / `install.sh`(macOS·Linux)로 GitHub Releases의 단일 실행 파일(Python 불필요, SHA-256 검증)을 전역 설치하면 어느 폴더에서나 `lustscript` 또는 짧은 별칭 `ah`로 위와 동일한 CLI 옵션을 사용할 수 있습니다(예: `ah`, `lustscript hello.ah`, `ah -c "moan(1 + 2)"`, `ah --check demo.ah`).
- 특정 버전 설치는 `LUSTSCRIPT_VERSION=v2.4.0`, 제거는 `LUSTSCRIPT_UNINSTALL=1`(`.\install.ps1 -Uninstall` / `sh install.sh --uninstall`)을 사용합니다.
- 이 저장소에서 `LustScript.py` 수정 사항을 검증할 때는 전역 바이너리가 아니라 반드시 로컬 `python LustScript.py`로 실행하세요.

### 필수 검증 규칙
- `.ah` 파일을 생성·수정했다면 반드시 `python LustScript.py <파일.ah>`로 직접 실행해 **종료 코드 0** 및 의도치 않은 `[WARNING]`(`NoAftercareWarning`, `StickyLeakWarning`) 미발생을 확인하세요.
- `LustScript.py`를 수정했다면:
  1. 단일 파일·외부 의존성 0개 원칙과 파이썬 내장 메서드 누수 차단 원칙을 유지하세요.
  2. `python -m unittest discover -s tests -v`, `python LustScript.py demo.ah`, `python LustScript.py hello.ah`, `python LustScript.py hello_world.ah`를 모두 실행해 회귀가 없는지 확인하세요.
  3. 문법·메서드·예외·표준 모듈이 바뀌면 `README.md`, `docs/`(`docs/AGENTS-users.md` 포함), `AGENTS.md`, `lustscript-vscode/`, `web/`을 함께 동기화하세요.

---

## 2. AI가 가장 자주 틀리는 절대 금지 사항 (Hard Rules)

1. **파이썬/JS 내장 메서드 호출 금지**: `.append()`, `.pop()`, `.push()`, `.sort()`, `.insert()`, `.remove()`, `.clear()`, `.map()`, `.filter()`, `.strip()`, `.split()`, `.upper()`, `.lower()`, `.replace()`, `.join()`, `.keys()`, `.values()`, `.items()`, `.get()`, `.copy()`, `.reverse()`, `len()`, `typeof` 등은 **전부 차단되어 `LustRuntimeError`**(또는 `LustNameError`)가 발생합니다. 반드시 4절의 LustScript 전용 메서드(`.depth()`, `.tame()`, `.slip_in()`, `.banish()`, `.cleanse()` 등)와 `taste(x)` / `fits`만 쓰세요.
2. **`+` 이종 타입 결합 및 딕셔너리 `+` 금지**: `"점수: " + 10`이나 `d1 + d2`는 `LustTypeError`입니다. 문자열 결합은 Moan-string `m"점수: {10}"` 또는 `"점수: " + (10 roleplay_as String)`, 딕셔너리 비파괴 병합은 `d1.entangle(d2)` 또는 `{**d1, **d2}`를 사용하세요. (`+`는 숫자+숫자, 문자열+문자열, 리스트+리스트, `Bytes`+`Bytes`, 또는 `op_add` 구현 `role`만 허용)
3. **불리언 산술/비트/비교 금지**: `hard`/`soft`는 `+`, `-`, `*`, `/`, `~/`, `%`, `**`, `&`, `|`, `^`, `~`, `<<`, `>>`, `<`, `<=`, `>`, `>=`, 단항 `+`/`-`, `harder`/`gentler`에 사용할 수 없습니다(`LustTypeError`). 또한 정수 나눗셈은 `//`(한 줄 주석)가 아니라 **`~/`**입니다.
4. **같은 블록 내 `climax` 뒤 코드 금지**: `climax` 실행 시 같은 블록에 후속 문장이 남아 있으면 **`PrematureClimaxError`**가 발생합니다. 조기 반환은 반드시 `tease (...) { climax x }`처럼 하위 블록의 마지막 문장으로 작성하세요.
5. **줄바꿈 규칙 준수**:
   - 함수 호출 `fn(a)`, 인덱싱 `arr[0]`, 증감 `x harder`/`x gentler`, 반환값 있는 `climax expr`는 **반드시 같은 줄**에 이어 써야 합니다. (`climax` 뒤 줄바꿈 시 `dry` 반환)
   - `.` 메서드 체이닝은 여러 줄에 걸쳐 쓸 수 있습니다.
6. **`aftercare` 및 `soothe` 규칙**: `foreplay { ... } aftercare`는 끝의 `aftercare`를 생략하지 마세요(`NoAftercareWarning`). 예외 정리용 `beg { ... } [punish (...) { ... }...] [soothe { ... }]`에서는 `punish`와 `soothe` 중 하나 이상이 필수이며, `soothe { ... }` 내부에서 바깥으로 탈출하는 `climax`/`safeword`/`deeper`는 금지됩니다(`LustSyntaxError`).
7. **`raw` 블록 외부 저수준 호출 금지**: `leash`, `yank`, `stretch`, `drain`은 반드시 `raw { ... }` 안에서만 호출하세요(`RawRequiredError`). `stretch()`로 할당한 힙은 `drain(ptr)` 또는 `maid()`로 정리해야 합니다(누락 시 `StickyLeakWarning`).
8. **예약어를 식별자로 사용 금지**: 아래 55개 키워드는 변수·함수·필드 이름으로 쓸 수 없습니다(`LustSyntaxError`).
   > `foreplay`, `aftercare`, `touch`, `chastity`, `hard`, `soft`, `dry`, `tease`, `rough`, `fantasy`, `scene`, `thrust`, `caress`, `in`, `edging`, `all_the_way`, `pace`, `deeper`, `safeword`, `harder`, `gentler`, `position`, `climax`, `tease_out`, `one_night`, `beg`, `punish`, `soothe`, `spank`, `taboo`, `raw`, `leash`, `yank`, `roleplay_as`, `fits`, `role`, `dom`, `sub`, `contract`, `submits_to`, `obey`, `freeuse`, `exposed`, `intimate`, `locked`, `crave`, `kneel`, `from`, `invite`, `as`, `and`, `or`, `not`, `vow`, `embrace`
9. **딕셔너리 안전 규칙**: 없는 키에 `d[k]` 접근/복합 대입/증감/`unfasten(k)` 시 `HardLimitError`가 발생합니다(안전 조회는 `d.peek(k, default)` 또는 `d.into(k)`). 키는 `String`/`Number`/`Bool`/`dry`만 허용됩니다(그 외 `TabooKeyError`).
10. **`collar` 잠금 주의**: `col.collar()`(인자 없음)는 **영구 잠금**이라 절대 풀 수 없습니다. 다시 풀려면 반드시 열쇠를 넘겨 `col.collar("key")` → `col.uncollar("key")`를 쓰세요(`hard`와 `1`은 다른 열쇠로 구분, 위반 시 `CollarViolationError`).

---

## 3. 핵심 문법 압축 요약

- **주석 / 세미콜론**: `// ...`, `/* ... */` (`#` 주석 미지원) / `;` 선택
- **변수 / 상수 / 구조 분해**:
  - `touch x = 1` (`touch x`는 `dry` 초기화), `chastity C = 1` (초기화 필수, 같은 스코프 재선언·재할당 및 최상위 내장 함수 덮어쓰기 시 `ChastityViolationError`)
  - 리스트/딕셔너리 구조 분해 & 다중 대입: `touch [a, *rest, z] = list`, `touch {name, lv: level = 1} = dict`, `touch a, b = 1, 2`, `a, b = b, a`, `[head, *tail] = list`
- **리터럴 / Falsy**:
  - `hard`(True), `soft`(False), `dry`(None)
  - 숫자: 정수·실수·구분자(`1_000_000`)·지수(`1.5e-3`)·진법(`0xff`, `0b1010`, `0o755`)
  - 문자열·바이트: `"..."`/`'...'` (`\n`, `\t`, `\r`, `\\`, `\"`, `\'`, `\0`, `\xXX`, `\uXXXX`, `\u{...}`), Moan-string `m"...{expr:spec}..."`/`m'...{expr}...'`(표현식 보간 + 포맷 지정자 `:.2f`/`:05d`/`:,.1f`/`:>8` 등, `{{`/`}}` 또는 `\{`/`\}` 리터럴 중괄호), 바이트 리터럴 `b"..."`/`b'...'` (`Bytes`, 불변)
  - 컬렉션·열거형: `[..., *xs]`(`List`/`Set`/`Flow`/`Bytes`/커스텀 이터러블 스프레드 지원), `{k: v, **d}` (키에서 `hard`/`1` 구분, 후행 쉼표 허용), `harem([iter])` (`Set`, `hard`/`1` 구분, 삽입 순서 보존), `flesh([src])` (`Bytes` 생성), `vow Name { A = 1, B }` (열거형 `Vow`, 자동 정수 증가)
  - Falsy는 `dry`, `soft`, `0`, `0.0`, `""`, `b""`, `[]`, `{}`, 빈 `harem()`뿐
- **연산자**:
  - 삼항 조건 `cond ? a : b` (단락 평가, 우결합), Null 병합 `a ?? b` (`a`가 `dry`일 때만 `b` 평가), 옵셔널 체이닝 `obj?.attr`, `col?.[idx]`, `fn?.(args)` (`dry`면 즉시 `dry` 반환)
  - 논리 `and`, `or`(단락 평가, 피연산자 값 반환), `not` (`&&`/`||`/`!` 미지원)
  - 비교·포함·타입: `==`, `!=` (`hard != 1`, 리스트·딕셔너리·집합 재귀 비교), `<`, `<=`, `>`, `>=` (숫자끼리 또는 문자열끼리), 멤버십 `x in col` / `x not in col` (`List`/`Dict`/`Set`/`String`/`Bytes`/`Vow`/커스텀 `op_contains`), 타입/역할/계약/열거형/예외 판별 `expr fits Type|dry|Role|Contract|Vow|Taboo|ErrType`
  - 산술·비트: `+`, `-`, `*`, `/`(실수), `~/`(정수 바닥 나눗셈), `%`, `**`(우결합 거듭제곱, `-2 ** 2 == -4`), 단항 `+`/`-`, 비트 연산 `&`, `|`, `^`, `~`, `<<`, `>>` (정수 전용, `Bool` 금지)
  - 형변환 `expr roleplay_as String|Number|Bool|List|Set|Bytes`
  - 복합 대입 `+=`, `-=`, `*=`, `/=`, `~/=`, `%=`, `**=`, `&=`, `|=`, `^=`, `<<=`, `>>=`, `??=` / 증감 문장 `target harder`(+1) / `target gentler`(-1)
- **제어문**:
  - `tease cond { ... } rough tease cond2 { ... } rough { ... }`
  - `fantasy (expr) { scene pattern [tease guard] { ... } ... [rough { ... }] }` (자동 탈출, 구조적 패턴 매칭: 리터럴, `fits Type [as v]`, `[a, *rest]`, `{"k": v, x}`, `Vow.MEMBER`, `as v`, `_`, `tease` 가드 지원)
  - `embrace expr [as alias] { ... }` (스코프 종료 시 자동 자원 해제: `cuffs`, `stretch` 힙, `Flow`, `Pipe`, `Server`, 커스텀 `role`의 `enter_embrace()`/`leave_embrace()`)
  - `thrust cond { ... }` (기본 최대 100,000회 초과 시 `IgnoredSafewordException`; `--no-limits`/`chamber.set_limits()`로 완화·해제 가능)
  - `caress x in iter { ... }` / `caress a, b in iter { ... }` (`List`/`Set`/`String`/`Bytes`/`Flow`/`Pipe`/커스텀 `caress_flow()`: `(idx, val)`, `Dict`: `(key, val)`; `RangeExpr` 직결 시 $O(1)$ 지연 순회)
  - 정수 범위 표현식(`LustList` 생성, 기본 최대 100,000개 초과 시 `RangeLimitError`, `caress` 직결 시 지연 순회): `start edging end` (`[start, end)`), `start all_the_way end` (`[start, end]`), 선택 보폭 `... pace step` (정수 전용, `step == 0` 불가)
  - `deeper` (`continue`), `safeword` (`break`) — 반복문 외부 및 내부 함수 경계 너머 사용 시 `LustSyntaxError`
- **함수 / 제너레이터 / 람다 / 데코레이터**:
  - `position fn(a, b = 10, *rest, **kwargs,) { climax a + b }` (키워드 인자 `fn(b=2, **opts)`·`**kwargs`(`Dict`)·`*rest`(`List`)·호출 시 스프레드 `fn(*arr, **d)`·후행 쉼표 지원; 기본값은 호출 시점 평가, 중복 매개변수명 정적 차단, 기본 반환 `dry`, 기본 호출 깊이 150 초과 시 `OverstimulatedError`)
  - **제너레이터 (`tease_out` → `Flow`)**: 함수/`one_night` 블록 내부에 `tease_out expr`가 있으면 호출 시 지연 이터레이터 `Flow`를 반환(`crave`/`init`/`moan_as`/`soothe` 내 사용 및 값 있는 `climax expr` 금지)
  - `one_night(x = 0, *rest, **kw) -> expr` / `one_night(x) -> { ... }` / `one_night(x) -> {"k": x}` (렉시컬 클로저 지원)
  - **데코레이터**: 내장 `@gag` (`moan` 음소거, 하위 호출·`crave`·`partner`·`orgy`에 전파; `whimper`/`whisper`는 유지), `@blindfold` (탈출 `LustRuntimeError`를 위치·스택 없는 `BlindfoldedError`로 은폐), `role` 전용 프로퍼티 `@getter`/`@setter`, 그리고 일반 사용자 정의 `@expr` / `@factory(args)` 데코레이터(함수 및 `role` 메서드 모두 지원)
- **예외 처리 · 커스텀 예외 (`taboo`) · 스택 트레이스**:
  - `taboo MyErr [sub ParentErr]`: 커스텀 예외 타입 선언(기본 부모 `SpankError`, 다른 `taboo`나 내장 `LustRuntimeError` 하위 상속 가능). `MyErr("msg"[, cause])`로 에러 객체 생성 후 `spank`로 발생.
  - `beg { ... } [punish (ErrType1, mod.MyErr as err) { ... }...] [punish (err) { ... }] [soothe { ... }]`: `err`는 구조화 에러 객체(`Error`: `.kind`, `.message`, `.line`, `.file`, `.trace`, `.trace_text`, `.cause` + 문자열 결합·메서드 하위 호환). 미포착 예외는 호출 스택 트레이스를 자동 출력.
  - `spank expr` (`SpankError` 또는 `LustScar` 발생), `punish` 블록 내 단독 `spank` (원본 예외 타입·스택 보존 재발생).

---

## 4. 내장 함수 및 전용 메서드 전체 목록

### 전역 내장 함수 (17개, 모두 `chastity`)
- `moan(*args)` (stdout), `whimper(*args)` (stderr `[whimper]`), `whisper(*args)` (stdout `[whisper]`, `--quiet` 시 숨김)
- `swallow(prompt="")` (stdin → String), `refractory(ms)` (sleep ms), `taste(x)` (런타임 타입명 문자열 반환: `"Number"`, `"String"`, `"Bool"`, `"Dry"`, `"List"`, `"Dict"`, `"Set"`, `"Bytes"`, `"Vow"`, `"Flow"`, `"Error"`, `"Taboo"`, `"Partner"`, `"Cuffs"`, `"Orgy"`, `"Pipe"`, `"Server"`, role/vow 이름 등)
- `harem([iterable])` (삽입 순서 보존·`collar` 지원 `Set` 생성), `flesh([src])` (불변 `Bytes` 생성 — `String`/정수 `List`/`Bytes`/정수 크기)
- `swear(cond, msg=dry)` (단언문: `cond`가 falsy면 `SwearError` 발생)
- `stretch(val=dry)` (`raw` 전용 힙 할당), `drain(heap_ptr)` (`raw` 전용 힙 해제), `maid()` (잔여 힙 일괄 회수, `raw` 밖 가능)
- `cuffs()` (뮤텍스 생성), `partner([name,] fn, *args)` (단일 스레드 생성·즉시 실행), `orgy(partners=2)` (파트너 스레드 풀 생성 — 정수 또는 이름 리스트), `pipe(capacity=0)` (스레드 안전 FIFO 채널 `Pipe` 생성), `race(tasks, timeout=dry)` (가장 먼저 완료된 작업의 결과값 반환)

### List 메서드 (21개)
- 변이(잠금 검사): `slide_in(*items) -> len`, `slip_in(idx, item) -> len`, `pull_out([idx]) -> val`, `banish(item) -> val`, `cleanse() -> self`, `tame(key_fn=dry, reverse=soft) -> self`, `flip() -> self`
- 조회/변환: `dress_up(fn)`(map), `seduce(fn)`(filter), `melt_into(fn, init)`(reduce), `stroke(fn)`(forEach), `holds(x)`, `spot(x)`(없으면 -1), `lace(sep=", ")`(join), `peel(start=0, end=dry)`, `hold_back(count=1)`(끝 `count`개 제외, 빈 리스트 `DryCollectionError`), `depth()`
- 잠금/복제: `collar([key]) -> self`, `uncollar(key) -> self`, `is_collared() -> Bool`, `spoil() -> uncollared copy`

### Dict 메서드 (15개)
- 변이(잠금 검사): `unfasten(k) -> val` (없으면 `HardLimitError`), `cleanse() -> self`, `claim(other) -> self`(제자리 병합)
- 조회/변환: `kinks()`(키 리스트), `desires()`(값 리스트), `pairs()`(`[k, v]` 리스트), `into(k)`(포함 여부), `peek(k, default=dry)`, `entangle(other)`(비파괴 병합), `confess(fn)`(`fn(k, v)` 필터), `depth()`
- 잠금/복제: `collar([key]) -> self`, `uncollar(key) -> self`, `is_collared() -> Bool`, `spoil() -> uncollared copy`

### String 메서드 (12개)
- `scream()`(upper), `purr()`(lower), `undress(chars=dry)`(strip), `tear(sep=dry)`(split → List), `swap(old, new)`(replace), `hides(sub)`, `leads_with(prefix)`, `trails_with(suffix)`, `peel(start=0, end=dry)`, `muffle(mask="*")`, `pant(n)`, `depth()`

### Set (`harem`) 메서드 (20개)
- 변이(잠금 검사): `claim(*items) -> self`, `dismiss(item) -> self`(없으면 `HardLimitError`), `release(item) -> Bool`, `cleanse() -> self`
- 조회/변환: `holds(item)`, `depth()`, `to_list()`, `seduce(fn)`, `dress_up(fn)`, `stroke(fn)`
- 집합 연산: `entangle(other)`(합집합), `overlap(other)`(교집합), `exclude(other)`(차집합), `clash(other)`(대칭차집합), `bows_to(other)`(부분집합), `dominates(other)`(상위집합)
- 잠금/복제: `collar([key]) -> self`, `uncollar(key) -> self`, `is_collared() -> Bool`, `spoil() -> uncollared copy`

### Flow (`tease_out` 제너레이터) 메서드 (8개)
- `next([default])`(소진 시 기본값 없으면 `DryCollectionError`), `is_spent()`, `take(n)`, `skip(n)`, `dress_up(fn)`(지연 map), `seduce(fn)`(지연 filter), `collect()`, `close()`(`soothe` 정리 실행)

### Bytes (`b"..."` / `flesh()`) 메서드 (6개)
- `depth()`, `decode(encoding="utf-8")`, `hex()`, `peel(start=0, end=dry)`, `holds(x)`, `to_list()`

### Vow (`vow` 열거형) 메서드 (4개) & 멤버 속성
- `Vow`: `members()`(멤버 `List`), `from_value(val)`(없으면 `HardLimitError`), `from_name(name)`(없으면 `HardLimitError`), `depth()`
- 멤버: `.name`, `.value`, `.vow` (`member fits VowName`, `member in VowName` 지원)

---

## 5. OOP · 비동기 · 동시성 · 모듈

### OOP (`dom role`, `role`, `contract`, `freeuse`, `moan_as`, 프로토콜·프로퍼티)
- 선언: `dom role Base { ... }`, `role Child sub Base submits_to C1, C2 { ... }` (`sub` 상속 대상은 반드시 `dom role`이어야 하며 일반 `role` 상속 시 `LustTypeError`; 다중 계층 중간 클래스는 `dom role Mid sub Base`)
- 생성자/자동 생성자/문자열화 훅: `position init(...) { ... }`을 정의하면 인스턴스 생성 시 호출됩니다. **`init`을 생략하면 상위 `dom role`부터 선언된 인스턴스 `touch` 필드 순서대로 값을 채우는 자동 생성자**가 동작합니다(`chastity`·`freeuse` 필드는 제외, 키워드 인자 및 `**kwargs` 지원, 생략된 인자는 기본값/`dry` 유지, 초과 인자 전달 시 `LustTypeError`). `exposed position moan_as() { climax "..." }` (`moan`/`m"..."`/`roleplay_as String` 자동 호출, 문자열 반환 필수, 재진입 시 기본 `<Role instance>` 폴백). **모든 필드는 반드시 `role` 본문에 미리 선언**해야 하며, `init`/메서드 내부·외부를 막론하고 선언되지 않은 필드에 대입(`self.new_f = v`)하면 `LustRuntimeError`가 발생합니다(단, `@setter`가 정의된 프로퍼티는 대입 허용).
- 프로퍼티(`@getter`/`@setter`): `role` 내부 메서드에 `@getter`(인자 0개) / `@setter`(인자 1개)를 붙여 `obj.prop` 읽기/대입을 가로챌 수 있습니다(`role` 외부 사용 시 `LustSyntaxError`).
- 프로토콜 훅 (커스텀 이터러블·자원 관리·연산자 오버로딩):
  - `position caress_flow()`: `Flow` 또는 이터러블을 반환해 `caress ... in obj` / `[*obj]` 지원
  - `position enter_embrace()` / `position leave_embrace()`: `embrace obj as x { ... }` 진입·종료 훅
  - 연산자 오버로딩 (16종): `op_add`, `op_sub`, `op_mul`, `op_div`, `op_floordiv`, `op_mod`, `op_pow`, `op_eq`, `op_lt`, `op_le`, `op_gt`, `op_ge`, `op_index`, `op_set_index`, `op_contains`, `op_neg`
- 정적 멤버(`freeuse`): `freeuse touch/chastity`, `freeuse position`으로 클래스 레벨 필드·메서드 선언(`Role.attr` 및 인스턴스 폴백 접근 가능, `freeuse` 메서드 내부엔 `self`/`master` 없음, `obey`·`init`·`moan_as`와 병용 불가).
- 접근 제어(기본 `exposed`, 멤버당 최대 1개): `exposed`(공개), `intimate`(상속 내부), `locked`(본 클래스 전용, 인스턴스·`freeuse` 멤버 모두 **상속 간 완전 격리**). 위반 시 `BoundaryViolationError`.
- `obey`: 상위 `dom`에 오버라이드 가능한(비-`locked`) 메서드가 없으면 `DisobedienceError`. 부모 호출은 `master.method(...)`.
- `contract Name { [exposed] [crave] position m(a, b) }`: `role` 선언 시 즉시 검증(존재, `exposed`, 인자 수 호환, `crave` 여부 양방향 일치) → 위반 시 `ContractBreachError`.

### `raw` 메모리 · `crave`/`kneel` 비동기 · `cuffs`/`partner`/`orgy`/`pipe`/`race` 동시성
- `raw { touch p = leash(x); yank(p) = 1; touch h = stretch(v); drain(h) }` — `raw` 여부는 동적 스코프 판정(`leash(Role.static_f)`도 지원). Use-After-Free / Double Free / 잘못된 포인터는 `BarebackSegfault`.
- `crave position fn(...) { ... }` 호출 시 `LustPromise` 반환 (`.status`는 `"aching"`/`"satisfied"`/`"ruined"`/`"cancelled"`, `.is_aching()`, `.is_satisfied()`, `.is_ruined()`, `.is_cancelled()`, `.cancel()`, `.await_for(timeout)`, `.then(cb)`, `.on_ruin(cb)`).
- `kneel x` (단일 `LustPromise`/`LustPartner`/`LustOrgy` 대기) / `kneel [x1, x2]` (리스트에 `LustPromise`·`LustPartner`·`LustOrgy`가 있으면 각 요소를 대기해 치환하고 일반 요소는 유지한 `LustList` 반환). `race(tasks, timeout=dry)`는 가장 먼저 끝난 작업의 결과값을 반환.
- `cuffs()`: `.tie_up(timeout=2.0)`, `.untie()` (셀프 데드락·타임아웃·비소유자 해제는 `TangledBondageError`; `embrace lock { ... }`로 자동 획득·해제 가능).
- `partner([name,] fn, *args)`: 단일 데몬 스레드 즉시 실행(`LustPartner`, 타입 `"Partner"`, `p.name`, `p.status`는 `"active"`/`"satisfied"`/`"ruined"`, `.is_active()`, `.is_satisfied()`, `.is_ruined()`, `.finish(timeout=dry)` — 타임아웃·자기대기 시 `TangledBondageError`, `kneel p`도 지원).
- `orgy(partners=2)`: 여러 `partner` 스레드가 큐 작업을 분담하는 스레드 풀(`orgy(n)` 또는 `orgy(["Luna", "Aria"])`, `pool.partners`, `.depth()`, `.dispatch(fn, *args) -> LustPromise`, `.finish(timeout=dry) -> LustList`, `kneel pool` 지원; 타임아웃·자기대기 시 `TangledBondageError`, 완료 후 재호출 시 `LustRuntimeError`).
- `pipe(capacity=0)`: 스레드 안전 FIFO 채널(`Pipe`: `.send(val, timeout=dry)`, `.recv(timeout=dry)`, `.try_recv(default=dry)`, `.close()`, `.is_closed()`, `.depth()`, `caress msg in ch`, `embrace ch` 지원).

### 모듈 시스템 (`invite` / `from ... invite`) & 표준 모듈 (8개)
- `invite "path" [as alias]`: `as` 생략 시 기본 모듈명(파일 스템)으로 `chastity` 바인딩.
- `from "path" invite a, b as alias` (괄호 멀티라인 `from "path" invite (a, b,)` 지원): 지정 멤버만 `chastity` 상수로 직접 바인딩(비공개 심볼은 `BoundaryViolationError`, 미존재 멤버 시 `ModuleInviteError`).
- **모듈 비공개(`locked`) & 엔트리포인트 가드**: 파일 최상위 선언(`touch`/`chastity`/`position`/`role`/`contract`/`taboo`/`vow`) 앞에 `locked`를 붙이면 외부에서 접근/임포트 불가(`BoundaryViolationError`). `chamber.is_main()`은 직접 실행 스크립트면 `hard`, `invite`된 모듈이면 `soft`.
- 상대 경로는 현재 `.ah` 파일 디렉터리 기준, `.ah` 확장자 자동 보완, UTF-8(BOM 포함) 지원. 각 모듈은 내장 함수만 공유하는 독립 최상위 스코프에서 실행되며 경로 캐싱, 순환 참조 시 `CircularInviteError`.
- **`"std/pleasure"`** (17): `PI`, `E`, `GOLDEN_RATIO`, `bare`, `root`, `escalate`, `floor_me`, `ceiling`, `smooth`, `bottom`, `peak`, `restrain(v, lo, hi)`, `wave`, `rhythm`, `whim`, `roulette(a, b)`, `pick(list)`
- **`"std/afterglow"`** (12): `pulse`, `pulse_ms`, `timestamp`, `is_midnight`, `elapsed_ms(start_ms)`, `now`, `utc`, `format(val, fmt)`, `parse(text, fmt=dry)`, `shift(val, delta)`, `diff(a, b)`, `date_of(y, m, d, H=0, M=0, S=0)`
- **`"std/vault"`** (23): `unseal`, `unseal_lines`, `unseal_raw`, `inscribe(path, text, create_dirs=soft)`, `inscribe_raw(path, data, create_dirs=soft)`, `linger`, `exists`, `is_scroll`, `is_room`, `peek_room`, `measure`, `inspect`, `carve_room`, `move_to`, `duplicate`, `erase(path, recursive=soft)`, `link(*parts)`, `here`, `resolve`, `parent`, `basename`, `stem`, `ext` (실패 시 `VaultError`)
- **`"std/chamber"`** (12): `args`, `script`, `env(name, default=dry)`, `env_all`, `set_env`, `unset_env`, `platform`, `version`, `is_main`, `dismiss(code=0)`, `limits`, `set_limits(cfg)`
- **`"std/pillowtalk"`** (4): `encode(val, indent=dry, sort_keys=soft)`, `decode(text)`, `load_scroll(path)`, `save_scroll(path, val, indent=2, create_dirs=soft)` (실패 시 `PillowtalkError`)
- **`"std/fetish"`** (8): `matches`, `exact`, `seek`, `hunt`, `harvest`, `reshape(pat, repl_or_fn, text, count=0, flags="")`, `shred`, `escape` (실패 시 `FetishError`)
- **`"std/tryst"`** (9): `request(method, url, options=dry, **kw)`(`headers`/`query`/`body`/`json`/`timeout`), `get`, `post`, `put`, `delete`, `encode_query`, `decode_query`, `parse_url`, `serve(host, port, handler)` → `Server` (`.host`, `.port`, `.url`, `.start()`, `.stop()`, `.handle_once(timeout=dry)`, `.is_running()`, `embrace` 지원; 실패 시 `TrystError`, 브라우저 Pyodide 환경의 네트워크 호출은 `TrystError`)
- **`"std/trial"`** (5): `equal(actual, expected, msg=dry)`, `not_equal(actual, unexpected, msg=dry)`, `near(actual, expected, tol=1e-6, msg=dry)`, `holds(container, item, msg=dry)`, `spanks(fn, err_type=dry, msg=dry)` (실패 시 `SwearError`, `--test` 러너와 연동)

---

## 6. 커스텀 예외 (32종: `LustRuntimeError` 계열 30종) & 경고 (2종)

- **예외**: `LustError` > `LustSyntaxError` | `LustRuntimeError` > `LustNameError`, `LustTypeError` (`TabooKeyError`), `TooDeepError`, `OverstimulatedError`, `RangeLimitError`, `DryCollectionError` (`DryPullOutError`), `HardLimitError`, `ChastityViolationError` (`CollarViolationError`), `PrematureClimaxError`, `IgnoredSafewordException`, `BarebackSegfault`, `RawRequiredError`, `TangledBondageError`, `SpankError`, `BoundaryViolationError`, `ContractBreachError`, `DisobedienceError`, `RuinedPromiseError`, `ModuleInviteError` (`CircularInviteError`), `BlindfoldedError`, `VaultError`, `PillowtalkError`, `FetishError`, `TrystError`, `SwearError` (사용자 커스텀 계층은 `taboo`로 선언)
- **경고 (`stderr`)**: `NoAftercareWarning`, `StickyLeakWarning`
- 더 자세한 예제와 설명이 필요할 때만 `docs/01-basics.md` ~ `docs/07-errors-and-repl.md`를 참조하세요.
