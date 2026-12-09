# 검증 기준 — bakerydemo를 Wagtail 8.1 · Django 6.0 · Python 3.12로 올린다

- 판을 올리기 전에 쓴 완료의 기준이다. 올리는 동안 이 문서의 「목표」 · 「완료 기준」 · 「변경 범위」를 바꾸지 않는다(바꿀 일이 생기면 사람이 정하고 `notes/decisions.md`에 까닭을 적는다)
- 근거 기록: 요청 `notes/request.md` · 지킬 기능 `notes/keep.md` · 차이 분석 `notes/gap.md` · 풀 문제 `notes/problems.md` · 판단 `notes/decisions.md`

## 기준점 (git 태그 — 사람이 단다)
| 태그 | 언제 | 무엇이 들어 있나 |
|---|---|---|
| `legacy-start` | 셋업 | 2022-04-11 원본 그대로 |
| `harness-ready` (이름은 사람이 정한다) | 3부 끝 | CLAUDE.md · `.claude/` · `harness/` · `notes/` |
| `tests-baseline` (이름은 사람이 정한다) | 4부 기능 고정 끝 | `tests/` · `tests/expected/` — **돌아올 기준점.** 이 태그 뒤로 `tests/`는 바뀌지 않는다 |

- `tests-baseline`을 달 때 사람이 할 일: ① `.\.venv\Scripts\python.exe manage.py test tests`의 `Ran N tests` 줄을 `notes/decisions.md`에 적는다(완료 기준 6의 비교 기준) ② `attrib +R tests\expected\* /S`로 기대값 파일을 읽기 전용으로 건다 ③ 기능 고정 중에 잠시 뺀 `tests/expected` deny 규칙을 되돌려 놓는다
- DB 기준점: 판을 올리기 전에 `Copy-Item bakerydemodb ..\bakerydemodb.before`(서버를 끄고). git은 가상환경과 DB를 되돌리지 않는다

## 목표 — 올리기가 끝나면 참이 되는 것
| 구성 | 지금 | 목표 |
|---|---|---|
| Python | 3.10.22 (`.venv`) | 3.12.x (`.venv312`, 키트 Python 3.12.16) |
| Django | 4.0.10 | 6.0.x |
| Wagtail | 2.16.3 | 8.1 |
| 원본 가상환경 `.venv` | 패키지 38개 = `../setup/lock-2022.txt` | **그대로** |

## 유지할 기능
`notes/keep.md`의 K01–K27이다. 4부에서 줄마다 테스트 하나(`test_k01_…`)가 붙는다. 「그대로」 = 원본(`legacy-start` · `.venv`)이 실제로 낸 결과이고, ⚠ 줄(K13 · K18 · K19 · K22)은 원본 버그를 지킨다.

| 묶음 | 줄 | 기대값의 출처 |
|---|---|---|
| 메뉴 · 공통 | K01–K07 | 원본 서버의 HTML에서 메뉴 글 · 순서 · 링크, footer · breadcrumb |
| 홈 · 블로그 | K08–K14 | 원본 출력의 제목 · 순서 · 태그 · 메시지 |
| 빵 · 매장 · 갤러리 | K15–K20 | 원본 출력의 개수 · Origin/Type · 영업시간 · 영업 상태(시각 고정) |
| 검색 · 문의 · 404 | K21–K25 | 원본 출력의 결과 · 순서 · 라벨 · 문구 · 감사 화면 |
| API · 데이터 | K26–K27 | 원본 `/api/v2/pages/` JSON, 페이지 31 · 이미지 37 |

## 완료 기준 — 사람이 명령 창에서 직접 돌리고 보는 것
| # | 명령 (modernize\bakerydemo) | 기대하는 결과 |
|---|---|---|
| 1 | `.\.venv312\Scripts\python.exe --version` | `Python 3.12.` 로 시작한다 |
| 2 | `.\.venv312\Scripts\python.exe -m pip show wagtail django` | wagtail `8.1` · Django `6.0.` |
| 3 | `.\.venv312\Scripts\python.exe -m pip check` | `No broken requirements found.` |
| 4 | `.\.venv312\Scripts\python.exe manage.py check` | `System check identified no issues` |
| 5 | `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` | `No changes detected` |
| 6 | `.\.venv312\Scripts\python.exe manage.py test tests` | `OK`이고, 테스트 수가 `tests-baseline`에서 `.\.venv\Scripts\python.exe manage.py test tests`로 센 수와 같다. `skipped`가 없다 |
| 7 | `git diff --stat tests-baseline -- tests` | 출력이 비어 있다(테스트 · 기대값이 기준점 그대로) |
| 8 | 새 서버(`.venv312` runserver 8040)에서 keep.md의 화면을 다시 본다 | K01–K27이 원본과 같다. K03(☰ 클릭)은 브라우저로 직접 본다 |
| 9 | 실제 DB를 올린 뒤 `manage.py shell`로 Page · Image 수, 검색어 · 일별 검색 수를 센다 | 페이지 31 · 이미지 37 · 검색어 5(chocolate · london · circus · bread · zzzzqq) · 일별 수 5 |
| 10 | `py check_setup.py --app modernize` (lab 폴더) | `원본 앱 Python 3.10.22 · 패키지 38개 = lock-2022.txt` 줄이 [통과] — 원본 가상환경이 그대로다 |
| 11 | `git log --oneline` · `git tag` · `git status` | 기준점 태그 셋과 올린 결과의 커밋이 있고, 남은 변경이 없다 |

- 6 · 9의 수는 Claude의 보고가 아니라 명령 출력으로 본다
- 지원 중단 경고(`-Wa`)는 완료 기준이 아니다. 남은 경고는 `notes/report.md`에 적는다

## 변경 범위
| 고쳐도 되는 파일 | 관련 문제 |
|---|---|
| `requirements.txt` · `requirements/base.txt` · `runtime.txt` | PR1 · PR3 |
| `bakerydemo/settings/*.py` · `bakerydemo/urls.py` | PR3 · PR4 · PR5 · PR7 |
| `bakerydemo/*/models.py` · `bakerydemo/base/blocks.py` · `bakerydemo/base/wagtail_hooks.py` · `bakerydemo/search/views.py` · `bakerydemo/base/templatetags/*.py` · `bakerydemo/base/management/commands/*.py` | PR4 · PR5 · PR6 · PR7 · PR8 |
| `bakerydemo/*/migrations/` — 옛 마이그레이션은 import 경로만, 새 마이그레이션은 추가만 | PR4 · PR8 · PR9 |
| `bakerydemo/templates/includes/head.html` · `bakerydemo/static/`의 FontAwesome 파일 추가 | PR2 |
| `CLAUDE.md`의 「실행 명령」 · `notes/` | 기록 |

| 고치면 안 되는 파일 | 까닭 |
|---|---|
| `tests/` · `tests/expected/` (`tests-baseline` 뒤) | 기능의 기준이다 |
| `.venv/` · `../setup/` · `../.tools/` | 원본과 키트다 |
| `harness/CONTRACT.md` (`harness-ready` 뒤) | 완료 기준을 올리는 도중에 바꾸지 않는다 |
| `requirements/production.txt` | decisions: 이번 범위 밖 |
| `bakerydemo/static/js/` (jQuery · bootstrap.js) · head.html 밖의 템플릿 | decisions F1 · 화면이 같아야 한다 |
| ⚠ 원본 버그를 만드는 로직: `BlogIndexPage.get_posts` · `get_child_tags`, `LocationPage.is_open`, `locations/choices.py`, 검색 결과 라벨 분기 | 원본 동작을 지킨다(import 줄 변경은 괜찮다) |
