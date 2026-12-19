import streamlit as st
import pandas as pd
from datetime import date, datetime
from io import BytesIO
from uuid import uuid4
from reportlab.pdfgen import canvas
from supabase import create_client

# =========================================================
# LANKE PRADEEP SMART MOBILE BILLING SYSTEM
# Educational simulation only - not connected to telecom
# networks and does not process real payments.
# =========================================================

st.set_page_config(
    page_title="LANKE PRADEEP SMART MOBILE BILLING",
    page_icon="📱",
    layout="wide"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700&family=Poppins:wght@300;400;500;600;700&display=swap');
.stApp {
    background: linear-gradient(135deg, #080808, #171717);
    color: #f5f5f5;
    font-family: 'Poppins', sans-serif;
}
h1,h2,h3 {font-family:'Cinzel',serif !important;color:#d4af37 !important;}
p,label,span,div {font-family:'Poppins',sans-serif;}
.hero {text-align:center;padding:22px 8px;border-bottom:1px solid #8b7025;margin-bottom:22px;}
.hero h1 {font-size:clamp(25px,5vw,42px);letter-spacing:2px;}
.hero p {color:#d4af37;letter-spacing:2px;}
div[data-testid="stMetric"] {background:#191919;border:1px solid #80651e;border-radius:12px;padding:14px;}
div[data-testid="stMetricLabel"] {color:#d4af37;}
.stButton>button,.stFormSubmitButton>button {
    background:linear-gradient(135deg,#d4af37,#9b771e);color:#080808;
    border:0;border-radius:10px;font-weight:700;min-height:44px;width:100%;
}
.stButton>button:hover,.stFormSubmitButton>button:hover {background:#f0d36b;color:#000;}
div[data-testid="stForm"] {background:#151515;padding:16px;border:1px solid #6d571e;border-radius:12px;}
input,textarea {color:white !important;}
section[data-testid="stSidebar"] {display:none;}
footer {visibility:hidden;}
.demo-note {border:1px solid #80651e;background:#151515;padding:12px;border-radius:10px;}
</style>
""", unsafe_allow_html=True)

# Demo rates only. These are not official telecom tariffs.
DATA_RATE = 10.00
CALL_RATE = 0.50
SMS_RATE = 0.20
GST_RATE = 0.18

for key, value in {
    "access_token": None,
    "refresh_token": None,
    "user_id": None,
    "section": "Home"
}.items():
    if key not in st.session_state:
        st.session_state[key] = value


def money(value):
    return f"₹{float(value or 0):,.2f}"


def safe_float(value):
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


def get_client():
    """Create an authenticated Supabase client using the signed-in user's JWT."""
    url = st.secrets.get("SUPABASE_URL", "")
    key = st.secrets.get("SUPABASE_KEY", "")
    if not url or not key:
        raise RuntimeError(
            "Supabase secrets are missing. Add SUPABASE_URL and SUPABASE_KEY "
            "in Streamlit App Settings → Secrets."
        )
    client = create_client(url, key)
    if st.session_state.access_token and st.session_state.refresh_token:
        client.auth.set_session(
            st.session_state.access_token,
            st.session_state.refresh_token
        )
    return client


def show_error(prefix, exc):
    st.error(f"{prefix}: {str(exc)}")
    st.caption("Check your Supabase table policies, Streamlit Secrets and connection.")


def add_audit(client, user_id, action, description):
    try:
        client.table("audit_logs").insert({
            "user_id": user_id,
            "action": action,
            "description": description
        }).execute()
    except Exception:
        # Audit logging must not block the main educational workflow.
        pass


def load_table(client, table, columns="*"):
    return client.table(table).select(columns).order(
        "created_at" if table in ["customers", "invoices"] else "id",
        desc=True
    ).execute().data or []


def load_customers(client):
    return client.table("customers").select("*").order(
        "created_at", desc=True
    ).execute().data or []


def load_usage(client, customer_ids=None):
    query = client.table("usage_records").select("*").order(
        "usage_date", desc=True
    )
    if customer_ids is not None:
        if not customer_ids:
            return []
        query = query.in_("customer_id", customer_ids)
    return query.execute().data or []


def load_invoices(client, customer_ids=None):
    query = client.table("invoices").select("*").order(
        "created_at", desc=True
    )
    if customer_ids is not None:
        if not customer_ids:
            return []
        query = query.in_("customer_id", customer_ids)
    return query.execute().data or []


def create_pdf(customer, month, data, calls, sms, recharge, charges, invoice_number):
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer)
    pdf.setTitle("Educational Mobile Usage Demo Bill")
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(45, 790, "LANKE PRADEEP")
    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(45, 765, "SMART MOBILE BILLING SYSTEM")
    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(45, 730, "MONTHLY USAGE SUMMARY - DEMO ONLY")
    pdf.setFont("Helvetica", 10)
    details = [
        f"Invoice: {invoice_number}",
        f"Customer: {customer.get('customer_name', '')}",
        f"Mobile: {customer.get('mobile_number', '')}",
        f"Provider (simulation): {customer.get('network', '')}",
        f"Connection: {customer.get('connection_type', '')}",
        f"Billing Month: {month}"
    ]
    y = 705
    for line in details:
        pdf.drawString(45, y, line)
        y -= 17
    pdf.line(45, y - 5, 550, y - 5)
    y -= 30
    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(45, y, "USAGE AND DEMO CHARGES")
    y -= 25
    pdf.setFont("Helvetica", 10)
    rows = [
        ("Data used", f"{data:.2f} GB"),
        ("Call minutes", f"{calls:.0f}"),
        ("SMS count", f"{sms:.0f}"),
        ("Recharge recorded (separate)", money(recharge)),
        ("Data charges", money(charges["data"])),
        ("Call charges", money(charges["calls"])),
        ("SMS charges", money(charges["sms"])),
        ("Subtotal", money(charges["subtotal"])),
        ("GST (18% sample)", money(charges["tax"])),
        ("Estimated demo total", money(charges["total"]))
    ]
    for label, value in rows:
        pdf.drawString(45, y, label)
        pdf.drawRightString(540, y, value)
        y -= 21
    pdf.line(45, y, 550, y)
    pdf.setFont("Helvetica-Bold", 9)
    pdf.drawString(45, 155, "IMPORTANT: Educational simulation only.")
    pdf.setFont("Helvetica", 8)
    pdf.drawString(45, 138, "Not an official Airtel, Jio, Vi or BSNL invoice.")
    pdf.drawString(45, 124, "No real telecom network usage or payment is connected.")
    pdf.drawString(45, 80, "Created by LANKE PRADEEP | AI & ML Project")
    pdf.save()
    buffer.seek(0)
    return buffer


# --------------------------- HEADER ---------------------------
st.markdown("""
<div class="hero">
  <h1>LANKE PRADEEP</h1>
  <h2>SMART MOBILE BILLING SYSTEM</h2>
  <p>CONNECT • TRACK • CALCULATE • MANAGE</p>
</div>
""", unsafe_allow_html=True)

# --------------------------- LOGIN ----------------------------
if not st.session_state.access_token:
    st.markdown("## 🔐 USER LOGIN")
    st.info("Sign in with the account you created in Supabase Authentication. "
            "Use fictional customer data for this educational project.")
    with st.form("login_form"):
        login_email = st.text_input("Email address")
        login_password = st.text_input("Password", type="password")
        login_submit = st.form_submit_button("SIGN IN")
    if login_submit:
        if not login_email.strip() or not login_password:
            st.error("Enter your email and password.")
        else:
            try:
                login_client = get_client()
                auth_result = login_client.auth.sign_in_with_password({
                    "email": login_email.strip(),
                    "password": login_password
                })
                if not auth_result.session or not auth_result.user:
                    st.error("Login did not return a valid session.")
                else:
                    st.session_state.access_token = auth_result.session.access_token
                    st.session_state.refresh_token = auth_result.session.refresh_token
                    st.session_state.user_id = auth_result.user.id
                    st.success("Signed in successfully.")
                    st.rerun()
            except Exception as exc:
                show_error("Login failed", exc)

    st.markdown("""
    <div class="demo-note">
    <b>Project notice:</b> Airtel, Jio, Vi and BSNL are selectable demo labels only.
    This app cannot read SIM usage automatically, connect to operator systems,
    issue real bills or accept real payments.
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# ----------------------- AUTHENTICATED APP --------------------
try:
    supabase = get_client()
    # Validate current authenticated session.
    auth_user = supabase.auth.get_user()
    user_id = auth_user.user.id
    st.session_state.user_id = user_id
except Exception as exc:
    st.session_state.access_token = None
    st.session_state.refresh_token = None
    st.session_state.user_id = None
    st.error("Your login session expired. Please sign in again.")
    st.stop()

top_left, top_right = st.columns([4, 1])
with top_left:
    st.caption(f"Signed in: {auth_user.user.email}")
with top_right:
    if st.button("SIGN OUT"):
        try:
            supabase.auth.sign_out()
        except Exception:
            pass
        st.session_state.access_token = None
        st.session_state.refresh_token = None
        st.session_state.user_id = None
        st.session_state.section = "Home"
        st.rerun()

try:
    customers = load_customers(supabase)
    customer_ids = [c["id"] for c in customers]
    usage_records = load_usage(supabase, customer_ids)
    invoices = load_invoices(supabase, customer_ids)
    payments = []
    if invoices:
        invoice_ids = [x["id"] for x in invoices]
        payments = supabase.table("payments").select("*").in_(
            "invoice_id", invoice_ids
        ).order("payment_date", desc=True).execute().data or []
    operators = supabase.table("operators").select("*").order("name").execute().data or []
except Exception as exc:
    show_error("Could not load dashboard data", exc)
    st.stop()

operator_names = [o["name"] for o in operators] or ["Airtel", "Jio", "Vi", "BSNL"]
operator_names = [n for n in operator_names if n.lower() != "lanke telecom"] + (
    ["Lanke Telecom (Demo)"] if any(o["name"].lower() == "lanke telecom" for o in operators) else []
)
plan_names = ["Basic - ₹99", "Silver - ₹199", "Gold - ₹399", "Premium - ₹599"]


def customer_title(c):
    return f"{c.get('customer_name','')} — {c.get('mobile_number','')}"


def choose_customer(key):
    if not customers:
        return None
    options = {customer_title(c): c for c in customers}
    selected = st.selectbox("Select Customer", list(options.keys()), key=key)
    return options[selected]


def usage_totals(customer_id, month):
    selected = [
        r for r in usage_records
        if r["customer_id"] == customer_id
        and str(r["usage_date"])[:7] == month
    ]
    data = sum(safe_float(r.get("data_used_gb")) for r in selected)
    calls = sum(int(r.get("call_minutes") or 0) for r in selected)
    sms = sum(int(r.get("sms_used") or 0) for r in selected)
    recharge = sum(safe_float(r.get("recharge_amount")) for r in selected)
    return data, calls, sms, recharge


def bill_charges(data, calls, sms):
    data_charge = data * DATA_RATE
    call_charge = calls * CALL_RATE
    sms_charge = sms * SMS_RATE
    subtotal = data_charge + call_charge + sms_charge
    tax = subtotal * GST_RATE
    return {
        "data": data_charge, "calls": call_charge, "sms": sms_charge,
        "subtotal": subtotal, "tax": tax, "total": subtotal + tax
    }


# ----------------------- NAVIGATION ----------------------------
sections = [
    "Home", "Customer Registration", "Record Usage", "Generate Bill",
    "Usage History", "Payments", "Bill History", "About Project"
]
nav_cols = st.columns(4)
for idx, section_name in enumerate(sections):
    with nav_cols[idx % 4]:
        if st.button(section_name, key=f"nav_{idx}"):
            st.session_state.section = section_name
            st.rerun()

section = st.session_state.section

# ---------------------------- HOME ------------------------------
if section == "Home":
    total_data = sum(safe_float(x.get("data_used_gb")) for x in usage_records)
    total_calls = sum(int(x.get("call_minutes") or 0) for x in usage_records)
    total_sms = sum(int(x.get("sms_used") or 0) for x in usage_records)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Customers", len(customers))
    c2.metric("Data Used", f"{total_data:.2f} GB")
    c3.metric("Call Minutes", total_calls)
    c4.metric("Demo Bills", len(invoices))
    st.markdown("## MAIN DASHBOARD")
    st.write("Choose a feature using the navigation buttons above.")
    features = [
        ("👤 Customer Registration", "Register a fictional demo customer."),
        ("📶 Record Usage", "Enter sample data, call and SMS usage."),
        ("🧾 Generate Bill", "Create a monthly estimated demo invoice."),
        ("📊 Usage History", "Review saved usage records."),
        ("💳 Payments", "Update demo payment status only."),
        ("📁 Bill History", "Review saved demo invoices."),
        ("📱 About Project", "Project scope and limitations.")
    ]
    for start in range(0, len(features), 2):
        cols = st.columns(2)
        for col, item in zip(cols, features[start:start+2]):
            with col:
                with st.container(border=True):
                    st.markdown(f"### {item[0]}")
                    st.caption(item[1])

# --------------------- CUSTOMER REGISTRATION -------------------
elif section == "Customer Registration":
    st.subheader("👤 CUSTOMER REGISTRATION")
    with st.form("customer_form", clear_on_submit=True):
        name = st.text_input("Customer Name")
        mobile = st.text_input("Mobile Number")
        email = st.text_input("Email Address")
        address = st.text_area("Address")
        network = st.selectbox("Demo Network Provider", operator_names)
        connection = st.selectbox("Connection Type", ["Prepaid", "Postpaid"])
        plan = st.selectbox("Demo Plan", plan_names)
        submitted = st.form_submit_button("REGISTER CUSTOMER")
    if submitted:
        clean_mobile = mobile.strip()
        if not name.strip() or not clean_mobile:
            st.error("Customer name and mobile number are required.")
        elif not clean_mobile.isdigit() or len(clean_mobile) != 10:
            st.error("Enter a valid 10-digit mobile number.")
        elif any(c.get("mobile_number") == clean_mobile for c in customers):
            st.error("This mobile number is already registered in your account.")
        else:
            try:
                result = supabase.table("customers").insert({
                    "customer_name": name.strip(),
                    "mobile_number": clean_mobile,
                    "email": email.strip() or None,
                    "address": address.strip() or None,
                    "network": network,
                    "connection_type": connection,
                    "plan": plan,
                    "user_id": user_id
                }).execute()
                add_audit(supabase, user_id, "CUSTOMER_CREATED",
                          f"Created demo customer {clean_mobile}")
                st.success("Customer registered and saved to Supabase.")
                st.rerun()
            except Exception as exc:
                show_error("Customer registration failed", exc)
    st.markdown("### REGISTERED CUSTOMERS")
    if customers:
        display = [{
            "Name": c.get("customer_name"), "Mobile": c.get("mobile_number"),
            "Email": c.get("email"), "Network": c.get("network"),
            "Connection": c.get("connection_type"), "Plan": c.get("plan")
        } for c in customers]
        st.dataframe(pd.DataFrame(display), use_container_width=True, hide_index=True)
    else:
        st.info("No customers registered yet.")

# ---------------------------- USAGE -----------------------------
elif section == "Record Usage":
    st.subheader("📶 RECORD MOBILE USAGE")
    st.info("Manual entry only. This app cannot read actual SIM or operator usage.")
    customer = choose_customer("usage_customer")
    if customer:
        with st.form("usage_form", clear_on_submit=True):
            usage_date = st.date_input("Usage Date", value=date.today())
            data = st.number_input("Data Used (GB)", min_value=0.0, max_value=10000.0, value=0.0, step=0.5)
            calls = st.number_input("Call Minutes", min_value=0, max_value=100000, value=0)
            sms = st.number_input("SMS Count", min_value=0, max_value=100000, value=0)
            recharge = st.number_input("Recharge Amount (₹) - demo record", min_value=0.0, value=0.0, step=10.0)
            mode = st.selectbox("Usage Entry Mode", ["Manual", "Simulated"])
            submitted = st.form_submit_button("SAVE USAGE RECORD")
        if submitted:
            try:
                supabase.table("usage_records").insert({
                    "customer_id": customer["id"],
                    "data_used_gb": float(data),
                    "call_minutes": int(calls),
                    "sms_used": int(sms),
                    "usage_date": str(usage_date),
                    "usage_mode": mode,
                    "recharge_amount": float(recharge)
                }).execute()
                add_audit(supabase, user_id, "USAGE_CREATED",
                          f"Added usage for customer {customer['mobile_number']}")
                st.success("Usage record saved to Supabase.")
                st.rerun()
            except Exception as exc:
                show_error("Usage save failed", exc)
    else:
        st.warning("Register a customer first.")
    if usage_records:
        st.markdown("### RECENT USAGE")
        usage_display = []
        customer_map = {c["id"]: c for c in customers}
        for r in usage_records:
            c = customer_map.get(r["customer_id"], {})
            usage_display.append({
                "Customer": c.get("customer_name", "Customer"),
                "Mobile": c.get("mobile_number", ""),
                "Date": r.get("usage_date"),
                "Data GB": r.get("data_used_gb"),
                "Call Minutes": r.get("call_minutes"),
                "SMS": r.get("sms_used"),
                "Mode": r.get("usage_mode")
            })
        st.dataframe(pd.DataFrame(usage_display), use_container_width=True, hide_index=True)

# --------------------------- GENERATE BILL ----------------------
elif section == "Generate Bill":
    st.subheader("🧾 MONTHLY DEMO BILL GENERATION")
    customer = choose_customer("bill_customer")
    if customer:
        customer_usage = [r for r in usage_records if r["customer_id"] == customer["id"]]
        months = sorted({str(r["usage_date"])[:7] for r in customer_usage}, reverse=True)
        month = st.selectbox("Billing Month", months or [date.today().strftime("%Y-%m")])
        data, calls, sms, recharge = usage_totals(customer["id"], month)
        charges = bill_charges(data, calls, sms)
        st.markdown("### CUSTOMER DETAILS")
        st.write(f"**Customer:** {customer.get('customer_name')}")
        st.write(f"**Mobile:** {customer.get('mobile_number')}")
        st.write(f"**Demo network:** {customer.get('network')}")
        st.write(f"**Connection:** {customer.get('connection_type')}")
        c1, c2, c3 = st.columns(3)
        c1.metric("Data Used", f"{data:.2f} GB")
        c2.metric("Call Minutes", calls)
        c3.metric("SMS", sms)
        st.markdown("### DEMO CHARGES")
        charge_df = pd.DataFrame([
            ["Data charges", charges["data"]],
            ["Call charges", charges["calls"]],
            ["SMS charges", charges["sms"]],
            ["Subtotal", charges["subtotal"]],
            ["GST (18% sample)", charges["tax"]]
        ], columns=["Description", "Amount (₹)"])
        st.dataframe(charge_df, use_container_width=True, hide_index=True)
        st.metric("ESTIMATED DEMO TOTAL", money(charges["total"]))
        st.caption(f"Recharge amount recorded separately: {money(recharge)}")
        st.warning("DEMO ONLY: Sample rates and tax are not official telecom tariffs or an actual invoice.")
        if st.button("SAVE DEMO BILL"):
            already = any(
                x.get("customer_id") == customer["id"] and
                x.get("billing_month") == month for x in invoices
            )
            if already:
                st.warning("A demo bill already exists for this customer and month.")
            else:
                invoice_number = "LP-" + datetime.now().strftime("%Y%m%d%H%M%S") + "-" + uuid4().hex[:4].upper()
                try:
                    inv_result = supabase.table("invoices").insert({
                        "customer_id": customer["id"],
                        "invoice_number": invoice_number,
                        "subtotal": charges["subtotal"],
                        "tax": charges["tax"],
                        "total_amount": charges["total"],
                        "invoice_status": "Unpaid (Demo)",
                        "billing_month": month,
                        "data_used_gb": data,
                        "call_minutes": calls,
                        "sms_used": sms,
                        "recharge_amount": recharge
                    }).execute()
                    invoice = inv_result.data[0]
                    items = [
                        ("Data charges", data, DATA_RATE, charges["data"]),
                        ("Call charges", calls, CALL_RATE, charges["calls"]),
                        ("SMS charges", sms, SMS_RATE, charges["sms"])
                    ]
                    supabase.table("invoice_items").insert([
                        {"invoice_id": invoice["id"], "description": label,
                         "quantity": qty, "unit_price": rate, "amount": amount}
                        for label, qty, rate, amount in items
                    ]).execute()
                    supabase.table("payments").insert({
                        "invoice_id": invoice["id"],
                        "amount": charges["total"],
                        "payment_method": "Demo",
                        "payment_status": "Unpaid (Demo)"
                    }).execute()
                    add_audit(supabase, user_id, "INVOICE_CREATED",
                              f"Created demo invoice {invoice_number}")
                    st.success(f"Demo invoice {invoice_number} saved.")
                    st.rerun()
                except Exception as exc:
                    show_error("Bill save failed", exc)
        latest_invoice = next((x for x in invoices
            if x.get("customer_id") == customer["id"] and x.get("billing_month") == month), None)
        pdf_invoice_number = latest_invoice.get("invoice_number") if latest_invoice else "PREVIEW"
        pdf_data = create_pdf(customer, month, data, calls, sms, recharge, charges, pdf_invoice_number)
        st.download_button(
            "📥 DOWNLOAD DEMO BILL PDF", data=pdf_data,
            file_name=f"Demo_Bill_{customer.get('mobile_number')}_{month}.pdf",
            mime="application/pdf", use_container_width=True
        )
    else:
        st.warning("Register a customer first.")

# --------------------------- USAGE HISTORY ----------------------
elif section == "Usage History":
    st.subheader("📊 MOBILE USAGE HISTORY")
    if usage_records:
        customer_map = {c["id"]: c for c in customers}
        rows = []
        for r in usage_records:
            c = customer_map.get(r["customer_id"], {})
            rows.append({
                "Customer": c.get("customer_name", ""),
                "Mobile": c.get("mobile_number", ""),
                "Date": r.get("usage_date"),
                "Data GB": r.get("data_used_gb"),
                "Call Minutes": r.get("call_minutes"),
                "SMS": r.get("sms_used"),
                "Recharge ₹": r.get("recharge_amount"),
                "Mode": r.get("usage_mode")
            })
        history_df = pd.DataFrame(rows)
        st.dataframe(history_df, use_container_width=True, hide_index=True)
        st.download_button("DOWNLOAD USAGE CSV",
            history_df.to_csv(index=False).encode("utf-8"),
            "mobile_usage_history.csv", "text/csv")
    else:
        st.info("No usage records available.")

# ----------------------------- PAYMENTS -------------------------
elif section == "Payments":
    st.subheader("💳 DEMO PAYMENT MANAGEMENT")
    st.info("This only changes a demo status. It does not collect money or process UPI, cards or bank payments.")
    if payments:
        invoice_map = {x["id"]: x for x in invoices}
        customer_map = {c["id"]: c for c in customers}
        for p in payments:
            inv = invoice_map.get(p["invoice_id"], {})
            cust = customer_map.get(inv.get("customer_id"), {})
            with st.container(border=True):
                st.write(f"**Customer:** {cust.get('customer_name', '')}")
                st.write(f"**Invoice:** {inv.get('invoice_number', '')}")
                st.write(f"**Amount:** {money(p.get('amount'))}")
                st.write(f"**Status:** {p.get('payment_status')}")
                if p.get("payment_status") != "Paid (Demo)":
                    if st.button("MARK AS PAID (DEMO)", key=f"paid_{p['id']}"):
                        try:
                            supabase.table("payments").update({
                                "payment_status": "Paid (Demo)",
                                "payment_method": "Demo"
                            }).eq("id", p["id"]).execute()
                            supabase.table("invoices").update({
                                "invoice_status": "Paid (Demo)"
                            }).eq("id", p["invoice_id"]).execute()
                            add_audit(supabase, user_id, "DEMO_PAYMENT_MARKED",
                                      f"Marked invoice {inv.get('invoice_number')} as paid in demo")
                            st.success("Demo payment status updated.")
                            st.rerun()
                        except Exception as exc:
                            show_error("Payment status update failed", exc)
    else:
        st.info("No demo payments available.")

# ---------------------------- BILL HISTORY ----------------------
elif section == "Bill History":
    st.subheader("📁 GENERATED BILL HISTORY")
    if invoices:
        customer_map = {c["id"]: c for c in customers}
        rows = []
        for inv in invoices:
            c = customer_map.get(inv["customer_id"], {})
            rows.append({
                "Invoice Number": inv.get("invoice_number"),
                "Customer": c.get("customer_name", ""),
                "Mobile": c.get("mobile_number", ""),
                "Month": inv.get("billing_month"),
                "Subtotal ₹": inv.get("subtotal"),
                "Tax ₹": inv.get("tax"),
                "Total ₹": inv.get("total_amount"),
                "Status": inv.get("invoice_status")
            })
        bill_df = pd.DataFrame(rows)
        st.dataframe(bill_df, use_container_width=True, hide_index=True)
        st.download_button("DOWNLOAD BILL HISTORY CSV",
            bill_df.to_csv(index=False).encode("utf-8"),
            "bill_history.csv", "text/csv")
    else:
        st.info("No bills generated yet.")

# ----------------------------- ABOUT ----------------------------
elif section == "About Project":
    st.subheader("📱 ABOUT THE PROJECT")
    st.markdown("""
### LANKE PRADEEP SMART MOBILE BILLING SYSTEM

An AI & ML student project demonstrating a telecom-style customer,
usage-recording and billing workflow using Streamlit and Supabase.

**Features**
- Authenticated user login through Supabase Auth.
- Customer registration with network simulation choices.
- Airtel, Jio, Vi, BSNL and Lanke Telecom demo labels (where seeded).
- Prepaid and postpaid connection labels.
- Manual or simulated data, call and SMS usage records.
- Monthly estimated demo invoice generation.
- PDF invoice download.
- Usage history and bill history.
- Demo payment-status tracking.
- Supabase database persistence with Row Level Security.

**Important limitations**
- No direct Airtel, Jio, Vi or BSNL integration.
- Cannot automatically read SIM call, SMS or data usage.
- No real telecom billing or official invoice.
- No real payment processing.
- Sample rates are not official tariffs or tax advice.

Use fictional customer information while testing.
""")

# ----------------------------- FOOTER ---------------------------
st.markdown("""
<div style="text-align:center;padding:22px;margin-top:28px;
border-top:1px solid #80651e;color:#d4af37;">
<h4>LANKE PRADEEP SMART MOBILE BILLING SYSTEM</h4>
<p>Created by LANKE PRADEEP | AI & ML Project</p>
<p>Educational demonstration only</p>
</div>
""", unsafe_allow_html=True)
