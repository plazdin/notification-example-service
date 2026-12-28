from typing import Any

import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration
from sentry_sdk.integrations.starlette import StarletteIntegration


class SentryHandler:
    ATTACH_STACKTRACE = True
    # Set traces sample rate to capture transactions for performance monitoring
    DEFAULT_TRACES_SAMPLE_RATE = 0.005
    # Set profiles to profile % of sample transactions (adjust in production)
    DEFAULT_PROFILES_SAMPLE_RATE = 0.005

    @staticmethod
    def init(**kwargs: Any) -> None:
        if "dsn" not in kwargs:
            return

        sentry_sdk.init(
            kwargs["dsn"],
            before_send=kwargs.get("before_send", SentryHandler.sentry_before_send),
            traces_sampler=kwargs.get("traces_sampler", SentryHandler.traces_sampler),
            profiles_sampler=kwargs.get("profiles_sampler", SentryHandler.profiles_sampler),
            environment=kwargs.get("environment"),
            attach_stacktrace=kwargs.get("attach_stacktrace", SentryHandler.ATTACH_STACKTRACE),
            integrations=[
                StarletteIntegration(transaction_style="url"),
                FastApiIntegration(transaction_style="url"),
                SqlalchemyIntegration(),
            ],
        )

    @staticmethod
    def set_tag(name: str, value: str | None) -> None:
        sentry_sdk.set_tag(name, value)

    @staticmethod
    def sentry_before_send(event: dict, hints: Any) -> dict | None:
        if "exception" not in event and "exc_info" not in hints:
            return None
        return event

    @staticmethod
    def traces_sampler(sample_ctx: Any) -> float:
        return SentryHandler.DEFAULT_TRACES_SAMPLE_RATE

    @staticmethod
    def profiles_sampler(sample_ctx: Any) -> float:
        return SentryHandler.DEFAULT_PROFILES_SAMPLE_RATE


def filter_api_exception(event: dict, hints: dict) -> dict | None:
    """
    This function is called before sending the event to Sentry.
    The purpose of this function is to determine if the exception should be reported to Sentry or not.
    If so, and the exception is an instance of APIException, it will be marked as handled.
    """

    return event
