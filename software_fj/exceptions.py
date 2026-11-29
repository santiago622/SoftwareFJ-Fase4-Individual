"""Custom exceptions used by the Software FJ application."""


class FJError(Exception):
    """Base class for application errors that can be shown to the user."""


class ValidationError(FJError):
    """Raised when data entered by a user does not meet the rules."""


class DuplicateClientError(FJError):
    """Raised when a client identifier is already registered."""


class DuplicateServiceError(FJError):
    """Raised when a service identifier is already registered."""


class ClientNotFoundError(FJError):
    """Raised when a requested client does not exist."""


class ServiceNotFoundError(FJError):
    """Raised when a requested service does not exist."""


class ServiceUnavailableError(FJError):
    """Raised when a service is not available for a reservation."""


class ReservationError(FJError):
    """Raised when a reservation cannot be created or located."""


class InvalidReservationStateError(ReservationError):
    """Raised when an operation is not allowed in the current state."""
