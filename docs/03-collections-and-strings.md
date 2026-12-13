# 03. 컬렉션 · 문자열 메서드 & `collar` 잠금

LustScript는 **완전한 몰입(Full-Immersion)**을 위해 Python/JS 내장 메서드(`.append()`, `.pop()`, `.sort()`, `.strip()`, `.split()`, `.keys()`, `.get()` 등)의 호출을 전부 차단합니다. 대신 `List`(21개), `Dict`(15개), `Harem`(20개), `String`(12개) 전용 메서드 **68개**를 제공합니다.

---

## 1. 공통 규칙

- **엄격한 타입 분리 (`Bool` vs `Number`)**:
  - `==` 비교, `Dict` 키, `Harem` 요소, `collar` 열쇠 모두 `hard`/`1`, `soft`/`0`을 서로 다른 값으로 구분합니다.
- **컬렉션 공통 메서드 6종 (`List`, `Dict`, `Harem`)**:
  - `depth()`: 요소(또는 키-값 쌍) 개수를 정수로 반환합니다.
  - `cleanse()`: 컬렉션을 비우고 자기 자신(`self`)을 반환합니다 (`collar` 잠금 시 `CollarViolationError`).
  - `mirror()`: `collar` 잠금이 풀린 상태의 얕은 복제본을 반환합니다.
  - `collar([key])`: 컬렉션을 잠급니다. 인자를 생략하면 **절대 풀 수 없는 영구 잠금**이 되며, 열쇠를 주면 해당 열쇠로만 풀 수 있습니다.
  - `uncollar(key)`: `collar(key)`와 일치하는 열쇠를 넘겨 잠금을 해제합니다.
  - `is_collared()`: 잠금 상태 여부를 `Bool`(`hard`/`soft`)로 반환합니다.

---

## 2. `List` 메서드 (21개)

| 분류 | 메서드 | 반환값 | 설명 |
| --- | --- | --- | --- |
| 변이 | `slide_in(*items)` | 새 길이 (`Number`) | 리스트 끝에 하나 이상의 요소를 추가 |
| 변이 | `slip_in(idx, item)` | 새 길이 (`Number`) | 지정 인덱스에 요소 삽입 (음수/범위 밖은 양 끝에 클램프) |
| 변이 | `pull_out([idx])` | 꺼낸 값 | 끝 요소(또는 `idx` 위치 요소)를 제거 후 반환. 빈 리스트면 **`DryPullOutError`**, 범위 밖이면 **`TooDeepError`** |
| 변이 | `banish(item)` | 제거된 값 | 첫 번째 일치 요소(`==`)를 제거 후 반환. 없으면 `LustRuntimeError` |
| 변이 | `flip()` | `self` | 리스트 순서를 제자리에서 뒤집기 |
| 변이 | `tame(key_fn=dry, reverse=soft)` | `self` | 제자리 정렬. `key_fn`은 `Position` 또는 `dry`, `reverse`는 `Bool`이어야 하며 키는 모두 숫자(NaN 제외) 또는 모두 문자열이어야 함 |
| 변이 | `cleanse()` | `self` | 모든 요소 제거 |
| 조회/변환 | `dress_up(fn)` | 새 `List` | 각 요소에 `fn(x)`를 적용한 새 리스트 반환 (map) |
| 조회/변환 | `seduce(fn)` | 새 `List` | `fn(x)`가 Truthy인 요소만 모은 새 리스트 반환 (filter) |
| 조회/변환 | `melt_into(fn, initial)` | 누적값 | `acc = fn(acc, x)` 순서로 축약 (reduce) |
| 조회/변환 | `stroke(fn)` | `dry` | 각 요소마다 `fn(x)` 실행 (forEach) |
| 조회/변환 | `holds(item)` | `Bool` | 요소 포함 여부 (`item in list`와 동일) |
| 조회/변환 | `spot(item)` | `Number` | 첫 번째 일치 인덱스 반환, 없으면 `-1` |
| 조회/변환 | `lace(sep=", ")` | `String` | 요소를 문자열로 변환해 `sep`로 연결 (join) |
| 조회/변환 | `peel(start=0, end=dry)` | 새 `List` | 부분 슬라이싱 `[start:end]` |
| 조회/변환 | `hold_back(count=1)` | 새 `List` | 끝에서 `count`개를 제외한 새 리스트 (`count >= depth()`이거나 빈 리스트면 `[]`) |
| 조회/변환 | `depth()` | `Number` | 길이 반환 |
| 잠금/복제 | `collar([key])` | `self` | 쓰기 잠금 |
| 잠금/복제 | `uncollar(key)` | `self` | 열쇠로 잠금 해제 |
| 잠금/복제 | `is_collared()` | `Bool` | 잠금 여부 |
| 잠금/복제 | `mirror()` | 새 `List` | 잠금 없는 얕은 복사본 |

```lustscript
foreplay {
    touch nums = [3, 1, 4, 1]
    nums.slide_in(5, 9)
    nums.tame()
    moan(nums.lace(" -> "))                    // 1 -> 1 -> 3 -> 4 -> 5 -> 9
    moan(nums.seduce(one_night(x) -> x >= 4))  // [4, 5, 9]
    moan(nums.melt_into(one_night(a, b) -> a + b, 0)) // 23
} aftercare
```

---

## 3. `Dict` 메서드 (15개)

딕셔너리 키는 `String`, `Number`(NaN 제외), `Bool`, `dry`만 허용되며(위반 시 **`TabooKeyError`**), 삽입 순서를 보존합니다. 없는 키를 `d[k]`로 조회하거나 `unfasten(k)`하면 **`HardLimitError`**가 발생합니다.

| 분류 | 메서드 | 반환값 | 설명 |
| --- | --- | --- | --- |
| 변이 | `unfasten(k)` | 삭제된 값 | 키 `k`를 삭제하고 값 반환 (없으면 `HardLimitError`) |
| 변이 | `absorb(other)` | `self` | 다른 `Dict`의 키-값을 제자리에서 덮어쓰기 병합 |
| 변이 | `cleanse()` | `self` | 모든 항목 삭제 |
| 조회/변환 | `kinks()` | 새 `List` | 키 리스트 |
| 조회/변환 | `desires()` | 새 `List` | 값 리스트 |
| 조회/변환 | `pairs()` | 새 `List` | `[키, 값]` 쌍의 리스트 |
| 조회/변환 | `holds(k)` | `Bool` | 키 존재 여부 (`k in d`와 동일) |
| 조회/변환 | `peek(k, default=dry)` | 값 또는 `default` | 예외 없이 안전 조회 |
| 조회/변환 | `entangle(other)` | 새 `Dict` | 비파괴 병합 (`other` 키가 우선) |
| 조회/변환 | `seduce(fn)` | 새 `Dict` | `fn(k, v)`가 Truthy인 항목만 모은 새 딕셔너리 |
| 조회/변환 | `depth()` | `Number` | 항목 개수 |
| 잠금/복제 | `collar([key])` | `self` | 쓰기 잠금 |
| 잠금/복제 | `uncollar(key)` | `self` | 열쇠로 잠금 해제 |
| 잠금/복제 | `is_collared()` | `Bool` | 잠금 여부 |
| 잠금/복제 | `mirror()` | 새 `Dict` | 잠금 없는 얕은 복사본 |

```lustscript
foreplay {
    touch cfg = {"host": "localhost", "port": 8080}
    touch merged = cfg.entangle({"port": 9000, "tls": hard})
    moan("안전 조회:", merged.peek("timeout", 30))
    moan("필터링:", merged.seduce(one_night(k, v) -> k != "host"))
} aftercare
```

---

## 4. `Harem` 메서드 (20개)

`harem([iterable])`로 생성하는 **삽입 순서 보존 집합(`Harem`)**입니다. `List`, `Harem`, `Dict`(키 기준), `String`(문자 기준)으로부터 생성할 수 있으며, 원소는 딕셔너리 키 규칙(`TabooKeyError`)을 따릅니다.

| 분류 | 메서드 | 반환값 | 설명 |
| --- | --- | --- | --- |
| 변이 | `claim(*items)` | `self` | 1개 이상의 요소를 추가 (인자 0개 시 `LustTypeError`) |
| 변이 | `banish(item)` | `self` | 요소 제거 (없으면 **`HardLimitError`**) |
| 변이 | `release(item)` | `Bool` | 요소가 있으면 제거 후 `hard`, 없으면 `soft` |
| 변이 | `cleanse()` | `self` | 모든 요소 제거 |
| 조회/변환 | `holds(item)` | `Bool` | 포함 여부 |
| 조회/변환 | `lineup()` | 새 `List` | 삽입 순서대로 리스트 변환 |
| 조회/변환 | `seduce(fn)` | 새 `Harem` | `fn(x)`가 Truthy인 요소만 필터링 |
| 조회/변환 | `dress_up(fn)` | 새 `Harem` | 각 요소에 `fn(x)`를 매핑한 새 하렘 |
| 조회/변환 | `stroke(fn)` | `dry` | 각 요소마다 `fn(x)` 실행 |
| 조회/변환 | `depth()` | `Number` | 원소 개수 |
| 집합 연산 | `entangle(other)` | 새 `Harem` | 합집합 ($A \cup B$) |
| 집합 연산 | `overlap(other)` | 새 `Harem` | 교집합 ($A \cap B$) |
| 집합 연산 | `exclude(other)` | 새 `Harem` | 차집합 ($A \setminus B$) |
| 집합 연산 | `clash(other)` | 새 `Harem` | 대칭차집합 ($A \triangle B$) |
| 집합 연산 | `bows_to(other)` | `Bool` | 부분집합 여부 ($A \subseteq B$) |
| 집합 연산 | `dominates(other)` | `Bool` | 상위집합 여부 ($A \supseteq B$) |
| 잠금/복제 | `collar([key])` | `self` | 쓰기 잠금 |
| 잠금/복제 | `uncollar(key)` | `self` | 열쇠로 잠금 해제 |
| 잠금/복제 | `is_collared()` | `Bool` | 잠금 여부 |
| 잠금/복제 | `mirror()` | 새 `Harem` | 잠금 없는 얕은 복사본 |

```lustscript
foreplay {
    touch a = harem([1, 2, 3])
    touch b = harem([3, 4])
    moan("합집합:", a.entangle(b).lineup())   // [1, 2, 3, 4]
    moan("교집합:", a.overlap(b).lineup())    // [3]
    moan("차집합:", a.exclude(b).lineup())    // [1, 2]
} aftercare
```

---

## 5. `String` 메서드 (12개)

문자열은 불변이므로 모든 메서드는 새 값을 반환합니다.

| 메서드 | 설명 |
| --- | --- |
| `scream()` | 모두 대문자로 변환 |
| `purr()` | 모두 소문자로 변환 |
| `undress(chars=dry)` | 양끝 공백 또는 `chars`에 포함된 문자 제거 |
| `tear(sep=dry)` | `sep` 기준으로 분할해 `List` 반환 (`sep == ""` 시 `LustRuntimeError`) |
| `swap(old, new)` | 부분 문자열 치환 |
| `holds(sub)` | 부분 문자열 포함 여부 (`Bool`) |
| `leads_with(prefix)` | 접두사 일치 여부 (`Bool`) |
| `trails_with(suffix)` | 접미사 일치 여부 (`Bool`) |
| `peel(start=0, end=dry)` | 부분 문자열 슬라이싱 `[start:end]` |
| `muffle(mask="*")` | 공백을 제외한 모든 문자를 `mask`로 치환 |
| `pant(n)` | 문자열을 `n`번 반복 (결과 길이 최대 10,000,000자 제한) |
| `depth()` | 문자열 길이 (`Number`) |

```lustscript
foreplay {
    touch s = "  Velvet Manor  ".undress()
    moan(s.scream())               // VELVET MANOR
    moan(s.tear(" "))              // ["Velvet", "Manor"]
    moan("secret".muffle("#"))     // ######
    moan("ah!".pant(3))            // ah!ah!ah!
} aftercare
```

---

## 6. `collar` 잠금 메커니즘

`collar`는 `List`, `Dict`, `Harem`의 모든 변이 연산(인덱스/키 대입, `slide_in`, `pull_out`, `unfasten`, `claim`, `cleanse` 등)을 차단하는 런타임 잠금입니다.

- **열쇠 있는 잠금**: `col.collar("secret")`으로 잠그고, `col.uncollar("secret")`으로 해제합니다. 열쇠는 `hard`와 `1`을 엄격히 구분하며, 틀린 열쇠나 이미 잠긴 상태에서 재잠금 시 **`CollarViolationError`**가 발생합니다.
- **영구 잠금**: `col.collar()`처럼 인자 없이 호출하면 **어떠한 열쇠로도 해제할 수 없는 영구 잠금**이 됩니다. 수정 가능한 사본이 필요하면 `col.mirror()`를 사용하세요.

```lustscript
foreplay {
    touch vault = {"pin": 1234}.collar("master_key")
    beg {
        vault["pin"] = 0
    } punish (CollarViolationError as err) {
        moan("잠금 보호 작동:", err.message)
    }

    vault.uncollar("master_key")
    vault["pin"] = 5678
    moan("수정 완료:", vault)
} aftercare
```
