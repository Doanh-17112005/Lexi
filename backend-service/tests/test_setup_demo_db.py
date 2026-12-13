import pytest

from scripts.setup_demo_db import _demo_uuid, resolve_demo_database_url


def test_resolve_demo_database_url_accepts_demo_suffix() -> None:
    dsn, db_name = resolve_demo_database_url("lexilingo_demo")
    assert db_name == "lexilingo_demo"
    assert dsn.endswith("/lexilingo_demo")


@pytest.mark.parametrize("bad_name", ["lexilingo", "LEXILINGO", "lexilingo_test", "prod", ""])
def test_resolve_demo_database_url_refuses_non_demo_targets(bad_name: str) -> None:
    with pytest.raises(RuntimeError):
        resolve_demo_database_url(bad_name)


def test_demo_uuid_emits_deterministic_uuid4() -> None:
    u1 = _demo_uuid("user:demo_learner")
    u2 = _demo_uuid("user:demo_learner")
    u3 = _demo_uuid("user:demo_admin")
    assert u1 == u2
    assert u1 != u3
    assert u1.version == 4
    assert u3.version == 4
