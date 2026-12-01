# 02. 제어문 · 함수 · 데코레이터 · 예외 처리

조건 분기, 반복문, 함수와 클로저, 데코레이터(`@gag`, `@blindfold`), 그리고 예외 처리(`beg`/`punish`/`spank`)를 다룹니다.

---

## 1. 조건문: `tease` / `rough`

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

---

## 2. 반복문: `thrust` / `caress` 및 `deeper` / `safeword`

### `thrust` (`while` 루프)
조건이 참인 동안 본문을 반복합니다.

- 무한 루프를 방지하기 위해 **최대 10,000회** 안전장치가 내장되어 있습니다.
- 10,000회를 초과하면 **`IgnoredSafewordException`** 예외가 발생하며 강제 중단됩니다.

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
| List | `x` = 요소 | `a` = 인덱스(`0..n-1`), `b` = 요소 |
| String | `x` = 한 글자 문자열 | `a` = 인덱스, `b` = 한 글자 문자열 |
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
- 메모리 보호를 위해 최대 **100,000개**까지만 생성할 수 있으며, 초과 시 **`TooDeepError`**가 발생합니다.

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

함수는 `position`으로 선언하고 `climax`로 값을 반환합니다. `climax` 없이 함수가 끝나면 `dry`를 반환합니다.

```lustscript
position add(a, b) {
    climax a + b
}

foreplay {
    moan("합계:", add(3, 7))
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

## 5. 데코레이터: `@gag` / `@blindfold`

데코레이터는 `position`, `crave position`, 또는 `role` 내부 메서드 선언 바로 앞에 붙입니다. 여러 개를 중첩할 수도 있습니다.

| 데코레이터 | 동작 |
| --- | --- |
| `@gag` | 함수 실행 중 발생하는 모든 `moan()` 출력을 **강제 음소거**합니다. 내부에서 호출한 하위 함수와 `crave` 비동기 작업에도 전파됩니다. (`whimper`, `whisper`는 차단되지 않음) |
| `@blindfold` | 함수 밖으로 탈출하는 모든 `LustRuntimeError`를 가로채어 에러 위치와 원인을 숨긴 **`BlindfoldedError`**(`??? (blindfolded: ...)`)로 바꿉니다. |

```lustscript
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

## 6. 예외 처리: `beg` / `punish` / `spank`

- `beg { ... } punish (err) { ... }`: `beg` 블록 안에서 발생한 모든 `LustRuntimeError`(및 하위 커스텀 예외)를 포착합니다.
- `punish (err)`의 `err` 변수에는 에러 메시지가 **문자열(`String`)** 형태로 바인딩됩니다.
- `spank 표현식`: 사용자가 직접 **`SpankError`** 예외를 던집니다.

```lustscript
position divide(a, b) {
    tease (b == 0) {
        spank "0으로는 나눌 수 없습니다"
    }
    climax a / b
}

foreplay {
    beg {
        moan(divide(10, 0))
    } punish (err) {
        whimper("예외 복구:", err)
    }
} aftercare
```

---

[← 이전: 01. 기초 문법](01-basics.md) | [목차 (README)](../README.md) | [다음: 03. 컬렉션 · 문자열 & 정조대 →](03-collections-and-strings.md)
