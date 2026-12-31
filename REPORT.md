# Electricity Billing System — Project Report

**Student:** Vatsal Sharma  
**Roll No.:** 26UCES0315  
**Subject:** Object-Oriented Programming (OOP Project 2026-27)  
**Due date:** 10 January 2027

**GitHub link:** https://github.com/vatsalsharma896/Electricity-billing-project-OOP  
**Live app link:** https://electricity-billing-vatsal-896.streamlit.app/

## 1. Aim

To make one small OOP application and put it online: an Electricity
Billing System that can add consumers, enter units consumed, calculate
a slab-based bill and view all bills, with data saved in an SQLite database.

## 2. Classes and Design

| Class | Data | Methods | Purpose |
|---|---|---|---|
| `Consumer` | `consumer_id`, `name`, `address`, `consumer_type`, `units` | `set_units()`, `calculate_bill()`, `to_dict()` | A domestic electricity consumer and its slab bill |
| `CommercialConsumer` | All of `Consumer`, plus `business_name` | `to_dict()` (overridden) | A commercial consumer; inherits from `Consumer` and overrides slab rates and fixed charge |
| `BillingOffice` | `consumers` (dictionary), `data_file` | `add_consumer()`, `find_consumer()`, `enter_units()`, `calculate_bill()`, `view_bills()`, `save_data()`, `load_data()` | Stores all consumers and handles SQLite saving/loading |

### Class diagram

```text
                    +----------------------+
                    |       Consumer       |
                    +----------------------+
                    | consumer_id          |
                    | name                 |
                    | address              |
                    | consumer_type        |
                    | units                |
                    +----------------------+
                    | set_units(units)     |
                    | calculate_bill()     |
                    | to_dict()            |
                    +----------^-----------+
                               | inherits
                    +----------+-----------+
                    |  CommercialConsumer  |
                    +----------------------+
                    | business_name        |
                    | (higher slab rates   |
                    |  and fixed charge)   |
                    +----------------------+

                    +----------------------+
                    |     BillingOffice    |
                    +----------------------+
                    | consumers (dict)     |
                    | data_file            |
                    +----------------------+
                    | add_consumer()       |
                    | find_consumer()      |
                    | enter_units()        |
                    | calculate_bill()     |
                    | view_bills()         |
                    | save_data()          |
                    | load_data()          |
                    +----------------------+
                               |
                               | stores many Consumer /
                               | CommercialConsumer objects
                               v
                          data.db (SQLite)
```

**Inheritance example:** `CommercialConsumer(Consumer)` reuses the
`Consumer` constructor with `super().__init__(...)`, adds a
`business_name`, and overrides the class attributes `SLABS` and
`FIXED_CHARGE`. The bill calculation method itself is inherited, so it
is written only once.

**Separation of logic and interface:** all classes are in `logic.py`
with no input/output. `main.py` (console), `tkinter_app.py` (desktop)
and `streamlit_app.py` (web) only take input and show output, reusing
the same logic. No billing calculation is duplicated anywhere.

## 3. Slab Rates

- **Domestic:** first 100 units @ Rs. 5, next 100 @ Rs. 7, next 100 @
  Rs. 9, above 300 @ Rs. 11 per unit, plus Rs. 50 fixed charge.
- **Commercial:** first 100 units @ Rs. 8, next 200 @ Rs. 10, above
  300 @ Rs. 12 per unit, plus Rs. 200 fixed charge.

## 4. How the Instructions Were Followed

| Step | Instruction | Done in |
|---|---|---|
| 1. Design | Classes, data and methods on one page (class diagram) | Section 2 of this report |
| 2. Logic | Classes in `logic.py` with a simple console menu (`main.py`) | `logic.py`, `main.py` |
| 3. Desktop app | Simple Tkinter screen (`tkinter_app.py`) using `logic.py` | `tkinter_app.py` |
| 4. Web app | Streamlit app (`streamlit_app.py`) using `logic.py`, code read and tested | `streamlit_app.py` |
| 5. GitHub | Public repository with the code | https://github.com/vatsalsharma896/Electricity-billing-project-OOP |
| 6. Deploy | Deploy on Streamlit Community Cloud | https://electricity-billing-vatsal-896.streamlit.app/ |

Allocated features: add consumer ✔, enter units ✔, calculate slab
bill ✔, view bills ✔, save data in an SQLite database ✔, one inheritance example ✔,
no crash on wrong input ✔, 5 test cases ✔, clear names and comments ✔.

## 5. Test Cases

| # | Test case | Input | Expected result | Actual result |
|---|---|---|---|---|
| 1 | Domestic slab bill | Consumer C101, 250 units | 100×5 + 100×7 + 50×9 + 50 = Rs. 1,700 | Rs. 1,700 — Pass |
| 2 | Commercial slab bill | Consumer C201, 250 units | 100×8 + 150×10 + 200 = Rs. 2,500 | Rs. 2,500 — Pass |
| 3 | Negative units | -10 units | Error message, program keeps running | "Units cannot be negative." — Pass |
| 4 | Duplicate consumer ID | Add C101 twice | Error message, no duplicate saved | "Consumer ID C101 already exists." — Pass |
| 5 | Unknown consumer ID | Calculate bill for a non-existing ID | Error message, program keeps running | "No consumer found with ID ..." — Pass |

The console, Tkinter and Streamlit versions were all tested with
these cases, including saving to and reloading from the SQLite database `data.db`, and migrating the old `data.json` consumers into SQLite.

## 6. Screenshots

### 6.1 Console app (`python3 main.py`)

Adding a domestic consumer, entering 250 units, calculating the slab bill
(Rs. 1,650 energy charge + Rs. 50 fixed charge = Rs. 1,700) and viewing bills.

![Console app showing menu, bill breakdown and all bills](screenshots/01-console.png)

### 6.2 Tkinter desktop app (`python3 tkinter_app.py`)

All five consumers in the table, with the bill breakdown for C105 (Messi,
2022.80 units, total bill Rs. 21,100.80).

![Tkinter window with consumers table and bill breakdown](screenshots/02-tkinter.png)

### 6.3 Streamlit web app dashboard

Dashboard of the deployed app: 5 consumers, 5 bills, 5743.60 total units and
Rs. 60,079.60 total bill amount, with bill amount by consumer chart.

![Streamlit dashboard with totals and chart](screenshots/03-streamlit-dashboard.png)

### 6.4 Streamlit bill breakdown (commercial consumer)

Calculate Bill page for C104 Rohan (Commercial, 2000 units): energy charge
Rs. 23,200 + fixed charge Rs. 200 = Rs. 23,400, using the commercial slab
rates inherited and overridden in `CommercialConsumer`.

![Streamlit Calculate Bill page showing commercial bill breakdown](screenshots/04-streamlit-bill-breakdown.png)

### 6.5 Deployed live app — View Bills

The live app at https://electricity-billing-vatsal-896.streamlit.app/ showing
all consumers and bills, with CSV/JSON download options.

![Live app View Bills table with all five consumers](screenshots/05-live-app-view-bills.png)

## 7. Prompts Used (Vibe Coding)

The Streamlit app (Step 4) was made with vibe coding, as instructed.
The main prompts used during the project were:

1. "Do the given project (for Vatsal Sharma), follow every instruction
   line by line, make the project file on my PC, don't make the Tkinter
   and Streamlit file for now, only write logic and main for now
   directly on my PC." — used for `logic.py` and `main.py`, following
   the allocation sheet (Electricity Billing System, classes
   `Consumer`, `CommercialConsumer`, `BillingOffice`).

2. "Now create streamlit_app.py for my existing Electricity Billing
   System project. Use my existing logic.py. Do not duplicate billing
   calculations or create a separate billing system. Create a
   professional, modern Streamlit web application with dashboard, add
   consumer, Domestic/Commercial selection, bill breakdown, table of
   all consumers and bills, CSV/JSON download, validation and friendly
   messages. Import classes from logic.py, make sure it works on
   Streamlit Community Cloud, avoid unnecessary dependencies, keep the
   code beginner-friendly and commented. Provide the complete
   streamlit_app.py code and requirements.txt, and explain how to run
   and test it locally."

3. A follow-up prompt to complete the remaining project work in the
   `Electricity_Billing_System` folder on the Desktop (Tkinter app,
   README and this report) and to state clearly what still remains
   (GitHub, deployment, screenshots, demo and viva).

The generated code was read, understood and tested before use, as
instructed: domestic 250 units gives Rs. 1,700 and commercial
250 units gives Rs. 2,500 in all three interfaces.

## 8. Conclusion

The project shows the main OOP ideas in a small, complete application:
classes and objects, inheritance with method/attribute overriding,
encapsulation of data and behaviour inside classes, and reuse of one
logic module by three different interfaces. Data persistence is done
with an SQLite database (`data.db`) using Python's built-in `sqlite3` module.

## 9. Viva Points

- **Why is `CommercialConsumer` a subclass?** It is a type of consumer
  with the same data and behaviour, but different rates — inheritance
  avoids repeating the bill calculation code.
- **Where is the bill calculated?** Only in `Consumer.calculate_bill()`
  in `logic.py`. Console, Tkinter and Streamlit all call it.
- **How is data saved?** `BillingOffice.save_data()` writes all
  consumers into the `consumers` table of the SQLite database
  `data.db`; `load_data()` recreates the correct objects (Domestic or
  Commercial) when the program starts. SQLite needs no extra package
  because `sqlite3` is built into Python, and old `data.json` data is
  migrated into the database automatically on the first run.
- **How is wrong input handled?** Validation raises `ValueError` with
  a clear message, and each interface catches it and shows the message
  instead of crashing.
- **What is a slab bill?** Units are charged in blocks (slabs) at
  increasing rates, plus a fixed charge.
