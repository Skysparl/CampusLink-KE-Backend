from app.database import _normalise


def test_postgres_urls_get_the_driver_name():
    assert _normalise("postgres://u:p@h/db") == "postgresql+psycopg://u:p@h/db"
    assert _normalise("postgresql://u:p@h/db") == "postgresql+psycopg://u:p@h/db"


def test_other_urls_are_left_alone():
    assert _normalise("sqlite:///./x.db") == "sqlite:///./x.db"
    assert _normalise("postgresql+psycopg://u:p@h/db") == "postgresql+psycopg://u:p@h/db"
