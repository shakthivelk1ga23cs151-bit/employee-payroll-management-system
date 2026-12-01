
import sqlite3
import math
import sys
from datetime import date, datetime
from contextlib import closing


# ============================================================
# MEMBER 8: PROJECT MANAGEMENT / CONFIGURATION
# ============================================================

DATABASE_NAME = "payroll.db"

# Demonstration overtime threshold.
# More than 40 hours requires administrator confirmation.
MAX_OVERTIME_HOURS = 40

# Contract allowances are disabled by default.
CONTRACT_ALLOWANCES_ENABLED = False

# Illustrative progressive MONTHLY tax slabs.
# These are configurable project values, NOT official tax rules.
TAX_SLABS = [
    (25000, 0),
    (50000, 5),
    (100000, 10),
    (None, 20)
]

# Dictionary to maintain employee records during execution.
employee_records = {}


# ============================================================
# DATABASE MANAGEMENT
# ============================================================

def get_connection():
    return sqlite3.connect(DATABASE_NAME)


def initialize_database():

    with closing(get_connection()) as con:

        cur = con.cursor()

        cur.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            emp_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            employee_type TEXT NOT NULL,
            basic_salary REAL NOT NULL DEFAULT 0,
            hra REAL NOT NULL DEFAULT 0,
            da REAL NOT NULL DEFAULT 0,
            approved_hours REAL NOT NULL DEFAULT 0,
            hourly_rate REAL NOT NULL DEFAULT 0,
            overtime_hours REAL NOT NULL DEFAULT 0,
            overtime_rate REAL NOT NULL DEFAULT 0,
            allowances REAL NOT NULL DEFAULT 0,
            deductions REAL NOT NULL DEFAULT 0,
            gross_salary REAL NOT NULL DEFAULT 0,
            net_salary REAL NOT NULL DEFAULT 0,
            tax REAL NOT NULL DEFAULT 0,
            payroll_month TEXT NOT NULL DEFAULT 'unknown',
            created_at TEXT NOT NULL DEFAULT ''
        )
        """)

        # Migrate an existing database created by the older program.
        existing_columns = {
            row[1] for row in cur.execute(
                "PRAGMA table_info(employees)"
            ).fetchall()
        }

        migrations = {
            "tax": "REAL NOT NULL DEFAULT 0",
            "payroll_month": "TEXT NOT NULL DEFAULT 'unknown'",
            "created_at": "TEXT NOT NULL DEFAULT ''"
        }

        for column, definition in migrations.items():

            if column not in existing_columns:

                cur.execute(
                    "ALTER TABLE employees ADD COLUMN "
                    + column + " " + definition
                )

        con.commit()


# ============================================================
# MEMBER 9: TESTING AND VALIDATION
# ============================================================

def validate_text(value, field):

    if value is None or value.strip() == "":
        raise ValueError(field + " cannot be empty")

    return value.strip()


def validate_number(value, field):

    try:
        number = float(value)

    except (ValueError, TypeError):
        raise ValueError(field + " must be a valid number")

    if not math.isfinite(number):
        raise ValueError(field + " must be a finite number")

    if number < 0:
        raise ValueError(field + " cannot be negative")

    return number


def validate_overtime_hours(hours):

    if hours > MAX_OVERTIME_HOURS:
        raise ValueError(
            "Overtime exceeds the configured threshold of "
            + str(MAX_OVERTIME_HOURS) + " hours"
        )

    return hours


def validate_payroll_month(value):

    try:
        datetime.strptime(value, "%Y-%m")

    except ValueError:
        raise ValueError(
            "Payroll month must be in YYYY-MM format"
        )

    return value


def check_employee_id(emp_id):

    with closing(get_connection()) as con:

        cur = con.cursor()

        cur.execute(
            "SELECT emp_id FROM employees WHERE emp_id = ?",
            (emp_id,)
        )

        if cur.fetchone():
            raise ValueError("Employee ID already exists")


def get_nonnegative_input(prompt, field):

    return validate_number(input(prompt), field)


def confirm(prompt):

    answer = input(prompt + " (yes/no): ").strip().lower()

    if answer not in ("yes", "no"):
        raise ValueError("Please enter yes or no")

    return answer == "yes"


# ============================================================
# MEMBER 6: CALCULATION MODULE
# ============================================================

def calculate_hra(basic_salary, percentage):

    return round(basic_salary * percentage / 100, 2)


def calculate_da(basic_salary, percentage):

    return round(basic_salary * percentage / 100, 2)


def calculate_contract_pay(hours, hourly_rate):

    return round(hours * hourly_rate, 2)


def calculate_tax(gross_salary):

    """
    Calculates progressive tax using configurable
    demonstration monthly tax slabs.
    """

    remaining_salary = gross_salary
    previous_limit = 0
    total_tax = 0

    for upper_limit, percentage in TAX_SLABS:

        if upper_limit is None:
            taxable_amount = remaining_salary

        else:
            slab_amount = upper_limit - previous_limit

            taxable_amount = min(
                remaining_salary,
                slab_amount
            )

        total_tax += taxable_amount * percentage / 100

        remaining_salary -= taxable_amount

        if remaining_salary <= 0:
            break

        if upper_limit is not None:
            previous_limit = upper_limit

    return round(total_tax, 2)


# ============================================================
# MEMBER 3: EMPLOYEE MANAGEMENT - BASE CLASS
# ============================================================

class Employee:

    def __init__(
        self,
        emp_id,
        name,
        department,
        overtime_hours,
        overtime_rate,
        allowances,
        deductions
    ):

        self._emp_id = validate_text(emp_id, "Employee ID")
        self._name = validate_text(name, "Name")
        self._department = validate_text(department, "Department")

        self._overtime_hours = validate_number(
            overtime_hours, "Overtime hours"
        )

        self._overtime_rate = validate_number(
            overtime_rate, "Overtime rate"
        )

        self._allowances = validate_number(
            allowances, "Allowances"
        )

        self._deductions = validate_number(
            deductions, "Deductions"
        )

    # Read-only properties for employee information.

    @property
    def emp_id(self):
        return self._emp_id

    @property
    def name(self):
        return self._name

    @property
    def department(self):
        return self._department

    @property
    def overtime_hours(self):
        return self._overtime_hours

    @property
    def overtime_rate(self):
        return self._overtime_rate

    @property
    def allowances(self):
        return self._allowances

    @property
    def deductions(self):
        return self._deductions

    def calculate_gross(self):
        raise NotImplementedError(
            "Child classes must implement calculate_gross()"
        )

    def calculate_tax(self):

        gross = self.calculate_gross()

        return calculate_tax(gross)

    def calculate_net(self):

        gross = self.calculate_gross()
        tax = self.calculate_tax()

        total_deductions = self.deductions + tax

        if total_deductions > gross:

            raise ValueError(
                "Tax and deductions cannot exceed gross salary"
            )

        return round(gross - total_deductions, 2)


# ============================================================
# MEMBER 2: PERMANENT EMPLOYEE
# ============================================================

class PermanentEmployee(Employee):

    def __init__(
        self,
        emp_id,
        name,
        department,
        basic_salary,
        hra_percent,
        da_percent,
        overtime_hours,
        overtime_rate,
        allowances,
        deductions
    ):

        super().__init__(
            emp_id,
            name,
            department,
            overtime_hours,
            overtime_rate,
            allowances,
            deductions
        )

        self.basic_salary = validate_number(
            basic_salary, "Basic salary"
        )

        self.hra = calculate_hra(
            self.basic_salary,
            validate_number(hra_percent, "HRA percentage")
        )

        self.da = calculate_da(
            self.basic_salary,
            validate_number(da_percent, "DA percentage")
        )

    def calculate_gross(self):

        overtime_pay = (
            self.overtime_hours * self.overtime_rate
        )

        return round(
            self.basic_salary
            + self.hra
            + self.da
            + overtime_pay
            + self.allowances,
            2
        )


# ============================================================
# MEMBER 4: CONTRACT EMPLOYEE
# ============================================================

class ContractEmployee(Employee):

    def __init__(
        self,
        emp_id,
        name,
        department,
        approved_hours,
        hourly_rate,
        overtime_hours,
        overtime_rate,
        allowances,
        deductions
    ):

        super().__init__(
            emp_id,
            name,
            department,
            overtime_hours,
            overtime_rate,
            allowances,
            deductions
        )

        self.approved_hours = validate_number(
            approved_hours, "Approved hours"
        )

        self.hourly_rate = validate_number(
            hourly_rate, "Hourly rate"
        )

        self.basic_pay = calculate_contract_pay(
            self.approved_hours,
            self.hourly_rate
        )

        # Contract allowances are disabled by default.
        if not CONTRACT_ALLOWANCES_ENABLED and self.allowances > 0:

            raise ValueError(
                "Contract allowances are not configured"
            )

    def calculate_gross(self):

        overtime_pay = (
            self.overtime_hours * self.overtime_rate
        )

        return round(
            self.basic_pay
            + overtime_pay
            + self.allowances,
            2
        )


# ============================================================
# MEMBER 5: SALARY PROCESSING
# ============================================================

def process_salary(employee):

    gross = employee.calculate_gross()
    tax = employee.calculate_tax()
    net = employee.calculate_net()

    return gross, tax, net


# ============================================================
# MEMBER 3: EMPLOYEE DATABASE MANAGEMENT
# ============================================================

def add_employee_to_database(
    employee,
    employee_type,
    payroll_month
):

    gross, tax, net = process_salary(employee)

    # Prepare employee information as a dictionary.
    record = {
        "emp_id": employee.emp_id,
        "name": employee.name,
        "department": employee.department,
        "employee_type": employee_type,
        "basic_salary": getattr(
            employee, "basic_salary",
            getattr(employee, "basic_pay", 0)
        ),
        "hra": getattr(employee, "hra", 0),
        "da": getattr(employee, "da", 0),
        "approved_hours": getattr(
            employee, "approved_hours", 0
        ),
        "hourly_rate": getattr(
            employee, "hourly_rate", 0
        ),
        "overtime_hours": employee.overtime_hours,
        "overtime_rate": employee.overtime_rate,
        "allowances": employee.allowances,
        "deductions": employee.deductions,
        "gross_salary": gross,
        "tax": tax,
        "net_salary": net,
        "payroll_month": payroll_month,
        "created_at": datetime.now().isoformat(timespec="seconds")
    }

    with closing(get_connection()) as con:

        with con:

            cur = con.cursor()

            cur.execute("""
                INSERT INTO employees (
                    emp_id, name, department, employee_type,
                    basic_salary, hra, da, approved_hours,
                    hourly_rate, overtime_hours, overtime_rate,
                    allowances, deductions, gross_salary,
                    net_salary, tax, payroll_month, created_at
                )
                VALUES (
                    :emp_id, :name, :department, :employee_type,
                    :basic_salary, :hra, :da, :approved_hours,
                    :hourly_rate, :overtime_hours, :overtime_rate,
                    :allowances, :deductions, :gross_salary,
                    :net_salary, :tax, :payroll_month, :created_at
                )
            """, record)

    # Store record in the in-memory dictionary.
    employee_records[employee.emp_id] = record


# ============================================================
# MEMBER 7: PAYSLIP GENERATION
# ============================================================

def generate_payslip(employee, employee_type):

    gross, tax, net = process_salary(employee)

    print("\n" + "=" * 45)
    print("             EMPLOYEE PAYSLIP")
    print("=" * 45)

    print("Employee ID    :", employee.emp_id)
    print("Name           :", employee.name)
    print("Department     :", employee.department)
    print("Employee Type  :", employee_type)

    print("-" * 45)

    if employee_type == "Permanent":

        print("Basic Salary   :", employee.basic_salary)
        print("HRA            :", employee.hra)
        print("DA             :", employee.da)

    else:

        print("Approved Hours :", employee.approved_hours)
        print("Hourly Rate    :", employee.hourly_rate)
        print("Basic Pay      :", employee.basic_pay)

    overtime_pay = (
        employee.overtime_hours * employee.overtime_rate
    )

    print("Overtime Hours :", employee.overtime_hours)
    print("Overtime Pay   :", round(overtime_pay, 2))
    print("Allowances     :", employee.allowances)

    print("-" * 45)

    print("Gross Salary   :", gross)
    print("Other Deductions:", employee.deductions)
    print("Tax            :", tax)

    print("-" * 45)

    print("NET SALARY     :", net)

    print("=" * 45)


# ============================================================
# MEMBER 1: MONTHLY PAYROLL SUMMARY
# ============================================================

def monthly_payroll_summary(payroll_month):

    with closing(get_connection()) as con:

        cur = con.cursor()

        cur.execute("""
            SELECT
                COUNT(*),
                SUM(gross_salary),
                SUM(deductions),
                SUM(tax),
                SUM(net_salary)
            FROM employees
            WHERE payroll_month = ?
        """, (payroll_month,))

        result = cur.fetchone()

    print("\n" + "=" * 45)
    print("          MONTHLY PAYROLL SUMMARY")
    print("Payroll Month:", payroll_month)
    print("=" * 45)

    print("Total Employees :", result[0])
    print("Total Gross     :", round(result[1] or 0, 2))
    print("Total Deductions:", round(result[2] or 0, 2))
    print("Total Tax       :", round(result[3] or 0, 2))
    print("Total Net       :", round(result[4] or 0, 2))

    print("=" * 45)


# ============================================================
# MEMBER 8: MAIN PROGRAM
# ============================================================

def main():

    initialize_database()

    print("\nEMPLOYEE PAYROLL MANAGEMENT SYSTEM")

    current_month = date.today().strftime("%Y-%m")

    month_input = input(
        "Enter payroll month (YYYY-MM) "
        "[Press Enter for " + current_month + "]: "
    ).strip()

    payroll_month = validate_payroll_month(
        month_input if month_input else current_month
    )

    while True:

        try:

            print("\n1. Add Permanent Employee")
            print("2. Add Contract Employee")
            print("3. View Monthly Payroll Summary")
            print("4. Exit")

            choice = input("Enter your choice: ").strip()

            if choice == "4":

                print("Exiting Payroll System...")
                break

            elif choice == "3":

                monthly_payroll_summary(payroll_month)
                continue

            elif choice not in ("1", "2"):

                print("Invalid choice. Select 1, 2, 3 or 4.")
                continue

            # Common employee information.

            emp_id = validate_text(
                input("Employee ID: "),
                "Employee ID"
            )

            check_employee_id(emp_id)

            name = validate_text(
                input("Employee Name: "),
                "Name"
            )

            department = validate_text(
                input("Department: "),
                "Department"
            )

            overtime_hours = get_nonnegative_input(
                "Overtime Hours: ",
                "Overtime hours"
            )

            # Unusually high overtime validation.

            if overtime_hours > MAX_OVERTIME_HOURS:

                print(
                    "WARNING: Overtime exceeds "
                    + str(MAX_OVERTIME_HOURS)
                    + " hours."
                )

                if not confirm("Do you want to approve this overtime"):

                    print("Employee entry cancelled.")
                    continue

            overtime_rate = get_nonnegative_input(
                "Overtime Rate per Hour: ",
                "Overtime rate"
            )

            deductions = get_nonnegative_input(
                "Other Deductions: ",
                "Deductions"
            )

            # Permanent employee.

            if choice == "1":

                basic_salary = get_nonnegative_input(
                    "Basic Salary: ",
                    "Basic salary"
                )

                hra_percent = get_nonnegative_input(
                    "HRA Percentage: ",
                    "HRA percentage"
                )

                da_percent = get_nonnegative_input(
                    "DA Percentage: ",
                    "DA percentage"
                )

                allowances = get_nonnegative_input(
                    "Allowances: ",
                    "Allowances"
                )

                employee = PermanentEmployee(
                    emp_id,
                    name,
                    department,
                    basic_salary,
                    hra_percent,
                    da_percent,
                    overtime_hours,
                    overtime_rate,
                    allowances,
                    deductions
                )

                employee_type = "Permanent"

            # Contract employee.

            else:

                approved_hours = get_nonnegative_input(
                    "Approved Working Hours: ",
                    "Approved hours"
                )

                hourly_rate = get_nonnegative_input(
                    "Hourly Rate: ",
                    "Hourly rate"
                )

                if CONTRACT_ALLOWANCES_ENABLED:

                    allowances = get_nonnegative_input(
                        "Contract Allowances: ",
                        "Allowances"
                    )

                else:

                    allowances = 0

                    print(
                        "Contract allowances are disabled."
                    )

                employee = ContractEmployee(
                    emp_id,
                    name,
                    department,
                    approved_hours,
                    hourly_rate,
                    overtime_hours,
                    overtime_rate,
                    allowances,
                    deductions
                )

                employee_type = "Contract"

            # Calculate and validate before database insertion.

            process_salary(employee)

            # Save employee details.

            add_employee_to_database(
                employee,
                employee_type,
                payroll_month
            )

            print("\nEmployee successfully registered!")

            # Generate payslip.

            generate_payslip(
                employee,
                employee_type
            )

        except ValueError as error:

            print("\nInput/Validation Error:", error)

        except sqlite3.IntegrityError:

            print("\nDatabase Error: Employee ID must be unique.")

        except sqlite3.Error as error:

            print("\nDatabase Error:", error)

        except Exception as error:

            print("\nUnexpected Error:", error)

        # The loop continues unless the user selects Exit.

    monthly_payroll_summary(payroll_month)

    print("\nThank you for using the Payroll System!")


# ============================================================
# MEMBER 9: AUTOMATED TEST CASES
# ============================================================

def run_self_tests():

    import unittest

    class PayrollTests(unittest.TestCase):

        def test_hra_calculation(self):
            self.assertEqual(calculate_hra(30000, 20), 6000)

        def test_da_calculation(self):
            self.assertEqual(calculate_da(30000, 10), 3000)

        def test_contract_pay(self):
            self.assertEqual(calculate_contract_pay(160, 200), 32000)

        def test_negative_salary(self):
            with self.assertRaises(ValueError):
                validate_number("-500", "Salary")

        def test_empty_name(self):
            with self.assertRaises(ValueError):
                validate_text("", "Name")

        def test_overtime_boundary(self):
            self.assertEqual(
                validate_overtime_hours(40), 40
            )

        def test_high_overtime(self):
            with self.assertRaises(ValueError):
                validate_overtime_hours(41)

        def test_progressive_tax(self):
            self.assertEqual(calculate_tax(50000), 1250)

        def test_permanent_gross_salary(self):

            employee = PermanentEmployee(
                "TEST101",
                "Rahul",
                "IT",
                30000,
                20,
                10,
                5,
                200,
                1000,
                500
            )

            self.assertEqual(
                employee.calculate_gross(), 42000
            )

        def test_contract_gross_salary(self):

            employee = ContractEmployee(
                "TEST102",
                "Priya",
                "IT",
                160,
                200,
                5,
                200,
                0,
                500
            )

            self.assertEqual(
                employee.calculate_gross(), 33000
            )

        def test_deductions_exceed_gross(self):

            employee = PermanentEmployee(
                "TEST103",
                "Kiran",
                "IT",
                10000,
                0,
                0,
                0,
                0,
                0,
                20000
            )

            with self.assertRaises(ValueError):
                employee.calculate_net()

    unittest.main(argv=["payroll.py"], exit=False)


# ============================================================
# PROGRAM EXECUTION
# ============================================================

if __name__ == "__main__":

    if "--test" in sys.argv:

        run_self_tests()

    else:

        try:
            main()

        except ValueError as error:
            print("Configuration Error:", error)

        except KeyboardInterrupt:
            print("\nProgram interrupted by user.")
