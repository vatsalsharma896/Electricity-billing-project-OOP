"""
Electricity Billing System - logic.py

Student: Vatsal Sharma
Roll No.: 26UCES0315
Project: Electricity Billing System (OOP Project, 2026-27)

This file contains only the classes and business logic.
It does not take any input from the user, so the same logic can later
be reused by main.py (console), tkinter_app.py and streamlit_app.py.

Classes:
    Consumer           - a domestic electricity consumer
    CommercialConsumer - a commercial consumer (inherits from Consumer)
    BillingOffice      - stores consumers, bills and the JSON data file
"""

import json
import math
import os


class Consumer:
    """A domestic electricity consumer."""

    # Slab rates for a domestic consumer: (units in this slab, rate per unit)
    # The last slab has None because it has no upper limit.
    SLABS = [
        (100, 5.0),    # first 100 units @ Rs. 5 per unit
        (100, 7.0),    # next 100 units  @ Rs. 7 per unit
        (100, 9.0),    # next 100 units  @ Rs. 9 per unit
        (None, 11.0),  # above 300 units @ Rs. 11 per unit
    ]
    FIXED_CHARGE = 50.0  # fixed charge added to every domestic bill

    def __init__(self, consumer_id, name, address=""):
        # Remove extra spaces and check that the important fields are given.
        self.consumer_id = "" if consumer_id is None else str(consumer_id).strip()
        self.name = "" if name is None else str(name).strip()
        self.address = "" if address is None else str(address).strip()
        self.consumer_type = "Domestic"
        self.units = 0.0

        if not self.consumer_id:
            raise ValueError("Consumer ID cannot be empty.")
        if not self.name:
            raise ValueError("Consumer name cannot be empty.")

    def set_units(self, units):
        """Store finite, non-negative units consumed."""
        try:
            units = float(units)
        except (TypeError, ValueError, OverflowError):
            raise ValueError("Units must be a number.") from None

        if not math.isfinite(units):
            raise ValueError("Units must be a finite number.")
        if units < 0:
            raise ValueError("Units cannot be negative.")

        self.units = units

    def calculate_bill(self):
        """
        Calculate the slab bill and return the bill details as a dictionary.

        Example for 250 domestic units:
            100 x 5 + 100 x 7 + 50 x 9 + 50 (fixed) = Rs. 1700
        """
        remaining_units = self.units
        energy_charge = 0.0

        for slab_units, rate in self.SLABS:
            if remaining_units <= 0:
                break

            if slab_units is None:
                units_in_slab = remaining_units
            else:
                units_in_slab = min(remaining_units, slab_units)

            energy_charge += units_in_slab * rate
            remaining_units -= units_in_slab

        total_bill = energy_charge + self.FIXED_CHARGE

        return {
            "consumer_id": self.consumer_id,
            "name": self.name,
            "consumer_type": self.consumer_type,
            "units": self.units,
            "energy_charge": round(energy_charge, 2),
            "fixed_charge": self.FIXED_CHARGE,
            "total_bill": round(total_bill, 2),
        }

    def to_dict(self):
        """Convert this consumer into a dictionary for saving in JSON."""
        return {
            "consumer_id": self.consumer_id,
            "name": self.name,
            "address": self.address,
            "consumer_type": self.consumer_type,
            "units": self.units,
            "business_name": "",
        }


class CommercialConsumer(Consumer):
    """
    A commercial electricity consumer.

    This is the inheritance example in the project:
    CommercialConsumer inherits from Consumer, adds a business name,
    and overrides the slab rates and fixed charge.
    """

    # Commercial consumers pay higher slab rates than domestic consumers.
    SLABS = [
        (100, 8.0),    # first 100 units @ Rs. 8 per unit
        (200, 10.0),   # next 200 units  @ Rs. 10 per unit
        (None, 12.0),  # above 300 units @ Rs. 12 per unit
    ]
    FIXED_CHARGE = 200.0  # fixed charge added to every commercial bill

    def __init__(self, consumer_id, name, address="", business_name=""):
        # Reuse the Consumer constructor instead of repeating the same code.
        super().__init__(consumer_id, name, address)
        self.consumer_type = "Commercial"
        self.business_name = (
            "" if business_name is None else str(business_name).strip()
        )

    def to_dict(self):
        """Convert this consumer into a dictionary for saving in JSON."""
        data = super().to_dict()
        data["business_name"] = self.business_name
        return data


class BillingOffice:
    """
    Stores all consumers and handles adding, billing and saving data.

    Data is saved in data.json in the same folder as logic.py, so the
    program works correctly no matter which folder it is started from.
    """

    def __init__(self, data_file=None):
        if data_file is None:
            project_folder = os.path.dirname(os.path.abspath(__file__))
            data_file = os.path.join(project_folder, "data.json")

        self.data_file = data_file
        self.consumers = {}  # consumer_id -> Consumer object
        self.load_data()

    def add_consumer(self, consumer):
        """Add a new consumer. The consumer ID must be unique."""
        if consumer.consumer_id in self.consumers:
            raise ValueError(
                f"Consumer ID {consumer.consumer_id} already exists."
            )

        self.consumers[consumer.consumer_id] = consumer
        try:
            self.save_data()
        except OSError:
            # Do not keep an in-memory consumer that could not be saved.
            del self.consumers[consumer.consumer_id]
            raise
        return consumer

    def find_consumer(self, consumer_id):
        """Return the consumer with this ID, or raise a clear error."""
        consumer_id = str(consumer_id).strip()

        if not consumer_id:
            raise ValueError("Consumer ID cannot be empty.")
        if consumer_id not in self.consumers:
            raise ValueError(f"No consumer found with ID {consumer_id}.")

        return self.consumers[consumer_id]

    def enter_units(self, consumer_id, units):
        """Enter/update the units consumed by one consumer."""
        consumer = self.find_consumer(consumer_id)
        previous_units = consumer.units
        consumer.set_units(units)
        try:
            self.save_data()
        except OSError:
            # Restore the old value if the update could not be saved.
            consumer.units = previous_units
            raise
        return consumer

    def calculate_bill(self, consumer_id):
        """Calculate and return the bill details for one consumer."""
        consumer = self.find_consumer(consumer_id)
        return consumer.calculate_bill()

    def view_bills(self):
        """Return bill details for every consumer, sorted by consumer ID."""
        bills = []
        for consumer_id in sorted(self.consumers):
            bills.append(self.consumers[consumer_id].calculate_bill())
        return bills

    def save_data(self):
        """Save all consumers in the JSON data file."""
        data = [consumer.to_dict() for consumer in self.consumers.values()]

        with open(self.data_file, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, allow_nan=False)
            file.write("\n")

    def load_data(self):
        """
        Load consumers from the JSON data file if it exists.

        If the file is missing or damaged, start with an empty list
        instead of crashing.
        """
        if not os.path.exists(self.data_file):
            return

        try:
            with open(self.data_file, "r", encoding="utf-8") as file:
                data = json.load(file)

            for item in data:
                if item.get("consumer_type") == "Commercial":
                    consumer = CommercialConsumer(
                        item["consumer_id"],
                        item["name"],
                        item.get("address", ""),
                        item.get("business_name", ""),
                    )
                else:
                    consumer = Consumer(
                        item["consumer_id"],
                        item["name"],
                        item.get("address", ""),
                    )

                consumer.set_units(item.get("units", 0))
                self.consumers[consumer.consumer_id] = consumer

        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            # Wrong or damaged data should not crash the program.
            self.consumers = {}
