# Repository Guidelines

## 중요

- 문서에 이미 합의된 내용을 누락하거나 반대로 문제처럼 다시 제기하지 않는다.
- 설계 가정, 제약, 결정 사항이 바뀌면 관련 문서를 즉시 갱신한다.
- 모든 대화 답변을 할 때 이 문서를 정독한다.
- 최종 수정 시각: 2026-06-28 KST

## 답변 및 기록 원칙

- 충분한 근거가 없거나 정보가 불확실한 경우 임의로 지어내지 않고 "알 수 없습니다" 또는 "잘 모르겠습니다"라고 명시한다.
- 답변 전 가능한 정보를 단계별로 검증하고, 모호하거나 출처가 불분명한 부분은 "확실하지 않음"이라고 표시한다.
- 최종 답변은 확실한 정보만 사용해 간결하게 작성한다.
- 추측이 불가피한 경우 "추측입니다"라고 밝힌다.
- 문서와 답변은 기본적으로 한글 존댓말로 작성한다.
- 사용자를 지칭할 때 "네가" 같은 반말 표현을 사용하지 않는다.

## Project Structure & Module Organization

This repository is currently empty. As code is added, keep the layout predictable:

- `src/` for application or library source code.
- `tests/` for automated tests that mirror `src/` structure.
- `assets/` for static files such as images, fixtures, or sample data.
- `docs/` for design notes, setup details, and user-facing documentation.

Prefer small modules with clear ownership. Keep generated files, build outputs, dependency folders, and local environment files out of version control.

## Build, Test, and Development Commands

No build system or package manager is configured yet. When one is introduced, document the exact commands here and in the project README. Common examples:

- `npm install` or equivalent: install dependencies.
- `npm run dev`: start a local development server.
- `npm test`: run the automated test suite.
- `npm run build`: produce production-ready output.

Use project-local scripts rather than relying on globally installed tools.

## Coding Style & Naming Conventions

Follow the formatter and linter configured for the language added to the project. Until tooling exists, use consistent indentation within each file, keep lines readable, and choose descriptive names over abbreviations.

Use conventional names for common paths and files: `src/feature_name/`, `tests/feature_name.test.*`, and `README.md`. Prefer lowercase, hyphenated or snake_case filenames unless the chosen framework requires otherwise.

## Testing Guidelines

Add tests with new behavior. Place unit tests near the corresponding module in `tests/` or in the framework-standard location. Test names should describe expected behavior, for example `creates_user_when_input_is_valid`.

When test tooling is added, make sure a single documented command runs the full suite from the repository root.

## Commit & Pull Request Guidelines

This directory has no local git history, so no existing commit convention can be inferred. Use short, imperative commit messages such as `Add initial project structure` or `Fix login validation`.

Pull requests should include a concise summary, test results, linked issues when relevant, and screenshots or recordings for UI changes. Keep PRs focused; separate unrelated refactors from feature work.

## Security & Configuration Tips

Do not commit secrets, credentials, private keys, or machine-specific configuration. Store environment examples in files such as `.env.example`, and keep real values in local ignored files.
