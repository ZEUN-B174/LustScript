# 04. 객체지향 (Role · 프로퍼티 · 프로토콜 · 상속 · Contract)

LustScript는 클래스(`dom role` / `role`), 생성자(`init`)·자동 생성자(키워드 인자 포함), 문자열화 훅(`moan_as`), 프로퍼티(`@getter`/`@setter`), 연산자 오버로딩(`op_*`)·커스텀 이터러블(`caress_flow`)·자원 관리(`enter_embrace`/`leave_embrace`), 정적 멤버(`freeuse`), 상속(`sub`), 명시적 오버라이드(`obey`), 부모 호출(`master`), 3단계 접근 제어(`exposed` / `intimate` / `locked`), 인터페이스 계약(`contract` / `submits_to`)을 지원합니다.

---

## 1. 클래스 선언과 인스턴스 생성: `dom role` / `role`

- 상속 가능한 상위 클래스는 반드시 **`dom role`**로 선언해야 합니다. 일반 **`role`**은 기본적으로 상속할 수 없으며(`LustTypeError`), 3단 이상 다중 계층 상속의 중간 클래스도 `dom role Mid sub Base`처럼 `dom`을 붙여 선언합니다.
- 생성자 이름은 **`init`**이며, `RoleName(인자...)`로 호출하면 필드 초기화(상위 클래스부터 순서대로) 후 `init`이 자동 실행됩니다.
- **자동 생성자**: `role`(및 상위 `dom role` 계층)에 `init`을 정의하지 않으면, 상위 클래스부터 선언된 **인스턴스 `touch` 필드 순서대로 위치 인자·키워드 인자(`Circle(diameter=4.0, name="원")`)를 채워주는 자동 생성자**가 동작합니다(`chastity` 상수 필드와 `freeuse` 정적 필드는 제외).
  - 인자를 생략한 필드(또는 0인자 `RoleName()` 호출)는 선언된 기본값(초기값 생략 시 `dry`)이 그대로 유지됩니다.
  - 자동 초기화 가능한 인스턴스 `touch` 필드 수보다 많은 인자를 전달하면 `LustTypeError`가 발생합니다.

```lustscript
dom role Greeter {
    exposed touch title = "Velvet"
    exposed touch name = ""

    position init(name) {
        self.name = name
    }

    exposed position greet() {
        moan("[" + title + "] 안녕하세요,", self.name)
    }
}

// init을 생략해도 선언된 인스턴스 touch 필드(name, diameter) 순서대로 자동 생성자 동작
dom role Circle {
    locked touch name
    locked touch diameter = 1.0

    exposed position explain() {
        moan(m"{self.name}: 지름 {self.diameter}")
    }
}

foreplay {
    touch g = Greeter("아리하")
    g.greet()

    touch c1 = Circle()            // dry: 지름 1.0
    touch c2 = Circle("원", 3.3)   // 원: 지름 3.3
    c1.explain()
    c2.explain()
} aftercare
```

### `self`와 엄격한 필드 선언 규칙
- 메서드 내부에서는 **`self.필드`**뿐 아니라 선언된 필드·메서드를 **`self.` 없이 이름만으로** 바로 참조할 수 있습니다(`title`, `secret` 등).
- **모든 인스턴스·정적 필드는 반드시 `role` 본문에 미리 선언**해야 합니다(`exposed` / `intimate` / `locked`).
- `init`·메서드 내부(`self.unknown = 1`)든 클래스 외부(`g.unknown = 1`)든 **선언되지 않은 필드에 대입하면 `LustRuntimeError`**가 발생합니다. (단, `@setter`가 선언된 프로퍼티 이름에 대한 대입은 허용됩니다.)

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
    exposed touch name = ""
    intimate touch power = 10

    position init(name) {
        self.name = name
    }

    exposed position announce() {
        moan(self.name + " 기본 강도:", power)
    }
}

role VelvetMaster sub BaseMaster {
    exposed touch motto = ""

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
`role` 본문의 메서드 앞에는 `@gag`, `@blindfold`, `@getter`, `@setter`, 사용자 정의 `@expr` 데코레이터, `exposed`/`intimate`/`locked`, `obey`, `freeuse`, `crave`를 **자유로운 순서로 조합**해 붙일 수 있습니다. (단, 접근 제어자는 멤버당 1개만 허용되며, 필드에는 `@데코레이터`·`obey`·`crave`를 붙일 수 없고, `freeuse` 메서드는 `obey`·`init`·`moan_as`·`@getter`·`@setter`와 함께 쓸 수 없습니다.)

---

## 5. 정적 멤버(`freeuse`)와 문자열화 훅(`position moan_as()`)

### 정적 필드 · 정적 메서드: `freeuse`
`freeuse` 수식자를 붙이면 인스턴스가 아닌 **클래스(`role`) 자체에 공유되는 정적 필드·메서드**를 선언할 수 있습니다.

- `Role.field` / `Role.method(...)`로 직접 접근하며, 인스턴스(`obj.field`, `obj.method(...)`)에서도 동일 이름의 인스턴스 멤버가 없으면 폴백 조회됩니다.
- `freeuse` 메서드 내부에는 `self`와 `master`가 바인딩되지 않으며, 같은 클래스의 `freeuse` 필드·메서드는 이름만으로 바로 참조할 수 있습니다.
- `exposed` / `intimate` / `locked` 접근 제어와 `chastity` 불변 규칙, `crave`(비동기) 및 `@gag`/`@blindfold` 데코레이터가 인스턴스 멤버와 동일하게 적용됩니다(`freeuse locked` 역시 상속 간 완전 격리).

### 인스턴스 문자열화 훅: `exposed position moan_as()`
`role`에 `exposed position moan_as()`를 정의하면 `moan(obj)`, `m"{obj}"`, `obj roleplay_as String`, `list.lace()` 등 모든 문자열 변환 시 자동으로 호출됩니다.

- 반드시 `exposed`(공개) 및 비-`crave`(동기) 메서드로 선언해야 하며, **`String`을 반환**해야 합니다(위반 시 `LustTypeError`).
- `obey position moan_as()`로 오버라이드하고 `master.moan_as()`를 호출할 수 있으며, `moan_as()` 내부에서 자기 자신(`self`)을 다시 포맷하는 재진입 시에는 무한 재귀 대신 기본 표기(`<RoleName instance>`)로 안전하게 폴백합니다.

```lustscript
dom role GuestCard {
    freeuse chastity MANOR = "Velvet Manor"
    freeuse touch issued = 0
    exposed touch name = ""
    exposed touch num = 0

    freeuse exposed position issue(name) {
        GuestCard.issued += 1
        climax GuestCard(name, GuestCard.issued)
    }

    position init(name, num) {
        self.name = name
        self.num = num
    }

    exposed position moan_as() {
        climax m"[{MANOR} #{self.num}] {self.name}"
    }
}

foreplay {
    touch card = GuestCard.issue("아르카나")
    moan(card, "/ 발급 수:", GuestCard.issued)    // [Velvet Manor #1] 아르카나 / 발급 수: 1
} aftercare
```

```lustscript
@gag
obey crave exposed position silent_async(msg) {
    moan("음소거됨:", msg)
    climax msg.undress()
}
```

---

## 6. 프로퍼티(`@getter`/`@setter`)와 프로토콜 훅

### 프로퍼티: `@getter` / `@setter`
`role` 내부 메서드에 `@getter`(매개변수 0개)와 `@setter`(매개변수 1개)를 붙이면 일반 필드처럼 `obj.prop` 읽기 및 `obj.prop = val` 대입을 가로챌 수 있습니다.

- 읽기 전용 프로퍼티(`@getter`만 정의)에 대입하려 하면 `LustRuntimeError`가 발생합니다.
- `@getter` / `@setter`를 `role` 외부의 일반 함수에 사용하면 파싱 단계에서 `LustSyntaxError`가 발생합니다.

### 커스텀 이터러블 · 자원 관리 · 연산자 오버로딩
`role`에 정해진 이름의 메서드를 구현하면 LustScript의 내장 제어문과 연산자에 자연스럽게 연동됩니다.

| 프로토콜 분류 | 메서드 이름 | 동작 |
| --- | --- | --- |
| 커스텀 이터러블 | `position caress_flow()` | `Flow`(`tease_out`) 또는 이터러블을 반환해 `caress x in obj`, `[*obj]`, `obj roleplay_as List` 지원 |
| 자동 자원 관리 | `position enter_embrace()` / `position leave_embrace()` | `embrace obj as x { ... }` 진입 시 `enter_embrace()`(선택), 종료 시 `leave_embrace()`(필수) 호출 |
| 산술 연산자 (7종) | `op_add`, `op_sub`, `op_mul`, `op_div`, `op_floordiv`, `op_mod`, `op_pow` | `+`, `-`, `*`, `/`, `~/`, `%`, `**` |
| 비교 연산자 (5종) | `op_eq`, `op_lt`, `op_le`, `op_gt`, `op_ge` | `==`/`!=`, `<`, `<=`, `>`, `>=` |
| 인덱싱·포함·단항 (4종) | `op_index(k)`, `op_set_index(k, v)`, `op_contains(x)`, `op_neg()` | `obj[k]`, `obj[k] = v`, `x in obj`, `-obj` |

```lustscript
role Vec2 {
    locked touch _x = 0
    locked touch _y = 0

    position init(x, y) {
        self._x = x
        self._y = y
    }

    @getter
    exposed position x() { climax self._x }

    @setter
    exposed position x(v) { self._x = v }

    exposed position op_add(other) {
        climax Vec2(self._x + other._x, self._y + other._y)
    }

    exposed position op_neg() {
        climax Vec2(-self._x, -self._y)
    }

    exposed position caress_flow() {
        tease_out self._x
        tease_out self._y
    }

    exposed position moan_as() {
        climax m"Vec2({self._x}, {self._y})"
    }
}

foreplay {
    touch a = Vec2(1, 2)
    a.x = 3
    touch b = a + Vec2(4, 5)
    moan("합:", b, "/ 음수:", -b, "/ 전개:", [*b])
} aftercare
```

---

[← 이전: 03. 컬렉션 · 문자열 & `collar` 잠금](03-collections-and-strings.md) | [목차 (README)](../README.md) | [다음: 05. 심화 런타임 →](05-advanced-runtime.md)
