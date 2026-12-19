
import streamlit as st
import pandas as pd
from datetime import date, datetime
from io import BytesIO
from reportlab.pdfgen import canvas

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="LANKE PRADEEP SMART MOBILE BILLING",
    page_icon="📱",
    layout="wide"
)

# =====================================================
# DESIGN
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700&family=Poppins:wght@300;400;500;600;700&display=swap');

.stApp {
    background: linear-gradient(135deg, #080808, #171717);
    color: #f5f5f5;
    font-family: 'Poppins', sans-serif;
}

h1, h2, h3 {
    font-family: 'Cinzel', serif !important;
    color: #d4af37 !important;
}

p, label, span, div {
    font-family: 'Poppins', sans-serif;
}

.hero {
    text-align: center;
    padding: 25px 10px;
    border-bottom: 1px solid #8b7025;
    margin-bottom: 25px;
}

.hero h1 {
    font-size: clamp(25px, 5vw, 42px);
    letter-spacing: 2px;
}

.hero p {
    color: #d4af37;
    letter-spacing: 3px;
}

div[data-testid="stMetric"] {
    background: #191919;
    border: 1px solid #80651e;
    border-radius: 12px;
    padding: 15px;
}

div[data-testid="stMetricLabel"] {
    color: #d4af37;
}

.stButton > button {
    background: linear-gradient(135deg, #d4af37, #9b771e);
    color: #080808;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    min-height: 45px;
    width: 100%;
}

.stButton > button:hover {
    background: #f0d36b;
    color: #000;
}

div[data-testid="stForm"] {
    background: #151515;
    padding: 18px;
    border: 1px solid #6d571e;
    border-radius: 12px;
}

input, textarea {
    color: white !important;
}

section[data-testid="stSidebar"] {
    display: none;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)

# =====================================================
# SESSION STATE
# =====================================================

defaults = {
    "customers": [],
    "usage": [],
    "bills": [],
    "payments": [],
    "section": "Home"
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# =====================================================
# DEMO RATES
# =====================================================

DATA_RATE = 10.00
CALL_RATE = 0.50
SMS_RATE = 0.20

# These are example project rates, not telecom tariffs.

# =====================================================
# HELPER FUNCTIONS
# =====================================================

def money(value):
    return f"₹{float(value):,.2f}"


def customer_label(customer):
    return f"{customer['Name']} - {customer['Mobile']}"


def get_customer(label):
    for customer in st.session_state.customers:
        if customer_label(customer) == label:
            return customer
    return None


def get_month_usage(mobile, month):
    records = [
        item for item in st.session_state.usage
        if item["Mobile"] == mobile
        and item["Date"][:7] == month
    ]

    data = sum(item["Data GB"] for item in records)
    calls = sum(item["Call Minutes"] for item in records)
    sms = sum(item["SMS"] for item in records)

    return data, calls, sms


def calculate_demo_bill(data, calls, sms):
    data_charge = data * DATA_RATE
    call_charge = calls * CALL_RATE
    sms_charge = sms * SMS_RATE

    subtotal = data_charge + call_charge + sms_charge
    gst = subtotal * 0.18
    total = subtotal + gst

    return {
        "Data Charge": data_charge,
        "Call Charge": call_charge,
        "SMS Charge": sms_charge,
        "Subtotal": subtotal,
        "GST": gst,
        "Total": total
    }


def create_pdf(customer, month, data, calls, sms, charges, recharge):
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer)

    pdf.setTitle("Mobile Usage Demo Bill")

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(45, 790, "LANKE PRADEEP")

    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(45, 765, "SMART MOBILE BILLING SYSTEM")

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(45, 725, "MONTHLY USAGE SUMMARY - DEMO ONLY")

    pdf.setFont("Helvetica", 10)
    pdf.drawString(45, 695, f"Customer: {customer['Name']}")
    pdf.drawString(45, 678, f"Mobile: {customer['Mobile']}")
    pdf.drawString(45, 661, f"Provider: {customer['Network']}")
    pdf.drawString(45, 644, f"Connection: {customer['Connection Type']}")
    pdf.drawString(45, 627, f"Billing Month: {month}")

    pdf.line(45, 610, 550, 610)

    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(45, 585, "USAGE DETAILS")

    pdf.setFont("Helvetica", 10)
    pdf.drawString(45, 560, f"Data Used: {data:.2f} GB")
    pdf.drawString(45, 542, f"Call Minutes: {calls:.0f}")
    pdf.drawString(45, 524, f"SMS Count: {sms:.0f}")
    pdf.drawString(45, 506, f"Recharge Recorded: {money(recharge)}")

    pdf.line(45, 485, 550, 485)

    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(45, 460, "DEMO CHARGES")

    pdf.setFont("Helvetica", 10)
    y = 435

    rows = [
        ("Data charges", charges["Data Charge"]),
        ("Call charges", charges["Call Charge"]),
        ("SMS charges", charges["SMS Charge"]),
        ("Subtotal", charges["Subtotal"]),
        ("GST (18% demo)", charges["GST"]),
    ]

    for label, amount in rows:
        pdf.drawString(45, y, label)
        pdf.drawRightString(540, y, money(amount))
        y -= 22

    pdf.line(45, y, 550, y)
    y -= 28

    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(45, y, "Estimated Demo Total")
    pdf.drawRightString(540, y, money(charges["Total"]))

    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(45, 190, "IMPORTANT NOTICE")

    pdf.setFont("Helvetica", 9)
    pdf.drawString(
        45, 172,
        "This is an educational project demonstration only."
    )
    pdf.drawString(
        45, 157,
        "It is NOT an official Airtel, Jio, Vi or BSNL invoice."
    )
    pdf.drawString(
        45, 142,
        "Rates and GST are sample values and may not match"
    )
    pdf.drawString(
        45, 127,
        "actual telecom plans, usage charges or taxes."
    )

    pdf.setFont("Helvetica-Oblique", 9)
    pdf.drawString(
        45, 75,
        "Created by LANKE PRADEEP | AI & ML Project"
    )

    pdf.save()
    buffer.seek(0)

    return buffer


# =====================================================
# HEADER
# =====================================================

st.markdown("""
<div class="hero">
    <h1>LANKE PRADEEP</h1>
    <h2>SMART MOBILE BILLING SYSTEM</h2>
    <p>CONNECT • TRACK • CALCULATE • MANAGE</p>
</div>
""", unsafe_allow_html=True)

# =====================================================
# HOME DASHBOARD
# =====================================================

section = st.session_state.section

if section == "Home":

    total_data = sum(x["Data GB"] for x in st.session_state.usage)
    total_calls = sum(x["Call Minutes"] for x in st.session_state.usage)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Customers", len(st.session_state.customers))
    col2.metric("Data Used", f"{total_data:.2f} GB")
    col3.metric("Call Minutes", f"{total_calls:.0f}")
    col4.metric("Demo Bills", len(st.session_state.bills))

    st.markdown("## MAIN DASHBOARD")
    st.write("Choose a feature to continue.")

    features = [
        ("👤", "Customer Registration", "Register customers"),
        ("📶", "Data Usage", "Record mobile data"),
        ("📞", "Call Usage", "Record call minutes"),
        ("🧾", "Generate Bill", "Calculate monthly demo bill"),
        ("📊", "Usage History", "View usage records"),
        ("💳", "Payments", "Manage demo payment status"),
        ("📁", "Bill History", "View generated bills"),
        ("📱", "About Project", "Project information"),
    ]

    for start in range(0, len(features), 2):
        col1, col2 = st.columns(2)

        for col, feature in zip(
            [col1, col2],
            features[start:start + 2]
        ):
            with col:
                with st.container(border=True):
                    st.markdown(
                        f"### {feature[0]} {feature[1]}"
                    )
                    st.caption(feature[2])

                    if st.button(
                        "OPEN",
                        key="open_" + feature[1],
                        use_container_width=True
                    ):
                        if feature[1] in ["Data Usage", "Call Usage"]:
                            st.session_state.section = "Record Usage"
                        else:
                            st.session_state.section = feature[1]

                        st.rerun()

# =====================================================
# CUSTOMER REGISTRATION
# =====================================================

elif section == "Customer Registration":

    st.subheader("👤 CUSTOMER REGISTRATION")

    with st.form("customer_form"):

        name = st.text_input("Customer Name")
        mobile = st.text_input("Mobile Number")
        email = st.text_input("Email Address")
        address = st.text_area("Address")

        network = st.selectbox(
            "Network Provider",
            ["Airtel", "Jio", "Vi", "BSNL"]
        )

        connection_type = st.selectbox(
            "Connection Type",
            ["Prepaid", "Postpaid"]
        )

        plan = st.selectbox(
            "Demo Plan",
            [
                "Basic - ₹99",
                "Silver - ₹199",
                "Gold - ₹399",
                "Premium - ₹599"
            ]
        )

        submitted = st.form_submit_button(
            "REGISTER CUSTOMER"
        )

        if submitted:

            if not name.strip() or not mobile.strip():
                st.error("Please enter customer name and mobile number.")

            elif not mobile.isdigit() or len(mobile) != 10:
                st.error("Enter a valid 10-digit mobile number.")

            elif any(
                c["Mobile"] == mobile
                for c in st.session_state.customers
            ):
                st.error("This mobile number is already registered.")

            else:
                st.session_state.customers.append({
                    "Name": name.strip(),
                    "Mobile": mobile,
                    "Email": email,
                    "Address": address,
                    "Network": network,
                    "Connection Type": connection_type,
                    "Plan": plan
                })

                st.success("Customer registered successfully!")
                st.rerun()

    if st.session_state.customers:
        st.subheader("REGISTERED CUSTOMERS")
        st.dataframe(
            pd.DataFrame(st.session_state.customers),
            use_container_width=True
        )

# =====================================================
# DATA AND CALL USAGE
# =====================================================

elif section == "Record Usage":

    st.subheader("📶 RECORD MOBILE USAGE")

    st.info(
        "Enter usage values from the provider's official app "
        "or your authorised usage records. This is manual entry."
    )

    if not st.session_state.customers:
        st.warning("Please register a customer first.")

    else:
        labels = [
            customer_label(c)
            for c in st.session_state.customers
        ]

        with st.form("usage_form"):

            selected = st.selectbox(
                "Select Customer",
                labels
            )

            usage_date = st.date_input(
                "Usage Date",
                value=date.today()
            )

            data = st.number_input(
                "Data Used (GB)",
                min_value=0.0,
                max_value=10000.0,
                value=0.0,
                step=0.5
            )

            calls = st.number_input(
                "Call Minutes",
                min_value=0,
                max_value=100000,
                value=0
            )

            sms = st.number_input(
                "SMS Count",
                min_value=0,
                max_value=100000,
                value=0
            )

            recharge = st.number_input(
                "Recharge Amount (₹)",
                min_value=0.0,
                value=0.0,
                step=10.0
            )

            submitted = st.form_submit_button(
                "SAVE USAGE RECORD"
            )

            if submitted:

                customer = get_customer(selected)

                st.session_state.usage.append({
                    "Name": customer["Name"],
                    "Mobile": customer["Mobile"],
                    "Network": customer["Network"],
                    "Connection Type": customer["Connection Type"],
                    "Date": str(usage_date),
                    "Data GB": float(data),
                    "Call Minutes": int(calls),
                    "SMS": int(sms),
                    "Recharge": float(recharge)
                })

                st.success("Usage record saved successfully!")
                st.rerun()

        if st.session_state.usage:
            st.subheader("RECENT USAGE RECORDS")
            st.dataframe(
                pd.DataFrame(st.session_state.usage),
                use_container_width=True
            )

# =====================================================
# GENERATE DEMO BILL
# =====================================================

elif section == "Generate Bill":

    st.subheader("🧾 MONTHLY DEMO BILL GENERATION")

    if not st.session_state.customers:
        st.warning("Register a customer first.")

    else:

        labels = [
            customer_label(c)
            for c in st.session_state.customers
        ]

        selected = st.selectbox(
            "Select Customer",
            labels,
            key="bill_customer"
        )

        customer = get_customer(selected)

        month = st.selectbox(
            "Select Billing Month",
            sorted(
                set(
                    item["Date"][:7]
                    for item in st.session_state.usage
                    if item["Mobile"] == customer["Mobile"]
                ),
                reverse=True
            ) or [date.today().strftime("%Y-%m")]
        )

        data, calls, sms = get_month_usage(
            customer["Mobile"],
            month
        )

        recharge = sum(
            item.get("Recharge", 0)
            for item in st.session_state.usage
            if item["Mobile"] == customer["Mobile"]
            and item["Date"][:7] == month
        )

        charges = calculate_demo_bill(data, calls, sms)

        st.markdown("### CUSTOMER DETAILS")

        st.write("Customer:", customer["Name"])
        st.write("Network:", customer["Network"])
        st.write("Connection:", customer["Connection Type"])
        st.write("Month:", month)

        st.markdown("### USAGE SUMMARY")

        c1, c2, c3 = st.columns(3)

        c1.metric("Data Used", f"{data:.2f} GB")
        c2.metric("Call Minutes", f"{calls:.0f}")
        c3.metric("SMS", f"{sms:.0f}")

        st.markdown("### DEMO CHARGES")

        charge_table = pd.DataFrame({
            "Description": [
                "Data Charges",
                "Call Charges",
                "SMS Charges",
                "Subtotal",
                "GST (18% demo)"
            ],
            "Amount": [
                charges["Data Charge"],
                charges["Call Charge"],
                charges["SMS Charge"],
                charges["Subtotal"],
                charges["GST"]
            ]
        })

        st.dataframe(
            charge_table,
            use_container_width=True,
            hide_index=True
        )

        st.metric(
            "ESTIMATED DEMO TOTAL",
            money(charges["Total"])
        )

        st.info(
            f"Recharge amount recorded separately: {money(recharge)}"
        )

        st.warning(
            "DEMO ONLY: These example rates are not official "
            "telecom tariffs or an actual provider invoice."
        )

        if st.button("SAVE DEMO BILL"):

            existing = any(
                b["Mobile"] == customer["Mobile"]
                and b["Month"] == month
                for b in st.session_state.bills
            )

            if existing:
                st.warning("A bill for this customer and month already exists.")

            else:
                bill = {
                    "Name": customer["Name"],
                    "Mobile": customer["Mobile"],
                    "Network": customer["Network"],
                    "Connection Type": customer["Connection Type"],
                    "Month": month,
                    "Data GB": data,
                    "Call Minutes": calls,
                    "SMS": sms,
                    "Recharge": recharge,
                    "Total": charges["Total"],
                    "Status": "Unpaid (Demo)"
                }

                st.session_state.bills.append(bill)

                st.session_state.payments.append({
                    "Mobile": customer["Mobile"],
                    "Name": customer["Name"],
                    "Month": month,
                    "Amount": charges["Total"],
                    "Status": "Unpaid (Demo)"
                })

                st.success("Demo bill saved!")
                st.rerun()

        pdf_file = create_pdf(
            customer,
            month,
            data,
            calls,
            sms,
            charges,
            recharge
        )

        st.download_button(
            "📥 DOWNLOAD DEMO BILL PDF",
            data=pdf_file,
            file_name=f"Demo_Bill_{customer['Mobile']}_{month}.pdf",
            mime="application/pdf",
            use_container_width=True
        )

# =====================================================
# USAGE HISTORY
# =====================================================

elif section == "Usage History":

    st.subheader("📊 MOBILE USAGE HISTORY")

    if st.session_state.usage:
        df = pd.DataFrame(st.session_state.usage)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "DOWNLOAD USAGE CSV",
            df.to_csv(index=False).encode("utf-8"),
            "mobile_usage_history.csv",
            "text/csv"
        )

    else:
        st.info("No usage records available.")

# =====================================================
# PAYMENTS
# =====================================================

elif section == "Payments":

    st.subheader("💳 DEMO PAYMENT MANAGEMENT")

    st.info(
        "This section records demo payment status only. "
        "It does not collect money or process real payments."
    )

    if not st.session_state.payments:
        st.info("No demo payments available.")

    else:

        for index, payment in enumerate(
            st.session_state.payments
        ):

            with st.container(border=True):

                st.write("Customer:", payment["Name"])
                st.write("Month:", payment["Month"])
                st.write("Amount:", money(payment["Amount"]))
                st.write("Status:", payment["Status"])

                if payment["Status"] != "Paid (Demo)":

                    if st.button(
                        "MARK AS PAID (DEMO)",
                        key=f"paid_{index}"
                    ):

                        payment["Status"] = "Paid (Demo)"

                        for bill in st.session_state.bills:
                            if (
                                bill["Mobile"] == payment["Mobile"]
                                and bill["Month"] == payment["Month"]
                            ):
                                bill["Status"] = "Paid (Demo)"

                        st.success("Demo payment status updated.")
                        st.rerun()

# =====================================================
# BILL HISTORY
# =====================================================

elif section == "Bill History":

    st.subheader("📁 GENERATED BILL HISTORY")

    if st.session_state.bills:

        df = pd.DataFrame(st.session_state.bills)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "DOWNLOAD BILL HISTORY CSV",
            df.to_csv(index=False).encode("utf-8"),
            "bill_history.csv",
            "text/csv"
        )

    else:
        st.info("No bills generated yet.")

# =====================================================
# ABOUT PROJECT
# =====================================================

elif section == "About Project":

    st.subheader("📱 ABOUT THE PROJECT")

    st.markdown("""
    ### LANKE PRADEEP SMART MOBILE BILLING SYSTEM

    This is an AI & ML student project demonstrating a
    mobile usage and billing management system.

    **Main features**

    - Multiple telecom provider selection.
    - Airtel, Jio, Vi and BSNL.
    - Prepaid and postpaid customer registration.
    - Manual data usage recording.
    - Manual call usage recording.
    - SMS and recharge recording.
    - Monthly demo bill generation.
    - PDF demo bill download.
    - Usage and bill history.
    - Demo payment status management.

    **Current limitations**

    - No direct telecom provider API connection.
    - No automatic phone call or data tracking.
    - No real payment processing.
    - Records are stored temporarily in the Streamlit session.
    - Rates are sample project values, not actual provider rates.

    **Created by LANKE PRADEEP**

    AI & ML Project
    """)

# =====================================================
# HOME NAVIGATION
# =====================================================

if st.session_state.section != "Home":

    st.divider()

    if st.button("🏠 BACK TO HOME", use_container_width=True):
        st.session_state.section = "Home"
        st.rerun()

# =====================================================
# FOOTER
# =====================================================

st.markdown("""
<div style="
    text-align:center;
    padding:25px;
    margin-top:30px;
    border-top:1px solid #80651e;
    color:#d4af37;
">
    <h4>LANKE PRADEEP SMART MOBILE BILLING SYSTEM</h4>
    <p>Created by LANKE PRADEEP | AI & ML Project</p>
    <p>Educational demonstration only</p>
</div>
""", unsafe_allow_html=True)
