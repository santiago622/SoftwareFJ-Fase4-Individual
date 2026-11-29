"""Abstract service and the three specialized Software FJ services."""
from __future__ import annotations

from abc import abstractmethod
import math
from typing import overload

from .exceptions import ServiceUnavailableError, ValidationError
from .models import Entity


def _is_finite_number(value: object) -> bool:
    """Return True only for finite int/float values (bool is not a price)."""
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


class Servicio(Entity):
    """Abstract service with common price rules and cost calculation variants."""

    def __init__(self, service_id: str, name: str, unit_price: float,
                 available: bool = True) -> None:
        super().__init__(service_id)
        if not isinstance(name, str) or not name.strip():
            raise ValidationError("Service name cannot be empty.")
        if not _is_finite_number(unit_price) or unit_price <= 0:
            raise ValidationError("Service unit price must be a finite number greater than zero.")
        if not isinstance(available, bool):
            raise ValidationError("Service availability must be True or False.")
        self.name = name.strip()
        self.unit_price = float(unit_price)
        self.available = available

    @abstractmethod
    def describe(self) -> str:
        """Describe the type of service."""

    @abstractmethod
    def _calculate_subtotal(self, duration: float) -> float:
        """Apply the pricing rule specific to each service."""

    @abstractmethod
    def validate_parameters(self, duration: float) -> None:
        """Validate the duration used by the specialized service."""

    @staticmethod
    def _validate_duration_range(duration: float, maximum: float, unit: str) -> None:
        if not _is_finite_number(duration):
            raise ValidationError("Duration must be a finite numeric value.")
        if duration <= 0 or duration > maximum:
            raise ValidationError(f"Duration must be greater than 0 and no more than {maximum:g} {unit}.")

    @overload
    def calculate_cost(self, duration: float) -> float: ...

    @overload
    def calculate_cost(self, duration: float, discount: float) -> float: ...

    @overload
    def calculate_cost(self, duration: float, discount: float, tax_rate: float) -> float: ...

    def calculate_cost(self, duration: float, discount: float = 0.0,
                       tax_rate: float = 0.19) -> float:
        """Calculate the total using one, two, or three supplied arguments.

        Python uses optional parameters for these call variants; the overload
        declarations document the accepted signatures for type checkers.
        """
        self.validate_parameters(duration)
        if not _is_finite_number(discount) or not 0 <= discount <= 1:
            raise ValidationError("Discount must be a finite value between 0 and 1.")
        if not _is_finite_number(tax_rate) or not 0 <= tax_rate <= 1:
            raise ValidationError("Tax rate must be a finite value between 0 and 1.")
        subtotal = self._calculate_subtotal(float(duration))
        total = subtotal * (1 - float(discount)) * (1 + float(tax_rate))
        if not math.isfinite(total):
            raise ValidationError("The calculated total is outside the supported numeric range.")
        return round(total, 2)

    def ensure_available(self) -> None:
        if not self.available:
            raise ServiceUnavailableError(f"Service '{self.name}' is currently unavailable.")

    def summary(self) -> str:
        state = "Available" if self.available else "Unavailable"
        return f"{self.name} | ${self.unit_price:,.2f} per unit | {state}"


class RoomReservationService(Servicio):
    """Meeting room reservation charged by the hour."""

    def describe(self) -> str:
        return "Meeting room reservation with presentation facilities."

    def validate_parameters(self, duration: float) -> None:
        self._validate_duration_range(duration, 24, "hours")

    def _calculate_subtotal(self, duration: float) -> float:
        return self.unit_price * duration


class EquipmentRentalService(Servicio):
    """Equipment rental charged by the day, including a one-time setup fee."""

    def __init__(self, service_id: str, name: str, unit_price: float,
                 available: bool = True, setup_fee: float = 15000.0) -> None:
        super().__init__(service_id, name, unit_price, available)
        if not _is_finite_number(setup_fee) or setup_fee < 0:
            raise ValidationError("Setup fee must be a finite number and cannot be negative.")
        self.setup_fee = float(setup_fee)

    def describe(self) -> str:
        return "Technology equipment rental, including a one-time setup fee."

    def validate_parameters(self, duration: float) -> None:
        self._validate_duration_range(duration, 30, "days")

    def _calculate_subtotal(self, duration: float) -> float:
        return self.unit_price * duration + self.setup_fee


class ConsultingService(Servicio):
    """Specialized professional consulting charged by the hour."""

    def describe(self) -> str:
        return "Specialized professional consulting and advisory session."

    def validate_parameters(self, duration: float) -> None:
        self._validate_duration_range(duration, 12, "hours")

    def _calculate_subtotal(self, duration: float) -> float:
        return self.unit_price * duration


# English alias used by the GUI and management layer.
Service = Servicio
