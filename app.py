
import streamlit as st
import pandas as pd
from datetime import date
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

st.set_page_config(
    page_title="LANKE PRADEEP SMART BILLING",
    page_icon="📱",
    layout="wide"
)

# ---------------- STYLE ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Poppins:wght@400;500;600;700&display=swap');

.stApp {
    background: linear-gradient(135deg,#080808,#171717);
    color: white;
    font-family: Poppins,sans-serif;
}

h1,h2,h3 {
    font-family: Cinzel,serif !important;
    color: #D4AF37 !important;
}

[data-testid="stMetric"] {
    background: #202020;
    border: 1px solid #B99745;
    padding: 15px;
    border-radius: 14px;
}

.stButton button, .stDownloadButton button {
    background: linear-gradient(90deg,#B99745,#F5D77A);
    color: black;
    border: none;
    border-radius: 10px;
    font-weight: bold;
    min-height: 48px;
    width: 100%;
}

[data-testid="stSidebar"] {
    display: none;
}
</style>
""", unsafe_allow_html=True)

# ---------------- STORAGE ----------------

for key in ["customers", "usage", "bills", "payments"]:
    if key not in st.session_state:
        st.session_state[key] = []

if "section" not in st.session_state:
    st.session_state.section = "Home"

# ---------------- BILL RATES ----------------

BASE_PLAN = 99
DATA_RATE = 10
CALL_RATE = 0.50
SMS_RATE = 0.20
TAX_RATE = 0.18

def calculate_bill(data, calls, sms):
    data_charge = data * DATA_RATE
    call_charge = calls * CALL_RATE
    sms_charge = sms * SMS_RATE
    subtotal = BASE_PLAN + data_charge + call_charge + sms_charge
    tax = subtotal * TAX_RATE

    return {
        "Base Plan": BASE_PLAN,
        "Data Charges": data_charge,
        "Call Charges": call_charge,
        "SMS Charges": sms_charge,
        "Subtotal": subtotal,
        "Tax": tax,
        "Total": subtotal + tax
    }

def go(section):
    st.session_state.section = section

# ---------------- HEADER ----------------

st.markdown("""
<h1 style="text-align:center">LANKE PRADEEP</h1>
<h3 style="text-align:center">SMART MOBILE BILLING</h3>
<p style="text-align:center;color:#D4AF37">
USE FIRST • PAY MONTHLY • SMART BILLING
</p>
""", unsafe_allow_html=True)

st.divider()

# ---------------- HOME ----------------

if st.session_state.section == "Home":

    st.subheader("🏠 Welcome to Home")

    usage = st.session_state.usage
    customers = st.session_state.customers

    df = pd.DataFrame(usage) if usage else pd.DataFrame()

    data = df["Data GB"].sum() if not df.empty else 0
    calls = df["Call Minutes"].sum() if not df.empty else 0

    a, b = st.columns(2)
    a.metric("CUSTOMERS", len(customers))
    b.metric("DATA USED", f"{data:.2f} GB")

    c, d = st.columns(2)
    c.metric("CALL MINUTES", f"{calls:.0f}")
    d.metric("BILLS", len(st.session_state.bills))

    st.divider()
    st.subheader("ALL SERVICES")

    # Two-column mobile-friendly service cards

    services = [
        ("👤", "Customer Registration"),
        ("📶", "Data Usage"),
        ("📞", "Call Usage"),
        ("🧾", "Generate Bill"),
        ("📋", "Usage History"),
        ("💳", "Payments"),
        ("📚", "Bill History"),
        ("ℹ️", "About Project")
    ]

    for i in range(0, len(services), 2):
        left, right = st.columns(2)

        for col, item in zip(
            [left, right],
            services[i:i+2]
        ):
            with col:
                if st.button(
                    f"{item[0]} {item[1]}",
                    key=item[1],
                    use_container_width=True
                ):
                    if item[1] == "Data Usage":
                        go("Record Usage")
                    elif item[1] == "Call Usage":
                        go("Record Usage")
                    else:
                        go(item[1])

    st.divider()
    st.info("Automatic Android tracking will be integrated in a future version.")

# ---------------- CUSTOMER ----------------

elif st.session_state.section == "Customer Registration":

    st.subheader("👤 Customer Registration")

    with st.form("customer_form"):

        name = st.text_input("Customer Name")
        mobile = st.text_input("Mobile Number", max_chars=10)
        email = st.text_input("Email")
        address = st.text_area("Address")

        plan = st.selectbox(
            "Plan",
            ["Basic - ₹99", "Silver - ₹199",
             "Gold - ₹399", "Premium - ₹599"]
        )

        submit = st.form_submit_button("REGISTER CUSTOMER")

        if submit:
            if not name.strip():
                st.error("Enter customer name.")
            elif len(mobile) != 10 or not mobile.isdigit():
                st.error("Enter valid mobile number.")
            elif any(x["Mobile"] == mobile for x in st.session_state.customers):
                st.error("Mobile already registered.")
            else:
                st.session_state.customers.append({
                    "Name": name,
                    "Mobile": mobile,
                    "Email": email,
                    "Address": address,
                    "Plan": plan
                })
                st.success("Customer registered!")
                st.rerun()

# ---------------- USAGE ----------------

elif st.session_state.section in ["Record Usage", "Data Usage", "Call Usage"]:

    st.subheader("📶 Mobile Usage Recording")

    if not st.session_state.customers:
        st.warning("Register a customer first.")
    else:
        options = {
            f"{x['Name']} - {x['Mobile']}": x
            for x in st.session_state.customers
        }

        with st.form("usage_form"):

            selected = st.selectbox("Customer", list(options.keys()))
            customer = options[selected]

            usage_date = st.date_input("Usage Date", date.today())

            data = st.number_input(
                "Data Used (GB)", min_value=0.0, step=0.1
            )

            calls = st.number_input(
                "Call Duration (Minutes)", min_value=0
            )

            sms = st.number_input("SMS Used", min_value=0)

            if st.form_submit_button("SAVE USAGE"):
                if data == 0 and calls == 0 and sms == 0:
                    st.error("Enter usage.")
                else:
                    st.session_state.usage.append({
                        "Name": customer["Name"],
                        "Mobile": customer["Mobile"],
                        "Date": str(usage_date),
                        "Data GB": data,
                        "Call Minutes": calls,
                        "SMS": sms
                    })
                    st.success("Usage saved!")
                    st.rerun()

# ---------------- GENERATE BILL ----------------

elif st.session_state.section == "Generate Bill":

    st.subheader("🧾 Monthly Bill")

    if not st.session_state.usage:
        st.warning("Record usage first.")
    else:
        df = pd.DataFrame(st.session_state.usage)

        mobile = st.selectbox(
            "Select Mobile",
            sorted(df["Mobile"].unique())
        )

        customer_df = df[df["Mobile"] == mobile]

        month = st.selectbox(
            "Billing Month",
            sorted(customer_df["Date"].str[:7].unique(), reverse=True)
        )

        monthly = customer_df[
            customer_df["Date"].str[:7] == month
        ]

        data = monthly["Data GB"].sum()
        calls = monthly["Call Minutes"].sum()
        sms = monthly["SMS"].sum()
        name = monthly.iloc[0]["Name"]

        bill = calculate_bill(data, calls, sms)

        st.write("Customer:", name)
        st.write("Mobile:", mobile)
        st.write("Billing Month:", month)

        for k, v in bill.items():
            st.write(f"**{k}: ₹{v:.2f}**")

        st.metric("TOTAL BILL", f"₹{bill['Total']:.2f}")

        buffer = BytesIO()
        pdf = canvas.Canvas(buffer, pagesize=A4)

        pdf.setFont("Helvetica-Bold", 20)
        pdf.drawString(50, 790, "LANKE PRADEEP SMART BILL")

        pdf.setFont("Helvetica", 12)
        pdf.drawString(50, 750, f"Customer: {name}")
        pdf.drawString(50, 730, f"Mobile: {mobile}")
        pdf.drawString(50, 710, f"Month: {month}")

        y = 660
        for k, v in bill.items():
            pdf.drawString(50, y, k)
            pdf.drawRightString(500, y, f"Rs. {v:.2f}")
            y -= 25

        pdf.save()
        buffer.seek(0)

        st.download_button(
            "📥 DOWNLOAD PDF BILL",
            buffer,
            f"bill_{mobile}_{month}.pdf",
            "application/pdf"
        )

        if st.button("SAVE BILL RECORD"):
            if not any(
                x["Mobile"] == mobile and x["Month"] == month
                for x in st.session_state.bills
            ):
                st.session_state.bills.append({
                    "Name": name,
                    "Mobile": mobile,
                    "Month": month,
                    "Amount": bill["Total"],
                    "Status": "Unpaid"
                })
                st.success("Bill record saved.")
            else:
                st.warning("Bill already saved.")

# ---------------- USAGE HISTORY ----------------

elif st.session_state.section == "Usage History":

    st.subheader("📋 Usage History")

    if st.session_state.usage:
        st.dataframe(
            pd.DataFrame(st.session_state.usage),
            use_container_width=True
        )
    else:
        st.info("No usage records.")

# ---------------- BILL HISTORY ----------------

elif st.session_state.section == "Bill History":

    st.subheader("📚 Bill History")

    if st.session_state.bills:
        st.dataframe(
            pd.DataFrame(st.session_state.bills),
            use_container_width=True
        )
    else:
        st.info("No saved bills.")

# ---------------- PAYMENTS ----------------

elif st.session_state.section == "Payments":

    st.subheader("💳 Payment Management")

    if not st.session_state.bills:
        st.info("No bills available.")
    else:
        for i, bill in enumerate(st.session_state.bills):
            st.write(
                f"{bill['Name']} | {bill['Month']} | "
                f"₹{bill['Amount']:.2f} | {bill['Status']}"
            )

            if bill["Status"] == "Unpaid":
                if st.button("MARK AS PAID", key=f"pay_{i}"):
                    st.session_state.bills[i]["Status"] = "Paid"
                    st.rerun()

# ---------------- ABOUT ----------------

elif st.session_state.section == "About Project":

    st.subheader("ℹ️ About Project")

    st.write("""
    LANKE PRADEEP SMART MOBILE BILLING SYSTEM

    Features:
    - Customer registration
    - Mobile data usage
    - Phone call usage
    - Monthly bill calculation
    - PDF invoice
    - Payment management

    Created using Python and Streamlit.
    """)

# ---------------- BOTTOM NAVIGATION ----------------

st.divider()

st.markdown(
    "<p style='text-align:center;color:#D4AF37'>"
    "LANKE PRADEEP | SMART MOBILE BILLING"
    "</p>",
    unsafe_allow_html=True
)

if st.button("🏠 HOME", use_container_width=True):
    go("Home")
    st.rerun()
