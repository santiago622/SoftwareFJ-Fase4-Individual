"""Start the Software FJ Tkinter application."""
import tkinter as tk
from tkinter import messagebox

from software_fj.gui import SoftwareFJApp
from software_fj.logging_config import get_logger


def main() -> None:
    logger = get_logger()
    try:
        app = SoftwareFJApp()
        app.mainloop()
    except tk.TclError as exc:
        logger.exception("Tkinter could not start.")
        try:
            messagebox.showerror("Startup error", f"Tkinter could not start: {exc}")
        except tk.TclError:
            print(f"Tkinter could not start: {exc}")
    except Exception:
        logger.exception("Unexpected application startup failure.")
        print("The application could not start. See logs/software_fj.log for details.")


if __name__ == "__main__":
    main()
