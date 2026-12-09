# bakerydemo — 레거시 현대화 챌린지

2022-04-11에 멈춘 Wagtail 예제 사이트(태그 `legacy-start`)를 현행 판으로 올린다. 답과 보고는 한국어로 쓴다.

## 목표
- Wagtail 2.16.3 · Django 4.0.10 · Python 3.10 → **Wagtail 8.1 · Django 6.0 · Python 3.12**
- 범위는 유저가 쓰는 화면과 외부 연동 API(`/api/v2/`)다. 관리 화면(`/admin/`)은 기동만 되면 된다
- 지킬 기능: `notes/keep.md`(K01–K27). 「그대로」 = 원본(`legacy-start` · `.venv`)이 실제로 내는 결과. 원본 버그(⚠ 줄)도 고치지 않고 지킨다
- 완료 조건 · 변경 범위: `harness/CONTRACT.md`. 풀 문제: `notes/problems.md`. 내가 정한 판단: `notes/decisions.md`

## 실행 명령
가상환경은 활성화하지 않고 Python을 경로로 부른다. 명령은 이 폴더(`modernize\bakerydemo`)에서 한 줄에 하나씩 친다. `;` · `&&`로 잇지 않고, 앞에 `cd`를 붙이지 않는다.

| 하는 일 | 원본 (`.venv`, Python 3.10) | 올린 판 (`.venv312`, Python 3.12) |
|---|---|---|
| 서버 | `.\.venv\Scripts\python.exe manage.py runserver 8040` | `.\.venv312\Scripts\python.exe manage.py runserver 8040` |
| 테스트 | `.\.venv\Scripts\python.exe manage.py test tests --settings=tests.settings` | `.\.venv312\Scripts\python.exe manage.py test tests --settings=tests.settings` |
| 경고까지 보며 테스트 | — | `.\.venv312\Scripts\python.exe -Wa manage.py test tests --settings=tests.settings` |
| Django 점검 | `.\.venv\Scripts\python.exe manage.py check` | `.\.venv312\Scripts\python.exe manage.py check` |
| 빠진 마이그레이션 | — | `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` |
| 설치된 판 | `py -3.12 ..\setup\kituv.py pip list -p .venv` | `.\.venv312\Scripts\python.exe -m pip list` |

- 서버는 사람이 명령 창에서 켜고 끈다. 가상환경에 설치하기 전에는 서버를 끈다(Windows는 쓰는 파일이 잠긴다)
- 키트 Python 3.12: `..\.tools\python\cpython-3.12.16-*\python.exe`. 새 가상환경은 `.venv312`이다
- 실제 DB는 `bakerydemodb`, 백업은 저장소 밖 `..\bakerydemodb.before`다
- 테스트는 원본 DB 스냅샷(`tests/data/bakerydemodb.sqlite3`)의 임시 사본에 지금 판의 마이그레이션을 걸어 쓴다(`tests/runner.py`). 실제 DB는 건드리지 않는다
- 기대값 수집 `tests/capture_expected.py`는 원본 판에서 기능 고정 때 한 번만 돈다. 다시 돌리지 않는다

## 폴더 규칙
| 자리 | 내용 | Claude가 할 수 있는 일 |
|---|---|---|
| `notes/` | 요청 · 체크리스트 · 차이 분석 · 문제 · 판단 · 보고 | 묻지 않고 쓴다 |
| `tests/` | 기능 중심 테스트 | 기능 고정 단계에서만 쓴다. 기준점 태그 뒤로는 고치지 않는다 |
| `tests/expected/` | 원본이 실제로 낸 기대값 | **고치지 않는다.** 기능 고정 단계에서 원본 출력으로 한 번만 쓴다 |
| `harness/` | 검증 기준 `CONTRACT.md` | 사람이 확인하고 쓴다 |
| `bakerydemo/` | 앱 코드 · 설정 · 템플릿 · 마이그레이션 | 올리기 단계에서만, 고칠 때마다 묻는다 |
| `requirements*.txt` · `requirements/` | 의존성 | 묻고 고친다 |
| `.claude/` · `CLAUDE.md` | 권한 · 스킬 · 이 규칙 | 묻고 고친다 |
| `.venv/` · `..\setup\` · `..\.tools\` | 원본 가상환경 · 키트 | **건드리지 않는다**(설치 · 삭제 금지) |
| `bakerydemodb` | 실제 DB | 사람이 허락한 단계(실제 DB 올리기)에서만 바꾼다. 그 전에 백업한다 |

## 공통 규칙
- **목표 판으로 한 번에 올린다.** `.venv312`에 목표 판을 설치하고 테스트가 모두 통과할 때까지 고친다. 실패가 많아 원인을 가릴 수 없으면 멈추고 사람에게 알린다(판을 나눠 올릴지는 사람이 정한다)
- **테스트와 기대값은 고치지 않는다.** 테스트가 실패하면 테스트와 기대값은 그대로 두고, 무엇이 왜 깨졌는지 근거와 함께 보고하고 멈춘다. 테스트를 건너뛰게(skip) 하거나 지우지도 않는다
- 기대값은 원본(`legacy-start` · `.venv`)이 실제로 낸 출력에서만 꺼낸다. 새 판의 출력을 기대값으로 옮기지 않는다
- 원본 버그를 「고치는」 수정을 하지 않는다. 새 판이 원본 동작을 바꿨으면 멈추고 사람에게 묻는다
- 고칠 때는 `notes/problems.md`의 문제와 `notes/decisions.md`의 판단 안에서만 고친다. 테스트 데이터에 맞춘 분기나 상수를 넣지 않는다
- 패키지 설치 · 가상환경 만들기 · 실제 DB 변경은 실행 전에 묻는다
- **커밋과 태그는 사람이 한다.** `git commit` · `git tag` · `git push` · `git reset --hard` · `git clean`을 하지 않는다
- 이 폴더 밖(`..\bakerydemodb.before` 백업은 예외)에 파일을 만들지 않는다

## 보고 형식
1. 결론 한 줄
2. 표 하나: 항목 | 결과 | 근거(파일:줄 또는 실행한 명령과 출력)
3. 내가 판단할 것: 1~3줄
- 테스트 결과는 명령 출력의 요약 줄(예: `Ran 27 tests … OK`)을 그대로 붙인다
- 직접 확인하지 못한 것은 「추측」이라고 쓴다
