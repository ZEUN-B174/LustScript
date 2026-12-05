# 02. 제어문 · 함수 · 데코레이터 · 예외 처리

조건 분기·패턴 매칭(`fantasy`), 반복문, 함수와 키워드 인자·클로저, 사용자 정의 데코레이터(`@expr`, `@gag`, `@blindfold`), 예외 처리(`beg`/`punish`/`soothe`/`spank`), 자동 자원 관리(`embrace`)와 단언문(`swear`)을 다룹니다.

---

## 1. 조건문(`tease` / `rough`)과 다중 분기문(`fantasy` / `scene`)

`tease`는 `if`, `rough tease`는 `else if`, `rough`는 `else`에 해당합니다. 조건식의 괄호 `(...)`는 선택 사항입니다.

```lustscript
foreplay {
    touch score = 82

    tease (score >= 90) {
        moan("S 등급")
    } rough tease (score >= 70) {
        moan("A 등급")
    } rough {
        moan("재도전")
    }
} aftercare
```

### 다중 분기문과 구조적 패턴 매칭: `fantasy` / `scene` / `rough`
하나의 값에 대해 여러 케이스를 분기하거나 구조를 분해·매칭할 때는 `fantasy (expr) { scene 패턴 [tease 가드] { ... } rough { ... } }`를 사용합니다.

- **값 패턴**: `scene "A", "B" { ... }`, `scene Status.OK { ... }` (엄격 동등 비교, `hard != 1`)
- **타입 패턴**: `scene fits Number as n tease n > 10 { ... }` (`fits` 검사 + 선택적 `as` 변수 바인딩 + `tease` 가드 조건)
- **리스트 패턴**: `scene [first, *rest] { ... }` (정확한 길이 또는 `*rest` 슬라이스 바인딩)
- **딕셔너리 패턴**: `scene {"kind": "hit", power} { ... }` (지정 키 존재·값 일치 검사, 축약 키 바인딩)
- **와일드카드 / 바인딩**: `scene _ { ... }` 또는 `scene as x tease x > 0 { ... }`
- 일치하는 첫 `scene` 블록만 실행되고 **자동으로 종료**됩니다(fall-through 없음). 패턴에서 바인딩된 변수는 해당 `scene` 블록 스코프 안에서만 유효합니다.
- 기본 분기 `rough { ... }`는 선택 사항이며, 최대 1번, 마지막 위치에만 둘 수 있습니다.

```lustscript
foreplay {
    touch events = [
        {"type": "score", "val": 95},
        [10, 20, 30],
        "velvet",
    ]
    caress ev in events {
        fantasy (ev) {
            scene {"type": "score", val} tease val >= 90 {
                moan("VIP 점수:", val)
            }
            scene [head, *tail] {
                moan("리스트:", head, "나머지:", tail)
            }
            scene fits String as s {
                moan("문자열:", s.scream())
            }
            rough {
                moan("기타:", ev)
            }
        }
    }
} aftercare
```

---

## 2. 반복문: `thrust` / `caress` 및 `deeper` / `safeword`

### `thrust` (`while` 루프)
조건이 참인 동안 본문을 반복합니다.

- 무한 루프를 방지하기 위해 **최대 100,000회** 안전장치가 내장되어 있습니다.
- 100,000회를 초과하면 **`IgnoredSafewordException`** 예외가 발생하며 강제 중단됩니다.

- `deeper`와 `safeword`는 반복문(`thrust`/`caress`) 내부에서만 사용할 수 있으며, 반복문 바깥이나 반복문 안에 정의된 함수 본문에서 사용하면 파싱 단계에서 `LustSyntaxError`가 발생합니다.

```lustscript
foreplay {
    touch i = 1
    thrust (i <= 5) {
        tease (i == 3) {
            i harder
            deeper         // continue
        }
        tease (i == 5) {
            safeword       // break
        }
        moan("반복:", i)
        i harder
    }
} aftercare
```

### `caress` (`for ... in` 순회)
리스트, 문자열, 딕셔너리를 순회합니다. 반복 변수를 **1개 또는 2개**로 지정할 수 있습니다.

| 순회 대상 | 변수 1개 (`caress x in ...`) | 변수 2개 (`caress a, b in ...`) |
| --- | --- | --- |
| List / Set / Flow / Pipe / 커스텀 `caress_flow()` | `x` = 요소 | `a` = 인덱스(`0..n-1`), `b` = 요소 |
| String / Bytes | `x` = 한 글자 문자열 / 정수 바이트(0~255) | `a` = 인덱스, `b` = 문자 / 바이트 |
| Dict | `x` = 키 | `a` = 키, `b` = 값 |

> `caress`는 시작 시점의 스냅샷을 기준으로 순회하므로, 루프 내부에서 원본 컬렉션을 변경해도 순회가 꼬이지 않습니다.

```lustscript
foreplay {
    caress idx, item in ["silk", "velvet", "lace"] {
        moan(idx, "->", item)
    }

    touch stats = {"hp": 100, "mp": 50}
    caress k, v in stats {
        moan(k, "=", v)
    }
} aftercare
```

### 정수 범위 표현식: `edging` / `all_the_way` / `pace`
숫자 횟수 반복이나 연속된 정수 리스트 생성을 위해 두 가지 범위 연산자와 선택적 보폭 지정자(`pace`)를 제공합니다. 범위 표현식은 일반 **리스트(`List`)**로 평가되므로 `caress` 순회는 물론 변수 대입과 리스트 메서드 체이닝에도 바로 사용할 수 있습니다.

| 문법 | 의미 | 예시 | 결과 |
| --- | --- | --- | --- |
| `start edging end` | 끝값 **직전까지** 애태우기 (`[start, end)`, `start..end`) | `0 edging 5` | `[0, 1, 2, 3, 4]` |
| `start all_the_way end` | 끝값까지 **끝까지 포함** (`[start, end]`, `start..=end`) | `1 all_the_way 5` | `[1, 2, 3, 4, 5]` |
| `... pace step` | 증감 보폭 지정 (0이 아닌 정수, 음수 역순 가능) | `5 all_the_way 1 pace -1` | `[5, 4, 3, 2, 1]` |

- `start`, `end`, `pace` 값은 모두 **정수(불리언 제외)**여야 합니다(`LustTypeError`). `pace 0`은 `LustRuntimeError`가 발생합니다.
- 기본 보폭은 `+1`이므로 `pace` 없이 `5 edging 0`처럼 시작값이 끝값보다 크면 빈 리스트 `[]`가 됩니다.
- 메모리 보호를 위해 최대 **100,000개**까지만 생성할 수 있으며, 초과 시 **`RangeLimitError`**가 발생합니다.

```lustscript
foreplay {
    // 0, 1, 2, 3, 4 (5 직전까지)
    caress i in 0 edging 5 {
        moan(i)
    }

    // 1, 2, 3, 4, 5 (5까지 포함)
    caress n in 1 all_the_way 5 {
        moan("단계:", n)
    }

    // 보폭(pace) & 역순 & 리스트 메서드 체이닝
    touch odds = 1 edging 10 pace 2                      // [1, 3, 5, 7, 9]
    touch countdown = 5 all_the_way 1 pace -1            // [5, 4, 3, 2, 1]
    touch squares = (1 all_the_way 5).dress_up(one_night(x) -> x * x)
    moan(odds, countdown, squares)
} aftercare
```

---

## 3. 함수와 반환: `position` / `climax`

함수는 `position`으로 선언하고 `climax`로 값을 반환합니다. `climax` 없이 함수가 끝나면 `dry`를 반환합니다. 함수(`position`/`one_night`) 바깥에서 `climax`를 사용하면 `LustSyntaxError`가 발생하며, 재귀 호출 깊이가 150회를 초과하면 `OverstimulatedError`가 발생합니다.

- **기본값 매개변수**: `position greet(name, prefix = "안녕")`처럼 기본값을 지정할 수 있으며, 기본값 표현식은 호출 시점에 매번 평가됩니다(가변 리스트 기본값 공유 문제 없음).
- **가변 위치 인자(`*rest`) · 키워드 인자(`name=val`) · 가변 키워드 인자(`**kwargs`)**:
  - 선언 순서: 일반 매개변수 → 기본값 매개변수 → `*rest`(`List`) → `**kwargs`(`Dict`)
  - 호출 시 `fn(1, *arr, key=val, **opts)` 형태로 위치 스프레드와 키워드 인자/딕셔너리 스프레드를 모두 지원합니다.
- **후행 쉼표 & 중복 차단**: 선언·호출 모두 후행 쉼표를 허용하며, 중복 매개변수 이름은 파싱 단계에서 `LustSyntaxError`로 차단됩니다.

```lustscript
position build_tag(name, level = 1, *tags, **opts,) {
    climax {"name": name, "level": level, "tags": tags, "opts": opts}
}

foreplay {
    touch extra = ["vip", "night"]
    touch cfg = {"theme": "velvet"}
    moan(build_tag("Luna", 3, *extra, mode="fast", **cfg,))
} aftercare
```

### 중요: `PrematureClimaxError` (조기 반환 도달 불가 코드 감지)
LustScript는 **같은 블록 안에 아직 실행되지 않은 문장이 남아 있는데 `climax`가 실행되면 `PrematureClimaxError`를 발생**시킵니다.

```lustscript
// 잘못된 예: 같은 블록에 climax 뒤 코드가 남아 있음 -> PrematureClimaxError!
position bad_fn(x) {
    climax x * 2
    moan("이 줄은 도달할 수 없습니다")
}

// 올바른 예: 조건문(하위 블록)의 마지막 문장으로 조기 반환
position clamp_zero(val) {
    tease (val < 0) {
        climax 0        // tease 블록의 마지막 문장이므로 정상 동작!
    }
    climax val
}
```

> 또한 `climax` 뒤에 반환할 표현식은 **같은 줄**에 써야 합니다. `climax`만 쓰고 줄을 바꾸면 `dry`를 반환하는 것으로 파싱됩니다.

### 제너레이터와 지연 이터레이터: `tease_out` (`Flow`)
`position` 또는 `one_night` 블록 내부에 **`tease_out 표현식`** 문장이 포함되어 있으면 자동으로 제너레이터 함수가 되며, 호출 시 즉시 실행되지 않고 지연 이터레이터 **`Flow`** 객체를 반환합니다.

- `.next([default])`, `.is_spent()`, `.take(n)`, `.skip(n)`, `.dress_up(fn)`, `.seduce(fn)`, `.collect()`, `.close()` 및 `caress x in flow`, `[*flow]`를 지원합니다.
- 제너레이터 안에서 값 없는 `climax`로 조기 종료할 수 있으며, `flow.close()` 호출 시 내부 `soothe` 정리 블록이 안전하게 실행됩니다.
- `crave position`, `init`, `moan_as`, `soothe` 블록 내부에서는 `tease_out`을 사용할 수 없고, 제너레이터 안에서 값 있는 `climax expr`은 `LustSyntaxError`입니다.

```lustscript
position naturals() {
    touch n = 1
    thrust (hard) {
        tease_out n
        n harder
    }
}

foreplay {
    touch evens = naturals()
        .seduce(one_night(x) -> x % 2 == 0)
        .dress_up(one_night(x) -> x * 10)
    moan("앞 3개:", evens.take(3))   // [20, 40, 60]
} aftercare
```

---

## 4. 익명 함수와 클로저: `one_night`

`one_night(매개변수) -> 본문` 형태로 일급 함수(람다)를 만들 수 있으며, 선언 시점의 렉시컬 스코프를 캡처하는 **클로저**를 완벽히 지원합니다.

- **단일 표현식 본문**: `one_night(x) -> x * 2`
- **블록 본문**: `one_night(x) -> { ... climax result }`
- **딕셔너리 리터럴 반환**: `one_night(x) -> {"val": x}` (파서가 `{` 뒤의 `:`를 선행 탐색해 블록이 아니라 딕셔너리 리터럴로 자동 인식합니다)

```lustscript
position make_counter(start) {
    touch n = start
    climax one_night() -> {
        n harder
        climax n
    }
}

foreplay {
    touch next_id = make_counter(10)
    moan(next_id(), next_id(), next_id())      // 11 12 13

    touch wrap = one_night(v) -> {"wrapped": v}
    moan(wrap("velvet"))                       // {'wrapped': velvet}
} aftercare
```

---

## 5. 데코레이터: `@gag` / `@blindfold` / `@getter` / `@setter` & 사용자 정의 `@expr`

데코레이터는 `position`, `crave position`, 또는 `role` 내부 메서드 선언 바로 앞에 붙입니다. 여러 개를 중첩할 수 있으며(아래에서 위로 적용), 내장 데코레이터 4종과 **임의의 함수/표현식 기반 사용자 정의 데코레이터**를 모두 지원합니다.

| 데코레이터 | 대상 | 동작 |
| --- | --- | --- |
| `@gag` | 함수·메서드 | 함수 실행 중 발생하는 모든 `moan()` 출력을 **강제 음소거**합니다. 내부에서 호출한 하위 함수, `crave` 비동기 작업, `partner` 스레드, `orgy` 워커에도 전파됩니다. (`whimper`, `whisper`는 차단되지 않음) |
| `@blindfold` | 함수·메서드 | 함수 밖으로 탈출하는 모든 `LustRuntimeError`를 가로채어 에러 위치와 원인을 숨긴 **`BlindfoldedError`**(`??? (blindfolded: ...)`)로 바꿉니다. |
| `@getter` / `@setter` | `role` 메서드 전용 | 속성 읽기/대입을 가로채는 프로퍼티 선언 ([OOP 가이드](04-oop.md#6-프로퍼티gettersetter와-프로토콜-훅) 참조; `role` 외부 사용 시 `LustSyntaxError`) |
| `@my_dec` / `@factory(args)` | 함수·메서드 | 호출 가능한 표현식 `dec(fn)`으로 함수를 감싸 반환하는 사용자 정의 데코레이터 (`role` 메서드에서는 `self` 컨텍스트를 유지한 채 동작) |

```lustscript
position double_result(fn) {
    climax one_night(*args, **kw) -> fn(*args, **kw) * 2
}

position add_offset(n) {
    climax one_night(fn) -> one_night(*args, **kw) -> fn(*args, **kw) + n
}

@add_offset(5)
@double_result
position calc(x) {
    climax x + 1
}

@gag
position silent_work() {
    moan("이 메시지는 재갈 때문에 출력되지 않습니다.")
    whisper("whisper 로그는 정상 출력됩니다.")
    climax "침묵 완료"
}

@blindfold
position risky_task(x) {
    tease (x < 0) {
        spank "비밀 내부 원인!"
    }
    climax x * 10
}

foreplay {
    moan("데코레이터 합산:", calc(3))     // ((3 + 1) * 2) + 5 = 13
    moan(silent_work())

    beg {
        risky_task(-1)
    } punish (err) {
        whimper("포착된 에러 ->", err)
        // [whimper] 포착된 에러 -> BlindfoldedError: ??? (blindfolded: ...)
    }
} aftercare
```

---

## 6. 예외 처리: `beg` / `punish` / `soothe` / `spank`

LustScript는 세 가지 조합의 예외 처리 블록을 지원합니다 (`punish`와 `soothe` 중 **최소 하나는 필수**이며 둘 다 생략하면 `LustSyntaxError`).

| 문법 | 대응 개념 | 설명 |
| --- | --- | --- |
| `beg { ... } punish (err) { ... }` | `try / catch` | `beg`에서 발생한 모든 `LustRuntimeError` 하위 예외를 포착 |
| `beg { ... } punish (ErrA, ErrB as err) { ... }` | 타입별 `catch` | 지정한 예외 타입(및 하위 타입)만 선택 포착. 여러 `punish` 절을 순서대로 연쇄 가능 |
| `beg { ... } soothe { ... }` | `try / finally` | 예외를 잡지 않고 전파하되, `soothe` 정리 블록은 반드시 실행 |
| `beg { ... } punish (...) { ... } soothe { ... }` | `try / catch / finally` | 예외 복구 후에도 `soothe` 정리 블록을 항상 실행 |

- `punish (ErrType as err)`에서는 30종 내장 `LustRuntimeError` 계열 이름뿐 아니라 사용자 선언 `taboo` 예외와 모듈 예외(`punish (errs.DomainError as err)`)까지 지정할 수 있으며(알 수 없는 이름은 `LustSyntaxError`), 전체 포착 `punish (err)`은 반드시 마지막 `punish` 절이어야 합니다.
- `punish`의 `err` 변수에는 구조화 에러 객체(**`Error`**)가 바인딩됩니다(`err.kind`, `err.message`, `err.line`, `err.file`, `err.trace`, `err.trace_text`, `err.cause` 제공). 기존 문자열 결합(`"prefix:" + err`)과 문자열 메서드(`err.hides(...)`)도 하위 호환됩니다.
- **커스텀 예외 선언 (`taboo`)**: `taboo ValidationError` 또는 `taboo AuthError sub ValidationError`처럼 커스텀 예외 계층을 정의하고 `spank AuthError("토큰 만료"[, cause_err])`로 발생시킬 수 있습니다(`err fits AuthError` 판별 지원).
- `soothe { ... }` 블록은 정상 완료, 예외 포착/미포착 전파, 조기 `climax`, 반복문의 `safeword`/`deeper` 등 **어떤 경로로 `beg`/`punish`를 빠져나가더라도 항상 실행**됩니다.
  - `beg` 또는 `punish` 안에서 `climax expr`을 실행하면 반환식 `expr`을 먼저 평가한 뒤 `soothe`를 실행하고 함수를 반환합니다.
  - 예외 삼킴이나 반환값 가로채기를 방지하기 위해, `soothe { ... }` 내부에서 **바깥 함수·반복문으로 직접 탈출하는 `climax`, `safeword`, `deeper` 및 `tease_out`은 파싱 단계에서 `LustSyntaxError`로 금지**됩니다. (단, `soothe` 내부에 선언한 자체 반복문의 `safeword`/`deeper`나 내부 `position`/`one_night`의 `climax`는 정상 허용됩니다.)
- `spank 표현식`: 문자열/값을 전달하면 **`SpankError`**를, `taboo` 에러 객체를 전달하면 해당 커스텀 예외를 던집니다. `punish` 블록 내부에서 표현식 없이 단독 `spank`를 쓰면 원본 예외 타입과 스택 트레이스를 보존한 채 재발생합니다.

```lustscript
position divide(a, b) {
    tease (b == 0) {
        spank "0으로는 나눌 수 없습니다"
    }
    climax a / b
}

position safe_work(lock) {
    lock.tie_up()
    beg {
        moan("작업 중...")
        climax "완료"           // 반환 직전에 soothe가 먼저 실행됨
    } soothe {
        lock.untie()           // 단독 beg ... soothe로 락 해제 보장
        moan("락 해제 완료")
    }
}

foreplay {
    beg {
        moan(divide(10, 0))
    } punish (err) {
        whimper("예외 복구:", err)
    } soothe {
        moan("나눗셈 뒤처리 완료")
    }

    touch lock = cuffs()
    moan("결과:", safe_work(lock))
} aftercare
```

---

## 7. 자동 자원 관리(`embrace`)와 단언문(`swear`)

### 스코프 기반 자원 자동 해제: `embrace`
`embrace 표현식 [as 별칭] { ... }`은 Python의 `with` 문과 같이, 블록을 정상 완료·조기 `climax`·예외 발생 등 어떤 경로로 벗어나더라도 자원을 자동으로 정리합니다.

| 지원 대상 | 진입 시 동작 | 종료 시 자동 정리 |
| --- | --- | --- |
| `cuffs()` 뮤텍스 | `tie_up()` 자동 획득 | `untie()` 자동 해제 |
| `stretch()` 가상 힙 포인터 | 포인터 바인딩 | `drain()` 자동 해제 (미해제 상태일 때) |
| `Flow` 제너레이터 | `Flow` 바인딩 | `close()` 호출 (`soothe` 정리 실행) |
| `Pipe` 채널 | `Pipe` 바인딩 | `close()` 자동 닫기 |
| `Server` (`tryst.serve`) | 필요 시 자동 시작 | `stop()` 자동 종료 |
| 커스텀 `role` 인스턴스 | `enter_embrace()` 있으면 호출(반환값을 `as`에 바인딩) | `leave_embrace()` 호출 (필수) |

```lustscript
foreplay {
    touch lock = cuffs()
    embrace lock {
        moan("뮤텍스 보호 구간 안전 실행")
    }

    embrace pipe(4) as ch {
        ch.send("velvet")
        moan("수신:", ch.recv())
    } // 블록 종료 시 ch.close() 자동 호출
} aftercare
```

### 단언문: `swear(cond, msg=dry)`
조건 `cond`가 거짓(Falsy)이면 즉시 **`SwearError`**를 발생시킵니다. 내장 테스트 표준 모듈 [`std/trial`](06-modules-and-stdlib.md#9-표준-모듈-stdtrial-테스트-단언-헬퍼) 및 CLI `--test` 러너와 함께 사용할 수 있습니다.

```lustscript
foreplay {
    touch score = 95
    swear(score >= 80, "점수가 80 미만입니다")
} aftercare
```

---

[← 이전: 01. 기초 문법](01-basics.md) | [목차 (README)](../README.md) | [다음: 03. 컬렉션 · 문자열 & `collar` 잠금 →](03-collections-and-strings.md)
