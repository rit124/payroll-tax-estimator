"""
Core procedural functions for salary, tax, classification, and payroll summary calculations.
"""


def calculate_annual_salary(monthly_salary):
    """Calculate gross annual salary from a monthly salary."""
    return monthly_salary * 12


def calculate_tax(annual_salary, tax_config):
    """Estimate annual tax based on the configured illustrative tax rate."""
    return annual_salary * tax_config["rate"]


def calculate_net_salary(annual_salary, tax_amount):
    """Calculate estimated net annual salary after deducting estimated tax."""
    return annual_salary - tax_amount


def classify_salary(annual_salary):
    """Classify an annual salary into Low, Medium, or High Salary."""
    if annual_salary < 48000:
        return "Low Salary"
    elif annual_salary < 96000:
        return "Medium Salary"
    else:
        return "High Salary"


def build_payroll_record(emp_id, details, tax_config):
    """Build a complete payroll dictionary for a single employee."""
    monthly_salary = details["monthly_salary"]
    annual_salary = calculate_annual_salary(monthly_salary)
    tax_amount = calculate_tax(annual_salary, tax_config)
    net_salary = calculate_net_salary(annual_salary, tax_amount)
    salary_category = classify_salary(annual_salary)

    return {
        "employee_id": emp_id,
        "name": details["name"],
        "department": details["department"],
        "monthly_salary": monthly_salary,
        "annual_salary": annual_salary,
        "estimated_tax": tax_amount,
        "net_annual_salary": net_salary,
        "salary_category": salary_category,
    }


def calculate_payroll_summary(employees, tax_config):
    """Process all employee records and return a list of payroll summary dictionaries."""
    summaries = []

    for emp_id, details in employees.items():
        summaries.append(build_payroll_record(emp_id, details, tax_config))

    return summaries
