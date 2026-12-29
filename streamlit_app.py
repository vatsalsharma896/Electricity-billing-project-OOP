"""
Electricity Billing System - streamlit_app.py

Student: Vatsal Sharma
Roll No.: 26UCES0315
Project: Electricity Billing System (OOP Project, 2026-27)

This is the Streamlit web version of the project.
It only takes input and shows output on a web page.
All classes and bill calculations come from logic.py, so the
same OOP logic is shared by main.py and this web app.

Run it locally with:
    streamlit run streamlit_app.py
"""

import csv
import io
import json

import streamlit as st

# Import the existing OOP classes. No billing logic is rewritten here.
from logic import BillingOffice, CommercialConsumer, Consumer


# ---------------------------------------------------------------------------
# Small helper functions (display and download only - no bill calculation)
# ---------------------------------------------------------------------------

def format_money(amount):
    """Return an amount like 1700 as 'Rs. 1,700.00'."""
    return f"Rs. {amount:,.2f}"


def make_table_rows(bills):
    """Convert bill dictionaries from logic.py into neat table rows."""
    rows = []
    for bill in bills:
        rows.append(
            {
                "Consumer ID": bill["consumer_id"],
                "Name": bill["name"],
                "Type": bill["consumer_type"],
                "Units": bill["units"],
                "Energy Charge (Rs.)": bill["energy_charge"],
                "Fixed Charge (Rs.)": bill["fixed_charge"],
                "Total Bill (Rs.)": bill["total_bill"],
            }
        )
    return rows


def bills_to_csv(bills):
    """Convert bills into CSV text for the download button."""
    output = io.StringIO()
    rows = make_table_rows(bills)

    if rows:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    return output.getvalue()


def show_slab_rates(consumer_type):
    """
    Show the slab rates by reading them from the class in logic.py.
    The rates are not typed again here, so they can never go out of sync.
    """
    consumer_class = (
        CommercialConsumer if consumer_type == "Commercial" else Consumer
    )

    rows = []
    units_so_far = 0
    for slab_units, rate in consumer_class.SLABS:
        if slab_units is None:
            slab_label = f"Above {units_so_far:g} units"
        elif units_so_far == 0:
            slab_label = f"First {slab_units:g} units"
            units_so_far += slab_units
        else:
            slab_label = f"Next {slab_units:g} units"
            units_so_far += slab_units

        rows.append(
            {"Slab": slab_label, "Rate (Rs. per unit)": rate}
        )

    st.write(f"**{consumer_type} slab rates** (from logic.py)")
    st.dataframe(rows, hide_index=True)
    st.caption(
        f"Fixed charge: {format_money(consumer_class.FIXED_CHARGE)} "
        "is added to every bill."
    )


def show_bill_breakdown(bill):
    """Display one bill's breakdown, as calculated by logic.py."""
    st.subheader("Bill Breakdown")

    col1, col2, col3 = st.columns(3)
    col1.metric("Units Consumed", f"{bill['units']:.2f}")
    col2.metric("Energy Charge", format_money(bill["energy_charge"]))
    col3.metric("Fixed Charge", format_money(bill["fixed_charge"]))

    st.metric("Total Bill", format_money(bill["total_bill"]))

    # A simple table makes the breakdown easy to read and screenshot.
    st.dataframe(
        [
            {"Item": "Consumer ID", "Details": bill["consumer_id"]},
            {"Item": "Name", "Details": bill["name"]},
            {"Item": "Consumer Type", "Details": bill["consumer_type"]},
            {"Item": "Units", "Details": f"{bill['units']:.2f}"},
            {
                "Item": "Energy Charge",
                "Details": format_money(bill["energy_charge"]),
            },
            {
                "Item": "Fixed Charge",
                "Details": format_money(bill["fixed_charge"]),
            },
            {
                "Item": "Total Bill",
                "Details": format_money(bill["total_bill"]),
            },
        ],
        hide_index=True,
    )


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------

def show_dashboard(office):
    """Dashboard: totals, a small chart and the latest bills."""
    st.header("Dashboard")

    bills = office.view_bills()
    total_consumers = len(bills)
    total_bills = len(bills)  # one bill per consumer
    total_units = sum(bill["units"] for bill in bills)
    total_amount = sum(bill["total_bill"] for bill in bills)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Consumers", total_consumers)
    col2.metric("Total Bills", total_bills)
    col3.metric("Total Units", f"{total_units:.2f}")
    col4.metric("Total Bill Amount", format_money(total_amount))

    if not bills:
        st.info(
            "No consumers yet. Go to **Add Consumer** in the sidebar "
            "to add your first consumer."
        )
        return

    st.subheader("Bill Amount by Consumer")
    chart_data = {
        f"{bill['consumer_id']} - {bill['name']}": bill["total_bill"]
        for bill in bills
    }
    st.bar_chart(chart_data)

    st.subheader("All Bills")
    st.dataframe(make_table_rows(bills), hide_index=True)


def show_add_consumer(office):
    """Add a new domestic or commercial consumer."""
    st.header("Add New Consumer")

    # This choice is outside the form so the business-name field
    # appears immediately when Commercial is selected.
    consumer_type = st.radio(
        "Consumer Type",
        ["Domestic", "Commercial"],
        horizontal=True,
    )

    # Show the rates for the selected type before the user submits.
    with st.expander("View slab rates"):
        show_slab_rates(consumer_type)

    with st.form("add_consumer_form", clear_on_submit=True):
        consumer_id = st.text_input(
            "Consumer ID *", placeholder="Example: C101"
        )
        name = st.text_input(
            "Consumer Name *", placeholder="Example: Asha Sharma"
        )
        address = st.text_input(
            "Address (optional)", placeholder="Example: Jaipur"
        )

        business_name = ""
        if consumer_type == "Commercial":
            business_name = st.text_input(
                "Business Name (optional)",
                placeholder="Example: Asha Store",
            )

        units = st.number_input(
            "Electricity Units Consumed *",
            min_value=0.0,
            step=1.0,
            format="%.2f",
            help="Units cannot be negative.",
        )

        submitted = st.form_submit_button("Add Consumer & Calculate Bill")

    if not submitted:
        return

    # Friendly validation first; logic.py validates again as a safety net.
    if not consumer_id.strip():
        st.error("Please enter a Consumer ID.")
        return
    if not name.strip():
        st.error("Please enter the consumer name.")
        return

    try:
        # Create the correct object using the classes from logic.py.
        if consumer_type == "Commercial":
            consumer = CommercialConsumer(
                consumer_id, name, address, business_name
            )
        else:
            consumer = Consumer(consumer_id, name, address)

        consumer.set_units(units)
        office.add_consumer(consumer)

    except ValueError as error:
        # For example: duplicate consumer ID or negative units.
        st.error(str(error))
        return
    except OSError:
        st.error(
            "The consumer could not be saved. Please check that "
            "data.json can be written in the project folder."
        )
        return

    st.success(
        f"{consumer_type} consumer {consumer.name} "
        f"({consumer.consumer_id}) added successfully."
    )

    # The bill is calculated by logic.py, not by this file.
    show_bill_breakdown(office.calculate_bill(consumer.consumer_id))


def show_calculate_bill(office):
    """Select an existing consumer, update units and calculate the bill."""
    st.header("Calculate Bill")

    bills = office.view_bills()
    if not bills:
        st.info(
            "No consumers yet. Please add a consumer first from "
            "**Add Consumer** in the sidebar."
        )
        return

    consumer_ids = [bill["consumer_id"] for bill in bills]
    bills_by_id = {bill["consumer_id"]: bill for bill in bills}

    selected_id = st.selectbox(
        "Select Consumer",
        consumer_ids,
        format_func=lambda consumer_id: (
            f"{consumer_id} - {bills_by_id[consumer_id]['name']} "
            f"({bills_by_id[consumer_id]['consumer_type']})"
        ),
    )

    current_bill = bills_by_id[selected_id]
    st.write(
        f"Current units for **{current_bill['name']}**: "
        f"**{current_bill['units']:.2f}**"
    )

    # A separate key per consumer stops one consumer's units
    # from appearing in another consumer's box.
    new_units = st.number_input(
        "Enter Units Consumed",
        min_value=0.0,
        value=float(current_bill["units"]),
        step=1.0,
        format="%.2f",
        key=f"units_{selected_id}",
        help="Units cannot be negative.",
    )

    col1, col2 = st.columns(2)
    calculate_clicked = col1.button("Calculate Bill")
    update_clicked = col2.button("Update Units & Calculate Bill")

    try:
        if update_clicked:
            office.enter_units(selected_id, new_units)
            st.success(
                f"Units updated for {current_bill['name']} "
                f"to {new_units:.2f}."
            )
            show_bill_breakdown(office.calculate_bill(selected_id))

        elif calculate_clicked:
            # Calculate using the units already saved for this consumer.
            show_bill_breakdown(office.calculate_bill(selected_id))

    except ValueError as error:
        st.error(str(error))
    except OSError:
        st.error(
            "The units could not be saved. Please check that "
            "data.json can be written in the project folder."
        )


def show_view_bills(office):
    """View, search, filter and download all bills."""
    st.header("All Consumers & Bills")

    bills = office.view_bills()
    if not bills:
        st.info(
            "No consumers yet. Please add a consumer first from "
            "**Add Consumer** in the sidebar."
        )
        return

    col1, col2 = st.columns(2)
    type_filter = col1.selectbox(
        "Filter by Type", ["All", "Domestic", "Commercial"]
    )
    search_text = col2.text_input(
        "Search by Consumer ID or Name", placeholder="Example: C101"
    ).strip().lower()

    filtered_bills = []
    for bill in bills:
        if type_filter != "All" and bill["consumer_type"] != type_filter:
            continue
        if search_text and search_text not in bill["consumer_id"].lower() \
                and search_text not in bill["name"].lower():
            continue
        filtered_bills.append(bill)

    if not filtered_bills:
        st.warning("No bills match your search or filter.")
        return

    st.dataframe(make_table_rows(filtered_bills), hide_index=True)

    total_amount = sum(bill["total_bill"] for bill in filtered_bills)
    st.write(
        f"Showing **{len(filtered_bills)}** bill(s) | "
        f"Total amount: **{format_money(total_amount)}**"
    )

    # Download the bills currently shown in the table.
    col1, col2 = st.columns(2)
    col1.download_button(
        label="Download Bills as CSV",
        data=bills_to_csv(filtered_bills),
        file_name="electricity_bills.csv",
        mime="text/csv",
    )
    col2.download_button(
        label="Download Bills as JSON",
        data=json.dumps(filtered_bills, indent=4),
        file_name="electricity_bills.json",
        mime="application/json",
    )


# ---------------------------------------------------------------------------
# Main app
# ---------------------------------------------------------------------------

def main():
    """Set up the page and show the selected section."""
    st.set_page_config(
        page_title="Electricity Billing System",
        page_icon="⚡",
        layout="wide",
    )

    st.title("⚡ Electricity Billing System")
    st.caption(
        "OOP Project 2026-27 | Student: Vatsal Sharma | "
        "Roll No.: 26UCES0315"
    )

    # BillingOffice loads data.json and provides every operation.
    # Creating it on each run keeps the page in sync with the saved data.
    office = BillingOffice()

    st.sidebar.title("Menu")
    page = st.sidebar.radio(
        "Go to",
        ["Dashboard", "Add Consumer", "Calculate Bill", "View Bills"],
    )
    st.sidebar.caption(
        "All bill calculations are done by the classes in logic.py."
    )

    if page == "Dashboard":
        show_dashboard(office)
    elif page == "Add Consumer":
        show_add_consumer(office)
    elif page == "Calculate Bill":
        show_calculate_bill(office)
    else:
        show_view_bills(office)

    st.divider()
    st.caption(
        "Electricity Billing System by Vatsal Sharma | "
        "Consumer, CommercialConsumer and BillingOffice classes "
        "are reused from logic.py."
    )


if __name__ == "__main__":
    main()
