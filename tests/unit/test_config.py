from railmind_ai.core.config import Settings


def test_mysql_url_keeps_password_as_a_url_component() -> None:
    settings = Settings(db_user="railmind", db_password="local@password")

    assert settings.database_url.drivername == "mysql+mysqlconnector"
    assert settings.database_url.username == "railmind"
    assert settings.database_url.password == "local@password"
    assert settings.database_url.host == "localhost"
    assert settings.database_url.port == 3306
    assert settings.database_url.database == "railmind"
