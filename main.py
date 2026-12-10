from typing import Optional

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, EmailStr, Field


class EmployeeBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    department: str = Field(..., min_length=1, max_length=50)
    salary: float = Field(..., ge=0)


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    department: Optional[str] = Field(None, min_length=1, max_length=50)
    salary: Optional[float] = Field(None, ge=0)


class Employee(EmployeeBase):
    id: int


app = FastAPI(
    title="Employee Management API",
    description="A CRUD REST API for managing employees.",
    version="1.0.0",
)

employees: dict[int, Employee] = {}
next_id: int = 1


@app.post("/employees", response_model=Employee, status_code=status.HTTP_201_CREATED)
def create_employee(employee: EmployeeCreate) -> Employee:
    global next_id
    new_employee = Employee(id=next_id, **employee.model_dump())
    employees[next_id] = new_employee
    next_id += 1
    return new_employee


@app.get("/employees", response_model=list[Employee])
def list_employees() -> list[Employee]:
    return list(employees.values())


@app.get("/employees/{employee_id}", response_model=Employee)
def get_employee(employee_id: int) -> Employee:
    employee = employees.get(employee_id)
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee


@app.put("/employees/{employee_id}", response_model=Employee)
def update_employee(employee_id: int, update: EmployeeUpdate) -> Employee:
    employee = employees.get(employee_id)
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")
    updated = employee.model_copy(update=update.model_dump(exclude_unset=True))
    employees[employee_id] = updated
    return updated


@app.delete("/employees/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(employee_id: int) -> None:
    if employee_id not in employees:
        raise HTTPException(status_code=404, detail="Employee not found")
    del employees[employee_id]
