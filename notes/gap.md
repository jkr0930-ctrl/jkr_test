# 차이 분석 — 지금(Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22) → 목표(Wagtail 8.1 · Django 6.0 · Python 3.12)

작성 2026-12-09. 아무것도 고치거나 설치하지 않고 찾기만 했다.
- 구분: **막음** = 이것을 풀지 않으면 목표 판에서 설치나 기동이 안 된다 / **깨짐** = 기동은 되지만 notes/keep.md의 기능이 달라질 수 있다 / **주의** = 지금은 문제없지만 판단이나 후속 작업이 필요하다
- 확인 수준: **확인** = 파일, 명령 출력, 공식 문서로 직접 봤다 / **추측** = 직접 확인하지 못했다
- 설치 판은 `py -3.12 ..\setup\kituv.py pip list -p .venv`로 봤다. 목표 판 조합은 `kituv.py pip compile --python-version 3.12`로 풀어만 봤다(설치 안 함)

## 근거로 쓴 공식 문서
- [W-up] Wagtail 「Upgrading Wagtail」 지원 표 — https://docs.wagtail.org/en/stable/releases/upgrading.html
- [W3] [W4] [W5] [W6] [W8] [W81] Wagtail 릴리스 노트 3.0 · 4.0 · 5.0 · 6.0 · 8.0 · 8.1 — https://docs.wagtail.org/en/stable/releases/
- [W81-pyproject] https://github.com/wagtail/wagtail/blob/v8.1/pyproject.toml
- [D50] [D51] [D60] Django 5.0 · 5.1 · 6.0 릴리스 노트 — https://docs.djangoproject.com/en/6.0/releases/
- [DDT] https://pypi.org/project/django-debug-toolbar/

## 지원 표에서 본 판 사슬 [W-up]
| Wagtail | Django | Python | 비고 |
|---|---|---|---|
| 2.16 (지금) | 3.2, 4.0 | 3.7–3.10 | |
| 4.1 | 3.2–4.1 | 3.7–3.11 | LTS |
| 5.2 | 3.2, 4.1, 4.2, 5.0 | 3.8–3.12 | LTS |
| 6.3 | 4.2–5.2 | 3.9–3.13 | LTS |
| 7.2 | 4.2, 5.1, 5.2, 6.0 | 3.10–3.14 | Django 6.0을 처음 지원 |
| 8.1 (목표) | 5.2, 6.0, 6.1 | 3.11–3.15 | `requires-python >=3.11`, Python 3.10 지원 끊음 [W81] |

- 셋을 따로 올릴 수 없다. Python 3.12를 지원하는 Wagtail은 5.2부터이고, Wagtail 5.0부터는 Django 4.0을 지원하지 않는다. Django 6.0은 Python 3.12 이상이 필요하다 [D60]
- Wagtail 문서는 「한 번에 기능 판 하나씩」 올리라고 권한다 [W-up]. 이 챌린지는 한 번에 올리기로 시작하고, 막히면 위 LTS 사슬(4.1 → 5.2 → 6.3 → 7.x → 8.1)로 나눠 올린다

---

## 1. 패키지
| # | 구분 | 무엇이 막나 / 깨지나 | 근거 | 영향 기능 | 확인 |
|---|---|---|---|---|---|
| P1 | 막음 | `wagtail>=2.16,<2.17`로 묶여 있다. 목표는 8.1 | `requirements/base.txt:4` | 전부 | 확인 |
| P2 | 막음 | `Django>=4.0,<4.1`로 묶여 있다. Wagtail 8.1은 `Django>=5.2`를 요구한다 | `requirements/base.txt:2`, [W81-pyproject] | 전부 | 확인 |
| P3 | 막음 | Wagtail 8.1이 요구하는 판이 지금 설치된 판보다 높다: django-modelcluster `>=6.5,<7`(지금 5.3), django-taggit `>=5.0,<7`(2.1.0), django-treebeard `>=4.8,<6`(4.7.1), djangorestframework `>=3.18`(3.15.1), django-filter `>=23.3`(21.1), draftjs_exporter `>=7.3`(2.1.7), beautifulsoup4 `>=4.13.3`(4.9.3), Willow `>=1.11`(1.4.1). 새로 들어오는 것: django-ninja, pydantic, laces, django-tasks, modelsearch, swapper, django-permissionedforms | [W81-pyproject], 설치 목록 | 전부 | 확인 |
| P4 | 막음 | Pillow 9.5.0(Wagtail 2.16의 Pillow 상한 때문에 머문 판). 풀어 보면 목표 조합에서는 Pillow 13.0.0과 pillow-heif로 올라간다. 「Pillow 9.5에는 Python 3.12용 설치 파일이 없다」는 교안의 말은 이번 풀어 보기로 확인하지 못했다(uv가 9.5.0을 풀어 냈다). 설치할 때 확인한다 | 설치 목록, pip compile 출력 | K08 · K15 · K16 · K20(이미지) | 상한: 확인 / 3.12 설치 파일: 추측 |
| P5 | 막음 | **wagtailfontawesome 1.1.4**: ① `from wagtail.core import hooks`가 실패하면 `wagtail.wagtailcore`로 넘어가는데, 둘 다 없어서 앱이 뜰 때 ImportError가 난다(wagtail.core는 5.0에서 없어졌다 [W5]) ② `from pkg_resources import parse_version` — 새 Python 3.12 가상환경에는 setuptools가 기본으로 없다 ③ `fontawesome_css` 태그가 인자 없이 `format_html(...)`을 부르는데, Django 6.0에서 이 호출은 없어졌다 [D60]. `head.html`에서 모든 화면이 이 태그를 부르므로 **화면 전부가 깨질 수 있다**. 의존성은 `wagtail>=1.4.0`뿐이라 pip은 막지 않는다. 최신 1.2.1이 위 셋을 고쳤는지는 확인하지 못했다(PyPI 페이지를 못 읽음) | `.venv/Lib/site-packages/wagtailfontawesome/wagtail_hooks.py:2,11-13`, `templatetags/*.py:42-47`, `requirements/base.txt:5`, `settings/base.py:65`, `templates/includes/head.html:30-31` | 화면 전부 · K07(아이콘) | 확인(1.2.1은 추측) |
| P6 | 막음 | **django-debug-toolbar `>=3.2,<4`**(지금 3.8.1, 분류자는 Django 4.1까지). 의존성이 `django>=3.2.4`뿐이라 pip은 막지 않는다. 그런데 `MIDDLEWARE` 맨 앞과 `urls.py`에 있어서 모든 요청을 거친다. Django 6.0 지원은 9.0.0(2026-12-07 공개, 「Django ≥ 5.2」)에서 확인했다. 8.0.0은 확인하지 못했다 | `requirements/base.txt:6`, `settings/base.py:66,78`, `urls.py:5,24`, [DDT] | 화면 전부 | 3.8.1 범위: 확인 / 실제로 깨지는지: 추측 |
| P7 | 주의 | django-dotenv 1.4.1. 풀어 보면 1.4.2까지 있다. Django 6에서 도는지는 확인하지 못했다 | `requirements/base.txt:3` | 기동 | 추측 |
| P8 | 주의 | 운영 배포용 `requirements/production.txt`의 낡은 고정 판(elasticsearch 5.5.3, whitenoise `<5.1`, django-storages `<1.9`, boto3 1.9, botocore `<1.13`, uwsgi). 셋업은 이 파일을 깔지 않았다(설치 목록 38개 = base). `requirements.txt:1`이 이 파일을 포함하므로 손볼지 범위를 정해야 한다 | `requirements/production.txt:1-15`, `requirements.txt:1` | 없음(로컬) | 확인 |
| P9 | 주의 | `runtime.txt`가 `python-3.10.2`다(Heroku용) | `runtime.txt:1` | 없음 | 확인 |

## 2. 코드 (Python)
| # | 구분 | 무엇이 막나 / 깨지나 | 근거 | 영향 기능 | 확인 |
|---|---|---|---|---|---|
| C1 | 막음 | `wagtail.core` import는 5.0에서 모듈째 없어졌다 [W3][W5]. `wagtail updatemodulepaths`가 기계적으로 바꿔 준다 | `base/blocks.py:3`, `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `search/views.py:5`, `base/templatetags/navigation_tags.py:3`, `base/management/commands/load_initial_data.py:8`, `urls.py:9` | 전부 | 확인 |
| C2 | 막음 | **옛 마이그레이션 파일**도 `wagtail.core.blocks`와 `wagtail.core.fields`를 import한다. 바꾸지 않으면 `manage.py` 명령이 모두 실패한다 | `base/migrations/0001_initial.py`, `0002_auto_20170329_0055.py`, `blog/` · `breads/` · `locations/`의 `0001`, `0003_auto_20170329_0055.py` (8개) | 전부 | 확인 |
| C3 | 막음 | 설정 `INSTALLED_APPS`의 `'wagtail.core'`는 `'wagtail'`로 바꿔야 한다 [W3]. `'wagtail.contrib.modeladmin'`은 6.0에서 없어졌다 [W6] | `settings/base.py:57,60` | 전부 | 확인 |
| C4 | 막음 | `wagtail_hooks.py`가 `wagtail.contrib.modeladmin`을 import한다. 없어졌으므로 앱이 뜰 때 ImportError가 난다 [W6]. 대안은 외부 패키지 `wagtail-modeladmin`이나 snippet ViewSet. 관리 화면은 범위 밖이지만 **기동을 막는다** | `base/wagtail_hooks.py:1-2,71-72` | 전부(기동) | 확인 |
| C5 | 막음 | `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel`은 5.0에서 없어졌다. `FieldPanel`로 바꾼다 [W3][W5]. 관리 화면 전용이지만 import가 실패하면 모델을 못 읽는다 | `base/models.py:8-19,60,129-130,253,261,265,320-321,356-357`, `blog/models.py:13,16,18,38,82-83,156`, `breads/models.py:7-8,14,127-128,174`, `locations/models.py:10,13,123,169-170` | 전부(기동) | 확인 |
| C6 | 막음 | **검색 화면**: `from wagtail.search.models import Query`와 `Query.get(...).add_hit()`. Query는 5.0에서 `wagtail.contrib.search_promotions`로 옮겨졌고 6.0에서 옛 자리가 없어졌다 [W5][W6]. import가 실패하면 `/search/`가 통째로 깨진다(앱은 이미 `search_promotions`를 설치해 두었다 `settings/base.py:44`) | `search/views.py:6,38-41` | K05 · K21 · K22 · K23 | 확인 |
| C7 | 깨짐 | 검색 백엔드 `wagtail.search.backends.database`. 8.x는 검색을 `modelsearch` 패키지에 기댄다 [W81-pyproject]. `INDEX` 설정은 `INDEX_PREFIX`로 바뀌었다 [W8]. 백엔드 경로가 그대로 유효한지, **결과의 개수와 순서가 같은지**는 확인하지 못했다. 원본 결과(q=bread): Bread Bagel → Bread Black bread → Blog post 4개 | `settings/base.py:179-184`, `search/views.py:24-34` | K21 · K22 | 추측 |
| C8 | 깨짐 | StreamField에 `use_json_field`가 없다. 3.0부터 JSON 저장을 권하고 5.0부터는 필수(6.0부터는 인자가 효과 없음)다 [W3][W5][W6]. 올리면 본문 필드 마이그레이션이 생기고 DB의 본문(텍스트)이 JSON으로 바뀐다 | `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:529`, `locations/models.py:361` | K08 · 각 상세의 본문 · K24 | 확인 |
| C9 | 주의 | `USE_L10N = True`는 Django 5.0에서 없어졌다 [D50]. 지금 값이 True라 지역화 출력(예: 「March 21, 2019」 · 「9 a.m.」)은 바뀌지 않을 것으로 본다 | `settings/base.py:152` | K10 · K17 | 설정 제거: 확인 / 출력 불변: 추측 |
| C10 | 주의 | `DEFAULT_AUTO_FIELD`. Django 6.0의 기본값은 BigAutoField다 [D60]. 이 앱은 `AutoField`로 정해 두어서 바뀌지 않는다 | `settings/base.py:91` | K27 | 확인 |
| C11 | 깨짐 | ⚠ 원본 버그 `is_open()`은 `datetime.now()`(서버 PC의 지역 시각, 이 PC는 KST)와 요일 코드 TUES · THUR의 어긋남에 기댄다. 판을 올려도 이 코드는 그대로다. 다만 「고쳐 주는」 수정이 끼어들면 K18 · K19가 바뀐다 | `locations/models.py:404-416`, `locations/choices.py:4,6` | K18 · K19 | 확인 |
| C12 | 깨짐 | ⚠ 원본 버그 태그 목록의 순서(`get_posts()`에 `order_by` 없음 → 트리 순서). 새 판에서 기본 정렬이 바뀌면 순서가 달라질 수 있다 | `blog/models.py:206-210` | K13 | 추측 |
| C13 | 주의 | `RoutablePageMixin`의 `@route`(정규식)는 아직 있고, 4.0부터는 `re_path`로 넘긴다 [W4] | `blog/models.py:181-182` | K12 · K14 | 확인 |
| C14 | 주의 | `AbstractEmailForm`: 3.0부터 받는/보내는 주소를 검증한다 [W3]. 데이터의 주소(us@example.com · you@example.com)는 형식에 맞는다 | `base/models.py:342-367` | K24 | 확인 |

## 3. 템플릿
| # | 구분 | 무엇이 막나 / 깨지나 | 근거 | 영향 기능 | 확인 |
|---|---|---|---|---|---|
| T1 | 깨짐 | `{% load wagtailfontawesome %}{% fontawesome_css %}` — P5 때문에 모든 화면의 head가 깨질 수 있다. 빼면 FontAwesome 아이콘(footer 셋, breadcrumb의 홈)이 사라진다 | `templates/includes/head.html:30-31`, `templates/includes/footer.html:9-28`, `templates/tags/breadcrumbs.html:11` | 화면 전부 · K06 · K07 | 확인 |
| T2 | 깨짐 | 문의 폼은 필드를 손으로 돌며 `label_tag`와 `{{ field }}`를 그린다. Django 5.0부터 폼 렌더링이 div 방식이고 위젯의 aria 속성도 바뀌었다 [D50]. 보이는 필드와 라벨 글은 같을 것으로 본다 | `templates/base/form_page.html:37-48` | K24 | 추측 |
| T3 | 주의 | `{% image %}`: 8.0부터 AVIF · WebP를 PNG로 바꾸지 않는다 [W8]. 이 사이트 그림은 JPEG라 영향이 없다. 렌디션 파일 이름과 URL은 바뀔 수 있으니 테스트는 URL을 고정하지 않는다 | `templates/base/home_page.html:7`, `templates/blog/blog_index_page.html:30` 외 | K08 · K15 · K16 · K20 | 추측 |
| T4 | 주의 | `{% wagtailuserbar %}`: 8.0에서 `construct_wagtail_userbar` 훅의 인자가 바뀌었다 [W8]. 이 앱에는 그 훅이 없다 | `templates/base.html:1,8` | 없음 | 확인 |
| T5 | 주의 | 검색 결과의 라벨 분기 `result.specific.content_type.model`(「Bread」 콜론 없음 ⚠) — 코드는 그대로 둔다 | `templates/search/search_results.html:20-26` | K22 | 확인 |

## 4. 프런트 (JS · CSS)
| # | 구분 | 무엇이 막나 / 깨지나 | 근거 | 영향 기능 | 확인 |
|---|---|---|---|---|---|
| F1 | 주의 | ☰ 메뉴는 jQuery 1.12.4와 bootstrap.js 3.3.7(정적 파일)에 기댄다. 패키지를 올려도 정적 파일은 그대로이므로 **판 올리기 때문에 깨지지는 않는다**. 지원이 끝난 JS를 바꿀지는 따로 정한다(바꾸면 K03 화면이 달라질 위험이 있다) | `templates/base.html:42-43`, `templates/includes/header.html:8,23`, `static/js/` | K03 | 확인 |
| F2 | 주의 | IE8용 html5shiv · respond는 조건부 주석 안에 있어서 요즘 브라우저는 읽지 않는다 | `templates/includes/head.html:45-48` | 없음 | 확인 |
| F3 | 깨짐 | FontAwesome 글꼴 CSS는 wagtailfontawesome 패키지의 static에서 온다(`/static/wagtailfontawesome/css/fontawesome.css`). 패키지를 빼면 아이콘이 사라진다 → P5 · T1과 함께 정한다 | `templates/includes/head.html:30-31` | K06 · K07 | 확인 |
| F4 | 주의 | `search_box.html`의 `glyphicon`은 어디서도 include하지 않는다(쓰이지 않는 템플릿) | `templates/search/search_box.html:8` | 없음 | 추측 |

## 5. 데이터 (DB · bakerydemodb)
지금 DB의 수(2026-12-09): 페이지 31 · 이미지 37 · 렌디션 57 · 검색 색인 72 · 검색어(Query) 5 · 일별 검색 수 5 · 문의 제출 2(1건은 오늘 확인하며 보낸 것) · 태그 13 · 사이트 1 · locale 1(en)

| # | 구분 | 무엇이 막나 / 깨지나 | 근거 | 영향 기능 | 확인 |
|---|---|---|---|---|---|
| D1 | 깨짐 | **올리면서 지워질 수 있는 데이터: 검색 기록**(`wagtailsearch_query` 5건, `wagtailsearch_querydailyhits` 5건). 5.0에서 search_promotions로 옮겨졌고, 6.0에서 옛 테이블이 없어진다. 일별 수는 `copy_daily_hits_from_wagtailsearch` 명령으로 옮긴다 [W5][W6]. 한 번에 올리면 이 명령을 부를 판(5.x)을 거치지 않으므로 **미리 빼 두었다가 다시 넣어야 할 수 있다** | DB 표 수, [W5][W6] | 화면 기능 없음(완료 조건 「DB 데이터 그대로」의 범위를 정해야 함) | 지워짐: 추측 / 옮기는 명령: 확인 |
| D2 | 깨짐 | StreamField 본문을 텍스트에서 JSON으로 바꾸는 마이그레이션(C8). 실제 DB에서 본문이 그대로 보이는지 확인해야 한다 | C8 근거 | K08 · K24 · 각 상세 | 추측 |
| D3 | 주의 | Wagtail 3.0에서 `PageRevision.content_json` → JSONField, 4.0에서 PageRevision → Revision으로 바뀐다 [W3][W4]. 이 DB의 리비전은 0건이라 영향이 작다 | DB 표 수 | 없음 | 확인 |
| D4 | 주의 | 2.16 DB를 8.1의 마이그레이션으로 한 번에 올릴 수 있는지(중간 판의 데이터 마이그레이션을 건너뛰는지)는 확인하지 못했다. 복사본 DB에서 먼저 해 본다 | [W-up]의 「한 판씩」 권고 | K27 | 추측 |
| D5 | 주의 | 검색 색인(SQLite FTS, `wagtailsearch_indexentry` 72건): 올린 뒤 `update_index`로 다시 만들어야 검색 결과가 나온다 | DB 표, `load_initial_data.py:42` | K21 | 추측 |
| D6 | 주의 | 5.0 이후 `rebuild_references_index`를 돌리라고 한다 [W5] | [W5] | 없음(관리 화면) | 확인 |
| D7 | 주의 | API 응답 `/api/v2/pages/`: total_count 30, items 20개씩, meta.locale 포함. 8.1에서 v2는 「바뀐 것 없이 지원」, 8.2부터 경고, 9.0에서 제거된다 [W81]. html_url · detail_url은 요청한 호스트를 따른다 | `bakerydemo/api.py`, [W81] | K26 | 확인 |
| D8 | 주의 | 사이트맵: 8.1부터 `WAGTAIL_I18N_ENABLED=True`이면 모든 locale의 페이지가 들어간다 [W81]. locale이 en 하나뿐이라 영향이 없다 | `settings/base.py:189`, DB | 없음(체크리스트 밖) | 확인 |

---

## 내 체크리스트(keep.md)의 기능별 위험
| 기능 | 위험 | 관련 줄 |
|---|---|---|
| K01–K04 메뉴 · ☰ · 로고 | 기동이 막히는 것(P5 · P6 · C1–C5)만 풀리면 낮다. ☰는 정적 JS라 그대로다 | P5, P6, C1–C5, F1 |
| K05 헤더 검색 | 높음 — 검색 화면 import 실패 | C6 |
| K06 breadcrumb | 중간 — 홈 아이콘이 FontAwesome | T1, F3 |
| K07 footer 아이콘 | 높음 — wagtailfontawesome | P5, T1, F3 |
| K08 홈 | 중간 — StreamField JSON 변환, 이미지 | C8, D2, T3 |
| K09–K12 블로그 | 낮음 — 쿼리는 같다 | C1, C13 |
| K13 ⚠ 태그 목록 순서 | 중간 — 기본 정렬에 기댄다 | C12 |
| K14 없는 태그 | 낮음 — `@route` 유지 | C13 |
| K15 빵 | 낮음 | T3 |
| K16–K17 매장 · 영업시간 | 낮음 — 시간 표기는 지역화 설정에 기댄다 | C9 |
| K18–K19 ⚠ 영업 상태 | 중간 — 코드는 그대로지만, 고쳐 주는 수정이 끼면 달라진다. 시각 고정이 필요하다 | C11 |
| K20 갤러리 | 낮음 | T3 |
| K21–K23 검색 결과 | 높음 — import 실패, 백엔드 · 색인 · 결과 순서 | C6, C7, D5 |
| K24 문의 | 중간 — 폼 렌더링, 본문 JSON | T2, C8, C14 |
| K25 404 | 낮음 | — |
| K26 API | 낮음 — v2 유지 | D7 |
| K27 페이지 · 이미지 수 | 중간 — 한 번에 마이그레이션 | D4, D1 |

## 내가 판단할 것
1. **wagtailfontawesome** — 1.2.1로 올려 보기 / 패키지를 빼고 FontAwesome CSS를 정적 파일로 두기(아이콘 화면 유지) / 아이콘 포기 중에서 정한다 (P5 · T1 · F3)
2. **debug-toolbar** — Django 6을 지원하는 판(9.0.0)으로 올리기 / 이번 범위에서 빼기 (P6)
3. **modeladmin** — `wagtail-modeladmin` 패키지 / snippet ViewSet으로 바꾸기 (C4). 관리 화면은 범위 밖이니 기동만 되면 된다
4. **검색 기록(D1)** 을 「DB 데이터 그대로」에 넣을지
5. **production.txt(P8)** 를 이번 범위에 넣을지
6. **지원 끝난 JS(F1)** 를 이번에 바꿀지(권장: 바꾸지 않고 decisions.md에 남긴다)
