# 원인 분석 기록 — 판 올리기 중 난 실패

## A1 검색 「bread」에서 Bagel이 빠진다 (K05 · K21 FAIL)

- **실패**: `.venv312`(Wagtail 8.1.1 · Django 6.0.11)에서 `test_k05_header_search` · `test_k21_search_results`가 FAIL. 나머지 25개는 통과
- **재현 명령**: `.\.venv312\Scripts\python.exe manage.py test tests --settings=tests.settings`
- **달라진 것**: `/search/?q=bread`의 결과가 원본 6개(Bread Bagel · Bread Black bread · Blog post 4개) → 지금 5개(Bagel 없음). 다른 검색어(yeast · akranes · reykjavik · chocolate)와 나머지 결과 순서는 원본과 같다
- **원인(확인)**: 원본의 Bagel은 「bread」와 맞지 않는데도 결과에 들어 있었다. 원본 DB의 검색 색인(`wagtailsearch_indexentry`)에서 object_id `39`가 두 항목에 겹친다 — 이미지 39 「Rye Bread」(`wagtailimages.image`)와 빵 페이지 39 「Bagel」(`breads.breadpage`). Bagel의 제목 · 본문에는 「bread」가 없다(본문 검색 결과 0건, 소개문에도 없음). Wagtail 2.16의 SQLite 검색이 색인 항목을 object_id로만 이어 **다른 모델(이미지)의 항목이 새어 들어와** Bagel이 걸린 것이다
- **판 차이와 잇기**: gap C7(검색 백엔드 · 결과 순서, 추측이었음)의 실체. Wagtail 5.0 릴리스 노트의 버그 수정 「Prevent unrelated models from leaking into SQLite FTS searches」(https://docs.wagtail.org/en/stable/releases/5.0.html)
- **구분**: 코드 경로 문제가 아니라 **원본 동작이 바뀐 것**(새 판이 원본 버그를 고쳤다). 앱 코드는 원본과 같다(`search/views.py`는 Query import 한 줄만 바뀜)
- **고칠 방법 견주기**
  1. 원본 동작을 재현: 검색 뷰가 이미지 색인을 같은 id의 페이지로 섞는 2.16의 버그를 앱 코드로 다시 만든다 — 일반적인 코드로 만들기 어렵고, 알려진 버그를 일부러 심는 것이라 비권장
  2. 새 동작을 받아들임: 사람이 K05 · K21의 기대값에서 Bagel 줄을 빼고 `notes/decisions.md`에 까닭을 적는다 — 앱 코드 변경 없음. 기대값 · 테스트 변경은 CLAUDE.md 규칙상 사람이 정한다
- **추천**: 2. 유저가 보는 차이는 「bread 검색 결과에 관련 없는 Bagel이 더는 안 나온다」 하나다
- **영향 기능**: K05 · K21 (K22의 라벨 집합은 그대로 — Bread 라벨은 Black bread가 계속 낸다)
