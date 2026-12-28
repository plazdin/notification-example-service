"""Tests for ModelRepository base class."""

import pytest
from exceptions.exception_handler import APIException
from repositories.notification_repository import NotificationRepository


class TestModelRepositoryFieldNotFound:
    """Unit tests for the field_not_found fix in ModelRepository.paginate."""

    def test_paginate_raises_field_not_found_for_invalid_sort_field(self) -> None:
        """
        1. Setup:
           Instantiate NotificationRepository with session=None (the raise
           happens before any session access).

        2. Execution:
           Call paginate with a sort_field that does not exist on the model.

        3. Expected result:
           APIException is raised with error_code == "Field_Not_Found".
        """
        repo = NotificationRepository(session=None)  # type: ignore[arg-type]

        with pytest.raises(APIException) as exc_info:
            repo.paginate(sort_field="does_not_exist")

        assert exc_info.value.error_code == "Field_Not_Found"
