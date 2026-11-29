"""Tkinter interface; all labels and messages shown to the user are in English."""
from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo
import tkinter as tk
from tkinter import messagebox, ttk

from .exceptions import FJError
from .logging_config import get_logger
from .manager import SoftwareFJManager
from .models import Client
from .services import RoomReservationService, EquipmentRentalService, ConsultingService


class SoftwareFJApp(tk.Tk):
    """Desktop interface for client, service and reservation management."""

    def __init__(self, manager: SoftwareFJManager | None = None) -> None:
        super().__init__()
        self.manager = manager or SoftwareFJManager()
        self.logger = get_logger()
        self.title("Software FJ - Client and Reservation Management")
        self.geometry("1120x760")
        self.minsize(980, 680)
        self.configure(padx=12, pady=12)
        self.report_callback_exception = self._handle_unexpected_callback_error
        self._seed_services()
        self._build_interface()
        self._refresh_all()
        self._update_clock()

    def _seed_services(self) -> None:
        """Load the three service categories required by the exercise."""
        if self.manager.services:
            return
        sample_services = (
            RoomReservationService("SRV-ROOM", "Meeting Room", 50000),
            EquipmentRentalService("SRV-EQUIP", "Equipment Rental", 85000, setup_fee=15000),
            ConsultingService("SRV-CONS", "Specialized Consulting", 120000),
        )
        for service in sample_services:
            self.manager.register_service(service)

    def _build_interface(self) -> None:
        header = ttk.Frame(self)
        header.pack(fill="x", pady=(0, 10))
        title_area = ttk.Frame(header)
        title_area.pack(side="left", fill="x", expand=True)
        ttk.Label(title_area, text="SOFTWARE FJ", font=("Arial", 20, "bold")).pack(anchor="w")
        ttk.Label(title_area, text="Client, service and reservation management",
                  font=("Arial", 10)).pack(anchor="w")
        self.clock_label = ttk.Label(header, text="System time: --", font=("Arial", 9))
        self.clock_label.pack(side="right", anchor="e")

        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True)
        self.client_tab = ttk.Frame(self.tabs, padding=12)
        self.reservation_tab = ttk.Frame(self.tabs, padding=12)
        self.service_tab = ttk.Frame(self.tabs, padding=12)
        self.tabs.add(self.client_tab, text="Clients")
        self.tabs.add(self.reservation_tab, text="Reservations")
        self.tabs.add(self.service_tab, text="Services")
        self._build_clients_tab()
        self._build_reservations_tab()
        self._build_services_tab()

        ttk.Label(self,
                  text="Data is held in memory. Events and errors are recorded in logs/software_fj.log.",
                  foreground="#555555").pack(anchor="w", pady=(8, 0))

    def _build_clients_tab(self) -> None:
        form = ttk.LabelFrame(self.client_tab, text="Register a client", padding=10)
        form.pack(fill="x")
        self.client_id = tk.StringVar()
        self.client_name = tk.StringVar()
        self.client_email = tk.StringVar()
        self.client_phone = tk.StringVar()
        fields = [("Client ID", self.client_id), ("Full name", self.client_name),
                  ("Email address", self.client_email), ("Phone number", self.client_phone)]
        for col, (label, variable) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=0, column=col, sticky="w", padx=5, pady=3)
            ttk.Entry(form, textvariable=variable, width=24).grid(row=1, column=col,
                                                                  sticky="ew", padx=5, pady=3)
        ttk.Button(form, text="Add client", command=self._add_client).grid(row=1, column=4, padx=8)
        for col in range(4):
            form.columnconfigure(col, weight=1)
        self.client_tree = self._make_tree(
            self.client_tab, ("id", "name", "email", "phone"),
            ("Client ID", "Name", "Email", "Phone"))

    def _build_reservations_tab(self) -> None:
        form = ttk.LabelFrame(self.reservation_tab, text="Create a reservation", padding=10)
        form.pack(fill="x")
        self.res_id = tk.StringVar()
        self.res_client = tk.StringVar()
        self.res_service = tk.StringVar()
        self.res_duration = tk.StringVar(value="1")
        self.res_discount = tk.StringVar(value="0")
        fields = [("Reservation ID", self.res_id), ("Client ID", self.res_client),
                  ("Service ID", self.res_service), ("Duration (hours/days)", self.res_duration),
                  ("Discount (0 to 1)", self.res_discount)]
        for col, (label, variable) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=0, column=col, sticky="w", padx=4)
            ttk.Entry(form, textvariable=variable, width=19).grid(row=1, column=col,
                                                                  sticky="ew", padx=4)
        ttk.Button(form, text="Create", command=self._create_reservation).grid(row=1, column=5, padx=6)
        for col in range(5):
            form.columnconfigure(col, weight=1)

        self.res_tree = self._make_tree(
            self.reservation_tab,
            ("id", "client", "service", "duration", "cost", "status"),
            ("Reservation ID", "Client", "Service", "Duration", "Total", "Status"))
        actions = ttk.Frame(self.reservation_tab)
        actions.pack(fill="x", pady=8)
        ttk.Button(actions, text="Confirm selected", command=self._confirm_selected).pack(side="left", padx=4)
        ttk.Button(actions, text="Cancel selected", command=self._cancel_selected).pack(side="left", padx=4)
        ttk.Button(actions, text="Process selected", command=self._process_selected).pack(side="left", padx=4)
        ttk.Button(actions, text="Refresh", command=self._refresh_all).pack(side="right", padx=4)

    def _build_services_tab(self) -> None:
        form = ttk.LabelFrame(self.service_tab, text="Register a service", padding=10)
        form.pack(fill="x")
        self.service_id = tk.StringVar()
        self.service_name = tk.StringVar()
        self.service_type = tk.StringVar(value="Room reservation")
        self.service_price = tk.StringVar()
        self.service_setup_fee = tk.StringVar(value="0")
        self.service_available = tk.BooleanVar(value=True)

        ttk.Label(form, text="Service ID").grid(row=0, column=0, sticky="w", padx=5)
        ttk.Entry(form, textvariable=self.service_id, width=18).grid(row=1, column=0, sticky="ew", padx=5)
        ttk.Label(form, text="Service name").grid(row=0, column=1, sticky="w", padx=5)
        ttk.Entry(form, textvariable=self.service_name, width=24).grid(row=1, column=1, sticky="ew", padx=5)
        ttk.Label(form, text="Service type").grid(row=0, column=2, sticky="w", padx=5)
        ttk.Combobox(form, textvariable=self.service_type, state="readonly", width=23,
                     values=("Room reservation", "Equipment rental", "Specialized consulting")).grid(
                         row=1, column=2, sticky="ew", padx=5)
        ttk.Label(form, text="Unit price (COP)").grid(row=0, column=3, sticky="w", padx=5)
        ttk.Entry(form, textvariable=self.service_price, width=17).grid(row=1, column=3, sticky="ew", padx=5)
        ttk.Label(form, text="Setup fee (COP)").grid(row=0, column=4, sticky="w", padx=5)
        ttk.Entry(form, textvariable=self.service_setup_fee, width=15).grid(row=1, column=4, sticky="ew", padx=5)
        ttk.Checkbutton(form, text="Available", variable=self.service_available).grid(
            row=1, column=5, sticky="w", padx=5)
        ttk.Button(form, text="Add service", command=self._add_service).grid(
            row=1, column=6, padx=8)
        for col in range(5):
            form.columnconfigure(col, weight=1)

        ttk.Label(self.service_tab, text="Services registered in the current session",
                  font=("Arial", 11, "bold")).pack(anchor="w", pady=(12, 0))
        self.service_tree = self._make_tree(
            self.service_tab, ("id", "name", "description", "price", "status"),
            ("Service ID", "Name", "Description", "Unit price", "Status"))

    @staticmethod
    def _make_tree(parent: ttk.Frame, keys: tuple[str, ...],
                   headings: tuple[str, ...]) -> ttk.Treeview:
        wrapper = ttk.Frame(parent)
        wrapper.pack(fill="both", expand=True, pady=(12, 0))
        tree = ttk.Treeview(wrapper, columns=keys, show="headings", height=15)
        default_width = max(100, int(900 / len(keys)))
        specific_widths = {
            "id": 115, "name": 165, "email": 230, "phone": 145,
            "description": 420, "price": 135, "client": 175,
            "service": 190, "duration": 110, "cost": 140, "status": 110,
        }
        for key, heading in zip(keys, headings):
            tree.heading(key, text=heading)
            tree.column(key, width=specific_widths.get(key, default_width), anchor="w")
        scrollbar = ttk.Scrollbar(wrapper, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        return tree

    def _update_clock(self) -> None:
        self.clock_label.configure(text=f"System time: {datetime.now(ZoneInfo('America/Bogota')):%Y-%m-%d %H:%M:%S}")
        self.after(1000, self._update_clock)

    def _safe_action(self, action, success_message: str) -> None:
        """Handle one GUI action and refresh the tables even after an error."""
        try:
            action()
        except FJError as exc:
            self.logger.exception("Controlled GUI operation failed.")
            messagebox.showerror("Operation could not be completed", str(exc), parent=self)
        except Exception as exc:
            self.logger.exception("Unexpected GUI error.")
            messagebox.showerror("Unexpected error",
                                 f"The application remains active. Details: {exc}", parent=self)
        else:
            messagebox.showinfo("Success", success_message, parent=self)
        finally:
            self._refresh_all()

    def _add_client(self) -> None:
        def action() -> None:
            client = Client(self.client_id.get(), self.client_name.get(),
                            self.client_email.get(), self.client_phone.get())
            self.manager.register_client(client)
            self.client_id.set("")
            self.client_name.set("")
            self.client_email.set("")
            self.client_phone.set("")
        self._safe_action(action, "Client registered successfully.")

    def _add_service(self) -> None:
        def action() -> None:
            service_id = self.service_id.get().strip()
            name = self.service_name.get().strip()
            price = self.manager.parse_positive_amount(self.service_price.get(), "Unit price")
            service_type = self.service_type.get()
            available = self.service_available.get()
            if service_type == "Room reservation":
                service = RoomReservationService(service_id, name, price, available)
            elif service_type == "Equipment rental":
                setup_fee = self.manager.parse_positive_amount(
                    self.service_setup_fee.get(), "Setup fee", allow_zero=True)
                service = EquipmentRentalService(service_id, name, price, available, setup_fee)
            elif service_type == "Specialized consulting":
                service = ConsultingService(service_id, name, price, available)
            else:
                raise FJError("Select one of the available service types.")
            self.manager.register_service(service)
            self.service_id.set("")
            self.service_name.set("")
            self.service_price.set("")
            self.service_setup_fee.set("0")
        self._safe_action(action, "Service registered successfully.")

    def _create_reservation(self) -> None:
        def action() -> None:
            duration = self.manager.parse_duration(self.res_duration.get())
            discount = self.manager.parse_rate(self.res_discount.get(), "Discount")
            self.manager.create_reservation(
                self.res_id.get().strip(), self.res_client.get().strip(),
                self.res_service.get().strip(), duration, discount)
            self.res_id.set("")
        self._safe_action(action, "Reservation created successfully.")

    def _selected_reservation_id(self) -> str:
        selected = self.res_tree.selection()
        if not selected:
            raise FJError("Select a reservation first.")
        return str(self.res_tree.item(selected[0], "values")[0])

    def _confirm_selected(self) -> None:
        self._safe_action(lambda: self.manager.confirm_reservation(self._selected_reservation_id()),
                          "Reservation confirmed.")

    def _cancel_selected(self) -> None:
        self._safe_action(lambda: self.manager.cancel_reservation(self._selected_reservation_id()),
                          "Reservation cancelled.")

    def _process_selected(self) -> None:
        self._safe_action(lambda: self.manager.process_reservation(self._selected_reservation_id()),
                          "Reservation processed.")

    def _refresh_all(self) -> None:
        # Keep the selected reservation highlighted after an action refreshes the table.
        selected_reservation_id = None
        selected = self.res_tree.selection() if hasattr(self, "res_tree") else ()
        if selected:
            selected_reservation_id = str(
                self.res_tree.item(selected[0], "values")[0])

        for tree in (self.client_tree, self.res_tree, self.service_tree):
            for item in tree.get_children():
                tree.delete(item)
        for client in self.manager.list_clients():
            self.client_tree.insert("", "end", iid=client.entity_id, values=(
                client.entity_id, client.name, client.email, client.phone))
        for service in self.manager.list_services():
            self.service_tree.insert("", "end", iid=service.entity_id, values=(
                service.entity_id, service.name, service.describe(),
                f"${service.unit_price:,.2f}",
                "Available" if service.available else "Unavailable"))
        for reservation in self.manager.list_reservations():
            self.res_tree.insert("", "end", iid=reservation.entity_id, values=(
                reservation.entity_id, reservation.client.name, reservation.service.name,
                reservation.duration, f"${reservation.total_cost:,.2f}",
                reservation.status.value))
        if selected_reservation_id and self.res_tree.exists(selected_reservation_id):
            self.res_tree.selection_set(selected_reservation_id)

    def _handle_unexpected_callback_error(self, exc_type, exc_value, exc_traceback) -> None:
        self.logger.error("Unhandled Tkinter callback exception",
                          exc_info=(exc_type, exc_value, exc_traceback))
        messagebox.showerror("Application error",
                             "An unexpected error was logged. The application will remain open.",
                             parent=self)
