# Name: Harshal
# Roll Number / ERP: RU-25-10559
# Unit: Unit 2
# Question: Q 2.3 - Fault-Tolerant Scientific Calculator & Logger

"""Fault-tolerant modular scientific calculator with custom exceptions and audit logging."""

import math
import sys
from datetime import datetime

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


class NegativeSqrtError(Exception):
    """Raised when a square root is requested for a negative real number."""


def parse_float(prompt: str) -> float:
    """Convert user input into a finite float or raise ValueError."""
    raw = input(prompt).strip()
    value = float(raw)
    if math.isnan(value) or math.isinf(value):
        raise ValueError("Input must be a finite real number.")
    return value


def perform_arithmetic() -> tuple[str, float]:
    """Execute basic arithmetic (+, -, *, /) with ZeroDivisionError protection."""
    op = input("Choose operator (+, -, *, /): ").strip()
    a = parse_float("Enter first number: ")
    b = parse_float("Enter second number: ")

    if op == "+":
        result = a + b
    elif op == "-":
        result = a - b
    elif op == "*":
        result = a * b
    elif op == "/":
        if b == 0:
            raise ZeroDivisionError("Cannot divide by zero.")
        result = a / b
    else:
        raise ValueError(f"Unsupported operator '{op}'. Use +, -, *, or /.")

    if math.isinf(result):
        raise OverflowError("Arithmetic result exceeded floating-point limits.")
    return f"{a} {op} {b}", result


def perform_power() -> tuple[str, float]:
    """Compute base raised to exponent using math.pow with OverflowError handling."""
    base = parse_float("Enter base (x): ")
    exponent = parse_float("Enter exponent (y): ")
    if base < 0 and not exponent.is_integer():
        raise ValueError("Negative base with fractional exponent is not real.")
    result = math.pow(base, exponent)
    if math.isinf(result):
        raise OverflowError("Power result overflowed IEEE 754 float range.")
    return f"pow({base}, {exponent})", result


def perform_sqrt() -> tuple[str, float]:
    """Compute square root and raise NegativeSqrtError if input is negative."""
    num = parse_float("Enter number for sqrt(x): ")
    if num < 0:
        raise NegativeSqrtError(f"Square root undefined in reals for negative value {num}.")
    return f"sqrt({num})", math.sqrt(num)


def perform_logarithm() -> tuple[str, float]:
    """Compute natural log (ln) or base-10 log (log10)."""
    mode = input("Log mode ('ln' for natural log, 'log10' for base-10): ").strip().lower()
    num = parse_float("Enter positive value (x > 0): ")
    if num <= 0:
        raise ValueError("Logarithm input must be strictly positive (x > 0).")

    if mode == "ln":
        return f"ln({num})", math.log(num)
    if mode == "log10":
        return f"log10({num})", math.log10(num)
    raise ValueError(f"Unknown logarithm mode '{mode}'. Choose 'ln' or 'log10'.")


def perform_trigonometry() -> tuple[str, float]:
    """Compute sin, cos, or tan for an angle given in degrees."""
    func = input("Trig function (sin, cos, tan): ").strip().lower()
    angle_deg = parse_float("Enter angle in degrees: ")
    angle_rad = math.radians(angle_deg)

    if func == "sin":
        return f"sin({angle_deg}°)", round(math.sin(angle_rad), 10)
    if func == "cos":
        return f"cos({angle_deg}°)", round(math.cos(angle_rad), 10)
    if func == "tan":
        cos_val = math.cos(angle_rad)
        if abs(cos_val) < 1e-12:
            raise ZeroDivisionError(f"tan({angle_deg}°) is undefined (cos is 0).")
        return f"tan({angle_deg}°)", round(math.tan(angle_rad), 10)
    raise ValueError(f"Unsupported trig function '{func}'. Use sin, cos, or tan.")


def display_history(history: list[dict[str, object]]) -> None:
    """Display all successful logged calculations from memory."""
    if not history:
        print("Calculation history is empty.")
        return

    print("\n" + "-" * 68)
    print(f"{'ID':<5} {'Timestamp':<20} {'Expression':<24} {'Result':>15}")
    print("-" * 68)
    for item in history:
        print(
            f"{int(item['id']):<5d} {str(item['timestamp']):<20} "
            f"{str(item['expression']):<24} {float(item['result']):>15.6g}"
        )
    print("-" * 68)


def print_menu() -> None:
    """Print calculator options."""
    print("\n=== FAULT-TOLERANT SCIENTIFIC CALCULATOR (UNIT 2 - Q2.3) ===")
    print("  1. Basic Arithmetic (+, -, *, /)")
    print("  2. Power (x^y)")
    print("  3. Square Root (sqrt)")
    print("  4. Logarithm (ln / log10)")
    print("  5. Trigonometry (sin / cos / tan in degrees)")
    print("  6. View Valid Calculation History")
    print("  7. Exit")


def main() -> None:
    """Run calculator loop using full try-except-else-finally blocks."""
    history: list[dict[str, object]] = []
    op_counter = 0

    handlers = {
        "1": perform_arithmetic,
        "2": perform_power,
        "3": perform_sqrt,
        "4": perform_logarithm,
        "5": perform_trigonometry,
    }

    while True:
        print_menu()
        try:
            choice = input("Select operation (1-7): ").strip()
        except EOFError:
            print("\nInput stream closed. Exiting calculator.")
            break

        if choice == "6":
            display_history(history)
            continue
        if choice == "7":
            print(f"Exiting calculator. Total valid calculations logged: {len(history)}.")
            break
        if choice not in handlers:
            print("Invalid menu choice. Please enter a number from 1 to 7.")
            continue

        op_counter += 1
        audit_status = "UNKNOWN"
        expression = ""
        result = 0.0

        try:
            expression, result = handlers[choice]()
        except NegativeSqrtError as err:
            audit_status = f"FAILED [NegativeSqrtError]: {err}"
            print(f"Math Domain Error: {err}")
        except ZeroDivisionError as err:
            audit_status = f"FAILED [ZeroDivisionError]: {err}"
            print(f"Division Error: {err}")
        except OverflowError as err:
            audit_status = f"FAILED [OverflowError]: {err}"
            print(f"Overflow Error: {err}")
        except ValueError as err:
            audit_status = f"FAILED [ValueError]: {err}"
            print(f"Input / Domain Error: {err}")
        else:
            audit_status = "SUCCESS"
            record = {
                "id": len(history) + 1,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "expression": expression,
                "result": result,
            }
            history.append(record)
            print(f"Result: {expression} = {result:.6g}")
        finally:
            print(
                f"[AUDIT] Attempt #{op_counter} | Status: {audit_status} | "
                f"Stored History Entries: {len(history)}"
            )


if __name__ == "__main__":
    main()
