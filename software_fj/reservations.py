"""Reservation entity and allowed reservation state transitions."""
from __future__ import annotations

from enum import Enum
import math

from .exceptions import InvalidReservationStateError, ReservationError
from .models import Client, Entity
from .services import Service


class ReservationStatus(str, Enum):
    PENDING = "Pending"
    CONFIRMED = "Confirmed"
    CANCELLED = "Cancelled"
    COMPLETED = "Completed"


class Reserva(Entity):
    """Reservation linking one client, one service, duration, cost and state."""

    def __init__(self, reservation_id: str, client: Client, service: Service,
                 duration: float, total_cost: float) -> None:
        super().__init__(reservation_id)
        if not isinstance(client, Client):
            raise ReservationError("A valid client object is required.")
        if not isinstance(service, Service):
            raise ReservationError("A valid service object is required.")
        if (isinstance(duration, bool) or not isinstance(duration, (int, float))
                or not math.isfinite(float(duration)) or duration <= 0):
            raise ReservationError("Duration must be a finite positive number.")
        if (isinstance(total_cost, bool) or not isinstance(total_cost, (int, float))
                or not math.isfinite(float(total_cost)) or total_cost < 0):
            raise ReservationError("Total cost must be a finite non-negative number.")
        self.client = client
        self.service = service
        self.duration = float(duration)
        self.total_cost = float(total_cost)
        self.status = ReservationStatus.PENDING

    def confirm(self) -> None:
        if self.status is not ReservationStatus.PENDING:
            raise InvalidReservationStateError("Only pending reservations can be confirmed.")
        self.service.ensure_available()
        self.status = ReservationStatus.CONFIRMED

    def cancel(self) -> None:
        if self.status not in (ReservationStatus.PENDING, ReservationStatus.CONFIRMED):
            raise InvalidReservationStateError("Only pending or confirmed reservations can be cancelled.")
        self.status = ReservationStatus.CANCELLED

    def process(self) -> None:
        if self.status is not ReservationStatus.CONFIRMED:
            raise InvalidReservationStateError("A reservation must be confirmed before processing.")
        self.status = ReservationStatus.COMPLETED

    def summary(self) -> str:
        return (f"{self.entity_id} | {self.client.name} | {self.service.name} | "
                f"{self.duration:g} units | ${self.total_cost:,.2f} | {self.status.value}")


# English alias used by the GUI and management layer.
Reservation = Reserva
