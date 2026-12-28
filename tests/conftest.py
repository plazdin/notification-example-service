from typing import Any
from unittest import mock

import pytest

pytest_plugins = [
    "tests.integration.fixtures.notification_fixtures",
    "tests.integration.fixtures.email_fixtures",
    "tests.fixtures",
]


def get_marks(request: Any) -> list:
    return [x.name for x in next((i.own_markers for i in getattr(request.node, "items", [request.node])), [])]


@pytest.fixture(scope="session", autouse=True)
def patches(
    request: Any,
) -> None:
    # if @pytest.mark.nopatch is used, this fixture is not auto used
    if "nopatch" in get_marks(request):
        return
    patches: dict[str, Any] = {"jose.jwt.get_unverified_claims": {"cognito:username": "TEST_USER"}}
    patched = []
    for patch in patches:
        _mock = mock.patch(target=patch, return_value=patches[patch])
        _mock.start()
        patched.append(_mock)

    def teardown() -> None:
        for _patch in patched:
            _patch.stop()

    request.addfinalizer(teardown)
