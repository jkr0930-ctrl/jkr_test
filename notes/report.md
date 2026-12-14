# 전후 비교 보고 — Wagtail 8.1 · Django 6.0 · Python 3.12로 올린 결과

- 2026-12-14 작성. 고치지 않고 확인만 한 보고다. 근거는 줄마다 내가 실행한 명령과 출력이다(명령은 `modernize\bakerydemo`에서 실행).
- 원본 = 태그 `legacy-start` · 가상환경 `.venv` · 원본 기록 `tests/expected/` · DB 기준점 `..\bakerydemodb.before`(2026-12-09). 지금 = 작업 폴더(커밋 전) · `.venv312` · 올린 실제 DB `bakerydemodb`.
- 받아들일지는 사람이 정한다. 달라진 줄은 「유저가 보는 결과가 달라졌나」를 표시했다.

**결론: 완료 조건 넷 중 셋(판 · 유저 기능 · API와 데이터)이 참이다. 「커밋」은 사람이 할 일이라 아직 거짓이다.** 유저가 보는 결과가 달라진 곳은 검색 결과 두 줄(Bagel · Bazin)뿐이고, 둘 다 원본 검색 색인 버그가 새 판에서 고쳐진 것이며 사람이 받아들이기로 정했다(`notes/decisions.md`).

## 1. 판

| 항목 | 원본 | 지금 | 근거 (명령 → 출력) | 같나 |
|---|---|---|---|---|
| Python | 3.10.22 | 3.12.16 | `.\.venv312\Scripts\python.exe --version` → `Python 3.12.16` | 목표 달성 |
| Wagtail | 2.16.3 | 8.1.1 | `.\.venv312\Scripts\python.exe -m pip show wagtail django` → `Name: wagtail Version: 8.1.1` | 목표 달성 |
| Django | 4.0.10 | 6.0.11 | 같은 명령 → `Name: Django Version: 6.0.11` | 목표 달성 |
| 의존성 | — | 깨진 것 없음 | `-m pip check` → `No broken requirements found.` | — |
| Django 점검 | — | 문제 없음 | `manage.py check` → `System check identified no issues (0 silenced).` | — |
| 빠진 마이그레이션 | — | 없음 | `manage.py makemigrations --check --dry-run` → `No changes detected` | — |
| 원본 가상환경 `.venv` | 패키지 38개 = lock-2022 | 그대로 | `py -3.13 check_setup.py`(lab 폴더) → `[통과] modernize · 원본 앱 Python 3.10.22 · 패키지 38개 = lock-2022.txt` | 같다 |

## 2. 기능 중심 테스트

| 항목 | 원본 (`tests-baseline`) | 지금 | 근거 | 같나 |
|---|---|---|---|---|
| 결과 | `Ran 27 tests … OK` (decisions.md 기준점 테스트 수) | `Ran 27 tests in 3.188s` · `OK` | `.\.venv312\Scripts\python.exe manage.py test tests --settings=tests.settings` | 같다 |
| 테스트 수 | 27 | 27 (`test_k01` ~ `test_k27`, 줄마다 `... ok` 27줄) | 같은 명령에 `-v 2` | 줄지 않았다 |
| 건너뛴 테스트 | 0 | 0 (`skipped` 줄 0) | 같은 명령에 `-v 2` | 같다 |
| 테스트 코드 | — | 그대로 | `git diff --stat tests-baseline -- tests` → `tests/expected/features.json` 한 파일만 | 같다(`test_features.py` 등 변경 없음) |
| 기대값 | 원본 출력 | **두 줄 뺌** | 같은 명령 → `tests/expected/features.json | 21 +++++-----` — K05 · K21 bread에서 Bagel, K21 akranes에서 Bazin, 파일 안 `_changes` 두 줄 | **다르다 — 사람이 정함** |

- 완료 기준 7(「출력이 비어 있다」)은 위 두 변경만큼 어긋난다. 두 변경 모두 `notes/decisions.md`에 까닭과 함께 있다(2026-12-09 Bagel, 2026-12-14 Bazin).

## 3. 화면 — keep.md 줄마다

테스트는 원본 DB 스냅샷에 지금 판의 마이그레이션을 걸어 화면 HTML을 원본 기대값과 견준다(`tests/runner.py`). 아래 「테스트」 칸은 2절 명령의 결과다. 「실제 DB 화면」 칸은 올린 실제 DB로 `.venv312` 서버(127.0.0.1:8040)를 띄우고 `Invoke-WebRequest`로 연 결과다.

| 줄 | 기능 | 테스트 | 실제 DB 화면 | 유저가 보는 결과가 달라졌나 |
|---|---|---|---|---|
| K01 | 위 메뉴 여섯 개 · 순서 · 링크 | `test_k01_menu_items_in_order ... ok` | `/` 200 | 아니다 |
| K02 | 메뉴 강조 | `test_k02 ... ok` | — | 아니다 |
| K03 | ☰ 메뉴 펼침 · 접힘 | `test_k03_mobile_menu_toggle ... ok`(단추 · collapse · JS 200까지) | 사람이 브라우저로 확인(2026-12-14): 창을 768px 아래로 좁히면 ☰가 나타나고, 누르면 메뉴가 펼쳐지고 다시 누르면 접힌다. CSS · JS 11개 200, `bootstrap.min.css`의 `@media (min-width:768px){.navbar-toggle{display:none}}` 원본 그대로 | 아니다 |
| K04 | 로고 → 홈 | `test_k04 ... ok` | `/` 200 | 아니다 |
| K05 | 헤더 검색 bread | `test_k05 ... ok`(Bagel 뺀 기대값) | 사람이 브라우저로 확인(2026-12-14): 헤더 「Search the site」 칸에 bread + Enter → 검색 결과가 뜬다. 서버 로그 `GET /search?q=bread` 301 → `GET /search/?q=bread` 200 | **그렇다 — Bagel이 빠짐(사람이 받아들임)** |
| K06 | breadcrumb | `test_k06 ... ok` | `/locations/akranes/` 200 | 아니다 |
| K07 | footer 문구 · 아이콘 셋 | `test_k07 ... ok` | — | 아니다(FontAwesome은 앱 정적 파일로 옮김, decisions PR2) |
| K08 | 홈 제목 · hero · 섹션 | `test_k08 ... ok` | `/` 200 「Home」 | 아니다 |
| K09 | 블로그 6개 최신순 | `test_k09 ... ok` | `/blog/` 200 | 아니다 |
| K10 | 블로그 카드 | `test_k10 ... ok` | `/blog/` 200 | 아니다 |
| K11 | 태그 여덟 개 | `test_k11 ... ok` | — | 아니다 |
| K12 | 태그 거르기 | `test_k12 ... ok` | — | 아니다 |
| K13 ⚠ | 태그 목록 트리 순서(원본 버그) | `test_k13_tag_list_order_preserved ... ok` | — | 아니다(버그 그대로 지킴) |
| K14 | 없는 태그 메시지 | `test_k14 ... ok` | — | 아니다 |
| K15 | 빵 11개 · Origin · Type | `test_k15 ... ok` | `/breads/` 200 · `/breads/bazin/` 200 | 아니다 |
| K16 | 매장 6개 이름순 | `test_k16 ... ok` | `/locations/` 200 | 아니다 |
| K17 | 영업시간 | `test_k17 ... ok` | `/locations/akranes/` 200 | 아니다 |
| K18 ⚠ | 영업 상태(지역 시각) | `test_k18_open_status ... ok`(시각 고정) | — | 아니다(버그 그대로 지킴) |
| K19 ⚠ | 화 · 목 closed 버그 | `test_k19_tuesday_thursday_closed_bug ... ok`(시각 고정) | — | 아니다(버그 그대로 지킴) |
| K20 | 갤러리 11장 | `test_k20 ... ok` | `/gallery/` 200 | 아니다 |
| K21 | 검색 결과 · 라벨 · 링크 | `test_k21 ... ok`(Bagel · Bazin 뺀 기대값) | `/search/?q=bread` → black-bread · bread-circuses · icelandic-baking · joy-baking-soda · sliced-bread, `/search/?q=akranes` → `/locations/akranes/` | **그렇다 — Bagel · Bazin이 빠짐(사람이 받아들임)** |
| K22 ⚠ | 빵 라벨 「Bread」(콜론 없음) | `test_k22 ... ok` | — | 아니다 |
| K23 | 빈 검색 · 결과 없음 문구 | `test_k23 ... ok` | — | 아니다 |
| K24 | 문의 폼 → 감사 화면 | `test_k24 ... ok` | `/contact-us/` 200 | 아니다 |
| K25 | 404 화면 | `test_k25 ... ok` | `/no-such-page/` 404 | 아니다 |
| K26 | `/api/v2/pages/` | `test_k26 ... ok` | `meta.total_count=30` · `items=20` | 아니다 |
| K27 | 페이지 31 · 이미지 37 | `test_k27 ... ok` | 4절 | 아니다 |

- 그 밖에 실제 DB 화면에서 연 곳: `/blog/bread-circuses/` 200 · `/about/` 200 · `/admin/login/` 200(「Sign in - Wagtail」, 관리 화면은 기동만 보면 된다).

## 4. 데이터 — 실제 DB

올린 순서: 원본 서버를 끔 → 오늘 오전 셋업이 다시 만든 DB를 `lab\backup-bakerydemo-20261214\bakerydemodb.reset-20261214`로 보관 → **DB 기준점 `..\bakerydemodb.before`(2026-12-09)로 실제 DB를 되돌림** → 검색 기록을 빼 둠(`lab\backup-bakerydemo-20261214\search-before-upgrade.json`) → `.venv312`로 `migrate`(미적용 0) → 검색 기록을 `search_promotions`에 다시 넣음 → `update_index` · `rebuild_references_index`. 같은 순서를 먼저 복사본 DB로 해 봤다.

| 항목 | 올리기 전 (`..\bakerydemodb.before`) | 올린 뒤 (`bakerydemodb`) | 근거 | 같나 |
|---|---|---|---|---|
| 페이지 | 31 | 31 | 전: sqlite3 `count(*) wagtailcore_page` / 뒤: `Page.objects.count()` | 같다 |
| 이미지 | 37 | 37 | `wagtailimages_image` / `Image.objects.count()` | 같다 |
| 검색어 | 5 (bread · chocolate · circus · london · zzzzqq) | 5 (같은 다섯) | `wagtailsearch_query` / `search_promotions.Query` | 같다 |
| 일별 검색 수 | 5 | 5 | `wagtailsearch_querydailyhits` / `QueryDailyHits` | 같다 |
| 문의 제출 | 2 | 2 | `wagtailforms_formsubmission` / `FormSubmission` | 같다 |
| 검색 색인 | 72 | 72 | `update_index` → `default: indexed 72 objects` | 같다 |
| 참조 색인 | — | 103 | `rebuild_references_index` → `Indexed 103 objects` | 새로 만듦 |
| 이미지 렌디션(썸네일) | 57 (gap.md) | 57 | `wagtail_update_image_renditions --purge-only` 뒤 서버를 다시 켜고 화면 11곳을 열어 다시 만듦 → `Rendition.objects.count()` 57, 화면 이미지 53개 중 404 0 | 같다 |

- 렌디션: 기준점 DB(12-09)의 렌디션 행이 가리키던 썸네일 파일이 오늘 오전 셋업(`bootstrap.py data --force`)이 media 폴더를 다시 만들 때 사라져, 올린 직후 화면 이미지가 404였다(사람이 브라우저로 보고 알림). 렌디션은 원본 이미지(37장, 모두 있음)에서 다시 만드는 캐시라 행을 지우고 다시 만들었다. 켜 둔 서버가 옛 렌디션을 메모리 캐시(LocMemCache)에 들고 있어 서버를 다시 켜야 했다.

- `migrate`가 옛 검색 기록을 0건으로 만들었다(`after migrate: {'queries': 0, 'daily_hits': 0}`). 빼 둔 기록을 다시 넣어 5 · 5가 됐다(decisions PR9).

## 5. 커밋

| 항목 | 지금 | 근거 | 완료 기준 |
|---|---|---|---|
| 기준점 태그 | `legacy-start` · `harness-ready` · `tests-baseline` | `git tag` | 있다 |
| 올린 결과 커밋 | **없다** | `git status --short` → 28줄(수정 24 · 새 파일 4: 마이그레이션 2 · `static/wagtailfontawesome/` · `notes/analysis.md`) + 이 보고 | **아직 아니다 — 사람이 커밋한다** |
| 바뀐 파일의 범위 | CONTRACT 「변경 범위」 안 | `git status`의 파일이 requirements · settings · urls · models · blocks · wagtail_hooks · templatetags · management · migrations · search/views · head.html · static FontAwesome · notes · `tests/expected`(사람이 정함)뿐 | 맞다 |

## 남은 경고 · 알아 둘 것

- 지원 중단 경고(`-Wa`)는 완료 기준이 아니다. 이번 확인에서는 테스트 출력에 `Warning`이 든 줄이 1줄 있었다(`.env` 파일이 없다는 django-dotenv 경고, 원본에도 있다). `-Wa`로 따로 세지는 않았다.
- lab 폴더 셋업 점검(`py -3.13 check_setup.py`)의 modernize 실패 4줄(원본 앱 `manage.py check` · 원본 앱 서버 · git 바뀐 파일 28개 · OS 변경 pip 캐시)은 **원본 판 그대로**를 보는 셋업 점검이라, 코드를 올린 지금은 실패가 맞다(원본 `.venv`로는 새 코드가 뜨지 않는다). pip 캐시 selfcheck는 이 작업 전부터 있던 실패다.
- 원본 판 서버(`.venv`)는 올린 실제 DB로는 뜨지 않는다. 원본을 다시 보려면 `..\bakerydemodb.before`를 복사해 쓴다.

## 확인하지 못한 것 — 사람이 직접 볼 방법

| 줄 | 볼 방법 |
|---|---|
| 화면 모양 전체 | 같은 서버에서 keep.md 화면을 원본 스크린숏(있다면)과 견준다. 원본은 `..\bakerydemodb.before` 복사본으로 `.venv` 서버를 띄워 본다 |
| 지원 중단 경고 | `.\.venv312\Scripts\python.exe -Wa manage.py test tests --settings=tests.settings`의 경고 줄을 센다 |

## 사람이 판단할 것

1. 검색 결과에서 Bagel · Bazin이 빠진 것(K05 · K21)을 받아들인 판단을 그대로 둔다 — 이미 `decisions.md`에 있다.
2. 올린 결과를 커밋하고 태그를 단다(예: `git add -A` → `git commit -m "Wagtail 8.1 · Django 6.0 · Python 3.12로 올림"` → `git tag upgraded`).
3. 위 「확인하지 못한 것」을 브라우저로 본다.
