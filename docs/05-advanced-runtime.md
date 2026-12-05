# 05. 심화 런타임 (`raw` 메모리 · 비동기 · 동시성)

가상 저수준 메모리와 포인터(`raw`), 공용 스레드 풀 기반 비동기 Promise(`crave` / `kneel` / `race`), 자동 자원 관리(`embrace`), 그리고 뮤텍스·단일 스레드·워커 풀·채널 동시성(`cuffs` / `partner` / `orgy` / `pipe`)을 다룹니다.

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

> 프로그램 종료 시 `drain()`이나 `maid()`로 해제되지 않은 힙 블록이 남아 있으면 표준 에러(`stderr`)로 **`StickyLeakWarning`** 경고가 출력됩니다. 작업 중 예외나 조기 `climax`가 발생해도 해제를 보장하려면 **`embrace stretch(val) as h { ... }`** 또는 `beg { ... } soothe { drain(h) }` 패턴을 권장합니다.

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
Promise는 네 가지 상태 중 하나를 가집니다: `"aching"`(대기 중) → `"satisfied"`(성공), `"ruined"`(실패), 또는 `"cancelled"`(취소됨).

| 속성 / 메서드 | 설명 |
| --- | --- |
| `p.status` | 현재 상태 문자열 (`"aching"`, `"satisfied"`, `"ruined"`, `"cancelled"`) |
| `p.is_aching()` | 아직 완료되지 않았는지 여부 (`Bool`) |
| `p.is_satisfied()` | 정상 완료되었는지 여부 (`Bool`) |
| `p.is_ruined()` | 예외로 실패했는지 여부 (`Bool`) |
| `p.is_cancelled()` | `cancel()`로 취소되었는지 여부 (`Bool`) |
| `p.cancel()` | 아직 시작/완료 전이면 작업을 취소하고 `hard` 반환(이미 완료 시 `soft`). 취소된 Promise를 `kneel`하면 `RuinedPromiseError` 발생 |
| `p.await_for(timeout)` | 지정 초(`timeout >= 0`) 내에 완료되기를 대기해 결과 반환. 시간 초과 시 `TangledBondageError` 발생 |
| `p.then(callback)` | 성공 결과를 `callback(val)`로 이어받아 새 `LustPromise` 반환 (콜백이 Promise를 반환하면 자동 언래핑) |
| `p.on_ruin(callback)` | 실패 시 에러 객체(`Error`)를 `callback(err)`로 받아 복구하는 새 `LustPromise` 반환 |

### `kneel` 대기 규칙 및 `race(tasks, timeout=dry)`
- **단일 Promise / Partner / Orgy**: `kneel x` → `LustPromise`, `LustPartner`, 또는 `LustOrgy`가 완료될 때까지 대기 후 결과 반환 (실패 시 원본 `LustRuntimeError` 또는 `RuinedPromiseError` 재발생)
- **리스트 병렬 대기**: `kneel [x1, x2, ...]` → 리스트에 `LustPromise`·`LustPartner`·`LustOrgy`가 하나 이상 포함되어 있으면 각 비동기/스레드 요소는 대기해 결과값으로 치환하고, 일반 값 요소는 그대로 유지한 결과 리스트를 반환합니다(JS `Promise.all`과 동일).
- **경주 대기 (`race(tasks, timeout=dry)`)**: 비어 있지 않은 `Promise`/`Partner` 리스트에서 **가장 먼저 완료된 작업** 하나의 결과값을 반환합니다(JS `Promise.race`와 동일). `timeout` 초과 시 `TangledBondageError`, 승자 작업이 실패했을 경우 해당 예외가 전파됩니다.
- **일반 값**: Promise/Partner/Orgy가 아닌 값이나 해당 요소가 없는 리스트에 `kneel`을 쓰면 그대로 반환
- **중첩 `kneel` 데드락 방지**: 비동기 스레드 풀 워커나 같은 `orgy` 파트너 스레드 내부에서 아직 시작되지 않은 Promise를 `kneel`할 때는 호출자 TLS를 보존한 채 인라인 실행하여 스레드 기아 데드락을 방지합니다.

> `@gag` 음소거 상태는 호출 스레드에서 비동기 작업(`crave`), `.then()`/`.on_ruin()` 콜백, `partner()` 단일 스레드, 그리고 `orgy.dispatch()` 워커로 자동 전파됩니다. `@blindfold` 역시 `crave`/`partner` 함수에서 발생한 예외를 `BlindfoldedError`로 은폐합니다.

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

## 3. 멀티스레드 동시성: `cuffs` (뮤텍스) · `partner` (단일 스레드) · `orgy` (스레드 풀) · `pipe` (채널)

독립적인 단일 스레드(`partner`)를 직접 띄우거나, 여러 파트너 워커가 모인 스레드 풀(`orgy`)을 만들어 병렬 작업을 돌리고 뮤텍스(`cuffs`)·스레드 안전 채널(`pipe`)로 안전하게 통신할 수 있습니다.

### `cuffs()` — 데드락 감지 뮤텍스
| 메서드 | 설명 |
| --- | --- |
| `lock.tie_up(timeout=2.0)` | 락 획득. `timeout`은 0 이상의 유한한 숫자(불리언 불가, 기본 2.0초). 이미 본인이 잡은 락을 또 잡으려 하면 **Self-Deadlock**, 타임아웃 초과 시 **데드락 타임아웃**으로 `TangledBondageError` 발생 (소유자가 `partner` 스레드면 이름도 메시지에 표시) |
| `lock.untie()` | 락 해제. 잠겨 있지 않거나 다른 스레드(`partner`)가 소유한 락을 풀려 하면 `TangledBondageError` 발생 |

> **`embrace lock { ... }`**로 감싸면 진입 시 `tie_up()`, 블록 종료 시(예외·조기 `climax` 포함) `untie()`가 자동으로 실행되어 데드락 실수를 원천 방지할 수 있습니다.

### `partner([name,] fn, *args)` — 단일 워커 스레드
호출 즉시 전용 데몬 스레드(`Partner`)를 시작합니다. 첫 인자로 비어 있지 않은 문자열을 넘기면 스레드 이름으로 지정되고, 생략하면 `"partner-1"`, `"partner-2"`처럼 자동 부여됩니다.

| 속성 / 메서드 | 설명 |
| --- | --- |
| `p.name` | 스레드 이름 문자열 (읽기 전용) |
| `p.status` | 현재 상태 문자열 (`"active"`, `"satisfied"`, `"ruined"`) |
| `p.is_active()` | 스레드가 아직 실행 중인지 여부 (`Bool`) |
| `p.is_satisfied()` | 예외 없이 정상 완료되었는지 여부 (`Bool`) |
| `p.is_ruined()` | 예외로 종료되었는지 여부 (`Bool`) |
| `p.finish(timeout=dry)` | 스레드 종료를 기다려 반환값 반환(멱등적). `timeout`은 0 이상의 유한한 숫자 또는 무제한 `dry`. 타임아웃 초과 또는 자기 자신 대기(Self-Deadlock) 시 `TangledBondageError`, 스레드 내부 예외는 호출측으로 재발생 |

> `kneel p` 및 `kneel [p1, p2]`로도 `partner` 스레드의 완료를 대기하고 결과를 수집할 수 있습니다. 브라우저(Pyodide WASM) 싱글스레드 환경에서는 `finish()` / `kneel` 시점에 인라인으로 호환 실행됩니다.

```lustscript
foreplay {
    touch lock = cuffs()
    touch log = []

    touch p1 = partner("Luna", one_night(tag, delay_ms) -> {
        refractory(delay_ms)
        lock.tie_up()
        beg {
            log.slide_in(tag)
        } soothe {
            lock.untie()
        }
        climax m"{tag} 완료"
    }, "Luna", 50)

    touch p2 = partner(one_night(x) -> x * 3, 14)

    // 타임아웃 체크 후 재대기 가능
    beg {
        p1.finish(0.01)
    } punish (TangledBondageError as err) {
        whisper("아직 실행 중:", p1.name, p1.is_active())
    }

    touch results = kneel [p1, p2]
    moan("결과:", results, "/ 상태:", p1.status, "/ fits:", p1 fits Partner)
} aftercare
```

### `orgy(partners=2)` — 파트너 스레드 풀
여러 `partner` 스레드가 공용 작업 큐를 분담해 병렬 처리하는 스레드 풀입니다.
- `orgy(n)` (`n >= 1` 정수, 기본값 `2`): 자동 명명된 `partner` 스레드 `n`명 배치
- `orgy(["Luna", "Aria", ...])` (비어 있지 않은 문자열 리스트): 지정한 이름의 `partner` 스레드들로 풀 구성 (각 파트너가 `cuffs`를 점유할 때도 실제 파트너 이름이 에러에 표시됨)

| 속성 / 메서드 | 설명 |
| --- | --- |
| `pool.partners` | 풀에 참여 중인 `partner` 스레드 이름 목록(`List`, 읽기 전용) |
| `pool.depth()` | 풀의 `partner` 스레드 수(`Number`) |
| `pool.dispatch(fn, *args)` | `position`, `one_night`, 또는 `role` 메서드를 작업 큐에 제출하고 해당 작업의 **`LustPromise`** 반환 (개별 `.status`, `.then()`, `.on_ruin()`, `kneel job` 가능) |
| `pool.finish(timeout=dry)` | 제출된 모든 작업이 끝날 때까지 대기하고 파트너 스레드들을 종료한 뒤, **각 작업의 반환값 리스트**를 제출 순서대로 반환. `timeout` 초과(풀은 종료되지 않아 재대기 가능) 또는 풀 내부 파트너의 자기대기(Self-Deadlock) 시 `TangledBondageError` 발생 |

> `kneel pool`로도 `pool.finish()`와 동일하게 모든 작업을 대기할 수 있습니다. `pool.finish()`가 정상 완료되어 풀이 종료된 뒤에는 다시 `dispatch()`나 `finish()`를 호출할 수 없으므로 새 `orgy()`를 생성하세요.

```lustscript
foreplay {
    touch lock = cuffs()
    touch pool = orgy(["Luna", "Aria"])
    touch total = 0

    touch job_a = pool.dispatch(one_night(bonus) -> {
        refractory(40)
        lock.tie_up()
        beg {
            total = total + bonus
        } soothe {
            lock.untie()
        }
        climax "A 완료"
    }, 30)

    pool.dispatch(one_night(bonus) -> {
        refractory(20)
        lock.tie_up()
        beg {
            total = total + bonus
        } soothe {
            lock.untie()
        }
        climax "B 완료"
    }, 70)

    touch note = job_a.then(one_night(msg) -> m"체이닝 -> {msg}")
    touch reports = kneel pool
    moan("파트너:", pool.partners, "/ 인원:", pool.depth(), "/ 보고서:", reports, "/ 합계:", total, "/", kneel note)
} aftercare
```

### `pipe(capacity=0)` — 스레드 안전 FIFO 채널
생산자-소비자 스레드 간 메시지를 안전하게 주고받는 FIFO 채널(`Pipe`)입니다. `capacity=0`(기본)은 무제한 버퍼, `capacity > 0`은 최대 버퍼 크기를 제한합니다.

| 메서드 | 설명 |
| --- | --- |
| `ch.send(value, timeout=dry)` | 채널에 값 전송. 닫힌 채널에 전송하면 `LustRuntimeError`, 가득 찬 상태에서 `timeout` 초과 시 `TangledBondageError` |
| `ch.recv(timeout=dry)` | 채널에서 값 수신. 닫히고 비어 있으면 `DryCollectionError`, 대기 중 `timeout` 초과 시 `TangledBondageError` |
| `ch.try_recv(default=dry)` | 블로킹 없이 즉시 1개 수신 (비어 있으면 `default` 반환) |
| `ch.close()` | 채널 닫기 (남은 버퍼 요소는 계속 `recv`/`caress` 가능) |
| `ch.is_closed()` | 닫힘 여부 (`Bool`) |
| `ch.depth()` | 현재 버퍼에 쌓인 항목 수 (`Number`) |

> `caress msg in ch { ... }`로 채널이 닫히고 빌 때까지 스트리밍 순회할 수 있으며, `embrace pipe(8) as ch { ... }`로 블록 종료 시 자동 `close()`를 보장할 수 있습니다.

```lustscript
foreplay {
    touch ch = pipe(4)
    touch producer = partner("Producer", one_night() -> {
        caress n in 1 all_the_way 3 {
            ch.send(n * 10)
        }
        ch.close()
    })

    touch received = []
    caress item in ch {
        received.slide_in(item)
    }
    kneel producer
    moan("수신 완료:", received)     // [10, 20, 30]
} aftercare
```

---

[← 이전: 04. 객체지향](04-oop.md) | [목차 (README)](../README.md) | [다음: 06. 모듈 시스템과 표준 모듈 →](06-modules-and-stdlib.md)
