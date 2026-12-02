# 05. 심화 런타임 (`raw` 메모리 · 비동기 · 동시성)

가상 저수준 메모리와 포인터(`raw`), 공용 스레드 풀 기반 비동기 Promise(`crave` / `kneel`), 그리고 뮤텍스·워커 풀 동시성(`cuffs` / `orgy`)을 다룹니다.

---

## 1. 가상 메모리와 포인터 (`raw`)

LustScript는 C/Rust의 `unsafe` 블록과 유사한 **`raw { ... }`** 영역과 가상 힙(Virtual Heap)을 제공합니다.

### `raw` 전용 연산
`leash()`, `yank()`, `stretch()`, `drain()`은 반드시 **`raw { ... }` 블록 내부**에서만 사용할 수 있습니다(`raw` 여부는 동적 스코프로 판정되므로, `raw { helper() }`처럼 `raw` 블록 안에서 호출한 헬퍼 함수 내부에서도 사용 가능). 바깥에서 호출하면 **`RawRequiredError`**가 발생합니다.

| 구문 / 함수 | 역할 | 비고 |
| --- | --- | --- |
| `leash(var)` / `leash(obj.field)` / `leash(Role.field)` | 변수, 인스턴스 필드 또는 `freeuse` 정적 필드를 가리키는 `VarPointer` 생성 | 접근 제어(`locked`/`intimate`) 검사 적용 |
| `stretch([initial_val])` | 가상 힙(`0x1000`부터 `0x10` 간격)에 값 할당 후 `HeapPointer` 반환 | 기본값 `dry` |
| `yank(ptr)` | 포인터가 가리키는 값 읽기 | Use-After-Free 시 `BarebackSegfault` |
| `yank(ptr) = val` / `yank(ptr) += val` | 포인터가 가리키는 대상에 값 대입 / 복합 대입 | `chastity` 대상이면 `ChastityViolationError` |
| `yank(ptr) harder` / `gentler` | 포인터가 가리키는 숫자 값을 1 증가 / 감소 | 같은 줄에 작성 |
| `drain(heap_ptr)` | `stretch()`로 할당한 힙 메모리 해제 | 이중 해제(Double Free) 또는 `VarPointer` 전달 시 `BarebackSegfault` |
| `maid()` | 미해제 힙 메모리를 전부 회수하고 회수 개수를 반환 | **`raw` 블록 바깥에서도 호출 가능** |

> 프로그램 종료 시 `drain()`이나 `maid()`로 해제되지 않은 힙 블록이 남아 있으면 표준 에러(`stderr`)로 **`StickyLeakWarning`** 경고가 출력됩니다. 작업 중 예외나 조기 `climax`가 발생해도 해제를 보장하려면 `beg { ... } soothe { drain(h) }` 패턴을 권장합니다.

```lustscript
foreplay {
    touch hp = 50

    raw {
        // 1) 변수 포인터(VarPointer)로 원본 직접 조작
        touch p_hp = leash(hp)
        yank(p_hp) = yank(p_hp) - 10
        yank(p_hp) gentler          // hp는 이제 39

        // 2) 가상 힙 할당(stretch) -> 읽기(yank) -> 해제(drain)
        touch h = stretch({"note": "힙 데이터"})
        moan("원본 hp:", hp, "/ 힙 값:", yank(h))
        drain(h)

        // 3) 해제 후 재접근(Use-After-Free) 차단 확인
        beg {
            moan(yank(h))
        } punish (err) {
            whimper("메모리 오류 ->", err)
        }

        // maid()가 치울 잔여 블록 1개 할당
        touch leftover = stretch("식어가는 찻잔")
    }

    // raw 바깥에서 잔여 힙 일괄 정리
    maid()
} aftercare
```

---

## 2. 비동기 함수와 Promise: `crave` / `kneel`

`crave position`으로 선언한 함수나 `role` 메서드는 호출 즉시 **공용 비동기 스레드 풀**(기본 64워커)에 작업을 예약하고 **`LustPromise`** 객체를 반환합니다.

### Promise 상태와 API
Promise는 세 가지 상태 중 하나를 가집니다: `"aching"`(대기 중) → `"satisfied"`(성공) 또는 `"ruined"`(실패).

| 속성 / 메서드 | 설명 |
| --- | --- |
| `p.status` | 현재 상태 문자열 (`"aching"`, `"satisfied"`, `"ruined"`) |
| `p.is_aching()` | 아직 완료되지 않았는지 여부 (`Bool`) |
| `p.is_satisfied()` | 정상 완료되었는지 여부 (`Bool`) |
| `p.is_ruined()` | 예외로 실패했는지 여부 (`Bool`) |
| `p.then(callback)` | 성공 결과를 `callback(val)`로 이어받아 새 `LustPromise` 반환 (콜백이 Promise를 반환하면 자동 언래핑) |
| `p.on_ruin(callback)` | 실패 시 에러 문자열을 `callback(err_str)`로 받아 복구하는 새 `LustPromise` 반환 |

### `kneel` 대기 규칙
- **단일 Promise**: `kneel p` → 완료될 때까지 대기 후 결과 반환 (실패 시 원본 `LustRuntimeError` 또는 `RuinedPromiseError` 재발생)
- **리스트 병렬 대기**: `kneel [p1, p2, ...]` → 리스트에 `LustPromise`가 하나 이상 포함되어 있으면 각 Promise 요소는 대기해 결과값으로 치환하고, 일반 값 요소는 그대로 유지한 결과 리스트를 반환합니다(JS `Promise.all`과 동일).
- **일반 값**: Promise가 아닌 값이나 Promise가 없는 리스트에 `kneel`을 쓰면 그대로 반환
- **중첩 `kneel` 데드락 방지**: 비동기 스레드 풀 워커 내부에서 아직 시작되지 않은 Promise를 `kneel`할 때는 호출자 TLS를 보존한 채 인라인 실행하여 스레드 기아 데드락을 방지합니다.

> `@gag` 음소거 상태는 호출 스레드에서 비동기 작업(`crave`), `.then()`/`.on_ruin()` 콜백, 그리고 `orgy.dispatch()` 워커로 자동 전파됩니다. `@blindfold` 역시 `crave` 함수에서 발생한 예외를 `BlindfoldedError`로 은폐합니다.

```lustscript
crave position fetch_word(word, delay_ms) {
    refractory(delay_ms)
    tease (word == "") {
        spank "빈 단어는 불러올 수 없습니다"
    }
    climax word.undress()
}

foreplay {
    touch p1 = fetch_word("  Hello  ", 60)
    touch p2 = fetch_word("  world  ", 40)
        .then(one_night(w) -> w.scream())
    touch p3 = fetch_word("", 20)
        .on_ruin(one_night(err) -> "RECOVERED")

    whisper("진행 상태:", p1.status, p2.status, p3.status)

    touch results = kneel [p1, p2, p3]
    moan("병렬 결과:", results)    // [Hello, WORLD, RECOVERED]
} aftercare
```

---

## 3. 멀티스레드 동시성: `cuffs` (뮤텍스) & `orgy` (스레드 풀)

직접 워커 스레드 풀을 만들어 병렬 작업을 돌리고 뮤텍스로 공유 상태를 보호할 수 있습니다.

### `cuffs()` — 데드락 감지 뮤텍스
| 메서드 | 설명 |
| --- | --- |
| `lock.tie_up(timeout=2.0)` | 락 획득. `timeout`은 0 이상의 유한한 숫자(불리언 불가, 기본 2.0초). 이미 본인이 잡은 락을 또 잡으려 하면 **Self-Deadlock**, 타임아웃 초과 시 **데드락 타임아웃**으로 `TangledBondageError` 발생 |
| `lock.untie()` | 락 해제. 잠겨 있지 않거나 다른 스레드가 소유한 락을 풀려 하면 `TangledBondageError` 발생 |

> `lock.tie_up()` 직후 `beg { ... } soothe { lock.untie() }`로 감싸면 예외나 조기 `climax` 시에도 데드락 없이 안전하게 락이 해제됩니다.

### `orgy(workers=2)` — 워커 스레드 풀
`workers`는 1 이상의 정수여야 합니다(기본값 `2`).

| 메서드 | 설명 |
| --- | --- |
| `pool.dispatch(fn, *args)` | `position`, `one_night`, 또는 `role` 메서드를 워커 풀에 제출 |
| `pool.finish()` | 제출된 모든 작업이 끝날 때까지 대기하고 풀을 종료한 뒤, **각 작업의 반환값 리스트**를 제출 순서대로 반환 |

> `pool.finish()`는 내부 `ThreadPoolExecutor`를 종료(shutdown)하므로, 완료된 풀에 다시 `dispatch()`하지 말고 새 `orgy()`를 생성하세요.

```lustscript
foreplay {
    touch lock = cuffs()
    touch pool = orgy(3)
    touch total = 0

    pool.dispatch(one_night(bonus) -> {
        refractory(40)
        lock.tie_up()
        total = total + bonus
        lock.untie()
        climax "A 완료"
    }, 30)

    pool.dispatch(one_night(bonus) -> {
        refractory(20)
        lock.tie_up()
        total = total + bonus
        lock.untie()
        climax "B 완료"
    }, 70)

    touch reports = pool.finish()
    moan("보고서:", reports, "/ 합계:", total)    // [A 완료, B 완료] / 합계: 100
} aftercare
```

---

[← 이전: 04. 객체지향](04-oop.md) | [목차 (README)](../README.md) | [다음: 06. 모듈 시스템과 표준 모듈 →](06-modules-and-stdlib.md)
