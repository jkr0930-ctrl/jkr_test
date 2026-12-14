# 내가 내린 판단 — 한 줄에 하나, 까닭과 함께

| 날짜 | 문제 | 판단 | 까닭 |
|---|---|---|---|
| 2026-12-09 | PR2 wagtailfontawesome | 1.2.1로 먼저 올려 보고, 안 되면 패키지를 빼고 FontAwesome CSS · 글꼴을 앱 정적 파일(`bakerydemo/static/`)로 옮긴다 | footer 아이콘 셋과 breadcrumb 홈 아이콘(K06 · K07)을 지켜야 한다. 아이콘 포기는 기능이 깨진다 |
| 2026-12-09 | PR3 django-debug-toolbar | 이번 범위에서 뺀다(requirements · INSTALLED_APPS · MIDDLEWARE · urls.py) | 유저 기능과 무관한 개발 도구다. Django 6을 지원하는 9.0.0은 공개된 지 이틀(2026-12-07)밖에 안 됐다 |
| 2026-12-09 | PR5 wagtail.contrib.modeladmin | snippet ViewSet(Wagtail 본체 기능)으로 바꾼다 | 외부 패키지를 늘리지 않는다. 관리 화면은 범위 밖이니 기동이 되고 메뉴가 있으면 된다 |
| 2026-12-09 | PR9 검색 기록 | 「DB 데이터 그대로」에 넣는다. 올리기 전에 검색어 · 일별 수를 빼 두었다가 search_promotions 테이블에 다시 넣는다 | 한 번에 올리면 5.x의 옮기는 명령을 거치지 않아 사라질 수 있다 |
| 2026-12-09 | gap F1 jQuery 1.12.4 · bootstrap.js 3.3.7 | 이번에는 바꾸지 않는다 | 판 올리기로 깨지지 않는다(정적 파일). 바꾸면 ☰ 메뉴(K03) 화면이 달라질 위험이 있다. 별도 과제로 남긴다 |
| 2026-12-09 | gap P8 requirements/production.txt | 이번 범위에서 뺀다(파일은 그대로 둔다) | 셋업이 설치하지 않은 운영 배포용이고, 로컬 유저 기능과 무관하다 |
| 2026-12-09 | 원본 버그(K13 · K18 · K19 · K22) | 고치지 않고 지킨다 | 기능 중심 테스트는 「옳은 동작」이 아니라 「지금 동작」을 고정한다 |
| 2026-12-09 | 문의 제출 데이터 | K24를 확인하며 실제 DB에 넣은 문의 1건(FormSubmission 1 → 2)은 그대로 둔다 | 페이지 · 이미지 수(K27)와 무관하다 |
| 2026-12-09 | 테스트 데이터 | fixture(bakerydemo.json) 대신 원본 DB 스냅샷 `tests/data/bakerydemodb.sqlite3`를 쓰고, 테스트마다 임시 사본에 지금 판의 마이그레이션을 건다(`tests/runner.py`) | fixture에 Wagtail 6.0에서 없어진 모델(wagtailsearch.query 등)이 있어 새 판에서 데이터를 넣지 못한다. 스냅샷은 실제 DB를 올리는 길과 같다 |
| 2026-12-09 | CONTRACT 완료 기준 6의 명령 | CONTRACT는 고치지 않고, 6번의 테스트 명령은 `--settings=tests.settings`를 붙여 읽는다(CLAUDE.md 「실행 명령」과 같다) | harness-ready 뒤로 CONTRACT를 바꾸지 않기로 했다. 테스트 전용 설정이 스냅샷 러너를 켠다 |
| 2026-12-09 | 일부러 깨 보기 결과 · K05 보강 | 27줄 모두 넣은 버그를 잡았다(FAIL). K05가 헤더 폼의 action(`/search`)을 확인하지 않는 빈틈은 보강하지 않고 둔다 | 사람이 정함. 폼 주소가 바뀌면 K05 테스트가 잡지 못하므로, 올린 뒤 화면 확인(완료 기준 8)에서 헤더 검색창을 직접 써 본다 |
| 2026-12-09 | 원격 저장소 | 산출물은 https://github.com/eunhye8143/bakerydemo-modernize 에 올린다(오전 모듈 실습 저장소 eunhye8143/test 와 따로) | 두 실습의 기록과 태그가 섞이지 않게 |
| 2026-12-09 | 기준점 테스트 수 | `.\.venv\Scripts\python.exe manage.py test tests --settings=tests.settings` → `Ran 27 tests … OK` (원본 판, skipped 없음) | 완료 기준 6의 비교 기준 |
| 2026-12-09 | 검색 bread에서 Bagel이 빠짐 (K05 · K21) | 새 동작을 받아들인다. `tests/expected/features.json`의 K05 · K21에서 Bagel 줄만 뺐다(파일 안 `_changes`에 기록). 완료 기준 7의 `git diff tests-baseline -- tests`에는 이 변경만 나와야 한다 | 원본 Bagel은 Wagtail 2.16 SQLite 검색의 색인 누수 버그(이미지 39 「Rye Bread」 → 페이지 39 「Bagel」)로 걸리던 것이고 Wagtail 5.0이 고쳤다. 재현하려면 알려진 버그를 일부러 심어야 한다 — notes/analysis.md A1 |
| 2026-12-14 | 검색 akranes에서 Bazin이 빠짐 (K21) | 새 동작을 받아들인다. `tests/expected/features.json`의 K21 akranes에서 Bazin 줄만 뺐다(`_changes`에 기록). 완료 기준 7의 `git diff tests-baseline -- tests`에는 Bagel · Bazin 두 변경만 나와야 한다 | Bagel과 같은 Wagtail 2.16 SQLite 색인 누수 버그다. 원본 스냅샷의 색인에 이미지 49 「Akranes」(wagtailimages.image) 행이 있고, 옛 검색이 object_id만 보고 페이지 49 「Bazin」(breads.breadpage)으로 이었다. Bazin 본문에는 akranes가 없다. 사람이 정함 |
