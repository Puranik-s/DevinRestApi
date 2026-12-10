"""Streamlit UI for the Employee Management API.

Run the FastAPI backend first:
    .venv/bin/uvicorn app.main:app

Then start the UI:
    .venv/bin/streamlit run ui.py
"""

import os

import httpx
import streamlit as st

API_URL = os.environ.get("API_URL", "http://localhost:8000").rstrip("/")

st.set_page_config(page_title="Employee Management", layout="wide")


def api(method: str, path: str, **kwargs):
    try:
        return httpx.request(method, f"{API_URL}{path}", timeout=10, **kwargs)
    except httpx.HTTPError as exc:
        st.error(f"Cannot reach the API at {API_URL}: {exc}")
        return None


def show_errors(resp) -> None:
    try:
        detail = resp.json().get("detail")
    except ValueError:
        detail = resp.text
    if isinstance(detail, list):
        for err in detail:
            loc = " -> ".join(str(x) for x in err.get("loc", []))
            st.error(f"{loc}: {err.get('msg')}")
    else:
        st.error(str(detail) if detail else f"Request failed ({resp.status_code})")


def fetch_employees(department: str = "") -> list:
    params = {"department": department} if department else {}
    resp = api("GET", "/employees", params=params)
    if resp is None:
        return []
    if resp.status_code != 200:
        show_errors(resp)
        return []
    return resp.json()


def employee_form(employee: dict, submit_label: str):
    name = st.text_input("Name", value=employee.get("name", ""))
    email = st.text_input("Email", value=employee.get("email", ""))
    department = st.text_input("Department", value=employee.get("department", ""))
    role = st.text_input("Role", value=employee.get("role", ""))
    salary = st.number_input(
        "Salary", min_value=0.0, step=1000.0, value=float(employee.get("salary", 0.0))
    )
    submitted = st.form_submit_button(submit_label)
    payload = {
        "name": name,
        "email": email,
        "department": department,
        "role": role,
        "salary": salary,
    }
    return submitted, payload


st.title("Employee Management")
st.caption(f"Backend: {API_URL}")

tab_list, tab_add, tab_manage = st.tabs(["Employees", "Add employee", "Manage employee"])

with tab_list:
    department_filter = st.text_input(
        "Filter by department", placeholder="e.g. Engineering"
    )
    employees = fetch_employees(department_filter.strip())
    if employees:
        st.dataframe(employees, use_container_width=True, hide_index=True)
    else:
        st.info("No employees found.")
    if st.button("Refresh"):
        st.rerun()

with tab_add:
    with st.form("add_employee", clear_on_submit=True):
        submitted, payload = employee_form({}, "Add employee")
    if submitted:
        resp = api("POST", "/employees", json=payload)
        if resp is not None:
            if resp.status_code == 201:
                st.success(f"Employee created with id {resp.json()['id']}.")
            else:
                show_errors(resp)

with tab_manage:
    employees = fetch_employees()
    if not employees:
        st.info("No employees to manage.")
    else:
        options = {f"{e['id']} - {e['name']}": e for e in employees}
        choice = st.selectbox("Select employee", list(options.keys()))
        emp = options[choice]

        with st.form("edit_employee"):
            submitted, payload = employee_form(emp, "Save changes")
        if submitted:
            resp = api("PUT", f"/employees/{emp['id']}", json=payload)
            if resp is not None:
                if resp.status_code == 200:
                    st.success("Employee updated.")
                else:
                    show_errors(resp)

        if st.button("Delete employee", type="primary"):
            resp = api("DELETE", f"/employees/{emp['id']}")
            if resp is not None:
                if resp.status_code == 204:
                    st.success("Employee deleted.")
                    st.rerun()
                else:
                    show_errors(resp)
