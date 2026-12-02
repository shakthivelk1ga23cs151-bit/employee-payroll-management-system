# Employee Payroll Management System

A Python-based Employee Payroll Management System developed using Object-Oriented Programming (OOP) and SQLite. The application manages permanent and contract employees, automates salary calculations, validates employee information, processes tax calculations, generates payslips, and provides monthly payroll summaries.

---

## 1. Project Overview

The Employee Payroll Management System simplifies employee salary processing through an automated, menu-driven application.

The system supports two types of employees:

1. **Permanent Employees** – Salary calculation based on basic salary, HRA, DA, overtime, and allowances.
2. **Contract Employees** – Salary calculation based on approved working hours and hourly rates.

### Key Features

- Permanent Employee Management
- Contract Employee Management
- Employee ID Validation
- Basic Salary Calculation
- HRA and DA Calculation
- Contract Salary Calculation
- Overtime Pay Calculation and Validation
- Allowances and Deduction Management
- Configurable Tax Slab Calculation
- Employee Payslip Generation
- Monthly Payroll Summary
- SQLite Database Integration
- Exception Handling
- Automated Testing

----

## 2. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3 | Core programming language |
| SQLite3 | Database management |
| OOP | Classes, objects, inheritance and encapsulation |
| unittest | Automated testing |
| Git | Version control |
| GitHub | Source code management and collaboration |

---

## 3. Project Structure

```text
employee-payroll-management-system/
│
├── payroll.py
│   └── Main application and payroll modules
│
├── payroll.db
│   └── SQLite database (created automatically)
│
├── README.md
│   └── Project documentation
│
└── .gitignore
    └── Files excluded from Git tracking
```

---

## 4. Salary Calculation

### 4.1 Permanent Employee

Permanent employees receive basic salary, HRA, DA, overtime pay, and allowances.

**Formulas:**

- HRA = Basic Salary × HRA Percentage / 100
- DA = Basic Salary × DA Percentage / 100
- Overtime Pay = Overtime Hours × Overtime Rate
- Gross Salary = Basic Salary + HRA + DA + Overtime Pay + Allowances
- Net Salary = Gross Salary − Other Deductions − Tax

### 4.2 Contract Employee

Contract employees receive salary based on approved working hours and hourly rates.

**Formulas:**

- Basic Pay = Approved Hours × Hourly Rate
- Overtime Pay = Overtime Hours × Overtime Rate
- Gross Salary = Basic Pay + Overtime Pay + Configured Allowances
- Net Salary = Gross Salary − Other Deductions − Tax

**Note:** HRA and DA are not automatically applied to contract employees. Contract allowances are disabled by default.

---

# 5. Team Submission Checklist

This project addresses all seven requirements specified in the team submission checklist.

### 5.1 Identify Classes, Attributes, Methods and Relationships Before Coding

The application is designed using three main classes.

| Class | Description |
|---|---|
| Employee | Base class containing common employee attributes and methods |
| PermanentEmployee | Handles permanent employee salary calculations |
| ContractEmployee | Handles contract employee salary calculations |

**Class Relationships:**

- Employee acts as the parent class.
- PermanentEmployee inherits from Employee.
- ContractEmployee inherits from Employee.

### 5.2 Use at Least 3 Classes, Constructors, Encapsulation and Inheritance

**Classes:**
- Employee
- PermanentEmployee
- ContractEmployee

**Constructors:**
- `Employee.__init__()`
- `PermanentEmployee.__init__()`
- `ContractEmployee.__init__()`

**Encapsulation:**

Employee information is stored using private-style attributes such as `_emp_id`, `_name`, and `_department`. Properties provide controlled read access.

**Inheritance:**

PermanentEmployee and ContractEmployee inherit common attributes and methods from the Employee parent class.

**Polymorphism:**

Both child classes implement their own `calculate_gross()` method according to their respective salary structures.

### 5.3 Create at Least 4 Meaningful User-Defined Functions/Methods

The application uses modular functions to separate different responsibilities.

| Function | Purpose |
|---|---|
| `validate_text()` | Validates text inputs |
| `validate_number()` | Validates numerical inputs |
| `calculate_hra()` | Calculates HRA |
| `calculate_da()` | Calculates DA |
| `calculate_contract_pay()` | Calculates contract employee basic pay |
| `calculate_tax()` | Calculates configurable progressive tax |
| `process_salary()` | Processes gross, tax and net salary |
| `add_employee_to_database()` | Stores employee information |
| `generate_payslip()` | Generates employee payslips |
| `monthly_payroll_summary()` | Displays monthly payroll information |

### 5.4 Use Suitable Lists/Dictionaries, Conditions and Loops

**Lists:**
- `TAX_SLABS` stores configurable tax slab information.

**Dictionaries:**
- `employee_records` stores employee records during program execution.
- Individual employee information is represented using dictionaries before database insertion.

**Conditions:**
- `if`, `elif`, and `else` statements determine employee types and validate information.

**Loops:**
- `while` loop allows multiple employee registrations.
- `for` loop processes tax slabs.

### 5.5 Include Input Validation and Exception Handling with Clear Messages

The application includes the following validation rules:

- Employee IDs must be unique.
- Employee names and departments cannot be empty.
- Salary values cannot be negative.
- Allowances and deductions cannot be negative.
- Approved working hours cannot be negative.
- Hourly rates cannot be negative.
- Overtime hours cannot be negative.
- Unusually high overtime requires administrator confirmation.
- Tax and deductions cannot exceed gross salary.
- Payroll month must follow YYYY-MM format.

**Exception handling includes:**

- `ValueError`
- `sqlite3.IntegrityError`
- `sqlite3.Error`
- `Exception`

The system displays meaningful error messages for invalid inputs and database errors.

### 5.6 Prepare and Execute at Least 5 Test Cases

The following five test cases cover valid inputs, invalid inputs, and boundary conditions.

| Test Case | Input / Scenario | Expected Result | Category |
|---|---|---|---|
| TC01 | Permanent employee: Basic ₹30,000, HRA 20%, DA 10%, Overtime 5 hours at ₹200, Allowances ₹1,000 | Gross Salary = ₹41,000 | Valid |
| TC02 | Contract employee: 160 approved hours at ₹200, Overtime 5 hours at ₹200, Allowances ₹0 | Gross Salary = ₹33,000 | Valid |
| TC03 | Enter negative basic salary: -₹5,000 | Display validation error: Salary cannot be negative | Invalid |
| TC04 | Enter an empty employee name | Display validation error: Name cannot be empty | Invalid |
| TC05 | Enter exactly 40 overtime hours | Accept the value because it is at the configured threshold | Boundary |

**Test Case Explanations:**

**TC01 – Permanent Employee**

- Basic Salary = ₹30,000
- HRA = ₹6,000
- DA = ₹3,000
- Overtime = ₹1,000
- Allowances = ₹1,000

Expected Gross Salary = ₹41,000.

**TC02 – Contract Employee**

- Approved Hours = 160
- Hourly Rate = ₹200
- Basic Pay = ₹32,000
- Overtime = ₹1,000
- Allowances = ₹0

Expected Gross Salary = ₹33,000.

**TC03 – Negative Salary Validation**

The application should reject negative salary values and display an appropriate validation message.

**TC04 – Empty Name Validation**

The application should prevent employee registration when the employee name is empty.

**TC05 – Overtime Boundary Validation**

The configured overtime threshold is 40 hours. Exactly 40 hours is accepted, while values above 40 hours require administrator confirmation.

**Note:** These are five representative assignment test scenarios. The Python application also contains an automated unit-test suite. Both the test suite and manual scenarios should be executed before submission.

### 5.7 Run the Complete Program Successfully

The application provides a menu-driven interface that allows administrators to:

- Register permanent employees.
- Register contract employees.
- View monthly payroll summaries.
- Generate employee payslips.
- Exit the application.

---

# 6. Team Members and Responsibilities

**Team Number: 6**

**Activity Number: 6 – Employee Payroll Management System**

The project was divided into individual modules, with each team member assigned a specific responsibility.

| No. | Team Member Name | Department | Role / Responsibility |
|---:|---|---|---|
| 1 | Bhoomi Chawla | AI & DS | Payroll Management |
| 2 | Dilipraj M. | AI & DS | Permanent Employee |
| 3 | Matade Shashank | AI & DS | Employee Management |
| 4 | Nandini K. B. | CSE | Contract Employee |
| 5 | Tijaswini N | CSE | Salary Processing |
| 6 | Sharmila S | CSE | Calculation Module |
| 7 | Megha | CSE | Payslip Generation |
| 8 | Shakthivel K | CSE | Project Management |
| 9 | Emmanuel Lara | AI & DS | Testing and Validation |
| 10 | Yashpal Singh | ISE | Debugging |

### Team Collaboration

Each team member was responsible for implementing and understanding their assigned module.

All individual modules were integrated into one complete Python application. The team collaborated on testing, debugging, validation, and successful execution of the payroll system.

Every team member is expected to explain their assigned responsibility, implementation, and integration with the complete application.

---

# 7. Installation and Execution

### Prerequisites

- Python 3.8 or above
- Windows / Linux / macOS
- SQLite3 (included with standard Python installations)

No additional Python packages are required.

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/employee-payroll-management-system.git
```

### Step 2: Navigate to the Project Directory

```bash
cd employee-payroll-management-system
```

### Step 3: Run the Application

```bash
python payroll.py
```

The SQLite database is created automatically when the application starts.

### Step 4: Run Automated Tests

```bash
python payroll.py --test
```

The test runner executes the automated unit tests and displays their results.

---

# 8. Application Menu

```text
EMPLOYEE PAYROLL MANAGEMENT SYSTEM

1. Add Permanent Employee
2. Add Contract Employee
3. View Monthly Payroll Summary
4. Exit

Enter your choice:
```

---

# 9. Database Management

The application uses SQLite for persistent employee and payroll data storage.

**Database Name:** `payroll.db`

**Table Name:** `employees`

The database stores:

- Employee ID
- Employee Name
- Department
- Employee Type
- Basic Salary
- HRA
- DA
- Approved Working Hours
- Hourly Rate
- Overtime Hours
- Overtime Rate
- Allowances
- Deductions
- Gross Salary
- Tax
- Net Salary
- Payroll Month
- Creation Timestamp

---

# 10. Configurable Payroll Rules

| Configuration | Default Value |
|---|---|
| Overtime threshold | 40 hours |
| Contract allowances | Disabled |
| Tax slabs | Configurable |
| Approved working hours maximum | Not specified |

Overtime exceeding the configured threshold requires administrator confirmation. There is no arbitrary maximum approved working-hours limit.

**Tax Disclaimer:** The tax slabs included in this academic project are illustrative demonstration values and do not represent official Indian income-tax regulations.

---

# 11. Learning Outcomes

Through this project, the team demonstrates:

- Practical implementation of Object-Oriented Programming.
- Understanding of classes, objects and constructors.
- Implementation of inheritance and encapsulation.
- Modular Python programming.
- Database connectivity using SQLite.
- Input validation and exception handling.
- Salary and tax calculations.
- Automated software testing.
- Team collaboration and version control using Git and GitHub.
- Integration and debugging of multiple programming modules.

---

<!-- # 12. Future Enhancements

- Graphical User Interface (GUI).
- Administrator authentication.
- Employee login and dashboard.
- PDF payslip generation.
- Employee search, update and deletion.
- Payroll history and reporting.
- Configurable organization-specific tax and overtime policies.
- Role-based access control.

--- -->

<!-- # 13. License

This project is developed for academic purposes as part of a team-based programming assignment.

--- -->

# 14. Project Information

| Detail | Information |
|---|---|
| Project Name | Employee Payroll Management System |
| Team Number | 6 |
| Activity Number | 6 |
| Programming Language | Python |
| Database | SQLite |
| Development Approach | Object-Oriented Programming |
| Project Type | Academic Team Project |

