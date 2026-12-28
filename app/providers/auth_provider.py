import logging
from typing import Any

import requests
from exceptions.provider_exception import ProviderException
from requests.exceptions import ConnectionError, Timeout
from settings.project_settings import project_settings as ps

logger = logging.getLogger(f"app.{__name__}")


class AuthProvider:
    auth_service_url = ps.AUTH_SERVICE_URL

    @classmethod
    def _handler_request(
        self, url: str, method: str, payload: dict | None = None, params: list | dict | None = None
    ) -> Any:
        """
        Sends an HTTP request (GET, POST, PATCH) to the specified URL and handles errors.

        Args:
            url (str): The URL for the request.
            method (str): HTTP method ("GET", "POST", "PATCH").
            payload (dict, optional): Data for POST/PATCH requests.
            params (list, dict, optional): params parameters for the request.

        Returns:
            Any: Parsed JSON response if status code is 200.

        Raises:
            AuthServiceException: For connection errors, timeouts, or non-200 status codes.
        """
        try:
            match method:
                case "GET":
                    response = requests.get(url, params=params, timeout=10)
                case "POST":
                    response = requests.post(url, json=payload, params=params, timeout=10)
                case "PATCH":
                    response = requests.patch(url, json=payload, params=params, timeout=10)
                case _:
                    raise ValueError(f"Unsupported HTTP method: {method}")

            if response.status_code != 200:
                logger.error(f"Error in request to {url}: {response.status_code} - {response.text}")
                raise ProviderException.Auth_Provider_Response_Error()

            return response.json()

        except ConnectionError as e:
            logger.error(f"Connection error while trying to reach {url}: {e}")
            raise ProviderException.Auth_Provider_Response_Error()

        except Timeout:
            logger.error(f"Timeout error while trying to reach {url}")
            raise ProviderException.Auth_Provider_Timeout_Error()

        except Exception as e:
            logger.error(f"Unexpected error while trying to reach {url}: {e}")
            raise ProviderException.Auth_Provider_Response_Error()

    @classmethod
    def user_can_do(self, user_uuid: str, system: str | None, perms: list[str]) -> bool:
        """
        Checks if a user has the required permissions to access a resource within a specific system.

        This static method sends a POST request to the authentication provider,
        with the user's UUID, the system name, and the list of required permissions.
        It returns `True` if the user has all the necessary permissions for the given system,
        or `False` otherwise.

        Args:
            user_uuid (str): The unique UUID of the user whose permissions will be checked.
            system (str | None): The system in which permissions are being validated.
            perms (list[str]): A list of permissions to verify.

        Returns:
            bool: `True` if the user has all required permissions in the specified system, `False` otherwise.

        Example:
            user_uuid = "123e4567-e89b-12d3-a456-426614174000"
            system = "example"
            perms = ["read_user", "update_user"]
        """
        auth_url = f"{self.auth_service_url}/auth/{user_uuid}"
        payload = {"system": system, "perms": perms}
        return self._handler_request(url=auth_url, method="POST", payload=payload)

    @classmethod
    def get_user_data(self, user_uuid: str) -> dict | None:
        """
        Fetches and returns minimal user data from the authentication provider for a given user UUID.

        Args:
            user_uuid (str): The UUID of the user to fetch data for.

        Returns (dict | None):
            Example of the expected response:
            ```
            {
                "uuid": "5f9b92f0-e4b8-4319-b7fe-f9160f1c4455",
                "username": "superuser",
                "name": "superuser",
                "last_name": "superuser",
                "country_phone_code": "+54",
                "phone_number": "1112341234",
                "email": "email@email.com",
                "enabled": true,
                "last_login": "2025-02-20T13:36:55",
                "created_at": "2025-02-19T19:25:08",
                "updated_at": "2025-02-20T13:36:55",
            }
            ```

        """
        auth_url = f"{self.auth_service_url}/user/{user_uuid}"
        return self._handler_request(url=auth_url, method="GET")

    @classmethod
    def get_users_data(self, user_uuids: list[str]) -> list:
        """
        Fetches minimal user data from the authentication provider for a given list of UUIDs.
        Args:
            user_uuids (list[str]) params parameter: A list of user UUIDs to fetch data for.

        Returns (list[dict]):

            ```
            [
                {
                    "uuid": "5f9b92f0-e4b8-4319-b7fe-f9160f1c4455",
                    "username": "superuser",
                    "name": "superuser",
                    "last_name": "superuser",
                    "country_phone_code": "+54",
                    "phone_number": "1112341234",
                    "email": "email@email.com",
                    "enabled": true,
                    "last_login": "2025-02-20T13:36:55",
                    "created_at": "2025-02-19T19:25:08",
                    "updated_at": "2025-02-20T13:36:55",
                },
            ]
            ```
        """
        auth_url = f"{self.auth_service_url}/user"
        params = [("uuids", uuid) for uuid in user_uuids]
        return self._handler_request(url=auth_url, method="GET", params=params)

    @classmethod
    def get_user_full_data(self, user_uuid: str) -> dict | None:
        """
        Fetches and returns full user data from the authentication provider for a given user UUID.

        Args:
            user_uuid (str): The UUID of the user to fetch data for.

        Returns:
            dict | None: A dictionary containing user data if found, otherwise None.
            Example of the expected response:
            {
                "uuid": "5f9b92f0-e4b8-4319-b7fe-f9160f1c4455",
                "username": "superuser",
                "name": "superuser",
                "lastName": "superuser",
                "countryPhoneCode": "+54",
                "phoneNumber": "1112341234",
                "email": "superuser@email.com",
                "enabled": true,
                "lastLogin": "2025-02-20T13:36:55",
                "createdAt": "2025-02-19T19:25:08",
                "updatedAt": "2025-02-20T13:36:55",
                "roleTemplate": {
                    "id": 1,
                    "name": "superuser",
                    "description": "can do everything",
                    "enabled": true,
                    "permissions": [
                        {
                            "id": 1,
                            "name": "read_permissions"
                        },
                        {
                            "id": 2,
                            "name": "create_role"
                        },
                        ...
                    ],
                    "createdAt": "2025-02-19T19:25:08"
                }
            }
        """
        auth_url = f"{self.auth_service_url}/user/full/{user_uuid}"
        return self._handler_request(url=auth_url, method="GET")

    @classmethod
    def get_users_full_data(self, user_uuids: list[str]) -> list:
        """
        Fetches user data from the authentication provider for a given list of UUIDs.

        This method sends a GET request to the authentication service, passing the list of user UUIDs.
        The response includes a list of user data.
        Args:
            user_uuids (list[str]) params parameter: A list of user UUIDs to fetch data for.

        Returns:
        list[dict]
            [
                {
                    "uuid": "5f9b92f0-e4b8-4319-b7fe-f9160f1c4455",
                    "username": "superuser",
                    "name": "superuser",
                    "lastName": "superuser",
                    "countryPhoneCode": "+54",
                    "phoneNumber": "1112341234",
                    "email": "superuser@email.com",
                    "password": "hashed pass",
                    "enabled": true,
                    "lastLogin": "2025-02-20T13:36:55",
                    "createdAt": "2025-02-19T19:25:08",
                    "updatedAt": "2025-02-20T13:36:55",
                    "roleTemplate": {
                        "id": 1,
                        "name": "superuser",
                        "description": "can do everything",
                        "enabled": true,
                        "permissions": [
                                {
                                "id": 1,
                                "name": "read_permissions"
                                },
                                .....
                            ],
                        "createdAt": "2025-02-19T19:25:08"
                    }
                },
                {
                ....
                },
                {
                ....
                }
            ]
        """
        auth_url = f"{self.auth_service_url}/user/full"
        params = [("uuids", uuid) for uuid in user_uuids]
        return self._handler_request(url=auth_url, method="GET", params=params)

    @classmethod
    def fill_single_entity_data(cls, entity: Any, fields: list[dict]) -> Any:
        """
        Fills the specified fields of an entity that require user data.
        For example, entity.created_by, entity.updated_by, etc.
        The data is fetched from the authentication service.

        Args:
            entity (Any): The entity to be filled.
            fields (list[dict]): The fields to be filled. The come in the form of
                a list of dictionaries, where each dictionary contains the field to fill
                as a key and the uuid as a value. E.g. [{"cancel_by": "uuid" | None}, {"updated_by": "uuid" | None}]

        Returns:
            Any: The entity with the specified fields filled.

        """
        assert fields, "No fields provided to fill"

        # Build a list with all uuids to fetch
        uuids = [uuid for field_data in fields for uuid in field_data.values() if uuid is not None]
        user_data = cls.get_users_data(uuids)

        for field_data in fields:
            for field, uuid in field_data.items():
                if uuid is None:
                    continue

                # Match the uuid with the user data
                user = next((user for user in user_data if user["uuid"] == uuid), None)
                if user is None:
                    logger.warning(f"User with UUID {uuid} not found in auth service.")
                    continue

                # Fill the entity with user data
                setattr(entity, field, user)
        return entity

    @classmethod
    def fill_multiple_entities_data(cls, entities: list[Any], created_field: str, uuid_field: str) -> list[Any]:
        """
        Fills the specified field of multiple entities that require user data.
        For example, entities.created_by, entities.updated_by, etc.
        The data is fetched from the authentication service.

        Args:
            entities (list[Any]): The list of entities to be filled.
            created_field (str): The field to fill (or create) with user data.
            uuid_field (str): The field that contains the user UUID.

        Returns:
            list[Any]: The list of entities with the specified field filled with user data.
        """

        assert entities, "No entities provided to fill"
        assert created_field, "No field provided to fill"
        assert uuid_field, "No uuid field provided to match"

        # Build a list with all uuids to fetch
        uuids = [getattr(entity, uuid_field) for entity in entities if getattr(entity, uuid_field) is not None]
        user_data = cls.get_users_data(uuids)

        for entity in entities:
            uuid = getattr(entity, uuid_field)
            if uuid is None:
                setattr(entity, created_field, None)

            # Match the uuid with the user data
            user = next((user for user in user_data if user["uuid"] == uuid), None)
            if user is None:
                logger.warning(f"User with UUID {uuid} not found in auth service when filling {created_field}.")
                setattr(entity, created_field, None)

            # Fill the entity with user data
            setattr(entity, created_field, user)

        return entities
