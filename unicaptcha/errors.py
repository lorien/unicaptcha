"""Exception hierarchy and error kinds.

Every class maps 1:1 to an ``ErrorKind`` value (class minus ``Error``,
SCREAMING_SNAKE). ``ProviderError`` is the unclassified catch-all and hosts
the one nested leaf, ``EmptySolutionError``.

Behavioral discipline enforced at call sites (not in these classes):

- Wrapped causes always chain: ``raise ... from cause``.
- Wrong-provider routing raises ``TypeError`` pre-flight, no network
  traffic; there is no dedicated exception for it.
- No ``SolveCancelledError`` and no ``UnknownTaskError`` — by
  construction.
"""

from __future__ import annotations

from collections.abc import Callable
from enum import Enum


class ErrorKind(Enum):
    """Classification of library errors."""

    NETWORK = "NETWORK"
    AUTHENTICATION = "AUTHENTICATION"
    INSUFFICIENT_BALANCE = "INSUFFICIENT_BALANCE"
    UNSUPPORTED_CHALLENGE = "UNSUPPORTED_CHALLENGE"
    INVALID_CHALLENGE = "INVALID_CHALLENGE"
    TASK_TIMEOUT = "TASK_TIMEOUT"
    RATE_LIMIT = "RATE_LIMIT"
    SERVICE_BUSY = "SERVICE_BUSY"
    NO_SOLUTION = "NO_SOLUTION"
    EMPTY_SOLUTION = "EMPTY_SOLUTION"
    CLIENT_CLOSED = "CLIENT_CLOSED"
    INVALID_CONFIG = "INVALID_CONFIG"
    NO_CAPTCHA_DETECTED = "NO_CAPTCHA_DETECTED"
    PROVIDER = "PROVIDER"


class UnicaptchaError(Exception):
    """Base of the library error hierarchy.

    Carries the error ``kind`` and the verbatim provider response body
    (``raw_response``) when one exists.
    """

    kind: ErrorKind
    raw_response: bytes

    def __init__(
        self,
        message: str,
        *,
        kind: ErrorKind,
        raw_response: bytes = b"",
    ) -> None:
        super().__init__(message)
        self.kind = kind
        self.raw_response = raw_response


class NetworkError(UnicaptchaError):
    """Transport-level failure (DNS, refused, TLS, timeout)."""

    def __init__(self, message: str, *, raw_response: bytes = b"") -> None:
        super().__init__(message, kind=ErrorKind.NETWORK, raw_response=raw_response)


class AuthenticationError(UnicaptchaError):
    """The provider rejected the API key."""

    def __init__(self, message: str, *, raw_response: bytes = b"") -> None:
        super().__init__(
            message, kind=ErrorKind.AUTHENTICATION, raw_response=raw_response
        )


class InsufficientBalanceError(UnicaptchaError):
    """The provider reported insufficient balance."""

    def __init__(self, message: str, *, raw_response: bytes = b"") -> None:
        super().__init__(
            message,
            kind=ErrorKind.INSUFFICIENT_BALANCE,
            raw_response=raw_response,
        )


class UnsupportedChallengeError(UnicaptchaError):
    """The provider does not support this operation for this captcha kind.

    Raised for server-side task-type rejections and client-side pre-flight
    coverage gaps alike. Never for wrong-provider routing
    (``TypeError``) or unknown task ids (``TaskStatus.UNKNOWN``).
    """

    def __init__(self, message: str, *, raw_response: bytes = b"") -> None:
        super().__init__(
            message,
            kind=ErrorKind.UNSUPPORTED_CHALLENGE,
            raw_response=raw_response,
        )


class InvalidChallengeError(UnicaptchaError):
    """A challenge was invalid client-side (validation failure)."""

    def __init__(self, message: str, *, raw_response: bytes = b"") -> None:
        super().__init__(
            message, kind=ErrorKind.INVALID_CHALLENGE, raw_response=raw_response
        )


class TaskTimeoutError(UnicaptchaError):
    """The solve/wait budget was exhausted."""

    def __init__(self, message: str, *, raw_response: bytes = b"") -> None:
        super().__init__(
            message, kind=ErrorKind.TASK_TIMEOUT, raw_response=raw_response
        )


class RateLimitError(UnicaptchaError):
    """Rate limiting exhausted the retry policy."""

    def __init__(self, message: str, *, raw_response: bytes = b"") -> None:
        super().__init__(message, kind=ErrorKind.RATE_LIMIT, raw_response=raw_response)


class ServiceBusyError(UnicaptchaError):
    """Provider capacity: no workers free."""

    def __init__(self, message: str, *, raw_response: bytes = b"") -> None:
        super().__init__(
            message, kind=ErrorKind.SERVICE_BUSY, raw_response=raw_response
        )


class NoSolutionError(UnicaptchaError):
    """Workers could not solve the captcha; no auto-resubmit."""

    def __init__(self, message: str, *, raw_response: bytes = b"") -> None:
        super().__init__(message, kind=ErrorKind.NO_SOLUTION, raw_response=raw_response)


class InvalidConfigError(UnicaptchaError):
    """A configuration value was explicitly set to an invalid value.

    ``None`` is always valid ("unspecified"); only explicit bad
    values raise.
    """

    def __init__(self, message: str) -> None:
        super().__init__(message, kind=ErrorKind.INVALID_CONFIG)


class ClientClosedError(UnicaptchaError):
    """An operation was attempted on a closed client."""

    def __init__(self, message: str, *, raw_response: bytes = b"") -> None:
        super().__init__(
            message, kind=ErrorKind.CLIENT_CLOSED, raw_response=raw_response
        )


class NoCaptchaDetectedError(UnicaptchaError):
    """Auto-solve found no supported captcha in the page."""

    def __init__(self, message: str, *, raw_response: bytes = b"") -> None:
        super().__init__(
            message,
            kind=ErrorKind.NO_CAPTCHA_DETECTED,
            raw_response=raw_response,
        )


class ProviderError(UnicaptchaError):
    """Unclassified provider error.

    Also raised for malformed responses (HTTP 200, unparseable or
    wrong-shape body) with the parse failure chained as ``__cause__`` and
    ``raw_response`` preserved.
    """

    def __init__(self, message: str, *, raw_response: bytes = b"") -> None:
        super().__init__(message, kind=ErrorKind.PROVIDER, raw_response=raw_response)


class EmptySolutionError(ProviderError):
    """A "solved" response whose solution payload was empty.

    Subclass of ``ProviderError`` with its own kind: empty answers are
    typically transient worker failures and may be retried/rerouted,
    unlike generic garbage.
    """

    def __init__(self, message: str, *, raw_response: bytes = b"") -> None:
        UnicaptchaError.__init__(
            self,
            message,
            kind=ErrorKind.EMPTY_SOLUTION,
            raw_response=raw_response,
        )


_KIND_CLASS: dict[ErrorKind, Callable[..., UnicaptchaError]] = {
    ErrorKind.NETWORK: NetworkError,
    ErrorKind.AUTHENTICATION: AuthenticationError,
    ErrorKind.INSUFFICIENT_BALANCE: InsufficientBalanceError,
    ErrorKind.UNSUPPORTED_CHALLENGE: UnsupportedChallengeError,
    ErrorKind.INVALID_CHALLENGE: InvalidChallengeError,
    ErrorKind.TASK_TIMEOUT: TaskTimeoutError,
    ErrorKind.RATE_LIMIT: RateLimitError,
    ErrorKind.SERVICE_BUSY: ServiceBusyError,
    ErrorKind.NO_SOLUTION: NoSolutionError,
    ErrorKind.EMPTY_SOLUTION: EmptySolutionError,
    ErrorKind.CLIENT_CLOSED: ClientClosedError,
    ErrorKind.INVALID_CONFIG: InvalidConfigError,
    ErrorKind.NO_CAPTCHA_DETECTED: NoCaptchaDetectedError,
    ErrorKind.PROVIDER: ProviderError,
}


def error_from_kind(
    kind: ErrorKind,
    message: str,
    raw_response: bytes = b"",
) -> UnicaptchaError:
    """Construct the exception leaf for an ``ErrorKind`` (provider mapping).

    Public so third-party adapters can raise mapped provider errors
    without touching ``unicaptcha._internal``.
    """
    if kind is ErrorKind.INVALID_CONFIG:
        return InvalidConfigError(message)
    cls = _KIND_CLASS.get(kind, ProviderError)
    return cls(message, raw_response=raw_response)


__all__ = [
    "AuthenticationError",
    "ClientClosedError",
    "EmptySolutionError",
    "ErrorKind",
    "InsufficientBalanceError",
    "InvalidChallengeError",
    "InvalidConfigError",
    "NetworkError",
    "NoCaptchaDetectedError",
    "NoSolutionError",
    "ProviderError",
    "RateLimitError",
    "ServiceBusyError",
    "TaskTimeoutError",
    "UnicaptchaError",
    "UnsupportedChallengeError",
    "error_from_kind",
]
