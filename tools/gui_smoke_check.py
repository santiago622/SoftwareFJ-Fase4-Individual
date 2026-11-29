"""Basic Tkinter integration check for the Software FJ interface.

Run this script in a graphical session. On Linux without a display, use:
    xvfb-run -a python3 tools/gui_smoke_check.py
"""

import sys
from pathlib import Path
import tkinter.messagebox as messagebox

# Ensure the project root is importable when this file is run from tools/.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from software_fj.gui import SoftwareFJApp


# Suppress modal dialogs so the check can run without manual clicks.
messagebox.showinfo = lambda *args, **kwargs: None
messagebox.showerror = lambda *args, **kwargs: None


def main() -> None:
    app = SoftwareFJApp()
    app.update_idletasks()
    app.update()

    # Register a client through the same callback used by the Add client button.
    app.client_id.set("GUI-001")
    app.client_name.set("Daniel Rojas")
    app.client_email.set("daniel@example.com")
    app.client_phone.set("3005556677")
    app._add_client()
    app.update()

    # Register a room service from the Services tab.
    app.tabs.select(app.service_tab)
    app.service_id.set("GUI-SRV-01")
    app.service_name.set("Training Room")
    app.service_type.set("Room reservation")
    app.service_price.set("60000")
    app._add_service()
    app.update()

    # Create, confirm and process a reservation from the GUI callbacks.
    app.tabs.select(app.reservation_tab)
    app.res_id.set("GUI-RES-01")
    app.res_client.set("GUI-001")
    app.res_service.set("GUI-SRV-01")
    app.res_duration.set("1.5")
    app.res_discount.set("0.05")
    app._create_reservation()
    app.update()
    first_item = app.res_tree.get_children()[0]
    app.res_tree.selection_set(first_item)
    app._confirm_selected()
    app._process_selected()
    app.update()

    # Invalid input must be handled without destroying the application window.
    app.client_id.set("GUI-002")
    app.client_name.set("Invalid Client")
    app.client_email.set("invalid-email")
    app.client_phone.set("3005556678")
    app._add_client()
    app.update()

    assert app.winfo_exists(), "The Tkinter window closed after a handled error."
    assert len(app.manager.clients) == 1, "The invalid client was added."
    assert app.manager.reservations[0].status.value == "Completed"
    print("GUI smoke check passed: client, service, reservation and handled error.")
    app.destroy()


if __name__ == "__main__":
    main()
