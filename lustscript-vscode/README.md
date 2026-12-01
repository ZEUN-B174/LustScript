# LustScript (.ah) VS Code Extension (v1.3.0)

LustScript v2.1 (Full-Immersion Edition) 문법 강조, 컴팩트한 보라색 하트 라인아트 아이콘, 코드 스니펫, 전용 다크 테마(**Velvet Manor Dark**)를 제공하는 VS Code 확장 패키지입니다.

## 설치 / 업데이트 방법

### 1) 로컬 폴더 복사 (가장 간편)

이 `lustscript-vscode` 폴더를 아래 VS Code 확장 경로에 복사(또는 덮어쓰기)한 뒤, VS Code에서 `Ctrl+Shift+P` -> `Developer: Reload Window`를 실행하세요.

- **Windows:** `C:\Users\<사용자명>\.vscode\extensions\lustscript-vscode`
- **macOS / Linux:** `~/.vscode/extensions/lustscript-vscode`

### 2) `.vsix` 패키지로 빌드해 설치 (배포용)

```bash
cd lustscript-vscode
npx @vscode/vsce package
code --install-extension lustscript-lang-1.3.0.vsix
```
