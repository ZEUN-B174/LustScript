# 06. 모듈 시스템(`invite`)과 표준 모듈

외부 `.ah` 파일을 모듈로 불러오는 `invite` 문법(`locked` 비공개 심볼 제어 포함)과 인터프리터에 내장된 8개의 표준 모듈(`std/pleasure`, `std/afterglow`, `std/vault`, `std/chamber`, `std/pillowtalk`, `std/fetish`, `std/tryst`, `std/trial`) 전체 API를 다룹니다.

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
  1. 내장 모듈 캐시(`std/pleasure`, `std/afterglow`, `std/vault`, `std/chamber`, `std/pillowtalk`, `std/fetish`, `std/tryst`, `std/trial`)를 먼저 확인합니다.
  2. 상대 경로는 **현재 실행 중인 `.ah` 파일이 위치한 디렉터리**(REPL에서는 현재 작업 디렉터리)를 기준으로 찾습니다.
  3. 파일이 없고 확장자가 `.ah`가 아니면 `.ah`를 자동으로 붙여 다시 찾습니다.
  4. 끝내 찾지 못하면 **`ModuleInviteError`**가 발생합니다.
- **내보내기(Export), `locked` 비공개 심볼 및 엔트리포인트 가드**:
  - 각 모듈은 내장 함수만 공유하는 독립 최상위 스코프에서 실행되므로 호출측 스크립트의 전역 변수에 접근할 수 없습니다.
  - 파일 최상위 선언 앞에 `locked`를 붙이면(`locked chastity _KEY = ...`, `locked position _helper() {}`, `locked taboo _Err`, `locked vow _State { ... }`, `locked invite ...`) 모듈 내부에서만 사용되고 외부 접근·`from ... invite` 시 **`BoundaryViolationError`**로 차단됩니다.
  - 직접 실행된 스크립트인지 `invite`로 불러온 모듈인지는 `std/chamber`의 `chamber.is_main()`으로 구분할 수 있습니다(직접 실행 시 `hard`, 모듈 로드 시 `soft`).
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

## 3. 표준 모듈: `"std/afterglow"` (시간 · 날짜 연산 · 경과 측정)

현재 시각 조회, 날짜 파싱·포맷팅·가감 연산, 경과 시간 측정, 심야 판정 기능 12종을 제공합니다. (실행 대기는 전역 내장 함수 `refractory(ms)`를 사용하세요.)

```lustscript
invite "std/afterglow" as glow
```

| 함수 | 반환 타입 | 설명 |
| --- | --- | --- |
| `pulse()` | `Number` (float) | 현재 Unix 타임스탬프(초 단위) |
| `pulse_ms()` | `Number` (int) | 현재 Unix 타임스탬프(밀리초 단위) |
| `timestamp()` | `String` | 로컬 시각 ISO-8601 문자열 (예: `"2026-12-05T20:15:30"`) |
| `is_midnight()` | `Bool` | 로컬 시각 기준 밤 22시 ~ 새벽 4시 59분이면 `hard`, 아니면 `soft` |
| `elapsed_ms(start_ms)` | `Number` (int) | `pulse_ms() - start_ms` 경과 밀리초 반환 |
| `now()` | `Dict` | 현재 로컬 시각 컴포넌트(`year`, `month`, `day`, `hour`, `minute`, `second`, `weekday`, `iso`, `epoch`) |
| `utc()` | `String` | 현재 UTC 시각 ISO-8601 문자열(`...Z`) |
| `format(val, fmt="%Y-%m-%d %H:%M:%S")` | `String` | epoch/ISO/날짜 딕셔너리를 지정 서식으로 포맷팅 |
| `parse(text, fmt=dry)` | `Dict` | ISO-8601(기본) 또는 지정 서식 문자열을 날짜 딕셔너리로 파싱 |
| `shift(val, delta)` | `String` | `delta`(`{weeks, days, hours, minutes, seconds, milliseconds}`)만큼 가감한 ISO 문자열 |
| `diff(a, b)` | `Dict` | 두 시각의 차이(`{"seconds", "minutes", "hours", "days"}`) |
| `date_of(year, month, day, hour=0, minute=0, second=0)` | `Dict` | 지정 연·월·일·시·분·초로 날짜 딕셔너리 생성 |

```lustscript
invite "std/afterglow" as glow

foreplay {
    touch d = glow.date_of(2026, 12, 5, 20, 30, 0)
    touch next_week = glow.shift(d, {"days": 7})
    moan("포맷:", glow.format(d, "%Y/%m/%d %H:%M"), "/ 7일 뒤:", next_week)
    moan("차이(일):", glow.diff(next_week, d)["days"])
} aftercare
```

---

## 4. 표준 모듈: `"std/vault"` (파일 시스템 I/O · 경로)

UTF-8 텍스트·바이너리(`Bytes`) 파일 입출력, 디렉터리 관리, 경로 유틸리티 23종을 제공합니다. 모든 OS I/O 오류는 **`VaultError`**로 래핑됩니다.

```lustscript
invite "std/vault" as vault
```

| 분류 | 함수 | 설명 |
| --- | --- | --- |
| 읽기 | `unseal(path)` / `unseal_lines(path)` / `unseal_raw(path)` | 전체 문자열 / 줄 단위 `List` / 원시 바이너리 `Bytes` 읽기 |
| 쓰기/추가 | `inscribe(path, text, create_dirs=soft)` / `inscribe_raw(path, data, create_dirs=soft)` / `linger(path, text, create_dirs=soft)` | 텍스트 덮어쓰기 / 바이너리(`Bytes`) 덮어쓰기 / 텍스트 이어쓰기 (쓴 바이트 수 반환) |
| 조회 | `exists(path)`, `is_scroll(path)`, `is_room(path)`, `peek_room(path=".")`, `measure(path)`, `inspect(path)` | 존재·파일·폴더 여부, 정렬된 항목 목록, 크기, 메타데이터 `Dict` |
| 관리 | `carve_room(path)`, `move_to(src, dst)`, `duplicate(src, dst)`, `erase(path, recursive=soft)` | 디렉터리 생성(`mkdir -p`), 이동, 복사, 삭제 |
| 경로 | `link(*parts)`, `here()`, `resolve(path)`, `parent(path)`, `basename(path)`, `stem(path)`, `ext(path)` | OS 안전 경로 결합 및 경로 구성 요소 추출 |

---

## 5. 표준 모듈: `"std/chamber"` (CLI 인자 · 환경변수 · 종료 코드 · 실행 상한)

실행 환경 제어, CLI 인자, 환경변수, 엔트리포인트 판별, 종료 코드 및 런타임 실행 상한 동적 제어 12종을 제공합니다.

```lustscript
invite "std/chamber" as chamber
```

| 함수 | 반환 타입 | 설명 |
| --- | --- | --- |
| `args()` | `List` | 스크립트 뒤에 전달된 CLI 인자 문자열 리스트 |
| `script()` | `String \| dry` | 실행 중인 메인 `.ah` 파일 절대 경로 (`-c`/REPL 시 `dry`) |
| `env(name, default=dry)` / `env_all()` | `String \| Any` / `Dict` | 환경변수 단일 조회 / 전체 딕셔너리 조회 |
| `set_env(name, value)` / `unset_env(name)` | `String` / `Bool` | 현재 프로세스 환경변수 설정 / 제거 |
| `platform()` / `version()` | `String` | `"windows"`/`"linux"`/`"macos"`/`"web"` / 인터프리터 버전(`"v2.4.0"`) |
| `is_main()` | `Bool` | 직접 실행 메인 스크립트면 `hard`, `invite`된 모듈이면 `soft` |
| `dismiss(code=0)` | `dry` | `soothe` 정리 블록 실행 후 종료 코드(`0`~`255`)로 종료 (`punish` 미포착) |
| `limits()` / `set_limits(cfg)` | `Dict` | `{"max_thrust", "max_depth", "max_range"}` 조회 및 동적 변경 (`0`/`dry`=무제한) |

---

## 6. 표준 모듈: `"std/pillowtalk"` (JSON 직렬화 · 역직렬화)

JSON 문자열 및 파일 입출력 4종을 제공합니다. 파싱/직렬화 오류(비문자열 키, `NaN`, 순환 참조 등)는 **`PillowtalkError`**가 발생합니다.

| 함수 | 설명 |
| --- | --- |
| `encode(value, indent=dry, sort_keys=soft)` | LustScript 값을 UTF-8 JSON 문자열로 직렬화 |
| `decode(text)` | JSON 문자열을 `LustDict`/`LustList` 등 LustScript 네이티브 값으로 파싱 |
| `load_scroll(path)` / `save_scroll(path, value, indent=2, create_dirs=soft)` | 파일에서 바로 JSON 읽기 / 저장 |

---

## 7. 표준 모듈: `"std/fetish"` (정규표현식 Regex)

정규표현식 매칭·추출·치환·분할 8종을 제공합니다. `flags`는 `"i"`(대소문자 무시), `"m"`(멀티라인), `"s"`(dotall), `"x"`(verbose) 조합을 지원하며 잘못된 패턴/플래그 시 **`FetishError`**가 발생합니다.

| 함수 | 설명 |
| --- | --- |
| `matches(pattern, text, flags="")` / `exact(pattern, text, flags="")` | 부분 매치 여부 / 전체 일치 여부 (`Bool`) |
| `seek(pattern, text, flags="")` / `hunt(pattern, text, flags="")` | 첫 매치 `Dict` (없으면 `dry`) / 모든 매치 `List[Dict]` (`{"text", "start", "end", "groups", "named"}`) |
| `harvest(pattern, text, flags="")` | 일치 부분 문자열(또는 캡처 그룹) `List` 반환 |
| `reshape(pattern, repl, text, count=0, flags="")` | 치환 (`repl`에 문자열 또는 콜백 `one_night(m) -> ...` 지원) |
| `shred(pattern, text, maxsplit=0, flags="")` / `escape(text)` | 정규식 분할 `List` / 메타문자 이스케이프 |

---

## 8. 표준 모듈: `"std/tryst"` (HTTP 클라이언트 · 경량 로컬 서버 · URL/쿼리)

Python 표준 라이브러리 `urllib`/`http.server` 기반의 HTTP 클라이언트, URL·쿼리 유틸리티, 경량 로컬 HTTP 서버 9종을 제공합니다. 네트워크·URL·서버 오류 시 **`TrystError`**가 발생합니다. (웹 브라우저 Pyodide 환경에서는 `parse_url`/`encode_query`/`decode_query`만 동작하며 직접 소켓/HTTP 호출은 `TrystError`로 안내됩니다.)

```lustscript
invite "std/tryst" as tryst
```

| 분류 | 함수 | 설명 |
| --- | --- | --- |
| HTTP 요청 | `request(method, url, options=dry, **kw)` | `headers`, `query`/`params`, `body`(`String`/`Bytes`), `json`, `timeout`(기본 15초) 지정 가능. 응답 `Dict`: `{"status", "ok", "url", "headers", "body", "body_bytes", "json"}` |
| 축약 요청 | `get(url, ...)`, `post(url, body_or_opts=dry, ...)`, `put(url, ...)`, `delete(url, ...)` | 메서드별 간편 호출 (`post`/`put`에 일반 `Dict`를 넘기면 자동 JSON 직렬화) |
| URL/쿼리 | `encode_query(dict)` / `decode_query(str)` / `parse_url(url)` | 쿼리스트링 인코딩·디코딩, URL 분해(`{"scheme", "host", "port", "path", "raw_query", "query", "fragment"}`) |
| 로컬 서버 | `serve(host, port, handler)` | `Server` 객체 반환 (`port=0`이면 OS가 빈 포트 자동 할당). 핸들러는 `req`(`{"method", "path", "query", "raw_query", "headers", "body", "body_bytes"}`)를 받아 문자열/`Bytes`/`{"status", "headers", "body"\|"json"}` 반환 |

### `Server` (`tryst.serve`) 속성 · 메서드
- 속성: `srv.host`, `srv.port`, `srv.url` (`"http://127.0.0.1:..."`)
- 메서드: `srv.start()`(백그라운드 스레드 시작), `srv.stop()`(중지·종료), `srv.handle_once(timeout=dry)`(1요청 동기 처리), `srv.is_running()`
- `embrace tryst.serve("127.0.0.1", 0, handler) as srv { ... }`로 감싸면 블록 진입 시 자동 `start()`, 종료 시 자동 `stop()`이 보장됩니다.

```lustscript
invite "std/tryst" as tryst

foreplay {
    embrace tryst.serve("127.0.0.1", 0, one_night(req) -> {
        climax {"status": 200, "json": {"path": req["path"], "ok": hard}}
    }) as srv {
        touch res = tryst.get(srv.url + "/ping")
        moan(res["status"], res["json"])
    }
} aftercare
```

---

## 9. 표준 모듈: `"std/trial"` (테스트 단언 헬퍼)

내장 `swear()` 및 CLI `--test` 러너와 함께 사용하는 테스트 단언 함수 5종을 제공합니다. 모든 실패는 **`SwearError`**를 발생시킵니다.

```lustscript
invite "std/trial" as trial
```

| 함수 | 반환값 | 설명 |
| --- | --- | --- |
| `equal(actual, expected, msg=dry)` | `hard` | 엄격 동등(`==`, `hard != 1`) 검증 |
| `not_equal(a, b, msg=dry)` | `hard` | 불일치(`!=`) 검증 |
| `near(actual, expected, tol=1e-6, msg=dry)` | `hard` | 부동소수점 근사 일치 검증 (`\|actual - expected\| <= tol`) |
| `holds(container, item, msg=dry)` | `hard` | `item in container` 포함 여부 검증 |
| `spanks(fn, err_type=dry, msg=dry)` | `Error` | `fn()` 실행 시 지정 예외(`taboo` 타입 또는 내장 예외명 문자열, 생략 시 모든 `LustRuntimeError`)가 발생하는지 검증하고 포착된 `Error` 객체 반환 |

---

[← 이전: 05. 심화 런타임](05-advanced-runtime.md) | [목차 (README)](../README.md) | [다음: 07. 에러 · 경고 사전 & CLI/REPL →](07-errors-and-repl.md)
