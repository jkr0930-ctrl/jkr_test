"""기능 중심 테스트(특성 테스트) — notes/keep.md의 한 줄(K번호)이 테스트 하나다.

- 기대값은 원본(legacy-start · .venv)이 실제로 낸 출력이다: tests/expected/features.json(capture_expected.py가 한 번 씀).
  「옳은 동작」이 아니라 「지금 동작」을 지킨다. ⚠ 표시는 원본 버그를 일부러 보존하는 테스트다.
- 기대값 파일과 견주는 것과 함께, keep.md에 적힌 값은 글자 그대로 한 번 더 확인한다
  (꺼내는 함수가 틀려 둘 다 같은 틀린 값을 내는 일을 막으려고).
- 실행: .\\.venv312\\Scripts\\python.exe manage.py test tests --settings=tests.settings
"""
import json
import os

from django.test import TestCase

from tests import extract

with open(os.path.join(os.path.dirname(__file__), "expected", "features.json"), encoding="utf-8") as _f:
    EXPECTED = json.load(_f)


class FeatureTests(TestCase):
    maxDiff = None

    def check(self, key):
        actual = extract.norm(extract.ALL[key](self.client))
        self.assertEqual(actual, EXPECTED[key], f"{key}가 원본과 다르다")
        return actual

    # 메뉴: 위 메뉴 여섯 개가 이 순서로 있고, 누르면 그 화면으로 간다
    def test_k01_menu_items_in_order(self):
        facts = self.check("K01")
        self.assertEqual([t for t, _ in facts["menu"]], ["Breads", "Locations", "Blog", "Gallery", "Contact Us", "About"])
        self.assertEqual(facts["status"], [200] * 6)

    # 메뉴: 메뉴의 화면에 들어가면 그 메뉴 항목이 강조(active)된다
    def test_k02_active_menu_item(self):
        facts = self.check("K02")
        self.assertIn(["/breads/", ["Breads"]], facts)

    # 메뉴: 좁은 창에서 ☰를 누르면 메뉴가 펼쳐지고 접힌다 (클릭 동작은 브라우저에서 사람이 본다)
    def test_k03_mobile_menu_toggle(self):
        facts = self.check("K03")
        self.assertTrue(facts["target_is_collapsible_nav"])
        self.assertTrue(all(facts["scripts_found"]))

    # 메뉴: 로고 「The Wagtail Bakery」를 누르면 홈으로 간다
    def test_k04_logo_goes_home(self):
        facts = self.check("K04")
        self.assertEqual(facts, {"text": "The Wagtail Bakery", "href": "/"})

    # 메뉴: 헤더 검색창에 bread를 넣고 Enter → 검색 결과 화면(/search → /search/ 리다이렉트)
    def test_k05_header_search(self):
        facts = self.check("K05")
        self.assertEqual(facts["status"], 200)

    # 메뉴: 상세 화면에 breadcrumb(홈 아이콘 → 상위 → 현재 제목)이 보인다
    def test_k06_breadcrumbs(self):
        facts = self.check("K06")
        akranes = facts["/locations/akranes/"]
        self.assertEqual([c[1] for c in akranes[:2]], ["/", "/locations/"])
        self.assertTrue(akranes[0][2], "홈 아이콘이 없다")

    # 메뉴: 아무 화면 맨 아래에 footer 문구와 아이콘 링크 셋(FontAwesome)이 보인다
    def test_k07_footer_text_and_icons(self):
        facts = self.check("K07")
        self.assertEqual(len(facts["icons"]), 3)
        self.assertTrue(facts["fontawesome_css_defines_icons"])

    # 홈: 제목 「Welcome to the Wagtail Bakery!」, hero 문구, CTA, promo, 추천 섹션 셋이 보인다
    def test_k08_home_page(self):
        facts = self.check("K08")
        self.assertEqual(facts["title"], "Welcome to the Wagtail Bakery!")
        self.assertEqual([f["title"] for f in facts["features"]], ["Breads", "Locations", "Blog"])

    # 블로그: /blog/ 의 글 6개가 발행일 최신순이다
    def test_k09_blog_order(self):
        facts = self.check("K09")
        self.assertEqual([t for t, _ in facts], [
            "The Great Icelandic Baking Show", "Desserts with Benefits", "Bread and Circuses",
            "The Joy of (Baking) Soda", "The Greatest Thing Since Sliced Bread", "Tracking Wild Yeast",
        ])

    # 블로그: 글 카드에 제목, 소개(15단어로 자름), 「날짜 by 작성자」가 보인다
    def test_k10_blog_cards(self):
        facts = self.check("K10")
        self.assertTrue(all(" by " in footer for _, _, footer in facts))

    # 블로그: 태그 단추 여덟 개가 알파벳순이다
    def test_k11_blog_tags(self):
        facts = self.check("K11")
        self.assertEqual([t for t, _ in facts], ["baking", "dessert", "fermentation", "fire", "grain", "sandwich", "soda", "yeast"])

    # 블로그: 태그 yeast를 누르면 「Viewing all blog posts by yeast」와 그 태그의 글만 남는다
    def test_k12_tag_filter(self):
        facts = self.check("K12")
        self.assertEqual(facts["viewing"], "Viewing all blog posts by yeast")

    # ⚠ 원본 버그 보존 — 블로그: 태그로 거른 목록은 최신순이 아니라 트리 순서다
    def test_k13_tag_list_order_preserved(self):
        facts = self.check("K13")
        self.assertEqual(facts["/blog/tags/yeast"], ["Tracking Wild Yeast", "Bread and Circuses", "The Joy of (Baking) Soda"])

    # 블로그: 없는 태그를 열면 /blog/ 로 돌아가고 「There are no blog posts tagged with "nope"」가 뜬다
    def test_k14_unknown_tag(self):
        facts = self.check("K14")
        self.assertEqual(facts["messages"], ['There are no blog posts tagged with "nope"'])

    # 빵: /breads/ 의 빵 11개가 카드마다 Origin과 Type을 보인다
    def test_k15_breads(self):
        facts = self.check("K15")
        self.assertEqual(len(facts["breads"]), 11)

    # 매장: /locations/ 의 매장 6개가 이름순이고 주소와 Map 링크가 있다
    def test_k16_locations(self):
        facts = self.check("K16")
        self.assertEqual([row[0] for row in facts], ["Akranes", "Hof", "Höfn", "Reykjavik", "Selfoss", "Vik"])

    # 매장: 매장 상세에 「Opening hours」 요일별 시간과 Closed가 보인다
    def test_k17_opening_hours(self):
        self.check("K17")

    # 매장: 매장 상세 맨 위에 영업 상태 문구가 보인다(시각 고정, 서버 PC의 지역 시각 기준)
    def test_k18_open_status(self):
        facts = self.check("K18")
        self.assertEqual(facts["MON 10:00"]["/locations/akranes/"], "This location is currently open")

    # ⚠ 원본 버그 보존 — 매장: 화요일 · 목요일에는 영업시간 안이어도 「closed」로 뜬다
    def test_k19_tuesday_thursday_closed_bug(self):
        facts = self.check("K19")
        self.assertEqual(facts["TUE 10:00"]["/locations/akranes/"], "Sorry, this location is currently closed")

    # 갤러리: /gallery/ 에 이미지 11장이 제목 캡션과 함께 나온다
    def test_k20_gallery(self):
        facts = self.check("K20")
        self.assertEqual(facts["images"], 11)

    # 검색: 검색하면 맞는 글 · 빵 · 매장이 라벨과 링크로 나온다
    def test_k21_search_results(self):
        facts = self.check("K21")
        self.assertEqual(facts["bread"]["searched"], "You searched for “bread”")

    # ⚠ 원본 버그 보존 — 검색: 빵 결과의 라벨은 콜론 없이 「Bread」다
    def test_k22_bread_label_without_colon(self):
        facts = self.check("K22")
        self.assertIn("Bread", facts)
        self.assertNotIn("Bread:", facts)

    # 검색: 검색어 없음 → 「You didn’t search for anything!」, 결과 없음 → 「No results found」
    def test_k23_empty_and_no_results(self):
        facts = self.check("K23")
        self.assertIn("You didn’t search for anything!", facts["empty"])
        self.assertIn("No results found", facts["no_results"])

    # 문의: 다섯 칸을 채워 보내면 감사 화면이 뜬다
    def test_k24_contact_form(self):
        facts = self.check("K24")
        self.assertTrue(facts["thanks"].startswith("Thanks!"))

    # 오류 화면: 없는 주소를 열면 404 「Page not found」
    def test_k25_not_found(self):
        facts = self.check("K25")
        self.assertEqual(facts["status"], 404)

    # 외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 원본 그대로다
    def test_k26_pages_api(self):
        facts = self.check("K26")
        self.assertEqual(facts["/api/v2/pages/"]["json"]["meta"]["total_count"], 30)

    # 데이터: 페이지 31개 · 이미지 37개가 그대로다
    def test_k27_page_and_image_counts(self):
        facts = self.check("K27")
        self.assertEqual(facts, {"pages": 31, "images": 37})
