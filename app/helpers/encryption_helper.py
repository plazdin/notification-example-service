import datetime as dt

from cryptography.fernet import Fernet
from exceptions.generic_exception import GenericException
from jose import jwt
from settings.project_settings import project_settings as ps


class EncryptionHelper:
    """Helps with all encryption, decode and enconde operations.
    Used mostly in needed password and token operations.
    """

    def __init__(self) -> None:
        self._key = self._load_key()
        self.encrypter = Fernet(self._key)

    def encrypt(self, string: str) -> bytes:
        """Encrypts any string using our current secret key"""
        return self.encrypter.encrypt(string.encode())

    def decrypt(self, encrypted_string: str) -> str:
        """Decrypts any string using our current secret key"""
        return self.encrypter.decrypt(encrypted_string).decode()

    def _load_key(self) -> bytes:
        """Loads our secret key taking into account our current environment"""
        key = None
        if ps.secret_dev_key_path is None or ps.secret_real_key_path is None:
            raise GenericException.Path_For_Secret_Not_found()

        if ps.Environment.upper() == "LOCAL" or ps.Environment.upper() == "DEV":
            key = open(f"{ps.secret_dev_key_path}", "rb").read()
        else:
            key = open(f"{ps.secret_real_key_path}", "rb").read()

        if key is None:
            raise GenericException.Secret_Not_found()
        return key

    def assamble_token_expiration(self) -> str:
        """Sets token expiration **minutes_until_expiration** after today"""
        minutes_until_expiration = dt.timedelta(minutes=ps.TOKEN_EXPIRATION)
        expires_at = dt.datetime.now(tz=dt.timezone.utc) + minutes_until_expiration
        return expires_at.strftime("%Y-%m-%d %H:%M:%S")

    def assamble_password_recovery_token_expiration(self) -> str:
        """Sets token expiration **minutes_until_expiration** after today"""
        minutes_until_expiration = dt.timedelta(minutes=ps.PASS_RECOVERY_TOKEN_EXPIRATION)
        expires_at = dt.datetime.now(tz=dt.timezone.utc) + minutes_until_expiration
        return expires_at.strftime("%Y-%m-%d %H:%M:%S")

    def is_token_expired(self, expiration: str) -> bool:
        # convert string to utc datetime
        expiration_utc = dt.datetime.strptime(expiration, "%Y-%m-%d %H:%M:%S").astimezone(dt.timezone.utc)
        now = self._get_today_utc()
        if expiration_utc < now:
            return True
        return False

    def _get_today_utc(self) -> dt.datetime:
        return dt.datetime.now(tz=dt.timezone.utc)

    def encode_token(self, payload: dict) -> str:
        return jwt.encode(payload, str(self._key), algorithm="HS256")

    def decode_token(self, token: str) -> dict:
        return jwt.decode(token, str(self._key), algorithms=["HS256"])
