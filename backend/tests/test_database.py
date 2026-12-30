import pytest

from tests.database import fresh_database


@pytest.mark.parametrize("name", ["enterpriseiq", "postgres", "enterpriseiq_browser"])
def test_only_the_test_database_in_use_can_be_deleted(name):
    with pytest.raises(ValueError):
        fresh_database(name)
