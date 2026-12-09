"""원본 DB 스냅샷으로 테스트 DB를 만드는 테스트 러너.

1. tests/data/bakerydemodb.sqlite3(2022년 원본 DB를 고정한 것)를 임시 폴더에 복사한다
2. 그 사본을 테스트 DB로 쓰고(keepdb), Django가 지금 판의 마이그레이션을 건다
   — 실제 DB를 올리는 것과 같은 길이다. 실제 DB(bakerydemodb)는 건드리지 않는다
3. 검색 색인을 다시 만든다(update_index)
4. 끝나면 임시 사본과 임시 미디어를 지운다
"""
import os
import shutil
import tempfile

from django.conf import settings
from django.core.management import call_command
from django.db import connections
from django.test.runner import DiscoverRunner

SNAPSHOT = os.path.join(os.path.dirname(__file__), "data", "bakerydemodb.sqlite3")


class SnapshotRunner(DiscoverRunner):
    def setup_databases(self, **kwargs):
        self._tmp_dir = tempfile.mkdtemp(prefix="bakerytest-db-")
        test_db = os.path.join(self._tmp_dir, "test.sqlite3")
        shutil.copyfile(SNAPSHOT, test_db)
        connections["default"].settings_dict.setdefault("TEST", {})["NAME"] = test_db
        self.keepdb = True  # 사본을 지우고 새로 만들지 않고, 그 위에 마이그레이션만 건다
        old_config = super().setup_databases(**kwargs)
        call_command("update_index", verbosity=0)
        return old_config

    def teardown_databases(self, old_config, **kwargs):
        super().teardown_databases(old_config, **kwargs)
        connections.close_all()
        shutil.rmtree(self._tmp_dir, ignore_errors=True)
        shutil.rmtree(settings.MEDIA_ROOT, ignore_errors=True)
