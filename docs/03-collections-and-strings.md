# 03. 컬렉션 · 문자열 · `Bytes` · `vow` & `collar` 잠금

LustScript v2.4은 **파이썬 내장 메서드의 누수를 완전히 차단**합니다. 리스트·딕셔너리·집합(`Set`)·바이트(`Bytes`)·열거형(`Vow`)·제너레이터(`Flow`)·문자열에는 반드시 LustScript 전용 메서드를 사용해야 합니다.

---

## 1. 기존 언어 메서드 빠른 대체표

`" hello ".strip()`이나 `arr.append(1)`처럼 기존 언어 메서드를 호출하면 `LustRuntimeError`가 발생합니다. 자주 쓰는 대응 메서드는 아래와 같습니다.

| 기존 메서드 (사용 불가) | LustScript 전용 메서드 | 대상 |
| --- | --- | --- |
| `len(x)` | `x.depth()` | 공통 (List/Dict/Set/String/Bytes/Vow/Pipe/Orgy) |
| `.append(x)` / `.extend(...)` | `.slide_in(*items)` | List |
| `.insert(i, x)` | `.slip_in(i, x)` | List |
| `.pop([i])` / `.remove(x)` | `.pull_out([i])` / `.banish(x)` | List |
| `.sort([key, reverse])` / `.clear()` | `.tame([key_fn, reverse])` / `.cleanse()` | List |
| `map` / `filter` / `reduce` / `forEach` | `.dress_up` / `.seduce` / `.melt_into` / `.stroke` | List |
| `x in list` / `.index(x)` | `x in list` (또는 `.holds(x)`) / `.spot(x)` | List |
| `sep.join(list)` / `list[a:b]` | `.lace(sep)` / `.peel(a, b)` | List |
| `.reverse()` / `.copy()` | `.flip()` / `.spoil()` | List |
| `.keys()` / `.values()` / `.items()` | `.kinks()` / `.desires()` / `.pairs()` | Dict |
| `k in dict` / `.get(k, d)` / `.pop(k)` / `.clear()` | `k in dict` (또는 `.into(k)`) / `.peek(k, d)` / `.unfasten(k)` / `.cleanse()` | Dict |
| `{**a, **b}` / `.update(b)` | `.entangle(b)` (또는 `{**a, **b}`) / `.claim(b)` | Dict |
| `.upper()` / `.lower()` / `.strip()` | `.scream()` / `.purr()` / `.undress()` | String |
| `.split(sep)` / `.replace(a, b)` | `.tear(sep)` / `.swap(a, b)` | String |
| `sub in s` / `.startswith` / `.endswith` | `sub in s` (또는 `.hides(sub)`) / `.leads_with` / `.trails_with` | String |

---

## 2. 리스트 (`List`) 전용 메서드 (21종)

인덱스 접근(`lst[i]`)이나 대입(`lst[i] = val`)은 음수 인덱스(`lst[-1]` 등 끝에서 역순 접근)도 지원하며, 범위를 벗어나면 **`TooDeepError`**가 발생합니다.

| 메서드 | 원본 변경 | 반환값 / 설명 |
| --- | :---: | --- |
| `slide_in(*items)` | O (잠금 검사) | 1개 이상의 요소를 끝에 추가하고 새 길이를 반환 |
| `slip_in(idx, item)` | O (잠금 검사) | 지정한 정수 인덱스 `idx` 위치에 요소를 삽입하고 새 길이를 반환 (`insert`) |
| `pull_out([idx])` | O (잠금 검사) | 마지막 요소(또는 `idx` 위치 요소) 제거 후 반환. 비어 있으면 `DryPullOutError`, 범위 초과 시 `TooDeepError` |
| `banish(item)` | O (잠금 검사) | 처음 일치하는 요소를 제거해 반환 (`remove`). 없으면 `LustRuntimeError` |
| `cleanse()` | O (잠금 검사) | 리스트의 모든 요소를 비우고 자기 자신 반환 (`clear`) |
| `tame(key_fn=dry, reverse=soft)` | O (잠금 검사) | 안정 정렬로 제자리 정렬 후 자기 자신 반환 (`sort`). 정렬 키는 모두 숫자이거나 모두 문자열이어야 함 (`LustTypeError`) |
| `dress_up(fn)` | X | 각 요소에 `fn(x)`를 적용한 새 리스트 반환 (`map`) |
| `seduce(fn)` | X | `fn(x)`가 참인 요소만 모은 새 리스트 반환 (`filter`) |
| `melt_into(fn, initial)` | X | `acc = fn(acc, x)`로 누적 축약한 최종 값 반환 (`reduce`) |
| `stroke(fn)` | X | 각 요소마다 `fn(x)` 실행, 반환값 `dry` (`forEach`) |
| `holds(item)` | X | 요소 포함 여부 (`hard` / `soft`) |
| `spot(item)` | X | 첫 등장 인덱스 반환, 없으면 `-1` |
| `lace(sep=", ")` | X | 요소들을 문자열로 변환해 `sep`로 이어 붙인 문자열 반환 |
| `peel(start=0, end=dry)` | X | `[start:end]` 구간을 잘라낸 새 리스트 반환 |
| `flip()` | O (잠금 검사) | 리스트 순서를 제자리에서 뒤집고 자기 자신 반환 |
| `hold_back(count=1)` | X | 끝에서 `count`개 직전까지 남긴 새 리스트 반환. 비어 있으면 `DryCollectionError` |
| `collar([key])` | O | `collar` 잠금 설정 후 자기 자신 반환 ([상세](#5-collar-불변-잠금)) |
| `uncollar(key)` | O | 열쇠가 일치하면 잠금 해제 후 자기 자신 반환 |
| `is_collared()` | X | 잠금 여부 (`hard` / `soft`) |
| `spoil()` | X | 잠금이 풀린 상태의 얕은 복제본 리스트 반환 |
| `depth()` | X | 요소 개수 반환 |

```lustscript
foreplay {
    touch nums = [1, 2, 3, 4, 5]
    nums.slide_in(6)                                        // [1, 2, 3, 4, 5, 6]
    touch last = nums.pull_out()                            // 6

    touch evens_sq = nums
        .seduce(one_night(x) -> x % 2 == 0)
        .dress_up(one_night(x) -> x * x)                    // [4, 16]
    touch total = nums.melt_into(one_night(acc, x) -> acc + x, 0) // 15

    moan("마지막:", last, "/ 짝수 제곱:", evens_sq.lace(" + "), "/ 합계:", total)
    moan("hold_back():", nums.hold_back(), "/ peel(1, 4):", nums.peel(1, 4))
} aftercare
```

---

## 3. 딕셔너리 (`Dict`) 전용 메서드 (15종)

- **허용되는 키 타입**: `String`, `Number`, `Bool`(`hard`/`soft`), `dry`만 키로 쓸 수 있습니다. 리스트·딕셔너리·인스턴스 등을 키로 쓰면 **`TabooKeyError`**가 발생합니다. 불리언 키와 숫자 키는 서로 구분됩니다(`{1: "a", hard: "b"}`는 별개의 2개 키로 저장).
- **없는 키 직접 접근**: `d["missing"]`, `d["missing"] += 1`, `d["missing"] harder`는 **`HardLimitError`**를 발생시킵니다. 안전하게 읽으려면 `d.peek("missing", 기본값)`을 사용하세요.

| 메서드 | 원본 변경 | 반환값 / 설명 |
| --- | :---: | --- |
| `kinks()` | X | 모든 키를 담은 새 리스트 반환 |
| `desires()` | X | 모든 값을 담은 새 리스트 반환 |
| `pairs()` | X | `[키, 값]` 쌍의 리스트 반환 |
| `into(k)` | X | 키 존재 여부 (`hard` / `soft`) |
| `peek(k, default=dry)` | X | 키가 있으면 값, 없으면 `default` 반환 |
| `unfasten(k)` | O (잠금 검사) | 키를 제거하고 해당 값 반환. 없으면 `HardLimitError` |
| `cleanse()` | O (잠금 검사) | 모든 항목을 비우고 자기 자신 반환 (`clear`) |
| `entangle(other)` | X | 두 딕셔너리를 병합한 **새 딕셔너리** 반환 (`other` 우선) |
| `claim(other)` | O (잠금 검사) | `other`의 항목으로 제자리 갱신 후 자기 자신 반환 |
| `confess(fn)` | X | `fn(k, v)`가 참인 항목만 모은 새 딕셔너리 반환 |
| `collar([key])` | O | `collar` 잠금 설정 후 자기 자신 반환 |
| `uncollar(key)` | O | 열쇠 일치 시 잠금 해제 후 자기 자신 반환 |
| `is_collared()` | X | 잠금 여부 (`hard` / `soft`) |
| `spoil()` | X | 잠금이 풀린 상태의 얕은 복제본 딕셔너리 반환 |
| `depth()` | X | 키-값 쌍 개수 반환 |

```lustscript
foreplay {
    touch profile = {"name": "Luna", "score": 10, "active": hard}
    profile["score"] harder

    touch merged = profile.entangle({"rank": "S"})
    touch filtered = merged.confess(one_night(k, v) -> k != "active")

    moan("키 목록:", profile.kinks())
    moan("안전 조회:", profile.peek("title", "손님"))
    moan("필터 결과:", filtered)
} aftercare
```

---

## 4. 문자열 (`String`) 전용 메서드 (12종)

문자열은 불변이며, 음수 인덱스를 포함한 인덱스 접근 `s[i]` 시 범위를 벗어나면 **`TooDeepError`**가 발생합니다.

| 메서드 | 반환값 / 설명 |
| --- | --- |
| `scream()` | 모두 대문자로 변환 |
| `purr()` | 모두 소문자로 변환 |
| `undress(chars=dry)` | 양쪽 공백(또는 지정 문자들) 제거 |
| `tear(sep=dry)` | 구분자 기준으로 분할한 리스트 반환 (`sep` 생략 시 공백 기준) |
| `swap(old, new)` | 부분 문자열 치환 |
| `hides(sub)` | 부분 문자열 포함 여부 (`hard` / `soft`) |
| `leads_with(prefix)` | 접두사 일치 여부 (`hard` / `soft`) |
| `trails_with(suffix)` | 접미사 일치 여부 (`hard` / `soft`) |
| `peel(start=0, end=dry)` | `[start:end]` 슬라이스 문자열 반환 |
| `muffle(mask="*")` | 공백을 제외한 모든 문자를 `mask`로 마스킹 |
| `pant(n)` | 문자열을 `n`회(`n >= 0` 정수) 반복 |
| `depth()` | 문자 길이 반환 |

```lustscript
foreplay {
    touch raw_text = "  Velvet Night  "
    touch clean = raw_text.undress()
    moan("대문자:", clean.scream())
    moan("분할:", clean.tear(" "))
    moan("마스킹:", clean.muffle("읍"))
    moan("반복:", "ha".pant(3))
} aftercare
```

---

## 5. `collar` 불변 잠금

리스트와 딕셔너리는 런타임에 **`collar()`**를 채워 변경 불가능(Immutable) 상태로 잠글 수 있습니다.

### 열쇠 잠금 vs 영구 잠금
- **열쇠 잠금** `col.collar("master_key")`: 나중에 정확히 같은 열쇠로 `col.uncollar("master_key")`를 호출해야 풀립니다.
  - 열쇠 비교 시 불리언과 숫자를 엄격히 구분합니다(`hard`와 `1`은 다른 열쇠로 판정).
- **영구 잠금** `col.collar()` (인자 생략): 열쇠가 없으므로 **절대 `uncollar`할 수 없습니다.**
- 이미 잠겨 있는 컬렉션에 다시 `collar()`를 호출하거나, 잘못된 열쇠로 `uncollar()`를 시도하면 **`CollarViolationError`**(`ChastityViolationError` 하위)가 발생합니다.

### 잠금 중 차단되는 작업 vs 허용되는 작업
- **차단 (`CollarViolationError`)**:
  - 리스트: `slide_in`, `slip_in`, `pull_out`, `banish`, `cleanse`, `tame`, `flip`, `lst[i] = val`, `lst[i] += ...`, `lst[i] harder/gentler`
  - 딕셔너리: `unfasten`, `cleanse`, `claim`, `d[k] = val`, `d[k] += ...`, `d[k] harder/gentler`
  - 집합(`Set`): `claim`, `dismiss`, `release`, `cleanse`
- **허용**:
  - 읽기·조회 메서드(`holds`, `spot`, `peek`, `into`, `depth`, `is_collared` 등)
  - 새 컬렉션을 만들어 반환하는 메서드(`dress_up`, `seduce`, `peel`, `hold_back`, `entangle`, `confess`, `overlap`, `exclude`, `clash`)
  - **`spoil()`**: 잠기지 않은 새 얕은 복제본을 얻어 자유롭게 수정할 수 있습니다.

```lustscript
foreplay {
    touch box = ["silk", "ribbon"].collar("key_123")
    moan("잠김:", box.is_collared())

    beg {
        box.slide_in("candle")
    } punish (err) {
        whimper("차단됨 ->", err)
    }

    // 잠금 해제 후 수정
    box.uncollar("key_123")
    box.slide_in("candle")
    moan("수정 후:", box)
} aftercare
```

---

## 6. 집합 (`Set` / `harem`) 전용 메서드 (20종)

`harem([iterable])` 또는 `iterable roleplay_as Set`으로 생성합니다. 삽입 순서를 보존하며 `Dict` 키와 동일하게 `String`/`Number`/`Bool`/`dry`만 허용하고(`TabooKeyError`) `hard`와 `1`을 구분합니다.

| 분류 | 메서드 | 설명 |
| --- | --- | --- |
| 변이 (잠금 검사) | `claim(*items)`, `dismiss(item)`, `release(item)`, `cleanse()` | 추가, 제거(없으면 `HardLimitError`), 안전 제거(`Bool`), 전체 비우기 |
| 조회 / 변환 | `holds(item)`, `depth()`, `to_list()`, `seduce(fn)`, `dress_up(fn)`, `stroke(fn)` | $O(1)$ 포함 검사, 크기, 리스트 변환, 필터·맵·순회 |
| 집합 연산 | `entangle(other)`, `overlap(other)`, `exclude(other)`, `clash(other)`, `bows_to(other)`, `dominates(other)` | 합집합, 교집합, 차집합, 대칭차집합, 부분집합(`Bool`), 상위집합(`Bool`) |
| 잠금 / 복제 | `collar([key])`, `uncollar(key)`, `is_collared()`, `spoil()` | `collar` 불변 잠금 및 잠기지 않은 복제본 생성 |

---

## 7. 제너레이터 (`Flow` / `tease_out`) 전용 메서드 (8종)

| 메서드 | 반환값 / 설명 |
| --- | --- |
| `next([default])` | 다음 요소 1개 지연 추출 (소진 시 `default` 미지정이면 `DryCollectionError`) |
| `is_spent()` | 소진 또는 종료 여부 (`Bool`) |
| `take(n)` | 앞에서 최대 `n`개만 꺼내 `List`로 반환 |
| `skip(n)` / `dress_up(fn)` / `seduce(fn)` | 건너뛰기 / 지연 맵 / 지연 필터 새 `Flow` 반환 |
| `collect()` | 남은 모든 요소를 `List`로 수집 (`max_range` 상한 적용) |
| `close()` | 제너레이터 조기 종료 및 내부 `soothe` 정리 블록 실행 |

---

## 8. 불변 바이트 시퀀스 (`Bytes` / `b"..."` / `flesh()`) 전용 메서드 (6종)

`b"hello\x00"`, `b'raw'`, `flesh([65, 66])`, 또는 `expr roleplay_as Bytes`로 생성하는 불변 바이너리 데이터 타입입니다.

- 인덱스 접근 `b[i]`는 `0..255` 정수를 반환하며(음수 인덱스 지원, 범위 초과 시 `TooDeepError`), `b1 + b2`로 연결할 수 있습니다.
- `in` / `not in`(정수 바이트 또는 부분 `Bytes` 검색), `caress byte in b`, `[*b]`, `std/vault`의 `unseal_raw()` / `inscribe_raw()`와 직접 연동됩니다.

| 메서드 | 반환값 / 설명 |
| --- | --- |
| `depth()` | 바이트 길이 반환 (`Number`) |
| `decode(encoding="utf-8")` | 지정 인코딩으로 문자열(`String`) 디코딩 (실패 시 `LustRuntimeError`) |
| `hex()` | 소문자 16진수 문자열 반환 (예: `b"AB".hex() == "4142"`) |
| `peel(start=0, end=dry)` | `[start:end]` 슬라이스 `Bytes` 반환 |
| `holds(x)` | 바이트(0~255 정수) 또는 부분 `Bytes` 포함 여부 (`Bool`) |
| `to_list()` | 각 바이트 정수(0~255)의 `List` 반환 |

```lustscript
foreplay {
    touch raw = b"Hi!" + flesh([0x20, 0x41])
    moan("디코딩:", raw.decode(), "/ 16진수:", raw.hex(), "/ 길이:", raw.depth())
    moan("포함:", b"Hi" in raw, 0x41 in raw, "/ 첫 바이트:", raw[0])
} aftercare
```

---

## 9. 열거형 (`vow` / `Vow`) 전용 메서드 (4종)

`vow 이름 { 멤버 [= 값], ... }`로 불변 열거형을 선언합니다. 값을 생략하면 첫 멤버는 `0`, 이후 멤버는 직전 정수 값에서 자동으로 `+1` 증가합니다.

- `VowName.MEMBER`로 멤버에 접근하며, 각 멤버는 `.name`(문자열), `.value`(원시 값), `.vow`(소속 `Vow`) 속성을 가집니다.
- `member fits VowName`, `member in VowName`, `fantasy (x) { scene VowName.MEMBER { ... } }`, 그리고 모듈 최상위 `locked vow` 선언을 지원합니다.

| 메서드 | 반환값 / 설명 |
| --- | --- |
| `Vow.members()` | 선언 순서대로 모든 멤버를 담은 `List` 반환 |
| `Vow.from_value(val)` | 값이 일치하는 멤버 반환 (없으면 `HardLimitError`) |
| `Vow.from_name(name)` | 이름이 일치하는 멤버 반환 (없으면 `HardLimitError`) |
| `Vow.depth()` | 멤버 수 반환 (`Number`) |

```lustscript
vow Mood {
    CALM = 1,
    TEASING,      // 2
    PASSIONATE,   // 3
}

foreplay {
    touch m = Mood.from_value(2)
    moan(m.name, m.value, m fits Mood, m in Mood, Mood.depth())
} aftercare
```

---

[← 이전: 02. 제어문 · 함수 · 데코레이터 · 예외 처리](02-control-and-functions.md) | [목차 (README)](../README.md) | [다음: 04. 객체지향 →](04-oop.md)
