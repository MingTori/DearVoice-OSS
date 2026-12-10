# CI 테스트 전용 설정: python manage.py test --settings=config.settings_test
# MySQL · Redis · 외부 API 없이 돌도록 DB 는 메모리 SQLite, Celery 는 바로 실행한다.
import os

os.environ.setdefault("SECRET_KEY", "test-secret-key-only-for-ci")

from .settings import *  # noqa: E402,F401,F403

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}

PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"

CELERY_TASK_ALWAYS_EAGER = True
CELERY_BROKER_URL = "memory://"
CELERY_RESULT_BACKEND = "cache+memory://"
