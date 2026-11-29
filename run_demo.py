"""Run valid and invalid Software FJ operations without stopping on errors."""
from software_fj.logging_config import get_logger
from software_fj.manager import SoftwareFJManager
from software_fj.models import Client
from software_fj.services import (ConsultingService, EquipmentRentalService,
                                  RoomReservationService)


def run_scenario(label, operation, expect_error=False):
    """Run one scenario and return whether the observed result was expected."""
    logger = get_logger()
    try:
        result = operation()
    except Exception as exc:
        if expect_error:
            logger.exception("Expected error in scenario '%s': %s",
                             label, type(exc).__name__)
            print(f"[PASS - EXPECTED ERROR] {label}: {type(exc).__name__}: {exc}")
            return True
        logger.exception("Unexpected failure in scenario '%s'.", label)
        print(f"[FAIL] {label}: {type(exc).__name__}: {exc}")
        return False
    else:
        if expect_error:
            logger.error("Scenario '%s' should have failed but completed.", label)
            print(f"[FAIL - ERROR NOT RAISED] {label}: {result}")
            return False
        logger.info("Scenario completed: %s", label)
        print(f"[PASS] {label}: {result if result is not None else 'completed'}")
        return True
    finally:
        logger.info("Scenario finished: %s", label)


def main() -> None:
    manager = SoftwareFJManager()
    results = []
    results.append(run_scenario(
        "1. Register valid client",
        lambda: manager.register_client(Client("C001", "Ana Torres", "ana@example.com", "3001234567")).summary()))
    results.append(run_scenario(
        "2. Register second valid client",
        lambda: manager.register_client(Client("C002", "Luis Gomez", "luis@example.com", "3107654321")).summary()))
    results.append(run_scenario(
        "3. Reject invalid email",
        lambda: Client("C003", "Bad Email", "not-an-email", "3001234567"), True))
    results.append(run_scenario(
        "4. Reject invalid phone",
        lambda: Client("C004", "Bad Phone", "phone@example.com", "123"), True))
    results.append(run_scenario(
        "5. Reject phone number containing letters",
        lambda: Client("C005", "Bad Phone", "phone2@example.com", "abc3001234567"), True))
    results.append(run_scenario(
        "6. Reject duplicate client ID",
        lambda: manager.register_client(Client("C001", "Duplicate", "dup@example.com", "3001234567")), True))
    results.append(run_scenario(
        "7. Register room service",
        lambda: manager.register_service(RoomReservationService("S001", "Meeting Room", 50000)).summary()))
    results.append(run_scenario(
        "8. Register equipment service",
        lambda: manager.register_service(EquipmentRentalService("S002", "Projector Rental", 80000, setup_fee=15000)).summary()))
    results.append(run_scenario(
        "9. Register consulting service",
        lambda: manager.register_service(ConsultingService("S003", "IT Consulting", 120000)).summary()))
    results.append(run_scenario(
        "10. Reject invalid service price",
        lambda: RoomReservationService("S004", "Invalid", -1), True))
    results.append(run_scenario(
        "11. Reject non-finite service price",
        lambda: RoomReservationService("S005", "Invalid", float("nan")), True))
    results.append(run_scenario(
        "12. Register unavailable service",
        lambda: manager.register_service(RoomReservationService("S006", "Closed Room", 45000, available=False)).summary()))
    results.append(run_scenario(
        "13. Reject reservation for unavailable service",
        lambda: manager.create_reservation("R001", "C001", "S006", 1), True))
    results.append(run_scenario(
        "14. Create valid room reservation",
        lambda: manager.create_reservation("R002", "C001", "S001", 2).summary()))
    results.append(run_scenario(
        "15. Confirm reservation",
        lambda: manager.confirm_reservation("R002").status.value))
    results.append(run_scenario(
        "16. Process confirmed reservation",
        lambda: manager.process_reservation("R002").status.value))
    results.append(run_scenario(
        "17. Reject missing client",
        lambda: manager.create_reservation("R003", "C999", "S001", 1), True))
    results.append(run_scenario(
        "18. Reject missing service",
        lambda: manager.create_reservation("R004", "C001", "S999", 1), True))
    results.append(run_scenario(
        "19. Reject negative duration",
        lambda: manager.create_reservation("R005", "C001", "S001", -5), True))
    results.append(run_scenario(
        "20. Reject NaN duration",
        lambda: manager.create_reservation("R006", "C001", "S001", float("nan")), True))
    results.append(run_scenario(
        "21. Reject discount above allowed range",
        lambda: manager.create_reservation("R007", "C001", "S001", 1, 1.5), True))
    results.append(run_scenario(
        "22. Create pending reservation for state validation",
        lambda: manager.create_reservation("R008", "C002", "S002", 1).summary()))
    results.append(run_scenario(
        "23. Reject processing before confirmation",
        lambda: manager.process_reservation("R008"), True))
    results.append(run_scenario(
        "24. Cancel pending reservation",
        lambda: manager.cancel_reservation("R008").status.value))
    results.append(run_scenario(
        "25. Reject cancellation after cancellation",
        lambda: manager.cancel_reservation("R008"), True))
    results.append(run_scenario(
        "26. Cost variant with duration only",
        lambda: f"${manager.get_service('S001').calculate_cost(1):,.2f}"))
    results.append(run_scenario(
        "27. Cost variant with discount",
        lambda: f"${manager.get_service('S001').calculate_cost(1, 0.10):,.2f}"))
    results.append(run_scenario(
        "28. Cost variant with discount and tax",
        lambda: f"${manager.get_service('S001').calculate_cost(1, 0.10, 0.05):,.2f}"))
    results.append(run_scenario(
        "29. Chain invalid duration conversion",
        lambda: manager.parse_duration("two hours"), True))
    results.append(run_scenario(
        "30. Reject non-finite discount",
        lambda: manager.parse_rate("nan", "Discount"), True))
    results.append(run_scenario(
        "31. Verify program remains responsive after errors",
        lambda: f"Clients={len(tuple(manager.list_clients()))}, "
                f"Services={len(tuple(manager.list_services()))}, "
                f"Reservations={len(tuple(manager.list_reservations()))}"))

    passed = sum(results)
    print(f"\nSimulation result: {passed}/{len(results)} scenarios behaved as expected.")
    print("Review logs/software_fj.log for successful events and handled errors.")
    if passed != len(results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
