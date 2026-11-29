"""Core domain entities for Software FJ."""
from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
import re

from .exceptions import ValidationError


class Entity(ABC):
    """Abstract parent class for the main entities in the system."""

    def __init__(self, entity_id: str) -> None:
        if not isinstance(entity_id, str) or not entity_id.strip():
            raise ValidationError("The identifier cannot be empty.")
        self._id = entity_id.strip()
        self._created_at = datetime.now()

    @property
    def entity_id(self) -> str:
        """Return the entity identifier without exposing the stored field."""
        return self._id

    @property
    def created_at(self) -> datetime:
        """Return the date and time when the object was created."""
        return self._created_at

    @abstractmethod
    def summary(self) -> str:
        """Return a short description of the object."""


class Cliente(Entity):
    """Client whose personal information is stored in private attributes."""

    def __init__(self, client_id: str, name: str, email: str, phone: str) -> None:
        super().__init__(client_id)
        self.__name = ""
        self.__email = ""
        self.__phone = ""
        self.name = name
        self.email = email
        self.phone = phone

    @property
    def name(self) -> str:
        return self.__name

    @name.setter
    def name(self, value: str) -> None:
        if not isinstance(value, str) or len(value.strip()) < 2:
            raise ValidationError("Client name must contain at least two characters.")
        self.__name = value.strip()

    @property
    def email(self) -> str:
        return self.__email

    @email.setter
    def email(self, value: str) -> None:
        if not isinstance(value, str):
            raise ValidationError("Email address must be text.")
        normalized = value.strip().lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", normalized):
            raise ValidationError("Enter a valid email address.")
        self.__email = normalized

    @property
    def phone(self) -> str:
        return self.__phone

    @phone.setter
    def phone(self, value: str) -> None:
        if not isinstance(value, str):
            raise ValidationError("Phone number must be entered as text.")
        cleaned = value.strip()
        if not cleaned or not re.fullmatch(r"[+0-9\s().-]+", cleaned):
            raise ValidationError("Phone number contains unsupported characters.")
        digits = re.sub(r"\D", "", cleaned)
        if not 7 <= len(digits) <= 15:
            raise ValidationError("Phone number must contain between 7 and 15 digits.")
        self.__phone = digits

    def summary(self) -> str:
        return f"{self.entity_id} - {self.name} ({self.email})"


# English alias used by the GUI and service layer.
Client = Cliente
