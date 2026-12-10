import requests
import streamlit as st

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Employee Management", layout="wide")
st.title("Employee Management")
st.caption(f"FastAPI backend: {API_URL}")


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


employees = get_employees()
if employees is None:
    st.error("Cannot reach the API. Start it first: `uvicorn main:app --port 8000`")
    st.stop()

tab_list, tab_add, tab_manage = st.tabs(["Employees", "Add Employee", "Edit / Delete"])

with tab_list:
    st.subheader(f"{len(employees)} employee(s)")
    if employees:
        st.dataframe(employees, use_container_width=True, hide_index=True)
    else:
        st.info("No employees yet. Add one in the 'Add Employee' tab.")
    if st.button("Refresh"):
        st.rerun()

with tab_add:
    st.subheader("Add a new employee")
    with st.form("add_form"):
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
                st.success(f"Added {resp.json()['name']} (id {resp.json()['id']})")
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
            salary = st.number_input("Salary", value=float(emp["salary"]), min_value=0.0, step=1000.0)
            if st.form_submit_button("Update Employee"):
                payload = {
                    "name": name,
                    "email": email,
                    "department": department,
                    "salary": salary,
                }
                resp = api("PUT", f"/employees/{emp['id']}", json=payload)
                if resp is not None and resp.status_code == 200:
                    st.success("Employee updated")
                    st.rerun()
                elif resp is not None:
                    show_error(resp)

        st.divider()
        if st.button(f"Delete {emp['name']}", type="primary"):
            resp = api("DELETE", f"/employees/{emp['id']}")
            if resp is not None and resp.status_code == 204:
                st.success("Employee deleted")
                st.rerun()
            elif resp is not None:
                show_error(resp)
