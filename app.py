
import streamlit as st
import pandas as pd
from datetime import date
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="LANKE PRADEEP SMART BILLING",
    page_icon="📱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================
# PREMIUM BLACK AND GOLD DESIGN
# =====================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@500;700&family=Poppins:wght@300;400;500;600;700&display=swap');

.stApp {
    background: linear-gradient(135deg,#080808,#151515,#202020);
    color: white;
    font-family: 'Poppins', sans-serif;
}

h1,h2,h3 {
    font-family: 'Cinzel', serif !important;
    color: #D4AF37 !important;
}

p,label,span {
    color: #EEEEEE;
}

[data-testid="stMetric"] {
    background: #202020;
    padding: 20px;
    border: 1px solid #B99745;
    border-radius: 15px;
}

[data-testid="stMetricValue"] {
    color: #D4AF37;
}

.stButton button, .stDownloadButton button {
    background: linear-gradient(90deg,#B99745,#F5D77A);
    color: #111111;
    font-weight: 700;
    border: none;
    border-radius: 10px;
    width: 100%;
}

section[data-testid="stSidebar"] {
    background: #111111;
}

div[data-baseweb="input"] input {
    color: white;
}

</style>
""", unsafe_allow_html=True)

# =====================================
# SESSION STORAGE
# =====================================

if "customers" not in st.session_state:
    st.session_state.customers = []

if "usage" not in st.session_state:
    st.session_state.usage = []

if "bills" not in st.session_state:
    st.session_state.bills = []

# =====================================
# BILLING RATES
# DEMONSTRATION RATES ONLY
# =====================================

BASE_PLAN = 99.00
DATA_RATE = 10.00
CALL_RATE = 0.50
SMS_RATE = 0.20
TAX_RATE = 0.18

def calculate_bill(data, calls, sms):

    data_charge = data * DATA_RATE
    call_charge = calls * CALL_RATE
    sms_charge = sms * SMS_RATE

    subtotal = (
        BASE_PLAN
        + data_charge
        + call_charge
        + sms_charge
    )

    tax = subtotal * TAX_RATE
    total = subtotal + tax

    return {
        "Base Plan": BASE_PLAN,
        "Data Charges": data_charge,
        "Call Charges": call_charge,
        "SMS Charges": sms_charge,
        "Subtotal": subtotal,
        "Tax": tax,
        "Total": total
    }

# =====================================
# HEADER
# =====================================

st.markdown(
    "<h1 style='text-align:center'>LANKE PRADEEP</h1>",
    unsafe_allow_html=True
)

st.markdown(
    "<h3 style='text-align:center'>SMART MOBILE BILLING SYSTEM</h3>",
    unsafe_allow_html=True
)

st.markdown(
    "<p style='text-align:center;color:#D4AF37'>"
    "USE FIRST • PAY MONTHLY • SMART BILLING"
    "</p>",
    unsafe_allow_html=True
)

st.divider()

# =====================================
# SIDEBAR
# =====================================

st.sidebar.markdown("# 📱 SMART BILLING")

page = st.sidebar.radio(
    "MAIN MENU",
    [
        "Dashboard",
        "Customer Registration",
        "Record Usage",
        "Usage History",
        "Generate Bill",
        "Bill History",
        "About Project"
    ]
)

st.sidebar.divider()

st.sidebar.caption(
    "Created by LANKE PRADEEP"
)

# =====================================
# DASHBOARD
# =====================================

if page == "Dashboard":

    st.header("📊 Dashboard")

    customers = st.session_state.customers
    usage = st.session_state.usage

    total_customers = len(customers)

    if usage:
        df = pd.DataFrame(usage)
        total_data = df["Data GB"].sum()
        total_calls = df["Call Minutes"].sum()
        total_sms = df["SMS"].sum()
    else:
        total_data = 0
        total_calls = 0
        total_sms = 0

    c1, c2 = st.columns(2)

    c1.metric("TOTAL CUSTOMERS", total_customers)
    c2.metric("TOTAL DATA USED", f"{total_data:.2f} GB")

    c3, c4 = st.columns(2)

    c3.metric("CALL MINUTES", f"{total_calls:.0f}")
    c4.metric("TOTAL SMS", int(total_sms))

    st.divider()

    st.subheader("Monthly Usage Overview")

    st.write("Mobile Data")
    st.progress(min(total_data / 30, 1.0))

    st.write("Call Usage")
    st.progress(min(total_calls / 1000, 1.0))

    st.info(
        "This dashboard currently uses demonstration and "
        "manually entered usage records."
    )

# =====================================
# CUSTOMER REGISTRATION
# =====================================

elif page == "Customer Registration":

    st.header("👤 Customer Registration")

    with st.form("customer_form"):

        name = st.text_input("Customer Name")

        mobile = st.text_input(
            "Mobile Number",
            max_chars=10
        )

        email = st.text_input("Email Address")

        address = st.text_area("Address")

        plan = st.selectbox(
            "Select Postpaid Plan",
            [
                "Basic - ₹99",
                "Silver - ₹199",
                "Gold - ₹399",
                "Premium - ₹599"
            ]
        )

        submit = st.form_submit_button(
            "REGISTER CUSTOMER"
        )

        if submit:

            if not name.strip():
                st.error("Enter customer name.")

            elif len(mobile) != 10 or not mobile.isdigit():
                st.error("Enter a valid 10-digit mobile number.")

            elif any(
                c["Mobile"] == mobile
                for c in st.session_state.customers
            ):
                st.error("Mobile number already registered.")

            else:

                st.session_state.customers.append({
                    "Name": name,
                    "Mobile": mobile,
                    "Email": email,
                    "Address": address,
                    "Plan": plan
                })

                st.success("Customer registered successfully!")
                st.rerun()

    if st.session_state.customers:

        st.subheader("Registered Customers")

        st.dataframe(
            pd.DataFrame(st.session_state.customers),
            use_container_width=True
        )

# =====================================
# RECORD USAGE
# =====================================

elif page == "Record Usage":

    st.header("📶 Record Mobile Usage")

    if not st.session_state.customers:

        st.warning("Register a customer first.")

    else:

        customers = st.session_state.customers

        options = {
            f"{c['Name']} - {c['Mobile']}": c
            for c in customers
        }

        with st.form("usage_form"):

            selected = st.selectbox(
                "Select Customer",
                list(options.keys())
            )

            customer = options[selected]

            usage_date = st.date_input(
                "Usage Date",
                value=date.today()
            )

            st.subheader("Mobile Data")

            data = st.number_input(
                "Data Used (GB)",
                min_value=0.0,
                max_value=1000.0,
                value=0.0,
                step=0.1
            )

            st.subheader("Phone Calls")

            calls = st.number_input(
                "Call Duration (Minutes)",
                min_value=0,
                max_value=100000,
                value=0
            )

            st.subheader("SMS")

            sms = st.number_input(
                "SMS Used",
                min_value=0,
                max_value=100000,
                value=0
            )

            submit = st.form_submit_button(
                "SAVE USAGE"
            )

            if submit:

                if data == 0 and calls == 0 and sms == 0:
                    st.error("Enter at least one usage value.")

                else:

                    st.session_state.usage.append({
                        "Name": customer["Name"],
                        "Mobile": customer["Mobile"],
                        "Date": str(usage_date),
                        "Data GB": data,
                        "Call Minutes": calls,
                        "SMS": sms
                    })

                    st.success("Usage recorded successfully!")
                    st.rerun()

# =====================================
# USAGE HISTORY
# =====================================

elif page == "Usage History":

    st.header("📋 Usage History")

    if st.session_state.usage:

        df = pd.DataFrame(st.session_state.usage)

        st.dataframe(
            df,
            use_container_width=True
        )

        csv = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "DOWNLOAD USAGE CSV",
            csv,
            "mobile_usage.csv",
            "text/csv"
        )

    else:

        st.info("No usage records available.")

# =====================================
# GENERATE BILL
# =====================================

elif page == "Generate Bill":

    st.header("🧾 Generate Monthly Bill")

    if not st.session_state.usage:

        st.warning("Record customer usage first.")

    else:

        df = pd.DataFrame(st.session_state.usage)

        mobiles = sorted(df["Mobile"].unique())

        mobile = st.selectbox(
            "Select Customer",
            mobiles
        )

        customer_df = df[df["Mobile"] == mobile]

        months = sorted(
            customer_df["Date"].str[:7].unique(),
            reverse=True
        )

        month = st.selectbox(
            "Select Billing Month",
            months
        )

        monthly = customer_df[
            customer_df["Date"].str[:7] == month
        ]

        data = monthly["Data GB"].sum()
        calls = monthly["Call Minutes"].sum()
        sms = monthly["SMS"].sum()

        customer = monthly.iloc[0]["Name"]

        bill = calculate_bill(data, calls, sms)

        st.divider()

        st.markdown("### LANKE PRADEEP SMART BILLING")

        st.write("Customer:", customer)
        st.write("Mobile:", mobile)
        st.write("Month:", month)

        st.divider()

        st.write(f"Data Used: {data:.2f} GB")
        st.write(f"Call Duration: {calls:.0f} minutes")
        st.write(f"SMS Used: {sms}")

        st.divider()

        for name, amount in bill.items():

            st.write(
                f"**{name}: ₹{amount:.2f}**"
            )

        st.metric(
            "TOTAL BILL AMOUNT",
            f"₹{bill['Total']:.2f}"
        )

        # PDF GENERATION

        buffer = BytesIO()

        pdf = canvas.Canvas(
            buffer,
            pagesize=A4
        )

        pdf.setFont("Helvetica-Bold", 20)

        pdf.drawString(
            50, 790,
            "LANKE PRADEEP SMART BILL"
        )

        pdf.setFont("Helvetica", 12)

        pdf.drawString(50, 750, f"Customer: {customer}")
        pdf.drawString(50, 730, f"Mobile: {mobile}")
        pdf.drawString(50, 710, f"Billing Month: {month}")

        pdf.drawString(50, 670, f"Data: {data:.2f} GB")
        pdf.drawString(50, 650, f"Calls: {calls:.0f} Minutes")
        pdf.drawString(50, 630, f"SMS: {sms}")

        y = 580

        for name, amount in bill.items():

            pdf.drawString(50, y, name)

            pdf.drawRightString(
                500,
                y,
                f"Rs. {amount:.2f}"
            )

            y -= 25

        pdf.setFont("Helvetica-Bold", 16)

        pdf.drawString(
            50,
            y - 20,
            f"TOTAL: Rs. {bill['Total']:.2f}"
        )

        pdf.setFont("Helvetica", 9)

        pdf.drawString(
            50, 60,
            "Educational billing demonstration."
        )

        pdf.drawString(
            50, 45,
            "Not an actual telecom operator invoice."
        )

        pdf.save()

        buffer.seek(0)

        st.download_button(
            "📥 DOWNLOAD PDF BILL",
            data=buffer,
            file_name=f"bill_{mobile}_{month}.pdf",
            mime="application/pdf"
        )

# =====================================
# BILL HISTORY
# =====================================

elif page == "Bill History":

    st.header("📚 Bill History")

    if st.session_state.bills:

        st.dataframe(
            pd.DataFrame(st.session_state.bills),
            use_container_width=True
        )

    else:

        st.info(
            "Generated bill history will be added "
            "with permanent database integration."
        )

# =====================================
# ABOUT
# =====================================

elif page == "About Project":

    st.header("About Our Project")

    st.markdown("""
    ### LANKE PRADEEP SMART MOBILE BILLING SYSTEM

    This project is designed to demonstrate a
    monthly postpaid mobile billing application.

    **Main Features**

    - Customer Registration
    - Mobile Data Usage
    - Phone Call Usage
    - SMS Usage
    - Monthly Bill Calculation
    - PDF Invoice Generation
    - Usage History

    **Future Features**

    - Android Automatic Usage Tracking
    - Supabase Database
    - Secure Customer Login
    - Automatic Monthly Billing
    - Online Payment Integration

    """)

    st.success("Developed using Python and Streamlit.")

st.divider()

st.markdown(
    "<p style='text-align:center;color:#D4AF37'>"
    "CREATED BY LANKE PRADEEP | SMART BILLING PROJECT"
    "</p>",
    unsafe_allow_html=True
)
