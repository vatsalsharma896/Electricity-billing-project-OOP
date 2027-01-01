"""
Electricity Billing System - streamlit_app.py (upgraded interface)

Student: Vatsal Sharma
Roll No.: 26UCES0315
Project: Electricity Billing System (OOP Project, 2026-27)

Modern "VoltBill" style web interface. This file only takes input and
shows output on a web page - all classes, bill calculations and the
SQLite database come from logic.py, shared with main.py and
tkinter_app.py. No billing logic is duplicated here.

Run it locally with:
    streamlit run streamlit_app.py
"""

import csv
import html
import io
import json

import streamlit as st

# Import the existing OOP classes. No billing logic is rewritten here.
from logic import BillingOffice, CommercialConsumer, Consumer


# ---------------------------------------------------------------------------
# Page setup and styling (display only)
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Electricity Billing System - Vatsal Sharma",
    page_icon="⚡",
    layout="wide",
)

PAGE_CSS = """
<style>
.stApp { background: #f5f5f7; color: #1d1d1f; }
/* Force dark text on the light background, even if the visitor's
   Streamlit theme is dark (otherwise headings look transparent). */
.stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp p, .stApp label, .stApp li { color: #1d1d1f; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {
    color: #6e6e73 !important;
}
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2,
[data-testid="stSidebar"] p, [data-testid="stSidebar"] label {
    color: #1d1d1f !important;
}
.hero h1 { color: #fff !important; }
.tariff h3, .receipt-head .who { color: #fff !important; }
[data-testid="stSidebar"] { background: rgba(255,255,255,.92); border-right: 1px solid #e3e3e6; }
[data-testid="stSidebar"] .stRadio label { font-weight: 600; }
.block-container { padding-top: 1.6rem; max-width: 1180px; }
.hero {
    text-align: center; padding: 46px 22px 38px; border-radius: 28px;
    margin-bottom: 22px; color: #fff;
    background:
        radial-gradient(600px 300px at 20% 0%, rgba(66,165,245,.55), transparent 60%),
        radial-gradient(600px 300px at 85% 100%, rgba(125,74,224,.5), transparent 60%),
        linear-gradient(140deg, #0b1220, #14263f);
    box-shadow: 0 18px 40px rgba(11,18,32,.25);
}
.hero .badge {
    display: inline-block; padding: 5px 14px; border-radius: 980px;
    background: rgba(255,255,255,.14); font-size: 12.5px; font-weight: 700;
    letter-spacing: .04em; margin-bottom: 14px;
}
.hero h1 { font-size: 44px; margin: 0 0 8px; letter-spacing: -.02em; }
.hero h1 span {
    background: linear-gradient(92deg, #42a5f5, #7dd0ff, #b18cff);
    -webkit-background-clip: text; background-clip: text; color: transparent;
}
.hero p { color: #c7d2e0; font-size: 16.5px; max-width: 640px; margin: 0 auto; }
.kpi-row { display: flex; gap: 14px; flex-wrap: wrap; margin-bottom: 8px; }
.kpi {
    flex: 1 1 200px; background: #fff; border: 1px solid #e3e3e6;
    border-radius: 18px; padding: 18px 20px;
    box-shadow: 0 6px 18px rgba(0,0,0,.05);
}
.kpi .icon { font-size: 22px; }
.kpi .lbl { color: #6e6e73; font-size: 13px; font-weight: 650; margin-top: 6px; }
.kpi .val { color: #1d1d1f; font-size: 27px; font-weight: 800; letter-spacing: -.01em; }
.kpi .hint { color: #86868b; font-size: 12.5px; }
.card {
    background: #fff; border: 1px solid #e3e3e6; border-radius: 18px;
    padding: 20px 22px; box-shadow: 0 6px 18px rgba(0,0,0,.05); height: 100%;
}
.card h3 { margin: 0 0 8px; color: #1d1d1f; }
.card p { color: #6e6e73; font-size: 14px; margin: 0; }
.tariff { border-radius: 18px; padding: 20px 22px; color: #fff; height: 100%;
          box-shadow: 0 12px 26px rgba(0,0,0,.18); }
.tariff h3 { margin: 0 0 10px; color: #fff; }
.tariff table { width: 100%; border-collapse: collapse; font-size: 14px; }
.tariff td { padding: 5px 0; border-bottom: 1px solid rgba(255,255,255,.25); }
.tariff td:last-child { text-align: right; font-weight: 700; }
.receipt {
    background: #fff; border: 1px solid #e3e3e6; border-radius: 20px;
    overflow: hidden; box-shadow: 0 14px 34px rgba(0,0,0,.10); margin-top: 14px;
}
.receipt-head {
    background: linear-gradient(140deg, #0060c9, #0071e3 55%, #42a5f5);
    color: #fff; padding: 24px 28px;
}
.receipt-head .who { font-size: 22px; font-weight: 800; }
.receipt-head .meta { color: #d6e9ff; font-size: 13.5px; }
.receipt-body { padding: 20px 28px 24px; }
.receipt-body table { width: 100%; border-collapse: collapse; font-size: 15px; }
.receipt-body td { padding: 7px 0; border-bottom: 1px dashed #e3e3e6; color: #1d1d1f; }
.receipt-body td:last-child { text-align: right; font-weight: 650; }
.receipt-total { display: flex; justify-content: space-between; align-items: center;
                 padding-top: 14px; }
.receipt-total .amt { font-size: 30px; font-weight: 850; color: #0071e3; }
.total-band {
    background: #1d1d1f; color: #fff; border-radius: 18px; padding: 18px 24px;
    display: flex; justify-content: space-between; align-items: center; margin: 14px 0;
}
.total-band .amt { font-size: 26px; font-weight: 850; }
.chip {
    display: inline-block; padding: 4px 12px; border-radius: 980px;
    background: #e8f2fd; color: #0060c9; font-size: 12.5px; font-weight: 700;
}
.footer { color: #86868b; font-size: 13px; text-align: center; padding: 26px 0 6px; }
.stButton > button, .stDownloadButton > button {
    border-radius: 980px; font-weight: 700; padding: .55rem 1.4rem;
    background: #fff; color: #1d1d1f !important;
    border: 1px solid #d2d2d7;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    border-color: #0071e3; color: #0060c9 !important;
}
button[data-testid="stBaseButton-primary"],
.stButton > button[kind="primary"] {
    background: #0071e3 !important; color: #fff !important;
    border-color: #0071e3 !important;
}
div[data-testid="stDataFrame"] { border-radius: 14px; overflow: hidden; }
</style>
"""


# ---------------------------------------------------------------------------
# Small helper functions (display and download only - no bill calculation)
# ---------------------------------------------------------------------------

def format_money(amount):
    """Return an amount like 1700 as 'Rs. 1,700.00'."""
    return f"Rs. {amount:,.2f}"


def make_table_rows(bills):
    """Convert bill dictionaries from logic.py into neat table rows."""
    return [
        {
            "Consumer ID": bill["consumer_id"],
            "Name": bill["name"],
            "Type": bill["consumer_type"],
            "Units": bill["units"],
            "Energy Charge (Rs.)": bill["energy_charge"],
            "Fixed Charge (Rs.)": bill["fixed_charge"],
            "Total Bill (Rs.)": bill["total_bill"],
        }
        for bill in bills
    ]


def bills_to_csv(bills):
    """Convert bills into CSV text for the download button."""
    output = io.StringIO()
    rows = make_table_rows(bills)
    if rows:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    return output.getvalue()


def slab_display_rows(consumer_type, units):
    """Rows showing how the units fall into slabs (display only).

    The rates are read from the classes in logic.py and the money
    totals always come from calculate_bill() in logic.py.
    """
    slabs = (
        CommercialConsumer.SLABS
        if consumer_type == "Commercial"
        else Consumer.SLABS
    )
    rows = []
    remaining = units
    start = 0
    for slab_units, rate in slabs:
        if remaining <= 0:
            break
        in_slab = remaining if slab_units is None else min(remaining, slab_units)
        end = "above" if slab_units is None else f"{start + slab_units:g}"
        rows.append(
            (f"{start:g} - {end} units @ Rs. {rate:g}", in_slab * rate)
        )
        remaining -= in_slab
        if slab_units is not None:
            start += slab_units
    return rows


def show_receipt(bill):
    """Show one bill as a neat receipt card."""
    rows = "".join(
        f"<tr><td>{html.escape(label)}</td><td>{format_money(amount)}</td></tr>"
        for label, amount in slab_display_rows(bill["consumer_type"], bill["units"])
    )
    st.markdown(
        f"""
        <div class="receipt">
          <div class="receipt-head">
            <div class="who">⚡ {html.escape(bill['name'])}</div>
            <div class="meta">{html.escape(bill['consumer_id'])} ·
              {html.escape(bill['consumer_type'])} consumer ·
              {bill['units']:g} units</div>
          </div>
          <div class="receipt-body">
            <table>
              {rows}
              <tr><td>Energy charge</td><td>{format_money(bill['energy_charge'])}</td></tr>
              <tr><td>Fixed charge</td><td>{format_money(bill['fixed_charge'])}</td></tr>
            </table>
            <div class="receipt-total">
              <span><b>Total bill</b></span>
              <span class="amt">{format_money(bill['total_bill'])}</span>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def show_tariff_card(title, consumer_class, gradient):
    """Show one tariff card, reading slab rates from logic.py."""
    rows = ""
    start = 0
    for slab_units, rate in consumer_class.SLABS:
        if slab_units is None:
            label = f"Above {start:g} units"
        else:
            label = f"{start:g} - {start + slab_units:g} units"
            start += slab_units
        rows += f"<tr><td>{label}</td><td>Rs. {rate:g} / unit</td></tr>"
    rows += (
        f"<tr><td>Fixed charge</td>"
        f"<td>Rs. {consumer_class.FIXED_CHARGE:g}</td></tr>"
    )
    st.markdown(
        f'<div class="tariff" style="background:{gradient}">'
        f"<h3>{title}</h3><table>{rows}</table></div>",
        unsafe_allow_html=True,
    )


def kpi_card(icon, label, value, hint=""):
    return (
        f'<div class="kpi"><div class="icon">{icon}</div>'
        f'<div class="lbl">{label}</div><div class="val">{value}</div>'
        f'<div class="hint">{hint}</div></div>'
    )


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------

def show_dashboard(office):
    bills = office.view_bills()
    total_units = sum(bill["units"] for bill in bills)
    total_amount = sum(bill["total_bill"] for bill in bills)
    domestic = sum(1 for b in bills if b["consumer_type"] == "Domestic")
    commercial = len(bills) - domestic

    st.markdown(
        """
        <div class="hero">
          <div class="badge">⚡ OOP PROJECT 2026-27</div>
          <h1>Electricity <span>Billing System</span></h1>
          <p>Add consumers, enter units and generate slab-accurate bills —
             powered by one OOP core and an SQLite database.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="kpi-row">'
        + kpi_card("👥", "Total Consumers", len(bills),
                   f"{domestic} domestic · {commercial} commercial")
        + kpi_card("🧾", "Total Bills", len(bills), "one bill per consumer")
        + kpi_card("🔌", "Total Units", f"{total_units:,.2f}", "units consumed")
        + kpi_card("💰", "Total Bill Amount", format_money(total_amount),
                   "energy + fixed charges")
        + "</div>",
        unsafe_allow_html=True,
    )

    if bills:
        st.subheader("📊 Bill amount by consumer")
        chart_data = {
            f"{bill['consumer_id']} · {bill['name']}": bill["total_bill"]
            for bill in bills
        }
        st.bar_chart(chart_data, color="#0071e3")

        top = max(bills, key=lambda bill: bill["total_bill"])
        st.markdown(
            f'<span class="chip">🏆 Highest bill: '
            f'{html.escape(top["name"])} ({html.escape(top["consumer_id"])}) — '
            f'{format_money(top["total_bill"])}</span>',
            unsafe_allow_html=True,
        )
    else:
        st.info("No consumers yet. Open **Add Consumer** from the sidebar "
                "to add your first consumer.")

    st.subheader("💡 Tariff plans")
    col1, col2 = st.columns(2)
    with col1:
        show_tariff_card(
            "🏠 Domestic",
            Consumer,
            "linear-gradient(145deg,#0060c9,#0071e3 55%,#42a5f5)",
        )
    with col2:
        show_tariff_card(
            "🏢 Commercial",
            CommercialConsumer,
            "linear-gradient(145deg,#4a2bb0,#7d4ae0 55%,#b18cff)",
        )


def show_add_consumer(office):
    st.title("➕ Add Consumer")
    st.caption("Register a domestic or commercial consumer and generate "
               "the first bill instantly.")

    left, right = st.columns([3, 2])
    with left:
        consumer_type = st.radio(
            "Consumer type", ["Domestic", "Commercial"], horizontal=True
        )
        consumer_id = st.text_input("Consumer ID", placeholder="e.g. C106")
        name = st.text_input("Consumer name", placeholder="e.g. Aarav Sharma")
        address = st.text_input("Address (optional)")
        business_name = ""
        if consumer_type == "Commercial":
            business_name = st.text_input("Business name (optional)")
        units = st.number_input(
            "Units consumed", min_value=0.0, step=1.0, format="%.2f"
        )
        add_clicked = st.button("Add Consumer & Generate Bill", type="primary")
    with right:
        if consumer_type == "Commercial":
            show_tariff_card(
                "🏢 Commercial tariff", CommercialConsumer,
                "linear-gradient(145deg,#4a2bb0,#7d4ae0 55%,#b18cff)",
            )
        else:
            show_tariff_card(
                "🏠 Domestic tariff", Consumer,
                "linear-gradient(145deg,#0060c9,#0071e3 55%,#42a5f5)",
            )

    if not add_clicked:
        return

    try:
        if consumer_type == "Commercial":
            consumer = CommercialConsumer(
                consumer_id, name, address, business_name
            )
        else:
            consumer = Consumer(consumer_id, name, address)
        consumer.set_units(units)
        office.add_consumer(consumer)
    except ValueError as error:
        st.error(str(error))
        return
    except OSError:
        st.error("The consumer could not be saved. Please check that "
                 "data.db can be written in the project folder.")
        return

    st.success(f"✅ Consumer {consumer.consumer_id} ({consumer.name}) "
               "added successfully!")
    show_receipt(consumer.calculate_bill())


def show_calculate_bill(office):
    st.title("🧮 Calculate Bill")
    st.caption("Pick a consumer, update the units if needed, and see the "
               "slab-wise bill breakdown.")

    if not office.consumers:
        st.info("No consumers yet. Add one from **Add Consumer** first.")
        return

    options = {
        f"{cid} · {office.consumers[cid].name} "
        f"({office.consumers[cid].consumer_type})": cid
        for cid in sorted(office.consumers)
    }
    selected = st.selectbox("Select consumer", list(options))
    consumer_id = options[selected]
    consumer = office.consumers[consumer_id]

    new_units = st.number_input(
        "Units consumed",
        min_value=0.0,
        value=float(consumer.units),
        step=1.0,
        format="%.2f",
    )
    if st.button("Update Units & Calculate", type="primary"):
        try:
            office.enter_units(consumer_id, new_units)
            st.success("✅ Units updated and bill recalculated.")
        except ValueError as error:
            st.error(str(error))
        except OSError:
            st.error("The units could not be saved. Please check that "
                     "data.db can be written in the project folder.")

    show_receipt(office.calculate_bill(consumer_id))


def show_view_bills(office):
    st.title("🧾 View Bills")
    st.caption("Every consumer and bill, saved in the SQLite database.")

    bills = office.view_bills()
    if not bills:
        st.info("No bills yet. Add a consumer first.")
        return

    col1, col2 = st.columns([2, 1])
    with col1:
        search = st.text_input("🔍 Search by ID or name").strip().lower()
    with col2:
        type_filter = st.selectbox(
            "Consumer type", ["All", "Domestic", "Commercial"]
        )

    filtered = [
        bill for bill in bills
        if (type_filter == "All" or bill["consumer_type"] == type_filter)
        and (not search
             or search in bill["consumer_id"].lower()
             or search in bill["name"].lower())
    ]

    if not filtered:
        st.warning("No consumers match your search.")
        return

    st.dataframe(make_table_rows(filtered), width="stretch",
                 hide_index=True)

    total = sum(bill["total_bill"] for bill in filtered)
    st.markdown(
        f'<div class="total-band"><span>Total amount across '
        f'{len(filtered)} bill(s)</span>'
        f'<span class="amt">{format_money(total)}</span></div>',
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)
    col1.download_button(
        "⬇️ Download Bills as CSV",
        data=bills_to_csv(filtered),
        file_name="electricity_bills.csv",
        mime="text/csv",
    )
    col2.download_button(
        "⬇️ Download Bills as JSON",
        data=json.dumps(filtered, indent=4),
        file_name="electricity_bills.json",
        mime="application/json",
    )


# ---------------------------------------------------------------------------
# Main app
# ---------------------------------------------------------------------------

def main():
    st.markdown(PAGE_CSS, unsafe_allow_html=True)

    # BillingOffice loads data.db (SQLite) and provides every operation.
    office = BillingOffice()

    with st.sidebar:
        st.markdown("## ⚡ VoltBill")
        st.caption("Electricity Billing System")
        page = st.radio(
            "Menu",
            ["🏠 Dashboard", "➕ Add Consumer",
             "🧮 Calculate Bill", "🧾 View Bills"],
        )
        st.divider()
        st.markdown(
            f'<span class="chip">🗄️ SQLite · {len(office.consumers)} '
            "consumer(s) saved</span>",
            unsafe_allow_html=True,
        )
        st.markdown("**Student:** Vatsal Sharma  \n**Roll No.:** 26UCES0315")

    if page.endswith("Dashboard"):
        show_dashboard(office)
    elif page.endswith("Add Consumer"):
        show_add_consumer(office)
    elif page.endswith("Calculate Bill"):
        show_calculate_bill(office)
    else:
        show_view_bills(office)

    st.markdown(
        '<div class="footer">Electricity Billing System · OOP Project '
        "2026-27 · Vatsal Sharma · Roll No. 26UCES0315</div>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
