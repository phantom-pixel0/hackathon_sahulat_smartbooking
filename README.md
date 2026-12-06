# Sahulat Smart Service Booking
## Live Application

Try Sahulat here:

https://hackathonsahulatsmartbooking-pprvmtfuktzwpqep6uclbi.streamlit.app/

## What it does
- Loads the supplied `services.csv` and `providers.csv`.
- Shows the catalogue price range in PKR.
- Filters providers by selected service and customer area.
- Prioritises verified providers, then higher ratings.
- Saves booking requests to `bookings_saved.csv`.
- Displays and allows download of saved bookings.

## Setup
1. Keep `app.py`, `services.csv`, and `providers.csv` in the same folder.
2. Install dependencies: `pip install -r requirements.txt`
3. Run: `streamlit run app.py`

## Test cases
| Test | Input/action | Expected result |
|---|---|---|
| Normal | Choose a service and area with a matching provider; enter a name; save | Booking is appended to bookings_saved.csv and appears under View bookings |
| Invalid | Submit the form with the customer name empty | App shows a validation error; no booking is saved |
| Edge | Choose a service/area combination with no matching provider | App warns that no provider matches and prevents saving |

## Flowchart
Start -> Load CSV files -> Validate columns -> Select category/service -> Show PKR range -> Select area -> Find matching providers -> Enter customer details -> Validate name/provider -> Save booking CSV -> View/download bookings -> End

## AI tool declaration
AI assistant used for planning, code drafting, and debugging support. The participant reviewed and tested the code and is responsible for understanding and explaining the submitted work.

## Limitations
- This is a prototype, not a live booking/payment integration.
- Price ranges are indicative catalogue values.
- A booking request is not a confirmed appointment.
