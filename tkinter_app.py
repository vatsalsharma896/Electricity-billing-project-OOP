"""
Electricity Billing System - tkinter_app.py

Student: Vatsal Sharma
Roll No.: 26UCES0315
Project: Electricity Billing System (OOP Project, 2026-27)

This is the simple Tkinter desktop screen for the project.
It only takes input and shows output in a window.
All classes and bill calculations come from logic.py, so the
same OOP logic is shared by main.py, this desktop app and
streamlit_app.py.

Run it with:
    python3 tkinter_app.py
"""

import tkinter as tk
from tkinter import messagebox, ttk

# Import the existing OOP classes. No billing logic is rewritten here.
from logic import BillingOffice, CommercialConsumer, Consumer


class ElectricityBillingApp:
    """Tkinter window for the Electricity Billing System."""

    def __init__(self, root):
        self.root = root
        self.root.title("Electricity Billing System - Vatsal Sharma")
        self.root.geometry("920x640")
        self.root.minsize(820, 560)

        # BillingOffice loads data.json and provides every operation.
        self.office = BillingOffice()

        self.create_widgets()
        self.view_bills()

    # ------------------------------------------------------------------
    # Window layout
    # ------------------------------------------------------------------

    def create_widgets(self):
        """Create the heading, form, buttons, bill box and table."""
        # Use a clean built-in theme if it is available.
        style = ttk.Style()
        if "clam" in style.theme_names():
            style.theme_use("clam")

        heading = ttk.Label(
            self.root,
            text="⚡ Electricity Billing System",
            font=("Helvetica", 18, "bold"),
        )
        heading.pack(pady=(14, 2))

        sub_heading = ttk.Label(
            self.root,
            text="OOP Project 2026-27 | Vatsal Sharma | Roll No.: 26UCES0315",
        )
        sub_heading.pack(pady=(0, 12))

        # Main area: form on the left, bill + table on the right.
        main_frame = ttk.Frame(self.root, padding=12)
        main_frame.pack(fill="both", expand=True)

        form_frame = ttk.LabelFrame(
            main_frame, text="Consumer Details", padding=12
        )
        form_frame.pack(side="left", fill="y", padx=(0, 12))

        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side="left", fill="both", expand=True)

        # --- Consumer type ---
        ttk.Label(form_frame, text="Consumer Type").grid(
            row=0, column=0, sticky="w", pady=4
        )
        self.consumer_type = tk.StringVar(value="Domestic")

        type_frame = ttk.Frame(form_frame)
        type_frame.grid(row=0, column=1, sticky="w", pady=4)
        ttk.Radiobutton(
            type_frame,
            text="Domestic",
            value="Domestic",
            variable=self.consumer_type,
            command=self.update_business_field,
        ).pack(side="left")
        ttk.Radiobutton(
            type_frame,
            text="Commercial",
            value="Commercial",
            variable=self.consumer_type,
            command=self.update_business_field,
        ).pack(side="left", padx=(10, 0))

        # --- Text fields ---
        # Each field is stored in a StringVar so its value is easy to read.
        self.consumer_id = tk.StringVar()
        self.name = tk.StringVar()
        self.address = tk.StringVar()
        self.business_name = tk.StringVar()
        self.units = tk.StringVar()

        fields = [
            ("Consumer ID *", self.consumer_id),
            ("Consumer Name *", self.name),
            ("Address", self.address),
            ("Business Name", self.business_name),
            ("Units Consumed *", self.units),
        ]

        self.entries = {}
        for row, (label, variable) in enumerate(fields, start=1):
            ttk.Label(form_frame, text=label).grid(
                row=row, column=0, sticky="w", pady=5
            )
            entry = ttk.Entry(form_frame, textvariable=variable, width=28)
            entry.grid(row=row, column=1, sticky="w", pady=5)
            self.entries[label] = entry

        # Business name is only needed for a commercial consumer.
        self.business_entry = self.entries["Business Name"]
        self.update_business_field()

        # --- Buttons ---
        ttk.Button(
            form_frame, text="Add Consumer", command=self.add_consumer
        ).grid(row=6, column=0, columnspan=2, sticky="ew", pady=(14, 6))

        ttk.Button(
            form_frame,
            text="Calculate Bill",
            command=self.calculate_bill,
        ).grid(row=7, column=0, columnspan=2, sticky="ew", pady=6)

        ttk.Button(
            form_frame,
            text="Update Units & Calculate",
            command=self.update_units,
        ).grid(row=8, column=0, columnspan=2, sticky="ew", pady=6)

        ttk.Button(
            form_frame, text="View Bills", command=self.view_bills
        ).grid(row=9, column=0, columnspan=2, sticky="ew", pady=6)

        ttk.Button(
            form_frame, text="Clear Form", command=self.clear_form
        ).grid(row=10, column=0, columnspan=2, sticky="ew", pady=6)

        ttk.Label(
            form_frame,
            text="Tip: double-click a row in the table\nto select that consumer.",
        ).grid(row=11, column=0, columnspan=2, sticky="w", pady=(12, 0))

        # --- Bill result box ---
        bill_frame = ttk.LabelFrame(
            right_frame, text="Bill Breakdown", padding=10
        )
        bill_frame.pack(fill="x", pady=(0, 12))

        self.bill_text = tk.Text(bill_frame, height=8, width=58)
        self.bill_text.pack(fill="x")
        self.show_message_in_bill_box(
            "Add a consumer or select one from the table,\n"
            "then calculate the bill."
        )

        # --- Bills table ---
        table_frame = ttk.LabelFrame(
            right_frame, text="All Consumers & Bills", padding=10
        )
        table_frame.pack(fill="both", expand=True)

        columns = ("id", "name", "type", "units", "total")
        self.table = ttk.Treeview(
            table_frame, columns=columns, show="headings", height=10
        )

        headings = {
            "id": ("Consumer ID", 110),
            "name": ("Name", 160),
            "type": ("Type", 110),
            "units": ("Units", 90),
            "total": ("Total Bill (Rs.)", 140),
        }
        for column, (title, width) in headings.items():
            self.table.heading(column, text=title)
            self.table.column(column, width=width, anchor="center")

        self.table.pack(fill="both", expand=True)
        self.table.bind("<Double-1>", self.select_from_table)

        # --- Status line at the bottom ---
        self.status = tk.StringVar(value="Ready.")
        ttk.Label(self.root, textvariable=self.status).pack(
            anchor="w", padx=12, pady=(0, 10)
        )

    # ------------------------------------------------------------------
    # Small helpers
    # ------------------------------------------------------------------

    def update_business_field(self):
        """Enable the business-name box only for commercial consumers."""
        if self.consumer_type.get() == "Commercial":
            self.business_entry.config(state="normal")
        else:
            self.business_name.set("")
            self.business_entry.config(state="disabled")

    def read_units(self):
        """Read and validate the units box. Returns a float."""
        units_text = self.units.get().strip()
        if not units_text:
            raise ValueError("Please enter the units consumed.")

        try:
            units = float(units_text)
        except ValueError:
            raise ValueError("Units must be a number.") from None

        if units < 0:
            raise ValueError("Units cannot be negative.")

        return units

    def show_message_in_bill_box(self, message):
        """Replace the text in the bill breakdown box."""
        self.bill_text.config(state="normal")
        self.bill_text.delete("1.0", "end")
        self.bill_text.insert("end", message)
        self.bill_text.config(state="disabled")

    def show_bill(self, bill):
        """Show one bill, as calculated by logic.py."""
        message = (
            f"Consumer ID   : {bill['consumer_id']}\n"
            f"Name          : {bill['name']}\n"
            f"Type          : {bill['consumer_type']}\n"
            f"Units         : {bill['units']:.2f}\n"
            f"Energy Charge : Rs. {bill['energy_charge']:.2f}\n"
            f"Fixed Charge  : Rs. {bill['fixed_charge']:.2f}\n"
            f"Total Bill    : Rs. {bill['total_bill']:.2f}"
        )
        self.show_message_in_bill_box(message)

    def clear_form(self):
        """Clear every field in the form."""
        self.consumer_id.set("")
        self.name.set("")
        self.address.set("")
        self.business_name.set("")
        self.units.set("")
        self.consumer_type.set("Domestic")
        self.update_business_field()
        self.status.set("Form cleared.")

    # ------------------------------------------------------------------
    # Button actions (all real work is done by logic.py)
    # ------------------------------------------------------------------

    def add_consumer(self):
        """Add a new domestic or commercial consumer."""
        try:
            if not self.consumer_id.get().strip():
                raise ValueError("Please enter a Consumer ID.")
            if not self.name.get().strip():
                raise ValueError("Please enter the consumer name.")

            units = self.read_units()

            # Create the correct object using the classes from logic.py.
            if self.consumer_type.get() == "Commercial":
                consumer = CommercialConsumer(
                    self.consumer_id.get(),
                    self.name.get(),
                    self.address.get(),
                    self.business_name.get(),
                )
            else:
                consumer = Consumer(
                    self.consumer_id.get(),
                    self.name.get(),
                    self.address.get(),
                )

            consumer.set_units(units)
            self.office.add_consumer(consumer)

        except ValueError as error:
            messagebox.showerror("Cannot Add Consumer", str(error))
            self.status.set(f"Error: {error}")
            return
        except OSError:
            messagebox.showerror(
                "Cannot Save",
                "The consumer could not be saved. Please check that "
                "data.json can be written in the project folder.",
            )
            return

        self.view_bills()
        self.show_bill(self.office.calculate_bill(consumer.consumer_id))
        self.status.set(
            f"{consumer.consumer_type} consumer {consumer.name} "
            f"({consumer.consumer_id}) added successfully."
        )
        messagebox.showinfo(
            "Success",
            f"{consumer.consumer_type} consumer added successfully.",
        )

    def calculate_bill(self):
        """Calculate the bill for the consumer ID in the form."""
        try:
            bill = self.office.calculate_bill(self.consumer_id.get())
        except ValueError as error:
            messagebox.showerror("Cannot Calculate Bill", str(error))
            self.status.set(f"Error: {error}")
            return

        self.show_bill(bill)
        self.status.set(
            f"Bill calculated for {bill['name']} ({bill['consumer_id']})."
        )

    def update_units(self):
        """Update units for the consumer ID in the form, then show bill."""
        try:
            units = self.read_units()
            consumer = self.office.enter_units(
                self.consumer_id.get(), units
            )
        except ValueError as error:
            messagebox.showerror("Cannot Update Units", str(error))
            self.status.set(f"Error: {error}")
            return
        except OSError:
            messagebox.showerror(
                "Cannot Save",
                "The units could not be saved. Please check that "
                "data.json can be written in the project folder.",
            )
            return

        self.view_bills()
        self.show_bill(self.office.calculate_bill(consumer.consumer_id))
        self.status.set(
            f"Units updated for {consumer.name} to {consumer.units:.2f}."
        )
        messagebox.showinfo("Success", "Units updated successfully.")

    def view_bills(self):
        """Refresh the table with all consumers and bills."""
        # Remove the old rows first.
        for row in self.table.get_children():
            self.table.delete(row)

        bills = self.office.view_bills()
        for bill in bills:
            self.table.insert(
                "",
                "end",
                values=(
                    bill["consumer_id"],
                    bill["name"],
                    bill["consumer_type"],
                    f"{bill['units']:.2f}",
                    f"{bill['total_bill']:.2f}",
                ),
            )

        if bills:
            self.status.set(f"Showing {len(bills)} consumer(s).")
        else:
            self.status.set("No consumers yet. Please add a consumer.")

    def select_from_table(self, event):
        """Double-clicking a row fills the form with that consumer."""
        selected = self.table.selection()
        if not selected:
            return

        values = self.table.item(selected[0], "values")
        if not values:
            return

        # values = (consumer_id, name, type, units, total_bill)
        self.consumer_id.set(values[0])
        self.name.set(values[1])
        self.consumer_type.set(values[2])
        self.units.set(values[3])
        self.update_business_field()
        self.calculate_bill()


def main():
    """Create the window and start the Tkinter app."""
    root = tk.Tk()
    ElectricityBillingApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
