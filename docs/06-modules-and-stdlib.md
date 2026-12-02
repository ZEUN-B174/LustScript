# 06. 모듈 시스템(`invite`)과 표준 모듈

외부 `.ah` 파일을 모듈로 불러오는 `invite` 문법과 인터프리터에 내장된 두 개의 표준 모듈(`std/pleasure`, `std/afterglow`) 전체 API를 다룹니다.

---

## 1. 모듈 불러오기: `invite` / `from ... invite`

```lustscript
invite "std/pleasure"                       // 기본 이름 pleasure로 바인딩
invite "std/afterglow" as glow              // 별칭 glow로 바인딩
invite "utils/helper" as helper             // .ah 확장자 생략 가능

from "std/pleasure" invite PI, roulette     // 원하는 심볼만 직접 바인딩
from "std/pleasure" invite (
    smooth as round_num,
    escalate as pow_num,
)
```

### 동작 규칙
- **바인딩 이름**:
  - `invite "path" [as 별칭]`: `as 별칭`을 생략하면 모듈의 기본 이름(표준 모듈은 `pleasure`/`afterglow`, 파일 모듈은 확장자를 뺀 파일명)으로 바인딩됩니다.
  - `from "path" invite a, b as c`: 지정한 멤버만 현재 스코프에 직접 바인딩합니다(괄호 멀티라인·후행 쉼표 지원). 모듈에 없는 멤버를 요청하면 `ModuleInviteError`가 발생합니다.
  - 파일명에 하이픈(`-`) 등이 포함되어 유효한 식별자가 아니면 반드시 `as 별칭`을 지정해야 하며, 생략 시 `ModuleInviteError`가 발생합니다.
  - 바인딩된 모듈 및 선택 임포트 변수는 모두 `chastity`(상수)로 등록됩니다.
- **경로 탐색**:
  1. 내장 모듈 캐시(`std/pleasure`, `std/afterglow`)를 먼저 확인합니다.
  2. 상대 경로는 **현재 실행 중인 `.ah` 파일이 위치한 디렉터리**(REPL에서는 현재 작업 디렉터리)를 기준으로 찾습니다.
  3. 파일이 없고 확장자가 `.ah`가 아니면 `.ah`를 자동으로 붙여 다시 찾습니다.
  4. 끝내 찾지 못하면 **`ModuleInviteError`**가 발생합니다.
- **내보내기(Export) 및 스코프 격리**: 각 모듈은 내장 함수만 공유하는 독립 최상위 스코프에서 실행되므로 호출측 스크립트의 전역 변수에 접근할 수 없으며, 모듈 최상위 스코프에 정의된 모든 변수·상수·함수·`role`·`contract`가 모듈 속성으로 노출됩니다.
- **인코딩**: 외부 `.ah` 모듈과 메인 스크립트 모두 UTF-8(BOM 포함 `utf-8-sig`)으로 읽습니다.
- **캐싱과 순환 참조 감지**:
  - 한 번 불러온 파일(절대 경로 기준)은 캐시되어 중복 실행되지 않습니다.
  - A → B → A처럼 서로를 순환 `invite`하면 **`CircularInviteError`**가 발생합니다.

### 외부 파일 모듈 예제

`math_helper.ah`:
```lustscript
chastity PREFIX = "[도움]"

position shout_sum(a, b) {
    touch s = (a + b) roleplay_as String
    climax PREFIX + " " + s
}
```

`main.ah`:
```lustscript
invite "math_helper" as mh

foreplay {
    moan(mh.shout_sum(12, 30))    // [도움] 42
} aftercare
```

---

## 2. 표준 모듈: `"std/pleasure"` (수학 · 난수)

수학 상수, 수치 계산, 삼각함수, 난수 유틸리티 17종을 제공합니다.

```lustscript
invite "std/pleasure" as pleasure
```

### 상수 (3종)
| 이름 | 값 / 설명 |
| --- | --- |
| `pleasure.PI` | 원주율 $\pi$ (`3.141592653589793`) |
| `pleasure.E` | 자연상수 $e$ (`2.718281828459045`) |
| `pleasure.GOLDEN_RATIO` | 황금비 $\phi = (1 + \sqrt{5}) / 2$ |

### 수학 함수 (11종)
| 함수 | 대응 연산 | 설명 |
| --- | --- | --- |
| `bare(x)` | `abs(x)` | 절댓값 |
| `root(x)` | `sqrt(x)` | 제곱근 |
| `escalate(x, y)` | `pow(x, y)` | 거듭제곱 ($x^y$) |
| `floor_me(x)` | `floor(x)` | 내림 정수 |
| `ceiling(x)` | `ceil(x)` | 올림 정수 |
| `smooth(x[, ndigits])` | `round(x, ndigits)` | 반올림 |
| `bottom(*args)` | `min(...)` | 최솟값 (빈 리스트 전달 시 `DryCollectionError`) |
| `peak(*args)` | `max(...)` | 최댓값 (빈 리스트 전달 시 `DryCollectionError`) |
| `restrain(v, lo, hi)` | `clamp(v, lo, hi)` | `v`를 `[lo, hi]` 범위 안으로 제한 |
| `wave(x)` | `sin(x)` | 사인(라디안) |
| `rhythm(x)` | `cos(x)` | 코사인(라디안) |

### 난수 함수 (3종)
| 함수 | 설명 |
| --- | --- |
| `whim()` | `0.0` 이상 `1.0` 미만의 무작위 실수 |
| `roulette(a, b)` | `a` 이상 `b` 이하의 무작위 정수 (양끝 포함) |
| `pick(list)` | 리스트에서 무작위 요소 1개 선택 (리스트가 아니면 `LustTypeError`, 비어 있으면 `DryCollectionError`) |

```lustscript
invite "std/pleasure" as pleasure

foreplay {
    moan("PI 반올림:", pleasure.smooth(pleasure.PI, 4))
    moan("클램프:", pleasure.restrain(150, 0, 100))       // 100
    moan("거듭제곱:", pleasure.escalate(2, 8))             // 256.0
    moan("주사위:", pleasure.roulette(1, 6))
    moan("랜덤 픽:", pleasure.pick(["silk", "velvet", "lace"]))
} aftercare
```

---

## 3. 표준 모듈: `"std/afterglow"` (시간 · 경과 측정)

현재 시각 조회, 경과 시간 측정, 심야 판정 기능 5종을 제공합니다. (실행 대기는 전역 내장 함수 `refractory(ms)`를 사용하세요.)

```lustscript
invite "std/afterglow" as glow
```

| 함수 | 반환 타입 | 설명 |
| --- | --- | --- |
| `pulse()` | `Number` (float) | 현재 Unix 타임스탬프(초 단위) |
| `pulse_ms()` | `Number` (int) | 현재 Unix 타임스탬프(밀리초 단위) |
| `timestamp()` | `String` | 로컬 시각 ISO-8601 문자열 (예: `"2026-12-02T00:15:30"`) |
| `is_midnight()` | `Bool` | 로컬 시각 기준 밤 22시 ~ 새벽 4시 59분이면 `hard`, 아니면 `soft` |
| `elapsed_ms(start_ms)` | `Number` (int) | `pulse_ms() - start_ms` 경과 밀리초 반환 |

```lustscript
invite "std/afterglow" as glow

foreplay {
    touch t0 = glow.pulse_ms()
    refractory(30)
    moan("현재 시각:", glow.timestamp())
    moan("심야 여부:", glow.is_midnight())
    moan("경과 시간(ms):", glow.elapsed_ms(t0))
} aftercare
```

---

[← 이전: 05. 심화 런타임](05-advanced-runtime.md) | [목차 (README)](../README.md) | [다음: 07. 에러 · 경고 사전 & CLI/REPL →](07-errors-and-repl.md)
