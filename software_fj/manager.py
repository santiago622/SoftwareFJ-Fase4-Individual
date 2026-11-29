"""Application service layer using in-memory lists and controlled exceptions."""
from __future__ import annotations

import math
from typing import Iterable

from .exceptions import (ClientNotFoundError, DuplicateClientError, DuplicateServiceError,
                         FJError, ReservationError, ServiceNotFoundError, ValidationError)
from .logging_config import get_logger
from .models import Client
from .reservations import Reservation
from .services import Service


class SoftwareFJManager:
    """Manage clients, services and reservations without a database."""

    def __init__(self) -> None:
        # The assignment requests internal lists, so these lists are the source of truth.
        self._clients: list[Client] = []
        self._services: list[Service] = []
        self._reservations: list[Reservation] = []
        self.logger = get_logger()
        self.logger.info("Software FJ manager initialized.")

    @property
    def clients(self) -> tuple[Client, ...]:
        """Read-only view of the internally managed client list."""
        return tuple(self._clients)

    @property
    def services(self) -> tuple[Service, ...]:
        """Read-only view of the internally managed service list."""
        return tuple(self._services)

    @property
    def reservations(self) -> tuple[Reservation, ...]:
        """Read-only view of the internally managed reservation list."""
        return tuple(self._reservations)

    def register_client(self, client: Client) -> Client:
        try:
            if not isinstance(client, Client):
                raise ValidationError("A Client object is required.")
            if any(item.entity_id == client.entity_id for item in self._clients):
                raise DuplicateClientError(f"Client ID '{client.entity_id}' already exists.")
            self._clients.append(client)
        except FJError:
            self.logger.exception("Client registration failed.")
            raise
        else:
            self.logger.info("Client registered: %s", client.entity_id)
            return client
        finally:
            self.logger.info("Client registration operation finished.")

    def register_service(self, service: Service) -> Service:
        try:
            if not isinstance(service, Service):
                raise ValidationError("A Service object is required.")
            if any(item.entity_id == service.entity_id for item in self._services):
                raise DuplicateServiceError(f"Service ID '{service.entity_id}' already exists.")
            self._services.append(service)
        except FJError:
            self.logger.exception("Service registration failed.")
            raise
        else:
            self.logger.info("Service registered: %s", service.entity_id)
            return service
        finally:
            self.logger.info("Service registration operation finished.")

    def get_client(self, client_id: str) -> Client:
        try:
            return next(client for client in self._clients if client.entity_id == client_id)
        except StopIteration as exc:
            self.logger.exception("Client lookup failed: %s", client_id)
            raise ClientNotFoundError(f"Client '{client_id}' was not found.") from exc
        finally:
            self.logger.info("Client lookup operation finished: %s", client_id)

    def get_service(self, service_id: str) -> Service:
        try:
            return next(service for service in self._services if service.entity_id == service_id)
        except StopIteration as exc:
            self.logger.exception("Service lookup failed: %s", service_id)
            raise ServiceNotFoundError(f"Service '{service_id}' was not found.") from exc
        finally:
            self.logger.info("Service lookup operation finished: %s", service_id)

    def create_reservation(self, reservation_id: str, client_id: str, service_id: str,
                           duration: float, discount: float = 0.0,
                           tax_rate: float = 0.19) -> Reservation:
        try:
            if not isinstance(reservation_id, str) or not reservation_id.strip():
                raise ValidationError("Reservation ID cannot be empty.")
            if any(item.entity_id == reservation_id.strip() for item in self._reservations):
                raise ReservationError(f"Reservation ID '{reservation_id}' already exists.")
            client = self.get_client(client_id)
            service = self.get_service(service_id)
            service.ensure_available()
            total = service.calculate_cost(duration, discount, tax_rate)
            reservation = Reservation(reservation_id, client, service, duration, total)
            self._reservations.append(reservation)
        except FJError:
            self.logger.exception("Reservation creation failed.")
            raise
        else:
            self.logger.info("Reservation created: %s", reservation_id)
            return reservation
        finally:
            self.logger.info("Reservation creation operation finished.")

    def confirm_reservation(self, reservation_id: str) -> Reservation:
        reservation = self._get_reservation(reservation_id)
        try:
            reservation.confirm()
        except FJError:
            self.logger.exception("Reservation confirmation failed: %s", reservation_id)
            raise
        else:
            self.logger.info("Reservation confirmed: %s", reservation_id)
            return reservation
        finally:
            self.logger.info("Reservation confirmation operation finished.")

    def cancel_reservation(self, reservation_id: str) -> Reservation:
        reservation = self._get_reservation(reservation_id)
        try:
            reservation.cancel()
        except FJError:
            self.logger.exception("Reservation cancellation failed: %s", reservation_id)
            raise
        else:
            self.logger.info("Reservation cancelled: %s", reservation_id)
            return reservation
        finally:
            self.logger.info("Reservation cancellation operation finished.")

    def process_reservation(self, reservation_id: str) -> Reservation:
        reservation = self._get_reservation(reservation_id)
        try:
            reservation.process()
        except FJError:
            self.logger.exception("Reservation processing failed: %s", reservation_id)
            raise
        else:
            self.logger.info("Reservation completed: %s", reservation_id)
            return reservation
        finally:
            self.logger.info("Reservation processing operation finished.")

    def _get_reservation(self, reservation_id: str) -> Reservation:
        try:
            return next(item for item in self._reservations if item.entity_id == reservation_id)
        except StopIteration as exc:
            self.logger.exception("Reservation lookup failed: %s", reservation_id)
            raise ReservationError(f"Reservation '{reservation_id}' was not found.") from exc

    @staticmethod
    def parse_duration(value: str) -> float:
        """Convert GUI text to a finite positive number, preserving the root cause."""
        try:
            duration = float(value)
            if not math.isfinite(duration) or duration <= 0:
                raise ValueError("duration must be finite and positive")
            return duration
        except (TypeError, ValueError) as exc:
            raise ValidationError("Duration must be a finite positive number.") from exc

    @staticmethod
    def parse_rate(value: str, field_name: str) -> float:
        """Convert a decimal rate (0 to 1) and retain conversion details."""
        try:
            rate = float(value)
            if not math.isfinite(rate) or not 0 <= rate <= 1:
                raise ValueError(f"{field_name} must be between 0 and 1")
            return rate
        except (TypeError, ValueError) as exc:
            raise ValidationError(f"{field_name} must be a number between 0 and 1.") from exc

    @staticmethod
    def parse_positive_amount(value: str, field_name: str, allow_zero: bool = False) -> float:
        """Convert an amount and reject non-finite or out-of-range values."""
        try:
            amount = float(value)
            minimum_ok = amount >= 0 if allow_zero else amount > 0
            if not math.isfinite(amount) or not minimum_ok:
                raise ValueError(f"{field_name} is outside the allowed range")
            return amount
        except (TypeError, ValueError) as exc:
            rule = "zero or greater" if allow_zero else "greater than zero"
            raise ValidationError(f"{field_name} must be a finite number {rule}.") from exc

    def list_clients(self) -> Iterable[Client]:
        return tuple(self._clients)

    def list_services(self) -> Iterable[Service]:
        return tuple(self._services)

    def list_reservations(self) -> Iterable[Reservation]:
        return tuple(self._reservations)
