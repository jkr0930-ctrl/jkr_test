# 풀 문제 — notes/gap.md에서 고른 것 (초안)

기준: **올리기를 막는 줄**과 **notes/keep.md의 기능을 깨뜨릴 수 있는 줄**만 문제로 올렸다.
명령은 modernize\bakerydemo의 명령 창 기준이고, `.venv312`는 4부에서 새로 만들 가상환경이다.
「판단 필요」는 풀 방법을 내가 정해야 하는 문제다.

## 함께 풀어야 하는 묶음
- **묶음 A (기동)**: PR1–PR6. 하나라도 남으면 `manage.py`가 뜨지 않으므로 한 번에 푼다
- **묶음 B (검색)**: PR7은 PR8 · PR10 뒤에 색인을 다시 만들어야 완료를 확인할 수 있다
- **묶음 C (데이터)**: PR9 · PR10은 같은 마이그레이션에서 일어난다. 복사본 DB로 먼저 해 본다

---

### PR1 의존성이 2022년 판에 묶여 있다 — 막음 · 묶음 A
- **문제**: wagtail `<2.17`, Django `<4.1`로 묶여 있다. Wagtail 8.1이 요구하는 modelcluster · taggit · treebeard · DRF · django-filter · draftjs_exporter · bs4 · Willow · Pillow는 지금 판보다 높아야 한다. django-dotenv가 Django 6에서 도는지는 모른다
- **근거**: gap P1 · P2 · P3 · P4 · P7 — `requirements/base.txt:2-6`, Wagtail 8.1 pyproject
- **완료 상태**: `.venv312`가 Python 3.12.x이고, Wagtail 8.1 · Django 6.0.x가 설치되어 있고, 의존성 충돌이 없다
- **확인 방법**: `.\.venv312\Scripts\python.exe --version` · `.\.venv312\Scripts\python.exe -m pip show wagtail django` · `.\.venv312\Scripts\python.exe -m pip check`

### PR2 wagtailfontawesome가 새 판에서 깨진다 — 막음 · 묶음 A · 판단 필요
- **문제**: 1.1.4가 `wagtail.core`와 `pkg_resources`를 import하고, Django 6에서 없어진 인자 없는 `format_html()`을 부른다. 모든 화면의 head가 이 태그를 부르므로 화면 전부가 깨질 수 있다. 빼면 footer 아이콘 셋과 breadcrumb의 홈 아이콘이 사라진다
- **근거**: gap P5 · T1 · F3 — `.venv/Lib/site-packages/wagtailfontawesome/wagtail_hooks.py:2,11-13`, `templatetags/*.py:42-47`, `templates/includes/head.html:30-31`
- **풀 방법(내가 정함)**: ① 1.2.1로 올려 보기 ② 패키지를 빼고 FontAwesome CSS를 앱 정적 파일로 두기 ③ 아이콘 포기(K07이 깨지므로 비권장)
- **완료 상태**: 모든 화면이 200으로 뜨고, footer의 아이콘 셋과 breadcrumb의 홈 아이콘이 원본처럼 보인다(K06 · K07)
- **확인 방법**: 새 서버에서 `/`와 `/locations/akranes/`를 열어 아이콘이 보이는지 본다. 페이지가 가리키는 FontAwesome CSS 주소가 200인지 본다

### PR3 debug-toolbar가 Django 6을 지원하지 않는 판에 묶여 있다 — 막음 · 묶음 A · 판단 필요
- **문제**: `django-debug-toolbar>=3.2,<4`(3.8.1, Django 4.1까지)가 `MIDDLEWARE` 맨 앞과 `urls.py`에 있어서 모든 요청을 거친다
- **근거**: gap P6 — `requirements/base.txt:6`, `settings/base.py:66,78`, `urls.py:5,24`
- **풀 방법(내가 정함)**: ① Django 6을 지원하는 판(9.0.0)으로 올리기 ② 이번 범위에서 빼기
- **완료 상태**: `manage.py check`가 통과하고, 유저 화면이 모두 200으로 뜬다
- **확인 방법**: `.\.venv312\Scripts\python.exe manage.py check`, 새 서버에서 `/` 열기

### PR4 `wagtail.core` 경로가 코드 · 마이그레이션 · 설정에 남아 있다 — 막음 · 묶음 A
- **문제**: `wagtail.core`는 Wagtail 5.0에서 모듈째 없어졌다. 앱 코드 9곳, 옛 마이그레이션 8개, `INSTALLED_APPS`에 남아 있다
- **근거**: gap C1 · C2 · C3 — `base/blocks.py:3`, `search/views.py:5`, `urls.py:9`, `settings/base.py:60`, `*/migrations/0001_initial.py` 외
- **완료 상태**: 저장소의 `.py` 파일(마이그레이션 포함)에 `wagtail.core`가 0건이다
- **확인 방법**: `git grep -n "wagtail.core" -- "*.py"`의 결과가 비어 있다(지금은 18개 파일에 50건). `.\.venv312\Scripts\python.exe manage.py check`

### PR5 `wagtail.contrib.modeladmin`이 없어져 기동이 막힌다 — 막음 · 묶음 A · 판단 필요
- **문제**: 6.0에서 없어진 modeladmin을 설정과 `wagtail_hooks.py`가 import한다. 관리 화면은 범위 밖이지만 앱이 뜨지 않는다
- **근거**: gap C3 · C4 — `settings/base.py:57`, `base/wagtail_hooks.py:1-2,71-72`
- **풀 방법(내가 정함)**: ① 외부 패키지 `wagtail-modeladmin` ② snippet ViewSet으로 바꾸기
- **완료 상태**: 앱이 뜨고, `/admin/`이 로그인 화면을 낸다(기능 검증은 범위 밖)
- **확인 방법**: `manage.py check`, 새 서버에서 `/admin/` 열기

### PR6 없어진 관리 화면 Panel 클래스 — 막음 · 묶음 A
- **문제**: `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel`은 5.0에서 없어졌다. import가 실패하면 모델을 읽지 못한다
- **근거**: gap C5 — `base/models.py:8-19`, `blog/models.py:13-18`, `breads/models.py:7-14`, `locations/models.py:10-13`
- **완료 상태**: 세 클래스의 사용이 0건이고 모델이 읽힌다
- **확인 방법**: `git grep -nE "StreamFieldPanel|ImageChooserPanel|SnippetChooserPanel"`의 결과가 비어 있다. `manage.py check`

### PR7 검색 화면이 깨진다 — 막음 · 깨짐 · 묶음 B
- **문제**: `from wagtail.search.models import Query`가 6.0에서 없어져 `/search/`가 통째로 깨진다. 검색 백엔드는 8.x에서 `modelsearch` 기반으로 바뀌었고 `INDEX` → `INDEX_PREFIX`로 바뀌었다. 결과의 개수와 순서가 달라질 수 있다. 올린 뒤에는 색인을 다시 만들어야 한다
- **근거**: gap C6 · C7 · D5 — `search/views.py:6,38-41`, `settings/base.py:179-184`
- **완료 상태**: K05 · K21 · K22 · K23이 원본과 같다 — `/search/?q=bread`의 결과 6개가 같은 순서(Bread Bagel → Bread Black bread → Blog post 4개)이고, 빈 검색과 결과 없는 검색의 문구가 같다
- **확인 방법**: 새 서버에서 `/search/?q=bread` · `/search/` · `/search/?q=zzzzqq`를 열고, 헤더 검색창에서 Enter를 쳐 본다. 4부의 기능 중심 테스트

### PR8 StreamField 본문이 텍스트에서 JSON으로 바뀐다 — 깨짐 · 묶음 B · C
- **문제**: 본문 필드 7곳에 `use_json_field`가 없다. 올리면 마이그레이션이 DB의 본문을 JSON으로 바꾼다. 변환이 어긋나면 홈과 상세의 본문, 문의 화면의 본문이 달라진다
- **근거**: gap C8 · D2 — `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:529`, `locations/models.py:361`
- **완료 상태**: 빠진 마이그레이션이 없고, 실제 DB로 띄운 홈 · 블로그 글 · 빵 · 매장 · 문의 화면의 본문 글이 원본과 같다
- **확인 방법**: `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run`, 새 서버에서 `/`, `/blog/icelandic-baking/` · `/breads/anadama-bread/` · `/locations/akranes/` 같은 상세 화면을 원본과 나란히 본다(4부 테스트)

### PR9 올리면서 검색 기록이 지워질 수 있다 — 깨짐 · 묶음 C · 판단 필요
- **문제**: `wagtailsearch_query` 5건과 `wagtailsearch_querydailyhits` 5건이 6.0에서 옛 테이블과 함께 없어진다. 옮기는 명령(`copy_daily_hits_from_wagtailsearch`)은 5.x에서 부른다. 한 번에 올리면 그 판을 건너뛴다
- **근거**: gap D1 — DB 표 수, Wagtail 5.0 · 6.0 릴리스 노트
- **풀 방법(내가 정함)**: 「DB 데이터 그대로」에 검색 기록을 넣을지 정한다. 넣는다면 올리기 전에 빼 두었다가 `search_promotions` 테이블에 다시 넣는다
- **완료 상태**: (넣기로 하면) 올린 뒤 검색어 5개(chocolate · london · circus · bread · zzzzqq)와 일별 수 5건이 있다
- **확인 방법**: 올리기 전과 후에 `manage.py shell`로 두 테이블의 수와 검색어 목록을 세어 견준다

### PR10 2.16 DB를 8.1로 한 번에 마이그레이션할 수 있는지 모른다 — 깨짐 · 묶음 C
- **문제**: Wagtail은 「한 판씩」 올리라고 권한다. 중간 판의 데이터 마이그레이션을 건너뛰면 데이터가 어긋날 수 있다(리비전 0건이라 그쪽 위험은 작다)
- **근거**: gap D4 · D3 — Upgrading Wagtail 지원 표의 권고
- **완료 상태**: 복사본 DB에서 `migrate`가 에러 없이 끝나고, 페이지 31 · 이미지 37이 그대로다(K27). 그다음에 실제 DB에도 같은 결과
- **확인 방법**: `Copy-Item bakerydemodb ..\bakerydemodb.before` 뒤 `.\.venv312\Scripts\python.exe manage.py migrate`, 이어서 `manage.py shell`로 Page · Image 수를 센다

### PR11 원본 버그가 「고쳐져」 동작이 달라질 수 있다 — 깨짐
- **문제**: 지킬 원본 동작 셋 — 태그 목록이 트리 순서(K13), 영업 상태를 서버 지역 시각으로 판단(K18), 화요일 · 목요일은 늘 closed(K19). 새 판의 기본 정렬이 바뀌거나 수정 중에 「고쳐 주는」 변경이 끼면 달라진다
- **근거**: gap C11 · C12 — `blog/models.py:206-210`, `locations/models.py:404-416`, `locations/choices.py:4,6`
- **완료 상태**: `/blog/tags/yeast/`가 Tracking Wild Yeast → Bread and Circuses → The Joy of (Baking) Soda이고, 시각을 고정한 테스트에서 월요일 영업시간 안은 open, 화요일 영업시간 안은 closed다
- **확인 방법**: 새 서버에서 `/blog/tags/yeast/` · `/blog/tags/fermentation/`을 열어 본다. 4부의 시각 고정 테스트. `git diff legacy-start -- bakerydemo/blog/models.py bakerydemo/locations/`에 로직 변경이 없다

### PR12 문의 폼의 렌더링이 달라질 수 있다 — 깨짐
- **문제**: Django 5.0부터 폼을 div 방식으로 그리고 위젯 속성도 바뀌었다. 3.0부터는 받는/보내는 주소를 검증한다. 보이는 필드나 라벨, 감사 화면이 달라질 수 있다
- **근거**: gap T2 · C14 — `templates/base/form_page.html:37-48`, `base/models.py:342-367`
- **완료 상태**: `/contact-us/`에 Subject · Your Name · Your Email · Purpose(Comment/Question/Feedback) · Body가 같은 라벨로 있고, 보내면 「Thanks! We've received your message…」 감사 화면이 뜬다(K24)
- **확인 방법**: 새 서버에서 폼을 채워 보낸다. 4부 테스트

---

## 올리지 않은 줄
| gap 줄 | 이유 |
|---|---|
| P8 production.txt의 낡은 판 | 셋업이 설치하지 않은 운영 배포용 파일이고, 로컬 기능에 영향이 없다. 범위에 넣을지는 decisions.md에서 정한다 |
| P9 runtime.txt | Heroku용 표기라 기능에 영향이 없다(PR1을 풀 때 함께 바꿔도 된다) |
| C9 USE_L10N | 지금 값이 True라 날짜 · 시간 표기가 바뀌지 않을 것으로 본다. 바뀌면 K10 · K17 테스트가 잡는다 |
| C10 DEFAULT_AUTO_FIELD | 이미 AutoField로 정해 두어서 Django 6의 기본값 변경과 무관하다 |
| C13 `@route` | 8.1에서도 동작한다. 깨지면 K12 · K14 테스트가 잡는다 |
| T3 `{% image %}` | JPEG만 써서 형식 변환과 무관하다. 렌디션 URL은 테스트가 고정하지 않는다 |
| T4 wagtailuserbar | 바뀐 훅을 쓰지 않는다 |
| T5 검색 라벨 분기 | 코드가 바뀌지 않는다. PR7의 확인(K22)에 포함된다 |
| F1 지원 끝난 jQuery · bootstrap.js | 판 올리기로 깨지지 않는다(정적 파일). 바꾸면 K03이 달라질 위험이 있어 이번에는 두고 decisions.md에 남긴다 |
| F2 html5shiv · respond | 요즘 브라우저는 읽지 않는다 |
| F4 search_box.html의 glyphicon | 쓰이지 않는 템플릿이다(추측) |
| D6 rebuild_references_index | 관리 화면 기능이라 범위 밖이다(올린 뒤 돌려 두면 된다) |
| D7 API v2 | 8.1에서 바뀐 것 없이 지원된다. K26 테스트가 지킨다 |
| D8 사이트맵의 locale | locale이 en 하나뿐이다 |
