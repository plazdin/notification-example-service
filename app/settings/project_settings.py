from pydantic_settings import BaseSettings, SettingsConfigDict


class ProjectSettings(BaseSettings):
    """
    Here goes any project specific settings.
    """

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    DEBUG: bool | None = True

    # Environment is a required field
    Environment: str = "LOCAL"

    RootPath: str | None = None
    CORSOrigins: list[str] | None = ["*"]
    secret_dev_key_path: str | None = "/workdir/app/settings/dev_secret.key"
    secret_real_key_path: str | None = "/workdir/app/settings/prod_secret.key"
    TOKEN_EXPIRATION: int | None = None
    AUTH_SERVICE_URL: str | None = None
    SENTRY_DSN: str | None = None
    SYSTEM_NAME: str | None = None
    SHOW_EXCEPTIONS: bool | None = False
    PROVIDER_DEFAULT_TIMEOUT: int | None = 10

    # SMTP / Email settings
    EMAIL_SENDER: str | None = None
    EMAIL_SENDER_PASS: str | None = None
    EMAIL_DEFAULT_SENDER_NAME: str = "EXAMPLE"
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USE_TLS: bool = True

    # When set, all outgoing emails redirect to this address
    OVERRIDE_RECEIPT_EMAIL: str | None = None

    # System CC URL
    SYSTEM_CC_URL: str | None = None
    NEXUS_CC_URL: str | None = None


project_settings = ProjectSettings()
