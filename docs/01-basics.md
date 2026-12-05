# 01. 기초 문법 (Basics)

LustScript(`.ah`)의 프로그램 구조, 변수·상수, 리터럴과 타입, 연산자, 형변환, 입출력 내장 함수를 다룹니다.

---

## 1. 프로그램 구조: `foreplay { ... } aftercare`

메인 실행 블록은 `foreplay { ... } aftercare`로 감쌉니다. `invite`, `chastity`, `position`, `contract`, `role` 같은 선언은 `foreplay` 바깥의 최상위 영역에 자유롭게 둘 수 있습니다.

```lustscript
chastity APP_NAME = "Velvet"

foreplay {
    moan("Welcome to", APP_NAME)
} aftercare
```

- `foreplay { ... }` 블록은 자체 지역 스코프를 생성합니다.
- 끝의 `aftercare`를 생략해도 코드는 실행되지만, 블록이 끝날 때 표준 에러(`stderr`)로 **`NoAftercareWarning`** 경고가 출력됩니다.
- 참고: 예외 처리의 `finally` 정리 블록에는 별도 키워드 `soothe { ... }`를 사용합니다([예외 처리 가이드](02-control-and-functions.md#6-예외-처리-beg--punish--soothe--spank)).

---

## 2. 주석 · 세미콜론 · 줄바꿈 규칙

### 주석
한 줄 주석(`//`)과 블록 주석(`/* ... */`) 두 가지를 지원합니다. (`#` 주석은 지원하지 않습니다.)

```lustscript
// 한 줄 주석
/* 여러 줄
   블록 주석 */
```

> 닫히지 않은 블록 주석(`/* ...`)은 `LustSyntaxError`를 발생시킵니다.

### 세미콜론과 줄바꿈 주의사항
- 문장 끝 세미콜론(`;`)은 **선택 사항**입니다.
- 다만 파서가 문장 경계를 자연스럽게 구분하기 위해 다음 구문은 **반드시 같은 줄**에 이어 써야 합니다.
  - 함수 호출 괄호 `fn(arg)` 및 인덱스 접근 `arr[0]`
  - 증감 문장 `count harder`, `count gentler`
  - 반환값이 있는 `climax expr` (`climax` 바로 뒤에서 줄을 바꾸면 `dry`를 반환합니다)
- 반면 `.`을 이용한 **메서드 체이닝**과 이항 연산자(`+`, `-`, `and`, `or` 등)는 여러 줄에 걸쳐 작성할 수 있습니다. (단, 표현식 문장 바로 다음 줄을 단항 `-expr`로 시작하면 이전 줄과 뺄셈으로 이어지므로 주의하세요.)

```lustscript
touch text = "  hello world  "
    .undress()
    .swap("world", "LustScript")
    .scream()
```

---

## 3. 변수 · 상수 · 구조 분해: `touch` / `chastity`

| 키워드 | 의미 | 특징 |
| --- | --- | --- |
| `touch` | 가변 변수 (`let`) | 초깃값 생략 시 `dry`로 초기화 |
| `chastity` | 불변 상수 (`const`) | **선언과 동시에 초기화 필수**, 같은 스코프 재선언·재할당 시 `ChastityViolationError` |

```lustscript
foreplay {
    touch score = 10
    touch empty_slot        // 값은 dry
    score = 20

    chastity LIMIT = 100
    // LIMIT = 200          // ChastityViolationError!

    // 리스트/딕셔너리 구조 분해 & 다중 대입 스왑
    touch [head, *tail] = [10, 20, 30]
    touch {name, rank = "S"} = {"name": "Luna"}
    touch a, b = 1, 2
    a, b = b, a
    moan(score, empty_slot, LIMIT, head, tail, name, rank, a, b)
} aftercare
```

> **참고**: `chastity`는 **변수 바인딩 재할당**을 막습니다. 리스트나 딕셔너리 내부 요소의 변경까지 잠그고 싶다면 컬렉션의 [`.collar()`](03-collections-and-strings.md#5-collar-불변-잠금)를 함께 사용하세요.

---

## 4. 리터럴과 자료형

LustScript는 다음 기본 자료형을 사용합니다.

| 타입 | 리터럴 예시 | 설명 |
| --- | --- | --- |
| Number | `42`, `3.14`, `1_000_000`, `1.5e-3`, `0xff`, `0b1010`, `0o755` | 정수(`int`)와 실수(`float`), 구분자(`_`)·지수·진법 표기 지원 |
| String | `"hello"`, `'world'`, `"\u2665"`, `m"hi {x}"` | `\n`, `\t`, `\r`, `\\`, `\"`, `\'`, `\0`, `\xXX`, `\uXXXX`, `\u{...}` 이스케이프 및 Moan-string(`m"..."`) 보간 지원 |
| Bytes | `b"hello\x00"`, `b'raw'`, `flesh([65, 66])` | 불변 바이트 시퀀스 (0~255 정수 인덱싱, UTF-8 디코딩, 16진수 변환 지원) |
| Bool | `hard`, `soft` | 참(`true`), 거짓(`false`) |
| Null | `dry` | 값 없음(`None` / `null`) |
| List | `[1, "a", *more,]` | 순서가 있는 가변 컬렉션 (스프레드 `*` 및 끝 쉼표 허용) |
| Dict | `{"name": "Luna", **extra,}` | 키-값 매핑 (스프레드 `**` 및 끝 쉼표 허용) |
| Set | `harem([1, 2, 2])` | 중복 없는 집합 (삽입 순서 보존, `hard`/`1` 구분, `collar` 지원) |
| Vow | `vow Status { OK = 200, NOT_FOUND = 404 }` | 불변 열거형(Enum). 값 생략 시 직전 정수에서 자동 +1 증가 |

### Moan-string (문자열 보간: `m"..."` / `m'...'`)
문자열 앞에 `m` 접두사를 붙이면 `{표현식}` 또는 **`{표현식:포맷지정자}`** 형태로 변수·연산·메서드 호출·범위 표현식 등을 바로 녹여 넣을 수 있습니다. 보간된 값은 `roleplay_as String`과 동일한 LustScript 표기법(`hard`, `soft`, `dry` 등)으로 자동 포맷되며 결과 타입은 일반 `String`입니다.

- **포맷 지정자**: `m"{pi:.2f}"`, `m"{n:05d}"`, `m"{big:,.1f}"`, `m"{name:>8}"`, `m"{hard:>6}"`처럼 소수점 자릿수·천 단위 구분·0 패딩·정렬을 지원합니다. 불리언에 숫자 전용 포맷(`:d`, `:f` 등)을 쓰면 `LustTypeError`가 발생합니다.
- 중괄호 문자 자체를 출력하려면 `{{` / `}}` (또는 `\{` / `\}`)로 이스케이프합니다.
- 보간 `{...}` 안에는 빈 표현식을 둘 수 없으며(`LustSyntaxError`), 일반 문자열·삼항 연산자(`? :`)·딕셔너리 리터럴·중첩 `m"..."`도 자유롭게 넣을 수 있습니다.
- `m`은 예약어가 아니므로 `touch m = 10`처럼 일반 변수명과 충돌하지 않습니다 (`m` 바로 뒤에 공백 없이 `"` 또는 `'`가 올 때만 Moan-string으로 해석).

```lustscript
foreplay {
    touch name = "luna"
    touch score = 95
    touch profile = {"rank": "S"}

    moan(m"환영합니다, {name.scream()}! 점수: {score + 5}, 등급: {profile['rank']}")
    moan(m"중괄호 출력: {{raw}} / 상태: {hard} / 범위: {1 all_the_way 3}")
    moan(m"체이닝도 가능: {name}".scream())
} aftercare
```

### 참/거짓 판정 (Truthiness)
조건문(`tease`, `thrust`), 논리 연산(`and`, `or`, `not`), `roleplay_as Bool`에서 아래 값만 거짓(Falsy)으로 취급되며, 그 외 모든 값은 참(Truthy)입니다.

- **Falsy**: `dry`, `soft`, `0`, `0.0`, `""`, `b""`, `[]`, `{}`, 빈 `harem()`
- **Truthy**: `hard`, 0이 아닌 숫자, 비어 있지 않은 문자열/바이트/리스트/딕셔너리, 함수, 인스턴스, `vow` 멤버 등

---

## 5. 연산자와 우선순위

우선순위가 **높은 것 → 낮은 것** 순입니다.

| 순위 | 연산자 | 설명 |
| --- | --- | --- |
| 1 | `.attr`, `?.attr`, `()`, `?.()`, `[]`, `?.[]` | 멤버 접근, 옵셔널 체이닝(`dry`면 즉시 `dry` 반환), 함수 호출(키워드 인자·`*arr`/`**d` 스프레드 지원), 인덱싱 |
| 2 | `roleplay_as Type` | 명시적 형변환 |
| 3 | `**` | 거듭제곱 (우결합, 숫자 전용; `-2 ** 2 == -4`, `2 ** 3 ** 2 == 512`) |
| 4 | `not`, `-`, `+`, `~` | 논리 부정(Bool 반환), 단항 음수/양수(숫자 전용), 비트 반전 `~`(정수 전용) |
| 5 | `*`, `/`, `~/`, `%` | 곱셈, 실수 나눗셈, **정수 바닥 나눗셈(`~/`)**, 나머지 (숫자 전용; `//`는 한 줄 주석) |
| 6 | `+`, `-` | `+`는 같은 타입끼리(숫자/문자열/리스트/Bytes 또는 `op_add`), `-`는 숫자 전용(`op_sub`) |
| 7 | `<<`, `>>` | 비트 시프트 (정수 전용, 음수 시프트 횟수 불가) |
| 8 | `edging`, `all_the_way`, `pace` | 정수 범위 `List` 생성 (`[start, end)`, `[start, end]`, 선택 보폭 `pace`) |
| 9 | `<`, `<=`, `>`, `>=`, `fits`, `in`, `not in` | 크기 비교, 타입·역할·계약·열거형·예외 판별(`fits`), 멤버십 검사(`in` / `not in`) |
| 10 | `==`, `!=` | 동등 비교 |
| 11 | `&` | 비트 AND (정수 전용) |
| 12 | `^` | 비트 XOR (정수 전용) |
| 13 | `|` | 비트 OR (정수 전용) |
| 14 | `and` | 단락(short-circuit) 논리곱 |
| 15 | `or` | 단락(short-circuit) 논리합 |
| 16 | `??` | Null 병합 (좌변이 **`dry`일 때만** 우변 평가; `0`, `""`, `soft`는 유지) |
| 17 | `cond ? a : b` | 삼항 조건 표현식 (우결합, 단락 평가) |

### 연산자 주의사항
- **`+`는 암묵적 형변환을 하지 않습니다.** `"점수: " + 10`은 `LustTypeError`가 발생하므로 `m"점수: {10}"` 또는 `10 roleplay_as String`으로 변환해야 합니다.
- **정수 바닥 나눗셈은 `~/`입니다.** `//`는 한 줄 주석이므로 정수 몫이 필요할 때는 `7 ~/ 2` (`3`), `-7 ~/ 2` (`-4`)처럼 `~/`를 사용하세요.
- **딕셔너리에는 `+`를 사용할 수 없습니다.** 비파괴 병합은 `d1.entangle(d2)` 또는 `{**d1, **d2}`, 제자리 병합은 `d1.claim(d2)`를 사용하세요.
- **멤버십 검사(`in` / `not in`)**: `List`, `Dict`(키), `Set`(`harem`), `String`(부분 문자열), `Bytes`(정수 바이트 또는 바이트 시퀀스), `Vow`(열거형 멤버), 그리고 `op_contains`를 구현한 커스텀 `role`에 모두 사용할 수 있습니다.
- **Null 안전 연산자(`??`, `?.`)**: `a ?? b`는 `a`가 정확히 `dry`일 때만 `b`를 평가하므로 `0 ?? 99`는 `0`, `"" ?? "기본"`은 `""`를 그대로 유지합니다. `obj?.a?.b`, `arr?.[0]`, `fn?.(1)`은 앞쪽이 `dry`이면 에러 없이 즉시 `dry`로 단락 평가됩니다.
- **논리 연산자는 단어 형태(`and`, `or`, `not`)만 지원합니다.** (`&&`, `||`, `!`는 `LustSyntaxError`)
- **숫자/비트 전용 연산자**(`-`, `*`, `/`, `~/`, `%`, `**`, `&`, `|`, `^`, `~`, `<<`, `>>`, 단항 `+`/`-`)에는 불리언(`hard`, `soft`)을 넣을 수 없으며, `<`, `<=`, `>`, `>=`는 **숫자끼리 또는 문자열끼리**(또는 `op_lt` 등 구현 `role`)만 비교할 수 있습니다.
- **동등 비교(`==`, `!=`)** 역시 불리언과 숫자를 엄격히 구분합니다(`hard == 1`, `soft == 0`은 모두 `soft`). 반면 정수와 실수는 같은 `Number`로 취급됩니다(`1 == 1.0`은 `hard`).
- **`and` / `or`**는 Python·JS와 마찬가지로 단락 평가하며, 불리언으로 강제 변환하지 않고 **결정된 피연산자 값 자체**를 반환합니다.

```lustscript
foreplay {
    touch a = [1, 2] + [3, 4]                        // [1, 2, 3, 4]
    touch d = {"x": 1}.entangle({"x": 9, "y": 2})    // {'x': 9, 'y': 2}
    touch fallback = "" or "기본값"                   // "기본값"
    touch keep_zero = 0 ?? 99                        // 0 (dry가 아니므로 유지)
    touch safe_name = dry?.profile?.name ?? "익명"    // "익명"
    touch label = (2 ** 3 > 5) ? "크다" : "작다"      // "크다"
    moan(a, d, fallback, keep_zero, safe_name, label, 2 in a, 7 ~/ 2, 0b1010 & 0b1100)
} aftercare
```

---

## 6. 형변환(`roleplay_as`)과 타입 검사(`taste` / `fits`)

`표현식 roleplay_as 타입명` 형식으로 변환합니다. 지원하는 타입명은 대소문자를 정확히 구분합니다.

| 대상 타입 | 동작 |
| --- | --- |
| `String` | LustScript 표기법 문자열로 변환 (`hard` → `"hard"`, `dry` → `"dry"`, `role`의 `moan_as()` 반영) |
| `Number` | `hard` → `1`, `soft` → `0`, 숫자 값은 그대로 유지, 문자열은 정수·실수(지수 표기 포함)로 파싱 |
| `Bool` | Truthiness 규칙에 따라 `hard` 또는 `soft` |
| `List` | 리스트 → 얕은 복제, 집합(`Set`)/`Flow`/커스텀 이터러블 → 리스트, `Bytes` → 바이트 정수(0~255) 리스트, 딕셔너리 → 키 리스트, 문자열 → 문자 리스트 |
| `Set` | 리스트/집합/`Flow`/`Bytes`/문자열/딕셔너리 키 → 중복 없는 집합(`Set`) |
| `Bytes` | 문자열(UTF-8 인코딩), 정수(0~255) 리스트, `Bytes`, 또는 0 이상 정수(제로 바이트 길이) → 불변 `Bytes` |

### 런타임 타입 확인: `taste(x)` / `x fits Target`
- **`taste(x)`**: 값의 런타임 타입명을 문자열(`"Number"`, `"String"`, `"Bytes"`, `"Bool"`, `"Dry"`, `"List"`, `"Dict"`, `"Set"`, `"Vow"`, `"Flow"`, `"Error"`, `"Taboo"`, `"Position"`, `"Role"`, `"Contract"`, `"Promise"`, `"Module"`, `"Pointer"`, `"Cuffs"`, `"Partner"`, `"Orgy"`, `"Pipe"`, `"Server"`, 또는 `role`/`vow` 이름)로 반환합니다.
- **`x fits Target`**: 값이 지정한 23종 내장 타입(`Number`, `String`, `Bytes`, `Bool`, `Dry`/`dry`, `List`, `Dict`, `Set`, `Vow`, `Flow`, `Error`, `Taboo`, `Position`, `Role`, `Contract`, `Promise`, `Module`, `Pointer`, `Cuffs`, `Partner`, `Orgy`, `Pipe`, `Server`), 내장·커스텀 예외 타입(`SpankError`, `MyErr` 등), `vow` 열거형, `role`(상속 계층 포함), 또는 `contract`(이행 여부)에 부합하는지 `Bool`로 반환합니다.

```lustscript
foreplay {
    touch age = "25" roleplay_as Number
    touch msg = "나이: " + (age roleplay_as String)
    touch chars = "abc" roleplay_as List
    moan(msg, chars, taste(age), age fits Number, dry fits dry)
} aftercare
```

---

## 7. 복합 대입(`+=` 등)과 증감 문장(`harder` / `gentler`)

- **복합 대입 연산자**: `+=`, `-=`, `*=`, `/=`, `~/=`, `%=`, `**=`, `&=`, `|=`, `^=`, `<<=`, `>>=`, `??=`를 변수, 객체/정적 필드, 리스트·딕셔너리 인덱스, 포인터(`yank(ptr)`)에 사용할 수 있습니다. (`??=`는 대상 값이 `dry`일 때만 우변을 단락 평가하여 대입합니다.)
- **증감 문장 (`harder` / `gentler`)**: 숫자 값을 1 증가(`++`)하거나 1 감소(`--`)시키는 **문장(Statement)**입니다.
  - 적용 가능 대상: 변수, 객체·정적 필드(`obj.hp`, `Role.count`), 리스트 요소(`arr[0]`), 딕셔너리 값(`dict["score"]`), 포인터 역참조(`yank(ptr)`)
  - 대상과 반드시 **같은 줄**에 써야 하며, 숫자(불리언 제외)가 아니면 `LustTypeError`가 발생합니다.
  - 상수(`chastity`)에 사용하면 `ChastityViolationError`, `collar`가 걸린 컬렉션 요소에 사용하면 `CollarViolationError`가 발생합니다.

```lustscript
foreplay {
    touch hp = 10
    hp harder              // 11
    hp gentler             // 10
    hp += 5                // 15

    touch stats = {"lv": 1}
    stats["lv"] harder     // 2
    stats["lv"] *= 3       // 6
    moan(hp, stats)
} aftercare
```

---

## 8. 입출력 및 기본 내장 함수

모든 내장 함수(총 17개)는 전역 스코프에 `chastity`(상수)로 등록되어 있어 덮어쓸 수 없습니다.

| 함수 | 출력 대상 / 반환값 | 설명 |
| --- | --- | --- |
| `moan(*args)` | `stdout` / `dry` | 인자들을 공백으로 이어 출력 (`@gag` 안에서는 음소거) |
| `whimper(*args)` | `stderr` / `dry` | `[whimper] ...` 형식으로 에러 스트림에 출력 (`@gag` 영향 없음) |
| `whisper(*args)` | `stdout` / `dry` | `[whisper] ...` 디버그 로그 출력 (`--quiet` 실행 시 생략) |
| `swallow(prompt="")` | `stdin` / `String` | 프롬프트를 보여주고 한 줄 입력받음 |
| `refractory(ms)` | `dry` | 지정한 밀리초(`ms >= 0`, 유한한 숫자, 불리언 불가)만큼 현재 스레드 대기 |
| `taste(x)` | `String` | 값 `x`의 런타임 타입명 반환 |
| `harem([iterable])` | `Set` | 중복 없는 집합(`Set`) 생성 |
| `flesh([src])` | `Bytes` | 불변 바이트 시퀀스(`Bytes`) 생성 (문자열, 정수 리스트, `Bytes`, 크기 정수) |
| `swear(cond, msg=dry)` | `hard` | 단언문(`assert`). `cond`가 falsy이면 **`SwearError`** 발생 |

```lustscript
foreplay {
    moan("일반 출력:", 1, hard, dry)
    whisper("디버그 메시지 (--quiet로 숨김 가능)")
    whimper("경고 또는 에러 기록")
    moan("길이:", "velvet".depth(), [10, 20, 30].depth())
    refractory(50)
} aftercare
```

---

[← 목차 (README)](../README.md) | [다음: 02. 제어문 · 함수 · 데코레이터 · 예외 처리 →](02-control-and-functions.md)
