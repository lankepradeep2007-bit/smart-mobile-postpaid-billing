
import streamlit as st
import pandas as pd
from datetime import date
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

st.set_page_config(
    page_title="Lanke Pradeep Smart Billing",
    page_icon="📱",
    layout="wide"
)

# ---------- PREMIUM DESIGN ----------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg,#07111f,#101d32);
    color: white;
}
h1,h2,h3,p,label {
    color: white !important;
}
[data-testid="stMetric"] {
    background: #172840;
    padding: 18px;
    border-radius: 14px;
    border: 1px solid #304763;
}
.stButton button {
    background: #d6ad55;
    color: #101827;
    border-radius: 10px;
    font-weight: bold;
    width: 100%;
}
</style>
""", unsafe_allow_html=True)

# ---------- SESSION STATE ----------
if "history" not in st.session_state:
    st.session_state.history = []

if "bills" not in st.session_state:
    st.session_state.bills = []

# ---------- HEADER ----------
st.title("📱 LANKE PRADEEP")
st.subheader("SMART MOBILE POSTPAID BILLING SYSTEM")
st.caption("USE FIRST • PAY MONTHLY • SMART BILLING")

st.divider()

# ---------- SIDEBAR ----------
st.sidebar.title("📱 SMART BILLING")
page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Record Usage",
        "Usage History",
        "Monthly Bill",
        "About Project"
    ]
)

# ---------- RATES ----------
BASE_PLAN = 99
DATA_RATE = 10       # Per GB
CALL_RATE = 0.50     # Per minute
SMS_RATE = 0.20      # Per SMS
TAX_RATE = 0.18

# ---------- CALCULATIONS ----------
def calculate_bill(data_gb, call_minutes, sms):
    data_charge = data_gb * DATA_RATE
    call_charge = call_minutes * CALL_RATE
    sms_charge = sms * SMS_RATE

    subtotal = BASE_PLAN + data_charge + call_charge + sms_charge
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

# ---------- DASHBOARD ----------
if page == "Dashboard":

    st.header("📊 Customer Dashboard")

    history = st.session_state.history

    if history:
        df = pd.DataFrame(history)
        data_used = df["Data (GB)"].sum()
        calls_used = df["Call Minutes"].sum()
        sms_used = df["SMS"].sum()
    else:
        data_used = 0
        calls_used = 0
        sms_used = 0

    bill = calculate_bill(data_used, calls_used, sms_used)

    c1, c2, c3 = st.columns(3)

    c1.metric("📶 Data Used", f"{data_used:.2f} GB")
    c2.metric("📞 Call Minutes", f"{calls_used:.0f}")
    c3.metric("💰 Estimated Bill", f"₹{bill['Total']:.2f}")

    st.divider()

    st.subheader("Monthly Usage Summary")

    st.progress(min(data_used / 30, 1.0))
    st.caption(f"Data usage: {data_used:.2f} GB / 30 GB sample allowance")

    st.progress(min(calls_used / 1000, 1.0))
    st.caption(f"Call usage: {calls_used:.0f} / 1000 sample minutes")

    st.info(
        "Your bill is calculated using the sample rates configured "
        "in this project. These are not actual telecom operator rates."
    )

# ---------- RECORD USAGE ----------
elif page == "Record Usage":

    st.header("📝 Record Mobile Usage")

    with st.form("usage_form"):

        customer = st.text_input("Customer Name")
        mobile = st.text_input("Mobile Number", max_chars=10)

        usage_date = st.date_input("Usage Date", value=date.today())

        data = st.number_input(
            "Mobile Data Used (GB)",
            min_value=0.0,
            max_value=100.0,
            value=0.0,
            step=0.1
        )

        calls = st.number_input(
            "Outgoing Call Duration (Minutes)",
            min_value=0,
            max_value=10000,
            value=0
        )

        sms = st.number_input(
            "SMS Used",
            min_value=0,
            max_value=10000,
            value=0
        )

        submitted = st.form_submit_button("Save Usage")

        if submitted:
            if not customer.strip():
                st.error("Please enter customer name.")
            elif len(mobile) != 10 or not mobile.isdigit():
                st.error("Enter a valid 10-digit mobile number.")
            elif data == 0 and calls == 0 and sms == 0:
                st.error("Enter at least one usage value.")
            else:
                st.session_state.history.append({
                    "Customer": customer,
                    "Mobile": mobile,
                    "Date": str(usage_date),
                    "Data (GB)": data,
                    "Call Minutes": calls,
                    "SMS": sms
                })
                st.success("Usage recorded successfully!")
                st.rerun()

# ---------- USAGE HISTORY ----------
elif page == "Usage History":

    st.header("📋 Usage History")

    if st.session_state.history:
        df = pd.DataFrame(st.session_state.history)
        st.dataframe(df, use_container_width=True)

        csv = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download Usage CSV",
            csv,
            "usage_history.csv",
            "text/csv"
        )
    else:
        st.info("No usage records available yet.")

# ---------- MONTHLY BILL ----------
elif page == "Monthly Bill":

    st.header("🧾 Monthly Invoice")

    history = st.session_state.history

    if not history:
        st.warning("Record usage first to generate a bill.")
    else:
        df = pd.DataFrame(history)

        customers = sorted(df["Mobile"].unique())

        selected_mobile = st.selectbox(
            "Select Customer Mobile Number",
            customers
        )

        customer_df = df[df["Mobile"] == selected_mobile]

        customer = customer_df.iloc[-1]["Customer"]

        current_month = date.today().strftime("%Y-%m")

        selected_month = st.selectbox(
            "Select Billing Month",
            sorted(customer_df["Date"].str[:7].unique(), reverse=True)
        )

        monthly_df = customer_df[
            customer_df["Date"].str[:7] == selected_month
        ]

        data_used = monthly_df["Data (GB)"].sum()
        calls_used = monthly_df["Call Minutes"].sum()
        sms_used = monthly_df["SMS"].sum()

        bill = calculate_bill(data_used, calls_used, sms_used)

        st.divider()

        st.markdown("### LANKE PRADEEP SMART BILLING")
        st.write("Customer:", customer)
        st.write("Mobile:", selected_mobile)
        st.write("Billing Month:", selected_month)

        st.divider()

        st.write(f"Data Used: {data_used:.2f} GB")
        st.write(f"Call Duration: {calls_used:.0f} minutes")
        st.write(f"SMS Used: {sms_used:.0f}")

        st.divider()

        for name, amount in bill.items():
            st.write(f"**{name}:** ₹{amount:.2f}")

        # PDF GENERATION
        buffer = BytesIO()
        pdf = canvas.Canvas(buffer, pagesize=A4)

        pdf.setFont("Helvetica-Bold", 20)
        pdf.drawString(50, 790, "SMART MOBILE BILL")

        pdf.setFont("Helvetica", 12)
        pdf.drawString(50, 750, f"Customer: {customer}")
        pdf.drawString(50, 730, f"Mobile: {selected_mobile}")
        pdf.drawString(50, 710, f"Billing Month: {selected_month}")

        pdf.drawString(50, 670, f"Data Used: {data_used:.2f} GB")
        pdf.drawString(50, 650, f"Call Minutes: {calls_used:.0f}")
        pdf.drawString(50, 630, f"SMS Used: {sms_used:.0f}")

        y = 580
        for name, amount in bill.items():
            pdf.drawString(50, y, name)
            pdf.drawRightString(500, y, f"Rs. {amount:.2f}")
            y -= 25

        pdf.setFont("Helvetica-Bold", 16)
        pdf.drawString(50, y - 20, f"TOTAL: Rs. {bill['Total']:.2f}")

        pdf.setFont("Helvetica", 9)
        pdf.drawString(50, 60, "Sample educational billing system.")
        pdf.drawString(50, 45, "Not an actual telecom operator invoice.")

        pdf.save()
        buffer.seek(0)

        st.download_button(
            "📥 Download Monthly Bill PDF",
            data=buffer,
            file_name=f"bill_{selected_mobile}_{selected_month}.pdf",
            mime="application/pdf"
        )

# ---------- ABOUT ----------
elif page == "About Project":

    st.header("About This Project")

    st.write("""
    LANKE PRADEEP SMART MOBILE POSTPAID BILLING SYSTEM.

    This project demonstrates a monthly postpaid billing model.

    Features:
    - Mobile data usage recording
    - Voice call usage recording
    - SMS usage recording
    - Monthly bill calculations
    - PDF invoice generation
    - Usage history

    Future development:
    - Android usage tracking
    - Supabase database
    - Automatic monthly billing
    - Customer authentication
    """)

    st.success("Developed using Python and Streamlit.")
    st.caption("Created by LANKE PRADEEP | AI & ML Project")
