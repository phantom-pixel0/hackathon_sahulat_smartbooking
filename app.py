
import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import date

st.set_page_config(
    page_title="Sahulat | Smart Booking",
    page_icon="🛠️",
    layout="wide"
)

# ==========================================
# SAHULAT — CUSTOM DESIGN
# ==========================================

st.markdown("""
<style>

/* Sahulat title border */
.sahulat-title {
    color: #183D34;
    font-family: Georgia, serif;
    font-size: 2.5rem;
    font-weight: 700;
    padding: 18px 22px;
    border: 1.5px solid #B69A62;
    border-radius: 12px;
    background: #FBFAF5;
    margin-bottom: 12px;
}

/* Overall background */
.stApp {
    background: #F7F5EF;
    color: #233F37;
}

.block-container {
    max-width: 1200px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* Headings */
h1 {
    color: #183D34 !important;
    font-family: Georgia, serif !important;
    font-size: 2.8rem !important;
    font-weight: 700 !important;
}

h2, h3 {
    color: #285347 !important;
    font-weight: 650 !important;
}

/* Caption */
[data-testid="stCaptionContainer"] {
    color: #7B877E !important;
}

/* Existing tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 10px;
    background: #EDEBE2;
    padding: 7px;
    border-radius: 12px;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 9px;
    padding: 11px 20px;
    color: #48645B;
    font-weight: 600;
}

.stTabs [aria-selected="true"] {
    background: #1B463B !important;
    color: white !important;
}

/* Existing input fields */
.stTextInput input,
.stSelectbox div[data-baseweb="select"] > div,
.stDateInput input {
    background: white !important;
    border: 1px solid #DCDDD3 !important;
    border-radius: 9px !important;
    color: #233F37 !important;
    min-height: 44px;
}

/* Existing buttons */
.stButton button,
.stFormSubmitButton button,
.stDownloadButton button {
    background: #1B463B !important;
    color: white !important;
    border: 1px solid #1B463B !important;
    border-radius: 9px !important;
    padding: 0.65rem 1.2rem !important;
    font-weight: 600 !important;
    transition: all 0.2s ease;
}

.stButton button:hover,
.stFormSubmitButton button:hover,
.stDownloadButton button:hover {
    background: #B69A62 !important;
    border-color: #B69A62 !important;
    color: #183D34 !important;
}

/* Existing booking form */
[data-testid="stForm"] {
    background: white;
    padding: 22px;
    border: 1px solid #E5E3D9;
    border-radius: 14px;
    box-shadow: 0 4px 14px rgba(25, 59, 54, 0.04);
}

/* Notifications */
[data-testid="stAlert"] {
    border-radius: 10px;
}

/* Booking count */
[data-testid="stMetric"] {
    background: white;
    border: 1px solid #E5E3D9;
    padding: 18px;
    border-radius: 13px;
}

[data-testid="stMetricValue"] {
    color: #1B463B !important;
}

/* Existing booking table */
[data-testid="stDataFrame"] {
    border: 1px solid #E1E2D9;
    border-radius: 11px;
    overflow: hidden;
}

/* Labels and dividers */
label {
    color: #35574D !important;
    font-weight: 550 !important;
}

hr {
    border-color: #DFE1D8 !important;
}

/* Hide default footer */
footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# DATA FILES
# ==========================================

DATA_DIR = Path(__file__).parent
SERVICES_FILE = DATA_DIR / "services.csv"
PROVIDERS_FILE = DATA_DIR / "providers.csv"
BOOKINGS_FILE = DATA_DIR / "bookings_saved.csv"

st.markdown("""
<div class="sahulat-title">
    Sahulat — Smart Service Booking
</div>
""", unsafe_allow_html=True)

st.caption(
    "Estimate service costs and save a booking. "
    "Prices are indicative ranges from the supplied service catalogue."
)


@st.cache_data
def load_data():
    services = pd.read_csv(SERVICES_FILE)
    providers = pd.read_csv(PROVIDERS_FILE)

    required_services = {
        "service_id", "category", "service_name",
        "min_price_pkr", "max_price_pkr"
    }

    required_providers = {
        "provider_id", "provider_name", "service_id",
        "areas_served", "rating_avg", "verified"
    }

    if not required_services.issubset(services.columns):
        raise ValueError("services.csv is missing required columns.")

    if not required_providers.issubset(providers.columns):
        raise ValueError("providers.csv is missing required columns.")

    services["min_price_pkr"] = pd.to_numeric(
        services["min_price_pkr"], errors="coerce"
    )

    services["max_price_pkr"] = pd.to_numeric(
        services["max_price_pkr"], errors="coerce"
    )

    services = services.dropna(
        subset=[
            "service_id", "service_name",
            "min_price_pkr", "max_price_pkr"
        ]
    )

    return services, providers


try:
    services, providers = load_data()

except FileNotFoundError:
    st.error(
        "Data file missing. Keep services.csv and providers.csv "
        "in the same folder as app.py."
    )
    st.stop()

except Exception as exc:
    st.error(f"Could not load the data: {exc}")
    st.stop()


tab_book, tab_view = st.tabs([
    "➕ Create booking",
    "📋 View bookings"
])


# ==========================================
# CREATE BOOKING
# ==========================================

with tab_book:

    st.subheader("1. Choose a service")

    categories = ["All categories"] + sorted(
        services["category"].dropna().unique().tolist()
    )

    category = st.selectbox("Service category", categories)

    filtered = (
        services if category == "All categories"
        else services[services["category"] == category]
    )

    service_name = st.selectbox(
        "Service", filtered["service_name"].tolist()
    )

    service = filtered.loc[
        filtered["service_name"] == service_name
    ].iloc[0]

    min_price = int(service["min_price_pkr"])
    max_price = int(service["max_price_pkr"])

    st.info(
        f"Estimated price range: **PKR {min_price:,} – {max_price:,}**"
    )

    st.subheader("2. Check provider availability by area")

    area_options = sorted({
        area.strip()
        for value in providers["areas_served"].dropna()
        for area in str(value).split(";")
        if area.strip()
    })

    area = st.selectbox("Customer area", area_options)

    matching = providers[
        (providers["service_id"].astype(str) == str(service["service_id"])) &
        (
            providers["areas_served"].fillna("").apply(
                lambda value: area in [
                    part.strip() for part in str(value).split(";")
                ]
            )
        )
    ].copy()

    matching["verified"] = (
        matching["verified"]
        .astype(str)
        .str.lower()
        .isin(["true", "1", "yes"])
    )

    matching = matching.sort_values(
        ["verified", "rating_avg"],
        ascending=[False, False]
    )

    if matching.empty:
        st.warning(
            "No provider in the supplied dataset is listed "
            "for this service and area."
        )
        provider_id = ""
        provider_label = "No matching provider"

    else:
        st.success(
            f"{len(matching)} matching provider(s) found."
        )

        matching["display"] = matching.apply(
            lambda row:
                f'{row["provider_name"]} | ⭐ {float(row["rating_avg"]):.2f} | '
                f'{"Verified" if row["verified"] else "Not verified"}',
            axis=1
        )

        provider_label = st.selectbox(
            "Select provider",
            matching["display"].tolist()
        )

        chosen = matching.loc[
            matching["display"] == provider_label
        ].iloc[0]

        provider_id = str(chosen["provider_id"])

    st.subheader("3. Customer details")

    with st.form("booking_form"):

        customer_name = st.text_input("Customer name")
        contact = st.text_input("Contact number (optional)")

        booking_date = st.date_input(
            "Preferred booking date",
            min_value=date.today()
        )

        submitted = st.form_submit_button("Save booking")

    if submitted:

        if not customer_name.strip():
            st.error("Please enter the customer's name.")

        elif not provider_id:
            st.error(
                "Cannot save: no matching provider is available "
                "in the supplied dataset."
            )

        else:
            new_booking = pd.DataFrame([{
                "customer_name": customer_name.strip(),
                "contact": contact.strip(),
                "service_id": service["service_id"],
                "service_name": service_name,
                "area": area,
                "provider_id": provider_id,
                "provider_name": chosen["provider_name"],
                "booking_date": booking_date.isoformat(),
                "min_price_pkr": min_price,
                "max_price_pkr": max_price,
                "status": "Requested"
            }])

            try:
                if BOOKINGS_FILE.exists():
                    old = pd.read_csv(BOOKINGS_FILE)
                    saved = pd.concat(
                        [old, new_booking],
                        ignore_index=True
                    )
                else:
                    saved = new_booking

                saved.to_csv(BOOKINGS_FILE, index=False)

                st.success(
                    "Booking saved successfully to bookings_saved.csv."
                )

            except PermissionError:
                st.error(
                    "The booking file is open elsewhere. "
                    "Close it and try again."
                )

            except Exception as exc:
                st.error(f"Could not save booking: {exc}")


# ==========================================
# VIEW BOOKINGS
# ==========================================

with tab_view:

    st.subheader("Saved Bookings")

    if BOOKINGS_FILE.exists():

        try:
            saved = pd.read_csv(BOOKINGS_FILE)

            st.metric("Total Saved Bookings", len(saved))
            st.subheader("Manage Bookings")

            if not saved.empty:

                record_options = {
                    f"Row {i + 1} | {row.get('customer_name', 'Unknown')} | "
                    f"{row.get('service_name', 'Unknown')} | "
                    f"{row.get('booking_date', 'Unknown')}": i
                    for i, (_, row) in enumerate(saved.iterrows())
                }

                selected_records = st.multiselect(
                    "Select records you want to delete",
                    options=list(record_options.keys())
                )

                if st.button("Delete Selected Bookings"):

                    if selected_records:

                        rows_to_delete = [
                            record_options[label]
                            for label in selected_records
                        ]

                        saved = saved.drop(
                            index=rows_to_delete
                        ).reset_index(drop=True)

                        saved.to_csv(BOOKINGS_FILE, index=False)

                        st.success(
                            "Selected bookings deleted successfully!"
                        )

                        st.rerun()

                    else:
                        st.warning("Please select a booking first.")

                duplicate_count = saved.duplicated().sum()

                if duplicate_count > 0:

                    st.warning(
                        f"{duplicate_count} exact duplicate records found."
                    )

                    if st.button("Remove Exact Duplicates"):

                        saved = saved.drop_duplicates().reset_index(drop=True)
                        saved.to_csv(BOOKINGS_FILE, index=False)

                        st.success("Duplicate records removed!")
                        st.rerun()

            st.subheader("All Booking Records")

            st.dataframe(
                saved,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "contact": st.column_config.TextColumn(
                        "Contact Number", width="medium"
                    ),
                    "customer_name": st.column_config.TextColumn(
                        "Customer Name", width="medium"
                    ),
                    "provider_name": st.column_config.TextColumn(
                        "Provider Name", width="large"
                    ),
                    "service_name": st.column_config.TextColumn(
                        "Service", width="medium"
                    )
                }
            )

            with open(BOOKINGS_FILE, "rb") as file:

                st.download_button(
                    "Download bookings CSV",
                    file,
                    file_name="bookings_saved.csv",
                    mime="text/csv"
                )

        except Exception as exc:
            st.error(f"Could not read saved bookings: {exc}")

    else:
        st.info(
            "No bookings have been saved yet. "
            "Create your first booking in the other tab."
        )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Note: This is a prototype. The displayed prices are catalogue "
    "ranges, not final quotations or confirmed appointments."
)
