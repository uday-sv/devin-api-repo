import html

import requests
import streamlit as st

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Employee Management", layout="wide")

st.markdown(
    """
    <style>
    h1, h2, h3 {
        font-family: 'Segoe UI', 'Helvetica Neue', Arial, sans-serif;
        color: #1e3a5f;
    }
    .emp-table {
        width: 100%;
        border-collapse: collapse;
        font-family: 'Segoe UI', 'Helvetica Neue', Arial, sans-serif;
        background: #ffffff;
        border-radius: 8px;
        overflow: hidden;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
    }
    .emp-table th {
        background: #1e3a5f;
        color: #ffffff;
        padding: 12px 14px;
        text-align: left;
        font-size: 15px;
        font-weight: 600;
        letter-spacing: 0.5px;
    }
    .emp-table td {
        padding: 11px 14px;
        color: #2c3e50;
        font-size: 14px;
        border-bottom: 1px solid #e6eaf1;
    }
    .emp-table tr:last-child td { border-bottom: none; }
    .emp-table tr:nth-child(even) td { background: #f0f4f9; }
    .emp-id { font-weight: 600; color: #1e3a5f; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Employee Management")
st.caption(f"FastAPI backend: {API_URL}")

if flash := st.session_state.pop("flash", None):
    st.success(flash)


def api(method, path, **kwargs):
    try:
        return requests.request(method, f"{API_URL}{path}", timeout=5, **kwargs)
    except requests.exceptions.ConnectionError:
        return None


def get_employees():
    resp = api("GET", "/employees")
    return None if resp is None else resp.json()


def show_error(resp):
    detail = resp.json().get("detail", resp.text)
    if isinstance(detail, list):
        for err in detail:
            st.error(f"{'.'.join(str(p) for p in err['loc'])}: {err['msg']}")
    else:
        st.error(detail)


def employees_table(rows):
    body = "".join(
        f"<tr><td class='emp-id'>{e['id']}</td>"
        f"<td>{html.escape(str(e['name']))}</td>"
        f"<td>{html.escape(str(e['email']))}</td>"
        f"<td>{html.escape(str(e['department']))}</td>"
        f"<td>{e['salary']:,.2f}</td></tr>"
        for e in rows
    )
    st.markdown(
        "<table class='emp-table'>"
        "<tr><th>ID</th><th>Name</th><th>Email</th><th>Department</th><th>Salary</th></tr>"
        + body
        + "</table>",
        unsafe_allow_html=True,
    )


employees = get_employees()
if employees is None:
    st.error("Cannot reach the API. Start it first: `uvicorn main:app --port 8000`")
    st.stop()

tab_list, tab_add, tab_manage = st.tabs(["Employees", "Add Employee", "Edit / Delete"])

with tab_list:
    st.subheader(f"{len(employees)} employee(s)")
    if employees:
        employees_table(employees)
    else:
        st.info("No employees yet. Add one in the 'Add Employee' tab.")
    if st.button("Refresh"):
        st.rerun()

with tab_add:
    st.subheader("Add a new employee")
    with st.form("add_form", clear_on_submit=True):
        name = st.text_input("Name")
        email = st.text_input("Email")
        department = st.text_input("Department")
        salary = st.number_input("Salary", min_value=0.0, step=1000.0)
        if st.form_submit_button("Add Employee"):
            payload = {
                "name": name,
                "email": email,
                "department": department,
                "salary": salary,
            }
            resp = api("POST", "/employees", json=payload)
            if resp is not None and resp.status_code == 201:
                body = resp.json()
                st.session_state["flash"] = f"Added {body['name']} (id {body['id']})"
                st.rerun()
            elif resp is not None:
                show_error(resp)

with tab_manage:
    if not employees:
        st.info("No employees to manage.")
    else:
        options = {f"#{e['id']} - {e['name']} ({e['department']})": e for e in employees}
        selected = st.selectbox("Select an employee", list(options))
        emp = options[selected]

        with st.form("edit_form"):
            name = st.text_input("Name", value=emp["name"])
            email = st.text_input("Email", value=emp["email"])
            department = st.text_input("Department", value=emp["department"])
            salary = st.number_input(
                "Salary", value=float(emp["salary"]), min_value=0.0, step=1000.0
            )
            if st.form_submit_button("Update Employee"):
                payload = {
                    "name": name,
                    "email": email,
                    "department": department,
                    "salary": salary,
                }
                resp = api("PUT", f"/employees/{emp['id']}", json=payload)
                if resp is not None and resp.status_code == 200:
                    st.session_state["flash"] = f"Updated {resp.json()['name']}"
                    st.rerun()
                elif resp is not None:
                    show_error(resp)

        st.divider()
        if st.button(f"Delete {emp['name']}", type="primary"):
            resp = api("DELETE", f"/employees/{emp['id']}")
            if resp is not None and resp.status_code == 204:
                st.session_state["flash"] = f"Deleted {emp['name']}"
                st.rerun()
            elif resp is not None:
                show_error(resp)
