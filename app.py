# app.py → CORPORATE OFFICE TICKET SYSTEM – EXACTLY LIKE FACTORY APP (NEW DB)
import streamlit as st
import pandas as pd
import pymongo
from datetime import datetime, timedelta
import hashlib
import io
import os

# ==================== CONFIG ====================
st.set_page_config(page_title="টিকেট বিতরণ", layout="centered")
MAX_TICKETS_PER_EMPLOYEE = 10
TOTAL_TICKETS = 1000
SESSION_TIMEOUT = timedelta(hours=4)

# ==================== MONGO CONNECTION – CORPORATE DB ====================
client = pymongo.MongoClient(st.secrets["MONGO_URI"])
db = client.corp_ticketdb                     # ← Your separate corporate DB
employees = db.employees
admins = db.admins
tickets = db.tickets
sales = db.sales

# ==================== AUTO IMPORT ON FIRST RUN ONLY ====================
def hash_password(pw): return hashlib.sha256(pw.encode()).hexdigest()

def import_employees():
    if employees.count_documents({}) > 0: return
    file_path = "employees_corporate.xlsx"
    if not os.path.exists(file_path):
        st.error(f"Missing file: {file_path}"); st.stop()
    df = pd.read_excel(file_path)
    if not {"employee_id", "employee_name"}.issubset(df.columns):
        st.error("Excel must have: employee_id, employee_name"); st.stop()
    data = [{"employee_id": str(r.employee_id), "employee_name": str(r.employee_name)} for r in df.itertuples()]
    employees.insert_many(data)
    st.success(f"Imported {len(data):,} corporate employees")

def import_admins():
    if admins.count_documents({}) > 0: return
    file_path = "admin.xlsx"
    if not os.path.exists(file_path):
        admins.update_one({"username": "admin"}, {"$set": {"password": hash_password("corporate123")}}, upsert=True)
        st.info("Default login: admin / corporate123")
        return
    df = pd.read_excel(file_path)
    records = []
    for _, row in df.iterrows():
        u = str(row.get("username", "")).strip()
        p = str(row.get("password", "corporate123")).strip()
        if u: records.append({"username": u, "password": hash_password(p)})
    if records:
        admins.insert_many(records)
        st.success(f"Imported {len(records)} admin accounts")

# Run once
if not st.session_state.get("setup_done"):
    with st.spinner("Setting up Corporate System..."):
        import_employees()
        import_admins()
    st.session_state.setup_done = True
    st.success("Corporate System Ready!")

# ==================== SAME BEAUTIFUL CSS AS FACTORY APP ====================
st.markdown("""
<style>
/* ================================================
   1. GLOBAL & BODY
   ================================================ */
html, body, .stApp {
    background: #f1f5f9 !important;
    font-family: 'Inter', 'Segoe UI', sans-serif;
    color: #1e293b;
}

/* ================================================
   2. MAIN CONTAINER – Glassmorphism
   ================================================ */
.block-container {
    background: linear-gradient(135deg,
                rgba(16, 185, 129, 0.14) 0%,
                rgba(34, 211, 238, 0.14) 100%);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    padding: 2rem !important;
    border-radius: 22px !important;
    border: 1px solid rgba(255,255,255,0.22);
    box-shadow: 0 14px 36px rgba(0,0,0,0.11);
    margin: 1rem auto;
}

/* ================================================
   3. HEADINGS
   ================================================ */
h1, h2, h3, h4, h5, h6 {
    color: #0f172a !important;
    font-weight: 600 !important;
    text-align: center;
    margin: 0 !important;
}

/* ================================================
   4. PRIMARY BUTTONS
   ================================================ */
.stButton > button {
    background: linear-gradient(135deg, #2563eb, #1d4ed8) !important;
    color: #fff !important;
    font-weight: 600 !important;
    border-radius: 12px !important;
    padding: 0.85rem 1.2rem !important;
    width: 100% !important;
    font-size: 1.05rem !important;
    border: none !important;
    box-shadow: 0 4px 12px rgba(37,99,235,0.25);
    transition: all 0.2s ease !important;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #1d4ed8, #1e40af) !important;
    transform: translateY(-2px);
    box-shadow: 0 6px 16px rgba(37,99,235,0.35);
}

/* ================================================
   5. HEADER CARD (Welcome)
   ================================================ */
.header-card {
    background: rgba(255,255,255,0.95);
    padding: 1.2rem 1.8rem !important;
    border-radius: 14px !important;
    box-shadow: 0 6px 20px rgba(0,0,0,0.08);
    margin-bottom: 1.8rem !important;
    text-align: center;
    border: 1px solid rgba(0,0,0,0.05);
}
.header-card h2 {
    margin: 0 !important;
    color: #1e293b !important;
    font-weight: 700 !important;
    font-size: 1.6rem;
}

/* ================================================
   6. SIDE BUTTONS
   ================================================ */
.side-btn { 
    display: flex; 
    flex-direction: column; 
    gap: 0.9rem; 
    margin-top: 2.2rem; 
}
.side-btn .stButton > button {
    width: 100% !important;
    font-size: 1rem !important;
    padding: 0.8rem !important;
}

/* ================================================
   7. METRIC CARDS (Summary)
   ================================================ */
.metric-card {
    background: #ffffff !important;
    padding: 1.3rem !important;
    border-radius: 14px !important;
    box-shadow: 0 6px 18px rgba(0,0,0,0.07);
    text-align: center;
    margin: 0.6rem !important;
    border: 1px solid rgba(0,0,0,0.04);
    transition: transform 0.2s;
}
.metric-card:hover { transform: translateY(-4px); }
.metric-card h3 { 
    margin: 0.4rem 0 0 !important; 
    font-size: 1.8rem; 
    color: #1e40af; 
}
.metric-card p { 
    margin: 0; 
    font-size: 0.95rem; 
    color: #64748b; 
}

/* ================================================
   8. SELLER BADGE
   ================================================ */
.seller-badge {
    background: linear-gradient(135deg, #fde047, #fbbf24) !important;
    color: #1e293b !important;
    padding: 0.45rem 0.9rem !important;
    border-radius: 30px !important;
    font-weight: 600 !important;
    font-size: 0.9rem;
    display: inline-block;
    box-shadow: 0 2px 6px rgba(251,191,36,0.3);
}

/* ================================================
   9. RECENT LOGS & EDIT BOX
   ================================================ */
.edit-box {
    background: #f0f9ff;
    border-left: 5px solid #0ea5e9;
    padding: 1rem;
    border-radius: 8px;
    margin: 1rem 0;
    font-size: 0.95rem;
}

/* ================================================
   10. WARNING & FOOTER
   ================================================ */
.warning-box {
    background: rgba(254,249,195,0.95) !important;
    border-left: 5px solid #facc15 !important;
    padding: 1.1rem !important;
    border-radius: 10px !important;
    margin: 1.2rem 0 !important;
    box-shadow: 0 4px 12px rgba(250,204,21,0.15);
}
.footer {
    text-align: center !important;
    margin-top: 2.5rem !important;
    color: #64748b !important;
    font-size: 0.9rem !important;
    padding: 1.2rem !important;
    background: rgba(255,255,255,0.9) !important;
    border-radius: 12px !important;
    box-shadow: 0 4px 12px rgba(0,0,0,0.06);
    border: 1px solid rgba(0,0,0,0.05);
}

/* ================================================
   11. ALERTS (Success, Error, etc.)
   ================================================ */
.stAlert { border-radius: 10px !important; padding: 0.9rem !important; }
.stSuccess { background: #f0fdf4 !important; border: 1px solid #bbf7d0 !important; }
.stError   { background: #fef2f2 !important; border: 1px solid #fecaca !important; }

/* ================================================
   12. MOBILE RESPONSIVE
   ================================================ */
@media (max-width: 600px) {
    .block-container { padding: 1.2rem !important; }
    .stButton > button { font-size: 0.95rem !important; padding: 0.7rem !important; }
    .header-card h2 { font-size: 1.4rem; }
    .metric-card h3 { font-size: 1.5rem; }
}
</style>
""", unsafe_allow_html=True)

# ==================== CORE FUNCTIONS (EXACT SAME AS FACTORY) ====================
def check_login(u, p): return admins.find_one({"username": u, "password": hash_password(p)}) is not None
def get_employee(eid):
    doc = employees.find_one({"employee_id": str(eid)})
    return doc["employee_name"] if doc else None
def get_total_tickets(eid):
    doc = tickets.find_one({"employee_id": str(eid)})
    return doc["total_quantity"] if doc else 0

def add_sale(emp_id, name, qty, seller, remark=""):
    ts = datetime.now().strftime("%d %b %Y, %I:%M %p")
    sales.insert_one({
        "employee_id": str(emp_id), "employee_name": name, "quantity": qty,
        "seller": seller, "remark": remark, "timestamp": ts, "edited": False
    })
    current = get_total_tickets(emp_id)
    tickets.update_one({"employee_id": str(emp_id)}, {"$set": {"total_quantity": current + qty}}, upsert=True)

def edit_sale(sale_id, new_emp_id, new_name, new_qty, editor, edit_remark):
    old_sale = sales.find_one({"_id": sale_id})
    if not old_sale: return False
    old_qty, old_emp_id = old_sale["quantity"], old_sale["employee_id"]
    old_total = get_total_tickets(old_emp_id)
    tickets.update_one({"employee_id": old_emp_id}, {"$set": {"total_quantity": old_total - old_qty}})
    if old_total - old_qty <= 0:
        tickets.delete_one({"employee_id": old_emp_id})
    new_total = get_total_tickets(new_emp_id)
    tickets.update_one({"employee_id": new_emp_id}, {"$set": {"total_quantity": new_total + new_qty}}, upsert=True)
    sales.update_one({"_id": sale_id}, {"$set": {
        "employee_id": str(new_emp_id), "employee_name": new_name, "quantity": new_qty,
        "edited": True, "edit_remark": f"Edited by {editor}: {edit_remark}",
        "edit_timestamp": datetime.now().strftime("%d %b %Y, %I:%M %p")
    }})
    return True

def get_stats():
    total_emp = employees.count_documents({})
    buyers = tickets.count_documents({})
    sold = next(tickets.aggregate([{"$group": {"_id": None, "total": {"$sum": "$total_quantity"}}}]), {"total": 0})["total"]
    remaining = max(0, TOTAL_TICKETS - sold)
    return total_emp, buyers, sold, remaining

def get_seller_stats():
    pipeline = [{"$group": {"_id": "$seller", "tickets_sold": {"$sum": "$quantity"}}}, {"$sort": {"tickets_sold": -1}}]
    df = pd.DataFrame(list(sales.aggregate(pipeline)))
    return df.rename(columns={"_id": "Seller", "tickets_sold": "Tickets Sold"}) if not df.empty else pd.DataFrame(columns=["Seller", "Tickets Sold"])

# ==================== SESSION & LOGIN (SAME AS FACTORY) ====================
for key in ['logged_in', 'username', 'page', 'login_time']:
    if key not in st.session_state:
        st.session_state[key] = False if key == 'logged_in' else ""

if st.session_state.logged_in and (datetime.now() - st.session_state.login_time > SESSION_TIMEOUT):
    st.session_state.clear()
    st.rerun()

page = st.session_state.page or "login"

if page == "login":
    st.markdown("<h1>কর্পোরেট টিকেট বিতরণ</h1>", unsafe_allow_html=True)
    st.info("নিচে সঠিক ইউজার ও পাসওয়ার্ড দিয়ে লগইন করুন")
    with st.form("login_form"):
        u = st.text_input("Username")
        p = st.text_input("Password", type="password")
        if st.form_submit_button("Login"):
            if check_login(u, p):
                st.session_state.logged_in = True
                st.session_state.username = u
                st.session_state.login_time = datetime.now()
                st.session_state.page = "home"
                st.success("সফলভাবে লগইন হয়েছে!")
                st.rerun()
            else:
                st.error("ভুল ইউজারনেম বা পাসওয়ার্ড")

elif st.session_state.logged_in:
    st.markdown(f'<div class="header-card"><h2>Welcome, <strong>{st.session_state.username}</strong>!</h2></div>', unsafe_allow_html=True)
    col_main, col_side = st.columns([3, 1])

    with col_side:
        st.markdown("<div class='side-btn'>", unsafe_allow_html=True)
        if st.button("Report"): st.session_state.page = "report"; st.rerun()
        if st.button("Admin"): st.session_state.page = "admin"; st.rerun()
        if st.button("Logout"): st.session_state.clear(); st.session_state.page = "login"; st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    # ==================== HOME ====================
    if st.session_state.page == "home":
        with col_main:
            st.subheader("কর্পোরেট টিকেট বিতরণ")
            emp_id = st.text_input("Employee ID *", placeholder="21....", key="emp_input")
            qty = st.number_input("Ticket Quantity *", min_value=1, max_value=10, step=1, value=1, key="qty_input")

            if st.button("সাবমিট করুন", type="primary"):
                name = get_employee(emp_id)
                if not name:
                    st.error("Employee লিস্টে পাওয়া যায়নি")
                elif get_total_tickets(emp_id) + qty > MAX_TICKETS_PER_EMPLOYEE:
                    st.error(f"সর্বোচ্চ {MAX_TICKETS_PER_EMPLOYEE} টি। ইতিমধ্যে {get_total_tickets(emp_id)} টি আছে")
                else:
                    add_sale(emp_id, name, qty, st.session_state.username)
                    st.success(f"সফল: {name} ({emp_id}) → {qty} টি টিকেট")
                    st.rerun()

            st.markdown("### সর্বশেষ ৫টি এন্ট্রি")
            recent = list(sales.find().sort("timestamp", -1).limit(5))
            for s in recent:
                badge = "Edited" if s.get("edited") else "New"
                st.markdown(f"""
                <div class="edit-box">
                    <strong>{badge} {s['timestamp']}</strong><br>
                    <b>{s['employee_name']} ({s['employee_id']})</b> → {s['quantity']} টি → {s['seller']}<br>
                    {f"<i>{s.get('edit_remark','')}</i>" if s.get("edited") else ""}
                </div>
                """, unsafe_allow_html=True)
                if st.button("Edit", key=f"edit_{s['_id']}"):
                    st.session_state.edit_sale = s
                    st.rerun()

            if "edit_sale" in st.session_state:
                s = st.session_state.edit_sale
                st.markdown("### ভুল এন্ট্রি সংশোধন করুন")
                with st.form("edit_form"):
                    new_id = st.text_input("নতুন Employee ID", value=s["employee_id"])
                    new_qty = st.number_input("নতুন পরিমাণ", 1, 10, s["quantity"])
                    remark = st.text_area("সংশোধনের কারণ (আবশ্যক)")
                    c1, c2 = st.columns(2)
                    if c1.form_submit_button("সংশোধন করুন", type="primary"):
                        if not remark.strip():
                            st.error("কারণ লিখুন")
                        else:
                            new_name = get_employee(new_id) or "Unknown"
                            edit_sale(s["_id"], new_id, new_name, new_qty, st.session_state.username, remark)
                            st.success("সংশোধন সফল!")
                            del st.session_state.edit_sale
                            st.rerun()
                    if c2.form_submit_button("বাতিল"):
                        del st.session_state.edit_sale
                        st.rerun()

# ==================== REPORT PAGE (FULLY WORKING) ====================
    elif st.session_state.page == "report":
        st.markdown("<h2>Report</h2>", unsafe_allow_html=True)
        if st.button("Home"): st.session_state.page = "home"; st.rerun()

        # Download All Reports
        if st.button("সব রিপোর্ট একসাথে ডাউনলোড (Excel)", type="primary"):
            buyers_df = pd.DataFrame(list(tickets.aggregate([
                {"$lookup": {"from": "employees", "localField": "employee_id", "foreignField": "employee_id", "as": "e"}},
                {"$unwind": "$e"},
                {"$project": {"ক্রেতার নাম": "$e.employee_name", "Employee ID": "$employee_id", "টিকেট সংখ্যা": "$total_quantity"}},
                {"$sort": {"টিকেট সংখ্যা": -1}}
            ])))
            sellers_df = get_seller_stats()
            log_df = pd.DataFrame(list(sales.find({}, {"_id": 0}).sort("timestamp", -1)))
            output = io.BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                buyers_df.to_excel(writer, sheet_name="ক্রেতা", index=False)
                sellers_df.to_excel(writer, sheet_name="বিক্রেতা", index=False)
                log_df.to_excel(writer, sheet_name="লগ", index=False)
            st.download_button("এখনই ডাউনলোড করুন", output.getvalue(), f"Corporate_Report_{datetime.now().strftime('%Y%m%d')}.xlsx")

        tab1, tab2, tab3 = st.tabs(["ক্রেতা লিস্ট", "বিক্রেতা র‍্যাঙ্ক", "সম্পূর্ণ লগ"])

        with tab1:
            df = pd.DataFrame(list(tickets.aggregate([
                {"$lookup": {"from": "employees", "localField": "employee_id", "foreignField": "employee_id", "as": "e"}},
                {"$unwind": "$e"},
                {"$project": {"ক্রেতার নাম": "$e.employee_name", "Employee ID": "$employee_id", "টিকেট সংখ্যা": "$total_quantity"}},
                {"$sort": {"টিকেট সংখ্যা": -1}}
            ])))
            st.dataframe(df, use_container_width=True)

        with tab2:
            df = get_seller_stats()
            for _, r in df.iterrows():
                st.markdown(f"<span class='seller-badge'>{r['Seller']}</span> → {r['Tickets Sold']} টিকেট", unsafe_allow_html=True)

        with tab3:
            df = pd.DataFrame(list(sales.find({}, {"_id": 0}).sort("timestamp", -1)))
            st.dataframe(df, use_container_width=True)

        # Summary Cards
        st.markdown("### Summary")
        te, b, s, r = get_stats()
        c1,c2,c3,c4 = st.columns(4)
        with c1: st.markdown(f"<div class='metric-card'><h3>{te}</h3><p>মোট কর্মী</p></div>", unsafe_allow_html=True)
        with c2: st.markdown(f"<div class='metric-card'><h3>{b}</h3><p>জন কিনেছে</p></div>", unsafe_allow_html=True)
        

    # ==================== ADMIN PAGE (FULLY WORKING) ====================
    elif st.session_state.page == "admin":
        st.markdown("<h2>অ্যাডমিন প্যানেল</h2>", unsafe_allow_html=True)
        if st.button("হোমে ফিরুন"): st.session_state.page = "home"; st.rerun()

        with st.expander("নতুন অ্যাডমিন যোগ করুন"):
            with st.form("add_admin"):
                u = st.text_input("ইউজারনেম")
                p = st.text_input("পাসওয়ার্ড", type="password")
                if st.form_submit_button("যোগ করুন"):
                    if u and p and u.lower() != "admin":
                        admins.insert_one({"username": u, "password": hash_password(p)})
                        st.success("নতুন অ্যাডমিন যোগ হয়েছে")
                    else:
                        st.error("ইউজারনেম অবৈধ")

        st.markdown("### All Summary")
        te, b, s, r = get_stats()
        c1,c2,c3,c4 = st.columns(4)
        with c1: st.markdown(f"<div class='metric-card'><h3>{te}</h3><p>মোট কর্মী</p></div>", unsafe_allow_html=True)
        with c2: st.markdown(f"<div class='metric-card'><h3>{b}</h3><p>ক্রেতা</p></div>", unsafe_allow_html=True)
        with c3: st.markdown(f"<div class='metric-card'><h3>{s}</h3><p>বিক্রি</p></div>", unsafe_allow_html=True)
        with c4: st.markdown(f"<div class='metric-card'><h3>{r}</h3><p>অবশিষ্ট</p></div>", unsafe_allow_html=True)

# ==================== FOOTER ====================
st.markdown("<div class='footer'>© 2025 Corporate Office • সর্বোচ্চ ১০টি টিকেট প্রতি কর্মী • ডাটাবেস: corp_ticketdb</div>", unsafe_allow_html=True)