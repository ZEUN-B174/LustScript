# LustScript (.ah) VS Code Extension (v1.5.0)

LustScript v2.3 (Full-Immersion Edition) 전용 VS Code 확장 패키지입니다. 외부 의존성(`node_modules`) 없이 순수 JavaScript로 동작합니다.

## 제공 기능

- **문법 하이라이팅 & 괄호/주석 지원**: 51개 예약어, 12개 내장 함수(`taste`, `partner` 포함), 전용 메서드(`tame`/`slip_in`/`banish`/`cleanse` 포함), 확장 숫자(`1_000`, `1e5`, `0xff`)·유니코드 이스케이프(`\u{...}`), Moan-string(`m"...{expr}..."`) 보간 하이라이팅, `@gag`/`@blindfold`, 2종 주석(`//`, `/* */`)
- **스마트 자동완성 (IntelliSense)**:
  - 키워드, 전역 함수, `@` 데코레이터, `roleplay_as` / `fits` 타입, `invite "..."` 및 `from "..." invite ...` 표준·로컬 모듈 경로 자동완성
  - 경량 타입 추론을 통한 `.` 뒤 컨텍스트별 메서드 추천 (`List`/`Dict`/`String`/`Promise`/`Cuffs`/`Partner`/`Orgy`, `std/pleasure`·`std/afterglow`, `self`/`master`/`role` 인스턴스 및 `freeuse` 정적 멤버, 외부 `.ah` 모듈 export)
- **호버 문서 (Hover)**: 키워드·함수·메서드·특수 메서드(`init`, `moan_as`, `master.init`)·표준 모듈·사용자 정의 심볼에 마우스를 올리면 시그니처, 한글 설명, 예제 표시
- **함수 인자 힌트 (Signature Help)**: `(` 또는 `,` 입력 시 내장 함수·전용 메서드·표준 모듈·사용자 `position` 및 `role` 생성자(`init` / 자동 생성자) 매개변수 팝업
- **실시간 진단 & Quick Fix (전구 버튼)**:
  - `.append()`, `.sort()`, `.insert()`, `.remove()`, `.clear()`, `.split()`, `.strip()`, `len()`, `typeof()` 등 차단된 파이썬/JS 메서드·함수 감지 및 원클릭 LustScript 전용 치환
  - `foreplay` 뒤 `aftercare` 누락 경고 및 원클릭 추가
  - `raw { ... }` 밖 저수준 메모리 호출(`RawRequiredError`), `climax` 뒤 도달 불가 코드(`PrematureClimaxError`), `beg` 핸들러 누락 및 `soothe { ... }` 탈출 제어문(`LustSyntaxError`), `chastity` 미초기화·재할당·복합 대입(`ChastityViolationError`), 일반 `role` 상속(`LustTypeError` + `dom role` 원클릭 변환), `role` 내 미선언·상위 `locked` 필드 대입(`LustRuntimeError`/`BoundaryViolationError`), 문자열+숫자 직접 결합(`LustTypeError`) 감지
- **정의로 이동 (`Ctrl+클릭` / `F12`) & 아웃라인 (`Ctrl+Shift+O`)**: 파일 내 변수·함수·`role`·`contract` 및 `invite` 로컬 `.ah` 파일로 이동
- **코드 스니펫 25종, 보라색 하트 아이콘, Velvet Manor Dark 전용 테마**

## 설치 / 업데이트 방법

### 1) 로컬 폴더 복사 (가장 간편)

이 `lustscript-vscode` 폴더를 아래 VS Code 확장 경로에 복사(또는 덮어쓰기)한 뒤, VS Code에서 `Ctrl+Shift+P` -> `Developer: Reload Window`를 실행하세요.

- **Windows:** `C:\Users\<사용자명>\.vscode\extensions\lustscript-vscode`
- **macOS / Linux:** `~/.vscode/extensions/lustscript-vscode`

### 2) `.vsix` 패키지로 빌드해 설치 (배포용)

```bash
cd lustscript-vscode
npx @vscode/vsce package
code --install-extension lustscript-lang-1.5.0.vsix
```

## 설정

- `lustscript.diagnostics.enable` (기본값 `true`): `.ah` 파일 실시간 정적 진단 및 Quick Fix 활성화 여부

## 라이선스

이 확장은 **MIT License** 하에 배포됩니다. 자세한 내용은 [`LICENSE`](LICENSE) 파일을 참고하세요.
