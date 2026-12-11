from typing import Dict, List, Optional

from fastapi import FastAPI, HTTPException, status

from app.models import Employee, EmployeeCreate, EmployeeUpdate

app = FastAPI(
    title="Employee Management API",
    description="A simple REST API for managing employees.",
    version="1.0.0",
)

employees: Dict[int, Employee] = {}
_next_id: int = 1


@app.post(
    "/employees",
    response_model=Employee,
    status_code=status.HTTP_201_CREATED,
    summary="Add an employee",
)
def create_employee(payload: EmployeeCreate) -> Employee:
    global _next_id
    employee = Employee(id=_next_id, **payload.model_dump())
    employees[employee.id] = employee
    _next_id += 1
    return employee


@app.get("/employees", response_model=List[Employee], summary="List employees")
def list_employees(department: Optional[str] = None) -> List[Employee]:
    result = list(employees.values())
    if department is not None:
        result = [e for e in result if e.department.lower() == department.lower()]
    return result


@app.get("/employees/{employee_id}", response_model=Employee, summary="Get an employee")
def get_employee(employee_id: int) -> Employee:
    employee = employees.get(employee_id)
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee


@app.put("/employees/{employee_id}", response_model=Employee, summary="Replace an employee")
def replace_employee(employee_id: int, payload: EmployeeCreate) -> Employee:
    if employee_id not in employees:
        raise HTTPException(status_code=404, detail="Employee not found")
    employee = Employee(id=employee_id, **payload.model_dump())
    employees[employee_id] = employee
    return employee


@app.patch("/employees/{employee_id}", response_model=Employee, summary="Update an employee")
def update_employee(employee_id: int, payload: EmployeeUpdate) -> Employee:
    employee = employees.get(employee_id)
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")
    updated = employee.model_copy(update=payload.model_dump(exclude_unset=True))
    employees[employee_id] = updated
    return updated


@app.delete(
    "/employees/{employee_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an employee",
)
def delete_employee(employee_id: int) -> None:
    if employee_id not in employees:
        raise HTTPException(status_code=404, detail="Employee not found")
    del employees[employee_id]
