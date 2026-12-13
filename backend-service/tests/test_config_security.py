import pytest

from app.core.config import Settings

BASE_PROD_KWARGS = dict(
    APP_ENV="production",
    DATABASE_URL="postgresql+asyncpg://u:p@localhost/db",
    SECRET_KEY="a-real-random-secret-key-value",
    DEBUG=False,
    ENABLE_APP_CORS=True,
    # Settings.model_config reads a local .env file (pydantic-settings
    # env_file), so any field not pinned here falls back to whatever a
    # developer's machine-local, gitignored .env happens to contain —
    # e.g. a local ALLOWED_ORIGINS with http://localhost:5959 for dev.
    # Pin every field validate_production_security() inspects so this
    # test's outcome never depends on ambient local config.
    ALLOWED_ORIGINS="https://lexilingo.me,https://www.lexilingo.me,https://admin.lexilingo.me",
    CONTENT_AGENT_ENABLED=False,
    LEARNER_STATE_ENABLED=False,
    GOOGLE_CLIENT_ID="client-id",
    GOOGLE_ADMIN_CLIENT_ID="admin-client-id",
    FIREBASE_CREDENTIALS_FILE=None,
    FIREBASE_CREDENTIALS_PATH=None,
)


def test_devtunnels_regex_escaped_dot_is_rejected():
    """CORS_ALLOW_ORIGIN_REGEX values are regexes, so a real dev-tunnel
    domain shows up as "devtunnels\\.ms", not the literal "devtunnels.ms" —
    the check must still catch it."""
    with pytest.raises(ValueError, match="development tunnel"):
        Settings(
            **BASE_PROD_KWARGS,
            CORS_ALLOW_ORIGIN_REGEX=r"https?://.*\.devtunnels\.ms(:\d+)?",
        )


def test_github_dev_regex_escaped_dot_is_rejected():
    with pytest.raises(ValueError, match="development tunnel"):
        Settings(
            **BASE_PROD_KWARGS,
            CORS_ALLOW_ORIGIN_REGEX=r"https?://.*\.github\.dev(:\d+)?",
        )


def test_clean_production_cors_regex_is_accepted():
    settings = Settings(
        **BASE_PROD_KWARGS,
        CORS_ALLOW_ORIGIN_REGEX=r"https?://([a-zA-Z0-9-]+\.)*lexilingo\.me(:\d+)?",
    )
    assert settings.is_production


def test_dev_auto_verify_email_requires_development_without_smtp():
    settings = Settings(
        APP_ENV="development",
        DEV_AUTO_VERIFY_EMAIL=True,
        SMTP_HOST=None,
    )
    assert settings.should_auto_verify_email_in_development


def test_dev_auto_verify_email_is_disabled_when_smtp_is_configured():
    settings = Settings(
        APP_ENV="development",
        DEV_AUTO_VERIFY_EMAIL=True,
        SMTP_HOST="smtp.example.com",
    )
    assert not settings.should_auto_verify_email_in_development


def test_dev_auto_verify_email_is_always_disabled_in_production():
    settings = Settings(
        **BASE_PROD_KWARGS,
        CORS_ALLOW_ORIGIN_REGEX=r"https?://([a-zA-Z0-9-]+\.)*lexilingo\.me(:\d+)?",
        DEV_AUTO_VERIFY_EMAIL=True,
        SMTP_HOST=None,
    )
    assert not settings.should_auto_verify_email_in_development


_CLEAN_CORS_REGEX = r"https?://([a-zA-Z0-9-]+\.)*lexilingo\.me(:\d+)?"


def test_firebase_credentials_file_inside_repo_is_rejected():
    kwargs = {
        **BASE_PROD_KWARGS,
        "CORS_ALLOW_ORIGIN_REGEX": _CLEAN_CORS_REGEX,
        "FIREBASE_CREDENTIALS_FILE": "./firebase-service-account.json",
    }
    with pytest.raises(ValueError, match="Firebase credentials file"):
        Settings(**kwargs)


def test_firebase_credentials_file_outside_repo_is_accepted():
    kwargs = {
        **BASE_PROD_KWARGS,
        "CORS_ALLOW_ORIGIN_REGEX": _CLEAN_CORS_REGEX,
        "FIREBASE_CREDENTIALS_FILE": "/run/secrets/firebase.json",
    }
    settings = Settings(**kwargs)
    assert settings.is_production


def test_firebase_credentials_path_alias_is_supported():
    settings = Settings(
        APP_ENV="development",
        FIREBASE_CREDENTIALS_FILE=None,
        FIREBASE_CREDENTIALS_PATH="C:/runtime-secrets/firebase.json",
    )
    assert settings.firebase_credentials_file == "C:/runtime-secrets/firebase.json"


def test_firebase_credentials_path_alias_inside_repo_is_rejected():
    kwargs = {
        **BASE_PROD_KWARGS,
        "CORS_ALLOW_ORIGIN_REGEX": _CLEAN_CORS_REGEX,
        "FIREBASE_CREDENTIALS_PATH": "./firebase-service-account.json",
    }
    with pytest.raises(ValueError, match="Firebase credentials file"):
        Settings(**kwargs)


def test_gateway_nginx_template_restricts_third_party_wildcard_cors():
    from pathlib import Path

    repo_root = Path(__file__).resolve().parents[2]
    tpl = repo_root / "gateway" / "nginx" / "templates" / "default.conf.template"
    content = tpl.read_text(encoding="utf-8")

    assert "devtunnels\\.ms" not in content
    assert "netlify\\.app" not in content
    assert "([a-zA-Z0-9-]+\\.)*vercel\\.app" not in content
    assert "lexilingo\\.me" in content
