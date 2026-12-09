# 지킬 기능 체크리스트 — bakerydemo (2022-04-11 원본 기준)

목표: Wagtail 8.1 · Django 6 · Python 3.12로 올린 뒤에도 아래가 그대로여야 한다.
한 줄 = 「유저가 하는 일 → 보이는 결과」. 4부에서 줄마다 기능 중심 테스트가 붙는다.
기대값은 원본(태그 legacy-start · .venv)이 실제로 내는 결과다. 원본의 버그도 지킨다(⚠ 표시).

- [ ] = 아직 확인 안 함 / [x] = 원본 서버(8040)에서 확인함 — 2026-12-09 수 16:45 KST(07:45 UTC), Claude가 HTTP로 확인

## 메뉴 (요청: 메뉴)
- [x] K01 위 메뉴를 본다 → Breads · Locations · Blog · Gallery · Contact Us · About 여섯 개가 이 순서로 있고, 누르면 그 화면으로 간다 — `base/templatetags/navigation_tags.py:23-38`
- [x] K02 메뉴의 화면에 들어간다 → 그 메뉴 항목이 강조(active)된다 — `navigation_tags.py:31`, `templates/tags/top_menu.html:5`
- [ ] K03 좁은 창에서 ☰를 누른다 → 메뉴가 펼쳐지고, 다시 누르면 접힌다 (HTML의 ☰ 단추 · collapse 메뉴 · jquery/bootstrap.js 200까지 확인, 클릭 동작은 브라우저에서 직접 볼 것) — `templates/includes/header.html:8,23`, `templates/base.html:42-43`
- [x] K04 로고 「The Wagtail Bakery」를 누른다 → 홈으로 간다 — `templates/includes/header.html:7`
- [x] K05 헤더 검색창에 bread를 넣고 Enter → 검색 결과 화면이 뜬다(폼은 /search로 보내고 /search/로 리다이렉트) — `templates/includes/header.html:15-16`
- [x] K06 상세 화면(예: /locations/akranes/)을 연다 → breadcrumb(홈 아이콘 → Locations → Akranes)이 보인다 — `navigation_tags.py:462-474`, `templates/tags/breadcrumbs.html`
- [x] K07 아무 화면이나 맨 아래를 본다 → footer 문구와 아이콘 링크 셋(GitHub · Twitter · wagtail.org, FontAwesome 글꼴)이 보인다 — `templates/includes/footer.html`, `templates/includes/head.html:30-31`

## 홈
- [x] K08 / 를 연다 → 제목 「Welcome to the Wagtail Bakery!」, hero 문구, CTA 링크, promo, 추천 섹션 셋이 보인다 — `templates/base/home_page.html`

## 블로그 (요청: 블로그)
- [x] K09 /blog/ 를 연다 → 글 6개가 발행일 최신순이다: The Great Icelandic Baking Show(2019-03-21) → Desserts with Benefits → Bread and Circuses → The Joy of (Baking) Soda → The Greatest Thing Since Sliced Bread → Tracking Wild Yeast(2019-01-12) — `blog/models.py:170-175`
- [x] K10 /blog/ 의 글 카드 → 제목, 소개(15단어로 자름), 「날짜 by 작성자」가 보인다 — `templates/blog/blog_index_page.html:34-43`
- [x] K11 /blog/ 의 태그 단추 → baking · dessert · fermentation · fire · grain · sandwich · soda · yeast 여덟 개가 알파벳순이다 — `blog/models.py:213-219`
- [x] K12 태그 yeast를 누른다 → /blog/tags/yeast/ 에 「Viewing all blog posts by yeast」가 뜨고 그 태그의 글만 남는다 — `blog/models.py:181-198`, `blog_index_page.html:8-14`
- [x] K13 ⚠ 태그로 거른 목록의 순서 → 최신순이 아니라 트리 순서다(get_posts에 order_by 없음). 이 순서를 지킨다. 원본 결과: yeast = Tracking Wild Yeast → Bread and Circuses → The Joy of (Baking) Soda, fermentation = Tracking Wild Yeast → The Great Icelandic Baking Show — `blog/models.py:206-210`
- [x] K14 없는 태그 /blog/tags/nope/ 를 연다 → /blog/ 로 돌아가고 「There are no blog posts tagged with "nope"」 메시지가 뜬다 — `blog/models.py:185-191`

## 빵 (요청: 빵)
- [x] K15 /breads/ 를 연다 → 빵 11개가 카드마다 Origin과 Type을 보인다(예: Anadama — United States (New England) · Yeast bread). 목록 순서는 최근 발행순(첫 카드 Bolani). 상세 주소는 slug대로(예: /breads/anadama-bread/) — `templates/breads/breads_index_page.html:27-32`

## 매장 (요청: 매장)
- [x] K16 /locations/ 를 연다 → 매장 6개가 이름순이고(Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik), 카드마다 주소와 Map 링크가 있다 — `locations/models.py:333-338`, `templates/locations/locations_index_page.html:27-28`
- [x] K17 매장 상세(예: /locations/akranes/)를 연다 → 「Opening hours」에 요일별 시간이 보이고 쉬는 날은 Closed다 — `templates/locations/location_page.html:41-60`
- [x] K18 매장 상세 맨 위 → 영업 중이면 「This location is currently open」, 아니면 「Sorry, this location is currently closed」. ⚠ 판단 시각은 datetime.now() = 서버 PC의 지역 시각(이 PC는 KST)이다. TIME_ZONE='UTC'인데도 Windows에서는 적용되지 않는다. 수 16:45 KST에 매장 6곳 모두 open — `location_page.html:22-26`, `locations/models.py:404-416`
- [ ] K19 ⚠ (수요일이라 화면으로는 못 봄 — 4부 시각 고정 테스트로 확인) 화요일 · 목요일에는 영업시간 안이어도 「closed」로 뜬다(DB의 TUES · THUR와 strftime('%a')의 TUE · THU가 어긋남, 시간대 무시). 이 동작을 지킨다 — `locations/choices.py:4,6`, `locations/models.py:405-413`

## 갤러리
- [x] K20 /gallery/ 를 연다 → Bakeries 컬렉션의 이미지 11장이 제목 캡션과 함께 나온다 — `base/templatetags/gallery_tags.py`, `templates/tags/gallery.html`

## 검색 (요청: 검색)
- [x] K21 /search/?q=bread → 「You searched for “bread”」와 맞는 글 · 빵 · 매장이 라벨(「Blog post:」 · 「Location:」 · 「Bread」)과 링크로 나온다. 결과는 10개씩 나뉜다 — `search/views.py:657-703`, `templates/search/search_results.html:14-31`
- [x] K22 ⚠ 빵 결과의 라벨은 콜론 없이 「Bread」다. 이대로 지킨다 — `search_results.html:25`
- [x] K23 /search/ (검색어 없음) → 「You didn’t search for anything!」, 맞는 것이 없는 검색어 → 「No results found」 — `search_results.html:33-37`

## 문의 (요청: 문의)
- [x] K24 /contact-us/ 에서 Subject · Your Name · Your Email · Purpose(Comment/Question/Feedback) · Body를 채워 보낸다 → 감사 화면(thank_you_text)이 뜬다 — `base/models.py:342-367`, `templates/base/form_page_landing.html`

## 오류 화면
- [x] K25 없는 주소(예: /no-such-page/)를 연다 → 404 화면에 「Page not found」가 뜬다 — `templates/404.html`

## 외부 연동 API (요청: 외부 연동 API)
- [x] K26 /api/v2/pages/ 를 연다 → meta.total_count(=30, 루트 페이지 제외)와 items(한 번에 20개)의 항목 이름(id · title · meta.type · meta.detail_url · meta.html_url · meta.slug · meta.first_published_at · meta.locale)과 값이 원본 그대로다 — `bakerydemo/api.py:7-16`

## 데이터 (요청: 데이터)
- [x] K27 DB를 센다 → 페이지 31개 · 이미지 37개가 그대로다 — 원본 DB(bakerydemodb)

---

## 넣지 않은 후보 (나중에 다시 볼 것)
- 블로그 글 상세의 작성자 · 발행일 · 「Tagged with:」 — `templates/blog/blog_page.html:16-40`
- 빵 상세의 Ingredients 목록 — `templates/breads/bread_page.html:44-57`
- /about/ 본문 — `templates/base/standard_page.html`
- /api/v2/images/ · /api/v2/documents/ 엔드포인트 — `bakerydemo/api.py:15-16`
- /sitemap.xml — `bakerydemo/urls.py:22`
- 문의를 보내면 FormSubmission이 한 건 는다 · 콘솔 메일 — `base/models.py:342`, `settings/dev.py:5`
- 검색하면 Query hit이 쌓인다 — `search/views.py:682-685`
- ⚠ 페이지 이동 링크의 `?page=&page=N` 중복 파라미터 — `templates/includes/pagination.html:19`
