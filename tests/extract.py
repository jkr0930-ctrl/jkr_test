"""화면과 API에서 「유저가 보는 결과」만 꺼내는 함수 — keep.md의 줄(K번호)마다 하나.

- 기대값 수집(capture_expected.py, 원본 판에서만)과 기능 중심 테스트(test_features.py)가 같은 함수를 쓴다.
  수집은 원본(Wagtail 2.16)의 출력을, 테스트는 지금 판의 출력을 꺼내 둘을 견준다.
- 꺼내는 것: 보이는 글, 순서, 링크, 응답 코드, 데이터 수. HTML 구조 · CSS 클래스 · 렌디션 파일 이름은 꺼내지 않는다.
- 판마다 경로가 바뀌는 import(wagtail.core / wagtail.models)를 쓰지 않는다. 모델은 apps.get_model로 찾는다.
"""
import datetime as _dt
import json
from unittest import mock

from bs4 import BeautifulSoup
from django.apps import apps
from django.contrib.staticfiles import finders

# 시각을 고정해 보는 때(2026-12-07이 월요일). 영업 상태는 서버 PC의 지역 시각(datetime.now)으로 정해진다.
FROZEN_TIMES = {
    "MON 10:00": _dt.datetime(2026, 12, 7, 10, 0),
    "TUE 10:00": _dt.datetime(2026, 12, 8, 10, 0),
    "WED 07:30": _dt.datetime(2026, 12, 9, 7, 30),
    "THU 10:00": _dt.datetime(2026, 12, 10, 10, 0),
    "FRI 19:00": _dt.datetime(2026, 12, 11, 19, 0),
    "SAT 12:00": _dt.datetime(2026, 12, 12, 12, 0),
    "SUN 10:00": _dt.datetime(2026, 12, 13, 10, 0),
}
BUG_TIMES = ("TUE 10:00", "THU 10:00")  # ⚠ K19: 요일 코드 TUES · THUR 어긋남이 드러나는 때

SEARCH_QUERIES = ("bread", "yeast", "akranes", "reykjavik", "chocolate")
BREADCRUMB_PAGES = ("/locations/akranes/", "/breads/anadama-bread/", "/blog/wild-yeast/")


# ---------- 공통 도우미 ----------

def norm(value):
    """튜플을 리스트로 — JSON에 저장한 기대값과 같은 꼴로 견주려고."""
    return json.loads(json.dumps(value, ensure_ascii=False))


def text(el):
    return " ".join(el.get_text(" ").split()) if el is not None else None


def soup_of(response):
    return BeautifulSoup(response.content.decode("utf-8"), "html.parser")


def get(client, path, **kwargs):
    return client.get(path, **kwargs)


def page(client, path, follow=False):
    response = get(client, path, follow=follow)
    assert response.status_code == 200, f"{path} -> {response.status_code}"
    return soup_of(response)


def menu_links(soup):
    return [(text(a), a.get("href")) for a in soup.select("#main-navigation a[role=menuitem]")]


def static_found(url):
    """정적 파일 주소(/static/...)가 실제 파일로 찾아지는지."""
    if not url or not url.startswith("/static/"):
        return False
    return finders.find(url[len("/static/"):]) is not None


def blog_titles(soup):
    return [text(h) for h in soup.select("h2.blog-list-title")]


class _FrozenDatetime(_dt.datetime):
    frozen = None

    @classmethod
    def now(cls, tz=None):
        return cls.frozen


def frozen_now(moment):
    """locations.models의 datetime.now()를 고정한다(원본 코드가 `from datetime import datetime`을 쓴다)."""
    frozen = type("Frozen", (_FrozenDatetime,), {"frozen": moment})
    return mock.patch("bakerydemo.locations.models.datetime", frozen)


def location_links(client):
    soup = page(client, "/locations/")
    return [a.get("href") for a in soup.select(".location-list-item > a") if a.find("h1") is not None]


def search_facts(client, query):
    soup = page(client, "/search/?q=" + query)
    main = soup.select_one("main")
    results = []
    for h4 in main.select("li > h4"):
        a = h4.find("a")
        label = text(h4)[: -len(text(a))].strip() if a is not None else text(h4)
        results.append((label, text(a), a.get("href") if a is not None else None))
    heading = main.find("p")
    return {"searched": text(heading), "results": results}


# ---------- keep.md의 줄마다 ----------

def k01(client):
    links = menu_links(page(client, "/"))
    return {"menu": links, "status": [get(client, href).status_code for _, href in links]}


def k02(client):
    out = []
    for _, href in menu_links(page(client, "/")):
        soup = page(client, href)
        active = [text(li.find("a")) for li in soup.select("#main-navigation li.active")]
        out.append((href, active))
    return out


def k03(client):
    soup = page(client, "/")
    button = soup.select_one("button.navbar-toggle")
    target = button.get("data-target") if button else None
    nav = soup.select_one(target) if target else None
    scripts = [s.get("src") for s in soup.select("script[src]") if s.get("src", "").startswith("/static/")]
    return {
        "button_label": button.get("aria-label") if button else None,
        "toggle": button.get("data-toggle") if button else None,
        "target": target,
        "target_is_collapsible_nav": bool(nav is not None and "collapse" in nav.get("class", [])),
        "scripts": scripts,
        "scripts_found": [static_found(s) for s in scripts],
    }


def k04(client):
    logo = page(client, "/").select_one("a.logo")
    return {"text": text(logo), "href": logo.get("href")}


def k05(client):
    response = get(client, "/search?q=bread", follow=True)
    return {
        "redirects": [(url, code) for url, code in response.redirect_chain],
        "status": response.status_code,
        "results": search_facts(client, "bread")["results"],
    }


def k06(client):
    out = {}
    for path in BREADCRUMB_PAGES:
        crumbs = []
        for li in page(client, path).select("ol.breadcrumb > li"):
            a = li.find("a")
            crumbs.append((text(li), a.get("href") if a else None, li.select_one("i.fa-home") is not None))
        out[path] = crumbs
    return out


def k07(client):
    soup = page(client, "/")
    footer = soup.select_one("footer")
    icons = []
    for a in footer.select("ul li a"):
        names = sorted(
            c for i in a.select("i") for c in i.get("class", [])
            if c.startswith("fa-") and c not in ("fa-stack-1x", "fa-stack-2x", "fa-inverse", "fa-circle")
        )
        icons.append((a.get("href"), names))
    css = [
        link.get("href") for link in soup.select("link[rel=stylesheet]")
        if "awesome" in (link.get("href") or "").lower()
    ]
    css_ok = False
    for href in css:
        path = finders.find(href[len("/static/"):]) if href.startswith("/static/") else None
        if path:
            with open(path, encoding="utf-8", errors="replace") as f:
                body = f.read()
            css_ok = css_ok or all(n in body for n in ("fa-github", "fa-twitter", "fa-link", "fa-home"))
    return {"icons": icons, "footer_text": text(footer), "fontawesome_css_defines_icons": css_ok}


def k08(client):
    soup = page(client, "/")
    hero = soup.select_one(".home-hero")
    cta = hero.select_one("a")
    features = []
    for n in (1, 2, 3):
        box = soup.select_one(f".feature-{n}")
        features.append({
            "title": text(box.find("h2")),
            "items": [(text(h3), h3.find("a").get("href") if h3.find("a") else None) for h3 in box.select("h3")],
        })
    return {
        "title": text(hero.find("h1")),
        "lead": text(hero.select_one(".lead")),
        "cta": (text(cta), cta.get("href") if cta else None),
        "promo": text(soup.select_one(".promo")),
        "features": features,
        "body": text(soup.select_one(".streamfield")),
    }


def k09(client):
    soup = page(client, "/blog/")
    return [(text(li.select_one("h2.blog-list-title")), li.find("a").get("href")) for li in soup.select(".blog-list-item")]


def k10(client):
    soup = page(client, "/blog/")
    return [
        (text(li.select_one("h2.blog-list-title")), text(li.select_one(".text p")), text(li.select_one(".footer")))
        for li in soup.select(".blog-list-item")
    ]


def k11(client):
    return [(text(a), a.get("href")) for a in page(client, "/blog/").select("ul.blog-tags a")]


def _tag_page(client, href):
    # 태그 단추의 주소는 끝에 / 가 없다(/blog/tags/yeast) — 원본도 301로 /blog/tags/yeast/ 로 보낸다
    soup = page(client, href, follow=True)
    viewing = next((text(p) for p in soup.select("main p") if "Viewing all blog posts" in text(p)), None)
    return {"viewing": viewing, "titles": blog_titles(soup)}


def k12(client):
    return _tag_page(client, "/blog/tags/yeast/")


def k13(client):
    return {href: _tag_page(client, href)["titles"] for _, href in k11(client)}


def k14(client):
    response = get(client, "/blog/tags/nope/", follow=True)
    soup = soup_of(response)
    return {
        "redirects": [(url, code) for url, code in response.redirect_chain],
        "status": response.status_code,
        "messages": [text(li) for li in soup.select("ul.messages li")],
    }


def k15(client):
    soup = page(client, "/breads/")
    breads = [
        (text(a.find("h2")), a.get("href"), [text(li) for li in a.select("ul.bread-meta li")])
        for a in soup.select("a.bread-list-item")
    ]
    pagination = soup.select_one("nav[aria-label=Pagination]")
    return {"breads": breads, "pagination": text(pagination)}


def k16(client):
    soup = page(client, "/locations/")
    out = []
    for item in soup.select(".location-list-item"):
        map_link = item.find("a", string=lambda s: s and s.strip() == "Map")
        out.append((
            text(item.select_one(".title")),
            item.find("a").get("href"),
            text(item.find("address")),
            map_link.get("href") if map_link else None,
        ))
    return out


def k17(client):
    out = {}
    for href in location_links(client):
        soup = page(client, href)
        out[href] = {
            "heading": text(soup.select_one(".location-opening h3")),
            "hours": [(text(t.select_one(".day")), text(t.select_one(".hours"))) for t in soup.select("time.location-time")],
            "address": text(soup.select_one(".location-address address")),
        }
    return out


def _open_status(client, labels):
    hrefs = location_links(client)
    out = {}
    for label in labels:
        with frozen_now(FROZEN_TIMES[label]):
            out[label] = {href: text(page(client, href).select_one(".hero .stand-first")) for href in hrefs}
    return out


def k18(client):
    return _open_status(client, [t for t in FROZEN_TIMES if t not in BUG_TIMES])


def k19(client):
    return _open_status(client, BUG_TIMES)


def k20(client):
    soup = page(client, "/gallery/")
    return {
        "title": text(soup.select_one("main h1")),
        "captions": [text(c) for c in soup.select("figure.gallery-figure figcaption")],
        "images": len(soup.select("figure.gallery-figure img")),
    }


def k21(client):
    return {q: search_facts(client, q) for q in SEARCH_QUERIES}


def k22(client):
    labels = sorted({label for q in SEARCH_QUERIES for label, _, _ in search_facts(client, q)["results"]})
    return labels


def k23(client):
    empty = page(client, "/search/").select_one("main .col-md-8")
    none = page(client, "/search/?q=zzzzqq").select_one("main .col-md-8")
    return {"empty": text(empty), "no_results": text(none)}


CONTACT_DATA = {
    "subject": "Modernize check",
    "your_name": "Tester",
    "your_email": "tester@example.com",
    "purpose": "Question",
    "body": "Hello from the feature tests.",
}


def k24(client):
    soup = page(client, "/contact-us/")
    form = soup.select_one("main form")
    fields = []
    for wrapper in form.select(".fieldWrapper"):
        label = wrapper.find("label")
        control = wrapper.find(["input", "select", "textarea"])
        fields.append((
            text(label),
            wrapper.select_one(".required") is not None,
            control.get("name") if control else None,
        ))
    options = [text(o) for o in form.select("select option")]
    response = client.post("/contact-us/", CONTACT_DATA, follow=True)
    thanks = soup_of(response).select_one(".form-page-thanks")
    return {"fields": fields, "options": options, "status": response.status_code, "thanks": text(thanks)}


def k25(client):
    response = get(client, "/no-such-page/")
    soup = soup_of(response)
    return {"status": response.status_code, "h1": text(soup.select_one("main h1")), "h2": text(soup.select_one("main h2"))}


def k26(client):
    out = {}
    for path in ("/api/v2/pages/", "/api/v2/pages/?offset=20"):
        response = get(client, path)
        out[path] = {"status": response.status_code, "json": json.loads(response.content.decode("utf-8"))}
    return out


def k27(client):
    return {
        "pages": apps.get_model("wagtailcore", "Page").objects.count(),
        "images": apps.get_model("wagtailimages", "Image").objects.count(),
    }


ALL = {f"K{n:02d}": globals()[f"k{n:02d}"] for n in range(1, 28)}
