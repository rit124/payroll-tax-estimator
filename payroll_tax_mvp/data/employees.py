"""
Employee records and illustrative tax configuration for the Corporate Payroll Tax Estimator.
Note: Tax rates and assumptions used here are purely illustrative and not official tax advice.
"""

# Dictionary mapping employee IDs to employee detail dictionaries
EMPLOYEES = {
    "E101": {
        "name": "Aarav Sharma",
        "department": "Engineering",
        "monthly_salary": 8500.00,
    },
    "E102": {
        "name": "Maya Lin",
        "department": "Marketing",
        "monthly_salary": 4500.00,
    },
    "E103": {
        "name": "Daniel Brooks",
        "department": "Operations",
        "monthly_salary": 3200.00,
    },
    "E104": {
        "name": "Priya Nair",
        "department": "Finance",
        "monthly_salary": 6200.00,
    },
    "E105": {
        "name": "Carlos Mendez",
        "department": "Human Resources",
        "monthly_salary": 3800.00,
    },
    "E106": {
        "name": "Elena Rostova",
        "department": "Product",
        "monthly_salary": 9400.00,
    },
}

# Illustrative flat payroll tax assumption (not official tax advice)
TAX_CONFIG = {
    "rate": 0.20,
    "label": "Illustrative Flat Payroll Tax (20% - For estimation only, not official tax advice)",
}
