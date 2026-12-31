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
    BillingOffice      - stores consumers and bills in an SQLite database
"""

import json
import math
import os
import sqlite3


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
        """Convert this consumer into a dictionary for saving in the database."""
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
        """Convert this consumer into a dictionary for saving in the database."""
        data = super().to_dict()
        data["business_name"] = self.business_name
        return data


class BillingOffice:
    """
    Stores all consumers and handles adding, billing and saving data.

    Data is saved in an SQLite database file, data.db, in the same
    folder as logic.py, so the program works correctly no matter which
    folder it is started from. SQLite is built into Python, so no extra
    package has to be installed.

    If an old data.json file from the previous version is found and the
    database is still empty, its consumers are copied into SQLite once,
    so existing data is not lost when shifting from JSON to SQLite.
    """

    def __init__(self, data_file=None):
        project_folder = os.path.dirname(os.path.abspath(__file__))

        if data_file is None:
            data_file = os.path.join(project_folder, "data.db")
            legacy_json_file = os.path.join(project_folder, "data.json")
        elif str(data_file).endswith(".json"):
            # Old code/tests may pass a JSON path; use a .db file beside it
            # and treat the JSON file as the legacy data to migrate.
            legacy_json_file = str(data_file)
            data_file = legacy_json_file[:-5] + ".db"
        else:
            legacy_json_file = os.path.join(
                os.path.dirname(os.path.abspath(str(data_file))), "data.json"
            )

        self.data_file = data_file
        self.legacy_json_file = legacy_json_file
        self.consumers = {}  # consumer_id -> Consumer object
        self.load_data()

    def _connect(self):
        """Open the SQLite database and make sure the table exists."""
        connection = sqlite3.connect(self.data_file)
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS consumers (
                consumer_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                address TEXT NOT NULL DEFAULT '',
                consumer_type TEXT NOT NULL DEFAULT 'Domestic',
                units REAL NOT NULL DEFAULT 0,
                business_name TEXT NOT NULL DEFAULT ''
            )
            """
        )
        return connection

    @staticmethod
    def _consumer_from_data(item):
        """Create the correct consumer object from one saved record."""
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
        return consumer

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
        """Save all consumers in the SQLite database."""
        try:
            with self._connect() as connection:
                # Replace the saved rows with the current consumers.
                # The "with" block commits only if every row is written.
                connection.execute("DELETE FROM consumers")
                connection.executemany(
                    """
                    INSERT INTO consumers (
                        consumer_id, name, address,
                        consumer_type, units, business_name
                    ) VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    [
                        (
                            data["consumer_id"],
                            data["name"],
                            data["address"],
                            data["consumer_type"],
                            data["units"],
                            data["business_name"],
                        )
                        for data in (
                            consumer.to_dict()
                            for consumer in self.consumers.values()
                        )
                    ],
                )
        except (OSError, sqlite3.Error) as error:
            # Interfaces already handle OSError as a friendly save error.
            raise OSError(f"Could not save data in {self.data_file}.") from error

    def load_data(self):
        """
        Load consumers from the SQLite database.

        On the first run after shifting from JSON, an existing
        data.json file is migrated into SQLite if the database is
        empty. If the database or old JSON file is damaged, start
        with an empty list instead of crashing.
        """
        try:
            with self._connect() as connection:
                rows = connection.execute(
                    """
                    SELECT consumer_id, name, address,
                           consumer_type, units, business_name
                    FROM consumers
                    ORDER BY consumer_id
                    """
                ).fetchall()

            for row in rows:
                item = {
                    "consumer_id": row[0],
                    "name": row[1],
                    "address": row[2],
                    "consumer_type": row[3],
                    "units": row[4],
                    "business_name": row[5],
                }
                consumer = self._consumer_from_data(item)
                self.consumers[consumer.consumer_id] = consumer

        except (OSError, sqlite3.Error, ValueError, KeyError, TypeError):
            # Wrong or damaged data should not crash the program.
            self.consumers = {}
            return

        if not self.consumers:
            self._migrate_legacy_json()

    def _migrate_legacy_json(self):
        """Copy consumers from an old data.json file into SQLite once."""
        if not os.path.exists(self.legacy_json_file):
            return

        try:
            with open(self.legacy_json_file, "r", encoding="utf-8") as file:
                data = json.load(file)

            for item in data:
                consumer = self._consumer_from_data(item)
                self.consumers[consumer.consumer_id] = consumer

            if self.consumers:
                self.save_data()

        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            # A damaged old JSON file should not crash the program.
            self.consumers = {}
