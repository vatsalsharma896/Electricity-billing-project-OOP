# ⚡ Electricity Billing System

**Student:** Vatsal Sharma  
**Roll No.:** 26UCES0315  
**Project:** OOP Project 2026-27 (BTech)  
**Due date:** 10 January 2027  
**Live app:** https://electricity-billing-vatsal-896.streamlit.app/

A small object-oriented Python application to add electricity consumers,
enter units consumed, calculate slab-based bills and view all bills.
The same OOP logic is reused by three interfaces: a console program,
a Tkinter desktop app and a Streamlit web app.

## Features

1. Add a consumer (Domestic or Commercial)
2. Enter / update units consumed
3. Calculate slab bill
4. View all consumers and bills
5. Data saved in a JSON file (`data.json`)
6. One example of inheritance: `CommercialConsumer` inherits from `Consumer`
7. No crash on wrong input (empty fields, duplicate ID, unknown ID,
   negative or non-numeric units)
8. Clear names and comments in the code

## Files

| File | Purpose |
|---|---|
| `logic.py` | Classes and business logic only: `Consumer`, `CommercialConsumer`, `BillingOffice` |
| `main.py` | Simple console menu program using `logic.py` |
| `tkinter_app.py` | Tkinter desktop screen using `logic.py` |
| `streamlit_app.py` | Streamlit web app using `logic.py` |
| `requirements.txt` | Python packages needed for the web app (`streamlit`) |
| `REPORT.md` | Short project report: class diagram, test cases, prompts used |
| `data.json` | Saved consumers (created automatically; not committed to GitHub) |

## Class Diagram

```mermaid
classDiagram
    class Consumer {
        +consumer_id
        +name
        +address
        +consumer_type
        +units
        +set_units(units)
        +calculate_bill()
        +to_dict()
    }
    class CommercialConsumer {
        +business_name
        +to_dict()
    }
    class BillingOffice {
        +consumers
        +data_file
        +add_consumer(consumer)
        +find_consumer(consumer_id)
        +enter_units(consumer_id, units)
        +calculate_bill(consumer_id)
        +view_bills()
        +save_data()
        +load_data()
    }
    Consumer <|-- CommercialConsumer : inherits
    BillingOffice o-- Consumer : stores many
```

## Slab Rates

**Domestic** (`Consumer`): first 100 units @ Rs. 5, next 100 @ Rs. 7,
next 100 @ Rs. 9, above 300 @ Rs. 11 per unit, plus Rs. 50 fixed charge.

**Commercial** (`CommercialConsumer`): first 100 units @ Rs. 8,
next 200 @ Rs. 10, above 300 @ Rs. 12 per unit, plus Rs. 200 fixed charge.

Example: 250 domestic units = 100×5 + 100×7 + 50×9 + 50 = **Rs. 1,700**.  
Example: 250 commercial units = 100×8 + 150×10 + 200 = **Rs. 2,500**.

## How to Run

### 1. Console program

```bash
python3 main.py
```

### 2. Tkinter desktop app

```bash
python3 tkinter_app.py
```

Tkinter is included with Python, so nothing extra needs to be installed.

### 3. Streamlit web app

```bash
python3 -m pip install -r requirements.txt
streamlit run streamlit_app.py
```

Then open `http://localhost:8501` in the browser.

## Test Cases

| # | Test case | Input | Expected result | Result |
|---|---|---|---|---|
| 1 | Domestic slab bill | 250 units | Rs. 1,700 | Pass |
| 2 | Commercial slab bill | 250 units | Rs. 2,500 | Pass |
| 3 | Negative units | -10 units | Clear error, no crash | Pass |
| 4 | Duplicate consumer ID | Add same ID twice | Clear error, no crash | Pass |
| 5 | Unknown consumer ID | Bill for a non-existing ID | Clear error, no crash | Pass |

## Deployment (Streamlit Community Cloud)

1. Push this project to a public GitHub repository.
2. Sign in at <https://share.streamlit.io> with GitHub.
3. Select the repository and set the main file to `streamlit_app.py`.
4. Click **Deploy**.

Note: on Streamlit Community Cloud, `data.json` is temporary demo storage
and can reset when the app restarts. Locally, data is saved permanently
in `data.json` in the project folder.
