import json

from exceptions.auth_exception import AuthException
from helpers.encryption_helper import EncryptionHelper
from sqlalchemy.orm import Session


class AuthHelper:
    """Main Authorization/Authentication class.
    - Checks users token: who he is, if he's enabled and if the token hasn't expired
    - Checks users permissions: checks if he have the perms for the resource he's tryin to access
    """

    def __init__(self, session: Session, token: str, executed_path: str, method: str, user_data: dict) -> None:
        self.encryption_helper = EncryptionHelper()
        self.executed_path = executed_path
        self.method = method
        self.token = token
        self.user = user_data

    def user_is_valid(self) -> None:
        """Checks if the user is valid by verifying the token and checking if the user is enabled."""
        decoded_payload = self.encryption_helper.decode_token(self.token)
        decrypted_token = self.encryption_helper.decrypt(decoded_payload["payload"][2:-1])
        payload: dict = json.loads(decrypted_token)

        if not payload.get("uuid") or not payload["expiration"]:
            raise AuthException.Not_Valid_Token()

        if self.encryption_helper.is_token_expired(payload["expiration"]):
            raise AuthException.Token_Expired()

        if self.user is None:
            raise AuthException.User_Not_Found()

        if self.user["enabled"] is not True:
            raise AuthException.Users_Is_Not_Active()

    @staticmethod
    def get_uuid_from_token(token: str) -> str:
        helper = EncryptionHelper()
        decoded = helper.decode_token(token)
        decrypted_token_payload = json.loads(helper.decrypt(decoded["payload"][2:-1]))
        return decrypted_token_payload["uuid"]
