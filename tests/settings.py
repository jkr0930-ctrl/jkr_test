"""기능 중심 테스트 전용 설정 — `manage.py test tests --settings=tests.settings`.

앱 설정(dev)을 그대로 쓰고, 테스트에 필요한 것만 덧붙인다.
- 테스트 DB: 원본 DB 스냅샷(tests/data/bakerydemodb.sqlite3)의 임시 사본 — tests/runner.py
- 미디어: 예제 데이터의 원본 그림(bakerydemo/base/fixtures/media)을 임시 폴더에 복사해 쓴다
  (렌디션이 실제 media 폴더에 생기지 않게)
"""
import os
import shutil
import tempfile

from bakerydemo.settings.dev import *  # noqa: F401,F403
from bakerydemo.settings.dev import PROJECT_DIR

TEST_RUNNER = "tests.runner.SnapshotRunner"

MEDIA_ROOT = tempfile.mkdtemp(prefix="bakerytest-media-")
shutil.copytree(
    os.path.join(PROJECT_DIR, "base", "fixtures", "media"), MEDIA_ROOT, dirs_exist_ok=True
)

PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
