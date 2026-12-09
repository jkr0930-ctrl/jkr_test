"""기대값 수집 — 원본 판(Wagtail 2.16 · Python 3.10, `.venv`)에서 기능 고정 단계에 한 번만 돌린다.

    $env:CAPTURE_EXPECTED = "1"
    .\\.venv\\Scripts\\python.exe manage.py test tests.capture_expected --settings=tests.settings

- 파일 이름이 test*.py가 아니라서 `manage.py test tests`는 이 모듈을 찾지 않는다(건너뜀 표시도 생기지 않는다).
- 원본 판이 아니거나 CAPTURE_EXPECTED=1이 없으면 실패하고 아무것도 쓰지 않는다 — 새 판의 출력이 기대값이 되는 일을 막는다.
"""
import json
import os
import sys

import wagtail
from django.test import TestCase

from tests import extract

EXPECTED_FILE = os.path.join(os.path.dirname(__file__), "expected", "features.json")


class CaptureExpected(TestCase):
    def test_capture(self):
        mode = os.environ.get("CAPTURE_EXPECTED")
        if mode == "dry":  # 꺼내 보기만 하고 아무것도 쓰지 않는다(꺼내는 함수 점검용)
            for key, fn in extract.ALL.items():
                print(key, json.dumps(extract.norm(fn(self.client_class())), ensure_ascii=False)[:300])
            return
        self.assertEqual(mode, "1", "CAPTURE_EXPECTED=1 없이 돌렸다 — 쓰지 않는다")
        self.assertTrue(wagtail.__version__.startswith("2.16"), f"원본 판이 아니다: Wagtail {wagtail.__version__}")
        self.assertEqual(sys.version_info[:2], (3, 10), "원본 Python(3.10)이 아니다")

        expected = {"_source": f"legacy-start · Wagtail {wagtail.__version__} · Python {sys.version.split()[0]}"}
        for key, fn in extract.ALL.items():
            expected[key] = extract.norm(fn(self.client_class()))

        with open(EXPECTED_FILE, "w", encoding="utf-8", newline="\n") as f:
            json.dump(expected, f, ensure_ascii=False, indent=1, sort_keys=False)
            f.write("\n")
