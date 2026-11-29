import math
import unittest

from software_fj.exceptions import (
    ClientNotFoundError,
    DuplicateClientError,
    DuplicateServiceError,
    InvalidReservationStateError,
    ReservationError,
    ServiceUnavailableError,
    ValidationError,
)
from software_fj.manager import SoftwareFJManager
from software_fj.models import Client, Cliente, Entity
from software_fj.reservations import ReservationStatus
from software_fj.services import (
    ConsultingService,
    Service,
    Servicio,
    EquipmentRentalService,
    RoomReservationService,
)


class SoftwareFJTests(unittest.TestCase):
    def setUp(self):
        self.manager = SoftwareFJManager()
        self.client = Client("C100", "Sofia Ramirez", "sofia@example.com", "3001234567")
        self.manager.register_client(self.client)
        self.room = RoomReservationService("S100", "Meeting Room", 50000)
        self.equipment = EquipmentRentalService("S200", "Laptop Rental", 70000, setup_fee=10000)
        self.consulting = ConsultingService("S300", "IT Consulting", 110000)
        for service in (self.room, self.equipment, self.consulting):
            self.manager.register_service(service)

    def test_manager_uses_internal_lists(self):
        self.assertIsInstance(self.manager._clients, list)
        self.assertIsInstance(self.manager._services, list)
        self.assertIsInstance(self.manager._reservations, list)
        self.assertIsInstance(self.manager.clients, tuple)
        self.assertIsInstance(self.manager.services, tuple)
        self.assertIsInstance(self.manager.reservations, tuple)

    def test_anexo_class_names_are_available(self):
        self.assertIs(Client, Cliente)
        self.assertEqual(Client.__name__, "Cliente")
        self.assertIs(Service, Servicio)
        self.assertEqual(Service.__name__, "Servicio")

    def test_abstract_classes_cannot_be_instantiated(self):
        with self.assertRaises(TypeError):
            Entity("E001")
        with self.assertRaises(TypeError):
            Service("S001", "Abstract", 1000)

    def test_public_collections_do_not_allow_external_append(self):
        client_snapshot = self.manager.clients
        with self.assertRaises(AttributeError):
            client_snapshot.append(Client("C200", "Other User", "other@example.com", "3001234568"))
        self.assertEqual(len(self.manager.clients), 1)

    def test_client_personal_data_uses_name_mangled_private_fields(self):
        self.assertFalse(hasattr(self.client, "_name"))
        self.assertFalse(hasattr(self.client, "_email"))
        self.assertFalse(hasattr(self.client, "_phone"))
        self.assertEqual(self.client._Cliente__name, "Sofia Ramirez")
        self.assertEqual(self.client._Cliente__email, "sofia@example.com")
        self.assertEqual(self.client._Cliente__phone, "3001234567")

    def test_client_property_setters_keep_validation(self):
        self.client.name = "Sofia R."
        self.client.email = "SOFIA.R@example.com"
        self.client.phone = "+57 300 123 4567"
        self.assertEqual(self.client.name, "Sofia R.")
        self.assertEqual(self.client.email, "sofia.r@example.com")
        self.assertEqual(self.client.phone, "573001234567")
        with self.assertRaises(ValidationError):
            self.client.email = "not-an-email"
        self.assertEqual(self.client.email, "sofia.r@example.com")

    def test_invalid_client_name_is_rejected(self):
        with self.assertRaises(ValidationError):
            Client("C108", " ", "test@example.com", "3001234567")

    def test_invalid_equipment_setup_fee_is_rejected(self):
        with self.assertRaises(ValidationError):
            EquipmentRentalService("S901", "Laptop", 50000, setup_fee=-1)

    def test_room_service_rejects_duration_over_one_day(self):
        with self.assertRaises(ValidationError):
            self.room.calculate_cost(25)

    def test_duplicate_reservation_id_is_rejected(self):
        self.manager.create_reservation("R109", "C100", "S100", 1)
        with self.assertRaises(ReservationError):
            self.manager.create_reservation("R109", "C100", "S100", 1)

    def test_cancelled_reservation_cannot_be_confirmed(self):
        reservation = self.manager.create_reservation("R110", "C100", "S100", 1)
        self.manager.cancel_reservation("R110")
        with self.assertRaises(InvalidReservationStateError):
            self.manager.confirm_reservation("R110")
        self.assertEqual(reservation.status, ReservationStatus.CANCELLED)

    def test_client_is_registered(self):
        self.assertIn(self.client, self.manager.clients)

    def test_invalid_email_is_rejected(self):
        with self.assertRaises(ValidationError):
            Client("C101", "Test User", "invalid", "3001234567")

    def test_invalid_phone_is_rejected(self):
        with self.assertRaises(ValidationError):
            Client("C102", "Test User", "test@example.com", "123")

    def test_phone_with_letters_is_rejected(self):
        with self.assertRaises(ValidationError):
            Client("C103", "Test User", "test2@example.com", "abc3001234567")

    def test_duplicate_client_is_rejected(self):
        with self.assertRaises(DuplicateClientError):
            self.manager.register_client(self.client)

    def test_duplicate_service_is_rejected(self):
        with self.assertRaises(DuplicateServiceError):
            self.manager.register_service(self.room)

    def test_non_finite_service_price_is_rejected(self):
        for value in (float("nan"), float("inf"), True):
            with self.subTest(value=value):
                with self.assertRaises(ValidationError):
                    RoomReservationService("S999", "Invalid", value)

    def test_polymorphic_service_costs(self):
        self.assertEqual(self.room._calculate_subtotal(2), 100000)
        self.assertEqual(self.equipment._calculate_subtotal(2), 150000)
        self.assertEqual(self.consulting._calculate_subtotal(2), 220000)

    def test_cost_variants(self):
        self.assertEqual(self.room.calculate_cost(1, 0, 0), 50000)
        self.assertEqual(self.room.calculate_cost(1, 0.1, 0), 45000)
        self.assertEqual(self.room.calculate_cost(1, 0.1, 0.19), 53550)

    def test_invalid_cost_rates_are_rejected(self):
        with self.assertRaises(ValidationError):
            self.room.calculate_cost(1, float("nan"), 0.19)
        with self.assertRaises(ValidationError):
            self.room.calculate_cost(1, 0, float("inf"))

    def test_create_and_confirm_reservation(self):
        reservation = self.manager.create_reservation("R100", "C100", "S100", 2)
        self.assertEqual(reservation.status, ReservationStatus.PENDING)
        self.manager.confirm_reservation("R100")
        self.assertEqual(reservation.status, ReservationStatus.CONFIRMED)

    def test_process_requires_confirmation(self):
        self.manager.create_reservation("R101", "C100", "S100", 1)
        with self.assertRaises(InvalidReservationStateError):
            self.manager.process_reservation("R101")

    def test_service_unavailable_is_rejected(self):
        service = RoomReservationService("S400", "Unavailable Room", 50000, available=False)
        self.manager.register_service(service)
        with self.assertRaises(ServiceUnavailableError):
            self.manager.create_reservation("R102", "C100", "S400", 1)

    def test_missing_client_exception_is_chained(self):
        with self.assertRaises(ClientNotFoundError) as caught:
            self.manager.create_reservation("R103", "UNKNOWN", "S100", 1)
        self.assertIsInstance(caught.exception.__cause__, StopIteration)

    def test_duration_parser_chains_conversion_error(self):
        with self.assertRaises(ValidationError) as caught:
            self.manager.parse_duration("not a number")
        self.assertIsInstance(caught.exception.__cause__, ValueError)

    def test_nan_duration_is_rejected(self):
        with self.assertRaises(ValidationError):
            self.manager.create_reservation("R106", "C100", "S100", math.nan)

    def test_cancel_reservation(self):
        reservation = self.manager.create_reservation("R104", "C100", "S100", 1)
        self.manager.cancel_reservation("R104")
        self.assertEqual(reservation.status, ReservationStatus.CANCELLED)

    def test_reservation_lifecycle(self):
        reservation = self.manager.create_reservation("R105", "C100", "S300", 1)
        self.manager.confirm_reservation("R105")
        self.manager.process_reservation("R105")
        self.assertEqual(reservation.status, ReservationStatus.COMPLETED)


if __name__ == "__main__":
    unittest.main(verbosity=2)
