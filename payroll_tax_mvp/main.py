"""
CLI entry point for the Corporate Payroll Tax Estimator MVP.
"""

from core.payroll import build_payroll_record, calculate_payroll_summary
from data.employees import EMPLOYEES, TAX_CONFIG

MENU_OPTIONS = (
    "1. View Employee Records",
    "2. Calculate Individual Payroll",
    "3. View All Payroll Summaries",
    "4. Exit",
)


def display_employee_records(employees):
    """Print all employee records in a formatted table."""
    print("\n--- Employee Records ---")
    for emp_id, details in employees.items():
        print(
            f"{emp_id} | {details['name']} | "
            f"{details['department']} | "
            f"Monthly Salary: ₹{details['monthly_salary']:,.2f}"
        )


def display_payroll_details(record):
    """Print a single employee's complete payroll breakdown."""
    print(f"\nEmployee ID       : {record['employee_id']}")
    print(f"Name              : {record['name']}")
    print(f"Department        : {record['department']}")
    print(f"Monthly Salary    : ₹{record['monthly_salary']:,.2f}")
    print(f"Annual Salary     : ₹{record['annual_salary']:,.2f}")
    print(f"Estimated Tax     : ₹{record['estimated_tax']:,.2f}")
    print(f"Net Annual Salary : ₹{record['net_annual_salary']:,.2f}")
    print(f"Salary Category   : {record['salary_category']}")


def handle_individual_payroll(employees, tax_config):
    """Prompt for an employee ID and display their estimated payroll."""
    emp_id = input("\nEnter Employee ID (e.g., E101): ").strip().upper()

    if emp_id not in employees:
        print(f"Invalid Employee ID '{emp_id}'. Please check the records and try again.")
        return

    record = build_payroll_record(emp_id, employees[emp_id], tax_config)

    print("\n--- Individual Payroll Estimate ---")
    print(f"Tax Assumption    : {tax_config['label']}")
    display_payroll_details(record)


def display_all_summaries(employees, tax_config):
    """Compute and display payroll summaries for all employees."""
    summaries = calculate_payroll_summary(employees, tax_config)

    print("\n--- All Employee Payroll Summaries ---")
    print(f"Tax Assumption: {tax_config['label']}")
    for record in summaries:
        display_payroll_details(record)
        print("-" * 40)


def main():
    """Run the interactive CLI menu loop."""
    print("========================================")
    print("   Corporate Payroll Tax Estimator")
    print("========================================")
    print(f"Note: {TAX_CONFIG['label']}")

    while True:
        print("\nMenu:")
        for option in MENU_OPTIONS:
            print(f"  {option}")

        choice = input("Enter your choice (1-4): ").strip()

        if choice == "1":
            display_employee_records(EMPLOYEES)
        elif choice == "2":
            handle_individual_payroll(EMPLOYEES, TAX_CONFIG)
        elif choice == "3":
            display_all_summaries(EMPLOYEES, TAX_CONFIG)
        elif choice == "4":
            print("\nExiting Corporate Payroll Tax Estimator. Goodbye!")
            break
        else:
            print("\nInvalid menu choice. Please enter a number from 1 to 4.")


if __name__ == "__main__":
    main()
