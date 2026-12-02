# 04. 객체지향 (Role · 상속 · Contract · 접근 제어)

LustScript는 클래스(`dom role` / `role`), 생성자(`init`), 상속(`sub`), 명시적 오버라이드(`obey`), 부모 호출(`master`), 3단계 접근 제어(`exposed` / `intimate` / `locked`), 인터페이스 계약(`contract` / `submits_to`)을 지원합니다.

---

## 1. 클래스 선언과 인스턴스 생성: `dom role` / `role`

- 상속 가능한 상위 클래스는 반드시 **`dom role`**로 선언해야 합니다. 일반 **`role`**은 기본적으로 상속할 수 없으며(`LustTypeError`), 3단 이상 다중 계층 상속의 중간 클래스도 `dom role Mid sub Base`처럼 `dom`을 붙여 선언합니다.
- 생성자 이름은 **`init`**이며, `RoleName(인자...)`로 호출하면 필드 초기화(상위 클래스부터 순서대로) 후 `init`이 자동 실행됩니다.
- `init`을 정의하지 않은 `role`에 인자를 넘겨 생성하면 `LustTypeError`가 발생합니다.

```lustscript
dom role Greeter {
    exposed touch title = "Velvet"

    position init(name) {
        self.name = name
    }

    exposed position greet() {
        moan("[" + title + "] 안녕하세요,", self.name)
    }
}

foreplay {
    touch g = Greeter("아리하")
    g.greet()
} aftercare
```

### `self`와 동적 필드 규칙
- 메서드 내부에서는 **`self.필드`**뿐 아니라 선언된 필드·메서드를 **`self.` 없이 이름만으로** 바로 참조할 수 있습니다(`title`, `secret` 등).
- 메서드 내부에서 `self.새필드 = 값`처럼 존재하지 않는 필드에 대입하면, 해당 인스턴스에 새로운 **`exposed` 필드**가 동적으로 생성됩니다.
- 반대로 클래스 **외부**에서 존재하지 않는 필드에 대입(`g.unknown = 1`)하면 `LustRuntimeError`가 발생합니다.

---

## 2. 접근 제어자: `exposed` / `intimate` / `locked`

필드(`touch`/`chastity`)와 메서드(`position`) 앞에 최대 1개의 접근 제어자를 지정할 수 있습니다. 생략하면 기본값은 **`exposed`**입니다.

| 제어자 | 의미 | 외부 코드 | 하위 `sub` 클래스 | 선언한 본 클래스 |
| --- | --- | :---: | :---: | :---: |
| `exposed` | 공개 (`public`) | O | O | O |
| `intimate` | 상속 내부 (`protected`) | X | O | O |
| `locked` | 비공개 (`private`) | X | X | O |

권한이 없는 위치에서 접근하면 **`BoundaryViolationError`**가 발생합니다. (포인터 [`leash(obj.field)`](05-advanced-runtime.md#1-가상-메모리와-포인터-raw)를 걸 때도 동일하게 접근 제어가 검사됩니다.)

### 상속 간 `locked` 필드·메서드 완전 격리
`locked` 필드는 인스턴스 내부에서 `(선언 클래스, 필드명)` 쌍으로 격리 저장되며, `locked` 메서드 역시 선언한 클래스 내부에서만 비가상으로 해석됩니다. 따라서 부모 `dom role`과 자식 `role`이 **같은 이름의 `locked` 필드나 메서드를 각자 선언해도 서로 덮어쓰거나 가로채지 않고 완전히 독립**적으로 유지됩니다. 또한 하위 클래스 내부에서 `self.` 없이 이름을 참조할 때 상위 클래스의 `locked` 멤버가 바깥 전역 변수를 가리지 않습니다.

```lustscript
dom role DomVault {
    locked touch secret = "상위 Dom의 비밀"
    exposed position read_dom() {
        climax secret
    }
}

role SubVault sub DomVault {
    locked touch secret = "하위 Sub의 비밀"
    exposed position read_sub() {
        climax secret
    }
}

foreplay {
    touch v = SubVault()
    moan(v.read_dom())    // 상위 Dom의 비밀
    moan(v.read_sub())    // 하위 Sub의 비밀

    beg {
        moan(v.secret)    // BoundaryViolationError!
    } punish (err) {
        whimper("접근 차단 ->", err)
    }
} aftercare
```

---

## 3. 상속 · 오버라이드 · 부모 호출: `sub` / `obey` / `master`

- **`role 자식 sub 부모`** (또는 **`dom role 중간 sub 부모`**): 상위 `dom role`을 단일 상속합니다. 일반 `role`을 상속하려 하면 **`LustTypeError`**가 발생합니다.
- **`obey`**: 상위 클래스의 메서드를 재정의(오버라이드)함을 명시합니다.
  - 상위 클래스에 해당 이름의 메서드가 없거나, 상위 메서드가 `locked`라면 선언 시점에 **`DisobedienceError`**가 발생합니다.
- **`master.메서드(...)`**: 상위 클래스의 메서드를 호출합니다(`super()` 역할).
  - 상위 클래스의 `locked` 메서드는 `master`로도 호출할 수 없으며 `BoundaryViolationError`가 발생합니다.

```lustscript
dom role BaseMaster {
    intimate touch power = 10

    position init(name) {
        self.name = name
    }

    exposed position announce() {
        moan(self.name + " 기본 강도:", power)
    }
}

role VelvetMaster sub BaseMaster {
    obey position init(name, motto) {
        master.init(name)
        self.motto = motto
    }

    obey exposed position announce() {
        master.announce()
        moan("  모토:", self.motto)
    }
}

foreplay {
    touch m = VelvetMaster("아르카나", "규율이 곧 자비")
    m.announce()
} aftercare
```

---

## 4. 인터페이스 계약: `contract` / `submits_to`

`contract`는 반드시 구현해야 할 메서드 시그니처 목록을 정의합니다.

- `contract` 내부에는 `[exposed] [crave] position 이름(매개변수...)` 형식의 시그니처만 적습니다.
- 여러 계약을 동시에 이행할 때는 쉼표로 구분합니다: `role A sub Base submits_to C1, C2 { ... }`
- **`role` 선언 시점에 즉시 계약 검증**이 수행되며, 아래 조건 중 하나라도 어기면 **`ContractBreachError`**가 발생합니다.
  1. 규약 메서드가 구현(또는 상속)되지 않음
  2. 구현된 메서드의 접근 제어자가 `exposed`가 아님
  3. 매개변수 개수가 규약과 다름
  4. 규약의 `crave`(비동기) 여부와 구현 메서드의 `crave` 여부가 다름(동기/비동기 양방향 일치 필수)

```lustscript
contract Ritual {
    crave position prepare(step)
    position execute(target)
}

role Servant submits_to Ritual {
    crave exposed position prepare(step) {
        refractory(20)
        climax "준비 완료: " + step
    }

    exposed position execute(target) {
        moan("실행 대상:", target)
    }
}

foreplay {
    touch s = Servant()
    moan(kneel s.prepare("촛불 점화"))
    s.execute("Velvet Room")
} aftercare
```

### 메서드 수식어 조합
`role` 본문의 메서드 앞에는 `@gag`, `@blindfold`, `exposed`/`intimate`/`locked`, `obey`, `crave`를 **자유로운 순서로 조합**해 붙일 수 있습니다. (단, 접근 제어자는 멤버당 1개만 허용되며, 필드에는 `@데코레이터`·`obey`·`crave`를 붙일 수 없습니다.)

```lustscript
@gag
obey crave exposed position silent_async(msg) {
    moan("음소거됨:", msg)
    climax msg.undress()
}
```

---

[← 이전: 03. 컬렉션 · 문자열 & 정조대](03-collections-and-strings.md) | [목차 (README)](../README.md) | [다음: 05. 심화 런타임 →](05-advanced-runtime.md)
