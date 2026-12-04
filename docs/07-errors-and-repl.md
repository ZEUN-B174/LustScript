# 07. 에러 · 경고 사전 & CLI/REPL 가이드

LustScript의 27종 커스텀 예외 계층(`LustError` · `LustSyntaxError` + `LustRuntimeError` 계열 25종), 2종 런타임 경고, CLI 옵션과 대화형 REPL 사용법, 그리고 초보자가 자주 겪는 실수(Gotchas)를 정리했습니다.

---

## 1. 커스텀 예외 계층도

`beg { ... } punish (err) { ... }`는 **`LustRuntimeError`와 그 모든 하위 예외**를 포착하며, `punish (TooDeepError, HardLimitError as err) { ... }`처럼 특정 예외 타입만 골라 다중 분기할 수도 있습니다. (`LustSyntaxError`는 실행 전 파싱 단계에서 발생합니다.)

```text
LustError
├── LustSyntaxError              # 렉싱 / 파싱 문법 오류
└── LustRuntimeError             # 일반 런타임 오류 (beg ... punish 포착 대상)
    ├── LustNameError            # 미정의 변수·함수·모듈 멤버
    ├── LustTypeError            # 타입·인자 개수 불일치
    │   └── TabooKeyError        # 딕셔너리 금기 키 타입 (리스트/딕셔너리 등)
    ├── TooDeepError             # 리스트·문자열 인덱스 범위 초과
    ├── OverstimulatedError      # 함수·재귀·비동기 체이닝 호출 깊이 150회 초과
    ├── RangeLimitError          # 범위 표현식(edging/all_the_way) 100,000개 초과
    ├── DryCollectionError       # 빈 리스트에서 hold_back() / bottom() / peak() / pick() 호출
    │   └── DryPullOutError      # 빈 리스트에서 pull_out() 호출
    ├── HardLimitError           # 딕셔너리에 존재하지 않는 키 접근/해제/증감
    ├── ChastityViolationError   # chastity 상수 변경·재선언 시도
    │   └── CollarViolationError # collar 잠금 컬렉션 변경 또는 해제 실패
    ├── PrematureClimaxError     # 같은 블록 내 도달 불가 코드를 남기고 climax 실행
    ├── IgnoredSafewordException # thrust 루프 100,000회 초과
    ├── BarebackSegfault         # 잘못된 포인터, Use-After-Free, Double Free
    ├── RawRequiredError         # raw { ... } 바깥에서 leash/yank/stretch/drain 호출
    ├── TangledBondageError      # cuffs 셀프 데드락·타임아웃·비정상 untie, partner/orgy finish() 타임아웃·자기대기
    ├── SpankError               # 사용자가 spank 키워드로 직접 발생시킨 예외
    ├── BoundaryViolationError   # locked / intimate 접근 제어 위반
    ├── ContractBreachError      # contract 필수 메서드 미구현·비공개·시그니처/crave 불일치
    ├── DisobedienceError        # 상위 dom에 없는(또는 locked) 메서드에 obey 선언
    ├── RuinedPromiseError       # crave 비동기 작업 또는 체이닝 중 치명적 실패
    ├── ModuleInviteError        # 모듈 파일 미발견, 읽기 실패, 식별자 바인딩 불가
    │   └── CircularInviteError  # 순환 모듈 invite 감지
    └── BlindfoldedError         # @blindfold 함수에서 탈출한 예외 (위치·원인 은폐)
```

---

## 2. 런타임 경고 (Warnings)

경고는 프로그램 실행을 중단시키지 않고 표준 에러(`stderr`)로 `[WARNING] ...` 메시지를 출력합니다.

| 경고 | 발생 조건 | 해결 방법 |
| --- | --- | --- |
| `NoAftercareWarning` | `foreplay { ... }` 블록 뒤에 `aftercare`를 생략함 | 블록 끝에 `aftercare` 키워드 추가 |
| `StickyLeakWarning` | 파일 실행 종료 시 `stretch()`로 할당한 가상 힙 블록이 남아 있음 | `raw` 안에서 `drain(ptr)`로 개별 해제하거나 종료 전 `maid()` 호출 |

---

## 3. CLI 옵션과 REPL 가이드

### CLI 실행 옵션

```bash
python LustScript.py                      # 대화형 REPL 시작 (기본 동작)
python LustScript.py script.ah            # .ah 파일 실행 (예: demo.ah)
python LustScript.py -c "moan(1 + 2)"     # 한 줄 코드 즉시 실행 (--eval)
python LustScript.py -                    # 표준 입력(stdin)에서 코드 실행
python LustScript.py -i script.ah         # 실행 후 상태를 유지한 채 REPL 진입 (--inspect)
python LustScript.py --check script.ah    # 실행 없이 문법(렉싱·파싱)만 검사
python LustScript.py -q script.ah         # whisper() 디버그 출력 비활성화 (--quiet)
python LustScript.py --repl               # 대화형 REPL 명시 시작
python LustScript.py -V                   # 버전 정보 출력 (--version)
python LustScript.py -h                   # 도움말 출력 (--help)
```

| 옵션 | 설명 |
| --- | --- |
| `file` | 실행할 `.ah` 소스 파일 경로 (`-` 지정 시 `stdin`에서 코드 실행, 생략 시 REPL 시작) |
| `-h`, `--help` | CLI 사용법·옵션·실행 예시 도움말 출력 후 종료 |
| `-V`, `--version` | 버전 정보(`LustScript v2.3.0 (Full-Immersion Edition)`) 출력 후 종료 |
| `-c CODE`, `--eval CODE` | 파일 없이 문자열로 전달된 코드를 즉시 실행 |
| `-i`, `--inspect` | 파일 또는 `-c` 코드 실행이 끝난 뒤 변수·함수·`role` 상태를 유지한 채 REPL 진입 (초기 실행 중 런타임 오류가 나도 REPL 진입) |
| `--check` | 코드를 실행하지 않고 렉싱·파싱만 수행해 문법 오류 검사 (정상 `0`, 오류 `1`) |
| `-q`, `--quiet` | `whisper()` 디버그 로그 비활성화 |
| `--repl` | 대화형 REPL 모드 명시 시작 (파일/`-c`와 동시 지정 불가, 실행 후 진입은 `-i` 사용) |

### 대화형 REPL (기본 실행 / `--repl` / `-i`)
- 파일 경로 없이 `python LustScript.py`(또는 전역 설치 CLI `lustscript` / `ah`)만 실행하면 바로 대화형 REPL로 진입합니다(`--repl` 옵션으로 명시할 수도 있습니다).
- `-i` / `--inspect`와 파일 또는 `-c` 코드를 함께 주면 초기 코드를 실행한 뒤 그 인터프리터 상태를 그대로 이어받아 REPL에서 바로 디버깅·실험할 수 있습니다.
- 기본 프롬프트는 `ah> `이며, 중괄호 `{`가 열려 있거나 블록 주석 `/*`가 닫히지 않은 경우 자동으로 이어 쓰기 프롬프트 `... `로 전환됩니다.
- 문자열 리터럴(`"..."`, `'...'`)이나 주석(`//`, `/* ... */`) 안의 `{` / `}`는 블록 균형 계산에서 정확히 무시됩니다.
- REPL에서는 한 줄씩 입력할 때마다 힙 누수 검사(`StickyLeakWarning`)를 생략하므로 `stretch()` 실험을 편하게 이어갈 수 있습니다.
- 빈 입력 상태에서 `help`를 입력하면 REPL 명령어와 자주 쓰는 문법 요약을 확인할 수 있으며, 종료하려면 `exit` 또는 `quit`(또는 `Ctrl+C` / `Ctrl+D`)을 입력합니다.

```text
ah> touch x = 10
ah> tease (x > 5) {
...     moan("크다:", x)
... }
크다: 10
ah> exit
뒤처리 완료. REPL을 종료합니다.
```

---

## 4. 자주 하는 실수 (Top 9 Gotchas)

1. **파이썬 기본 메서드를 습관적으로 호출함**
   - ❌ `" hi ".strip()`, `arr.append(1)`, `d.keys()`
   - ✅ `" hi ".undress()`, `arr.slide_in(1)`, `d.kinks()` ([전체 대체표](03-collections-and-strings.md#1-기존-언어-메서드-빠른-대체표))
2. **`+` 연산자로 문자열과 숫자를 바로 합침**
   - ❌ `"레벨: " + 5` → `LustTypeError`
   - ✅ `m"레벨: {5}"` (Moan-string 보간) 또는 `"레벨: " + (5 roleplay_as String)`
3. **같은 블록 안에서 `climax` 뒤에 문장을 남겨둠**
   - ❌ `position f() { climax 1; moan("끝") }` → `PrematureClimaxError`
   - ✅ 조기 반환은 반드시 `tease (...) { climax 1 }`처럼 하위 블록의 마지막 문장으로 작성
4. **줄바꿈 규칙 위반**
   - ❌ `climax` 뒤 줄바꿈 후 반환값 작성 / `x` 다음 줄에 `harder` 작성
   - ✅ `climax expr`, `x harder`, `fn(args)`, `arr[i]`는 모두 **같은 줄**에 연결
5. **딕셔너리의 없는 키를 `d["key"]`로 바로 읽음**
   - ❌ `d["nope"]` → `HardLimitError`
   - ✅ `d.peek("nope", 기본값)` 또는 `d.into("nope")` 먼저 확인
6. **열쇠 없이 `collar()`를 채웠다가 풀려고 함**
   - `col.collar()`(무인자)는 **영구 잠금**입니다. 다시 풀어야 한다면 `col.collar("my_key")`로 열쇠를 지정하거나, `col.spoil()`로 잠기지 않은 복제본을 만드세요.
7. **`raw { ... }` 밖에서 `leash`/`yank`/`stretch`/`drain` 호출**
   - 네 기능은 `raw { ... }` 내부에서만 동작합니다(`maid()`는 예외적으로 외부 호출 가능).
8. **`thrust` 루프에서 카운터 증가를 빼먹음**
   - 100,000회 도달 시 `IgnoredSafewordException`으로 자동 강제 종료됩니다. 종료 조건이나 `i harder` / `safeword`를 확인하세요.
9. **예약어를 변수 이름으로 사용함**
   - `raw`, `role`, `sub`, `dom`, `hard`, `soft`, `dry`, `in`, `as`, `from`, `fits`, `fantasy`, `scene`, `freeuse`, `position`, `soothe` 등 51개 예약 키워드는 변수명으로 쓸 수 없습니다(`LustSyntaxError`). `raw_text`, `user_role`처럼 구분된 이름을 사용하세요.

---

[← 이전: 06. 모듈 시스템과 표준 모듈](06-modules-and-stdlib.md) | [목차 (README)](../README.md)
