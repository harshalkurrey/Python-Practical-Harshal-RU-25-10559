# Name: Harshal
# Roll Number / ERP: RU-25-10559
# Unit: Unit 3
# Question: Q 3.2 - University Employee & Payroll System

"""University payroll system demonstrating inheritance, overriding, and polymorphism."""

import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


class Employee:
    """Base class representing a university employee."""

    def __init__(
        self, emp_id: str, name: str, department: str, base_salary: float
    ) -> None:
        if base_salary < 0:
            raise ValueError("Base salary cannot be negative.")
        self.emp_id: str = emp_id
        self.name: str = name
        self.department: str = department
        self.base_salary: float = float(base_salary)

    def calculate_salary(self) -> float:
        """Compute monthly compensation for the employee."""
        return round(self.base_salary, 2)

    def display_info(self) -> None:
        """Display formatted base employee information and net pay."""
        print(
            f"[{self.emp_id}] {self.name:<20} | Dept: {self.department:<16} | "
            f"Role: General Staff     | Net Pay: ₹{self.calculate_salary():>10,.2f}"
        )


class FullTimeEmployee(Employee):
    """Permanent faculty/staff receiving HRA, DA, and performance bonus."""

    def __init__(
        self,
        emp_id: str,
        name: str,
        department: str,
        base_salary: float,
        hra_pct: float = 20.0,
        da_pct: float = 12.0,
        bonus: float = 5000.0,
    ) -> None:
        super().__init__(emp_id, name, department, base_salary)
        self.hra_pct: float = float(hra_pct)
        self.da_pct: float = float(da_pct)
        self.bonus: float = float(bonus)

    def calculate_salary(self) -> float:
        """Return base salary plus HRA, DA, and bonus."""
        hra = self.base_salary * (self.hra_pct / 100.0)
        da = self.base_salary * (self.da_pct / 100.0)
        return round(self.base_salary + hra + da + self.bonus, 2)

    def display_info(self) -> None:
        """Display full-time employee breakdown and total salary."""
        hra = self.base_salary * (self.hra_pct / 100.0)
        da = self.base_salary * (self.da_pct / 100.0)
        print(
            f"[{self.emp_id}] {self.name:<20} | Dept: {self.department:<16} | "
            f"Role: Full-Time Faculty | Net Pay: ₹{self.calculate_salary():>10,.2f}"
        )
        print(
            f"          -> Base: ₹{self.base_salary:,.2f} | "
            f"HRA ({self.hra_pct:.0f}%): ₹{hra:,.2f} | "
            f"DA ({self.da_pct:.0f}%): ₹{da:,.2f} | Bonus: ₹{self.bonus:,.2f}"
        )


class PartTimeEmployee(Employee):
    """Visiting/part-time lecturer paid strictly by hourly rate * hours worked."""

    def __init__(
        self,
        emp_id: str,
        name: str,
        department: str,
        hourly_rate: float,
        hours_worked: float,
    ) -> None:
        if hourly_rate < 0 or hours_worked < 0:
            raise ValueError("Hourly rate and hours worked must be non-negative.")
        super().__init__(emp_id, name, department, base_salary=0.0)
        self.hourly_rate: float = float(hourly_rate)
        self.hours_worked: float = float(hours_worked)

    def calculate_salary(self) -> float:
        """Return hourly_rate multiplied by hours_worked."""
        return round(self.hourly_rate * self.hours_worked, 2)

    def display_info(self) -> None:
        """Display part-time employee hourly breakdown and total salary."""
        print(
            f"[{self.emp_id}] {self.name:<20} | Dept: {self.department:<16} | "
            f"Role: Part-Time Staff   | Net Pay: ₹{self.calculate_salary():>10,.2f}"
        )
        print(
            f"          -> Rate: ₹{self.hourly_rate:,.2f}/hr x "
            f"{self.hours_worked:.1f} hrs"
        )


class Intern(Employee):
    """University intern paid a fixed stipend scaled by attendance factor."""

    def __init__(
        self,
        emp_id: str,
        name: str,
        department: str,
        stipend: float,
        attendance_factor: float = 1.0,
    ) -> None:
        if not 0.0 <= attendance_factor <= 1.0:
            raise ValueError("Attendance factor must be between 0.0 and 1.0.")
        super().__init__(emp_id, name, department, base_salary=stipend)
        self.attendance_factor: float = float(attendance_factor)

    def calculate_salary(self) -> float:
        """Return fixed stipend multiplied by attendance factor."""
        return round(self.base_salary * self.attendance_factor, 2)

    def display_info(self) -> None:
        """Display intern stipend and attendance-adjusted payout."""
        print(
            f"[{self.emp_id}] {self.name:<20} | Dept: {self.department:<16} | "
            f"Role: Research Intern   | Net Pay: ₹{self.calculate_salary():>10,.2f}"
        )
        print(
            f"          -> Fixed Stipend: ₹{self.base_salary:,.2f} | "
            f"Attendance Factor: {self.attendance_factor * 100:.1f}%"
        )


def build_university_roster() -> list[Employee]:
    """Create a realistic polymorphic roster of university employees."""
    return [
        FullTimeEmployee(
            "EMP-101", "Dr. Ananya Rao", "Computer Science", 85000.0, 20.0, 12.0, 8000.0
        ),
        FullTimeEmployee(
            "EMP-102", "Prof. Vikram Mehta", "Mathematics", 78000.0, 18.0, 10.0, 6000.0
        ),
        PartTimeEmployee("EMP-201", "Neha Kulkarni", "Physics", 1100.0, 42.5),
        PartTimeEmployee("EMP-202", "Rohan Deshmukh", "Data Science", 1250.0, 36.0),
        Intern("EMP-301", "Harshal", "AI Research Lab", 20000.0, 0.95),
        Intern("EMP-302", "Ishita Verma", "Cybersecurity", 18000.0, 0.88),
    ]


def generate_payroll_report(employees: list[Employee]) -> None:
    """Iterate polymorphically over mixed Employee objects to print monthly payroll."""
    print("=" * 84)
    print("              UNIVERSITY MONTHLY PAYROLL REPORT (POLYMORPHIC DISPATCH)")
    print("=" * 84)

    total_payroll = 0.0
    category_totals: dict[str, float] = {}

    for emp in employees:
        emp.display_info()
        pay = emp.calculate_salary()
        total_payroll += pay
        role_name = type(emp).__name__
        category_totals[role_name] = round(category_totals.get(role_name, 0.0) + pay, 2)
        print("-" * 84)

    print("PAYROLL SUMMARY BY CATEGORY:")
    for role_name, subtotal in category_totals.items():
        print(f"  - {role_name:<20}: ₹{subtotal:>12,.2f}")
    print("=" * 84)
    print(f"Total Employees Paid       : {len(employees)}")
    print(f"Total Monthly Expenditure  : ₹{total_payroll:,.2f}")
    print("=" * 84)


def main() -> None:
    """Run the University Employee & Payroll System report."""
    roster = build_university_roster()
    generate_payroll_report(roster)


if __name__ == "__main__":
    main()
