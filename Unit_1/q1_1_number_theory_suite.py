# Name: Harshal
# Roll Number / ERP: RU-25-10559
# Unit: Unit 1
# Question: Q 1.1 - Menu-Driven Number Theory & Pattern Suite

"""Menu-driven console application for number theory and pattern generation."""

import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def read_int(prompt: str, min_val: int | None = None, max_val: int | None = None) -> int:
    """Read and validate an integer from standard input using explicit int() casting."""
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
        except ValueError:
            print("Invalid input: please enter a valid integer.")
            continue

        if min_val is not None and value < min_val:
            print(f"Invalid input: value must be at least {min_val}.")
            continue
        if max_val is not None and value > max_val:
            print(f"Invalid input: value must be at most {max_val}.")
            continue
        return value


def is_prime(n: int) -> bool:
    """Return True if integer n is prime, else False."""
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    limit = int(n ** 0.5) + 1
    for divisor in range(3, limit, 2):
        if n % divisor == 0:
            return False
    return True


def prime_factorization(n: int) -> list[int]:
    """Return the list of prime factors of n (for n >= 2)."""
    factors: list[int] = []
    remaining = n

    while remaining % 2 == 0:
        factors.append(2)
        remaining //= 2

    divisor = 3
    while divisor * divisor <= remaining:
        while remaining % divisor == 0:
            factors.append(divisor)
            remaining //= divisor
        divisor += 2

    if remaining > 1:
        factors.append(remaining)
    return factors


def handle_prime_suite() -> None:
    """Run prime check and prime factorization for a user-supplied integer."""
    num = read_int("Enter a positive integer (>= 1): ", min_val=1)
    if num == 1:
        print("1 is neither prime nor composite, and has no prime factors.")
        return

    prime_status = is_prime(num)
    factors = prime_factorization(num)
    factor_expr = " x ".join(str(f) for f in factors)

    print(f"Prime Check      : {num} is {'a PRIME' if prime_status else 'a COMPOSITE'} number.")
    print(f"Prime Factors    : {factors}")
    print(f"Factorization    : {num} = {factor_expr}")


def check_armstrong(n: int) -> tuple[bool, int]:
    """Check whether non-negative integer n is an Armstrong number."""
    digits_count = len(str(n))
    temp = n
    armstrong_sum = 0
    while temp > 0:
        digit = temp % 10
        armstrong_sum += digit ** digits_count
        temp //= 10
    if n == 0:
        armstrong_sum = 0
    return armstrong_sum == n, armstrong_sum


def check_palindrome(n: int) -> tuple[bool, int]:
    """Check whether non-negative integer n is a numeric palindrome."""
    temp = n
    reversed_num = 0
    while temp > 0:
        digit = temp % 10
        reversed_num = reversed_num * 10 + digit
        temp //= 10
    return reversed_num == n, reversed_num


def handle_armstrong_palindrome() -> None:
    """Verify Armstrong and Palindrome properties for a non-negative integer."""
    num = read_int("Enter a non-negative integer (>= 0): ", min_val=0)
    is_arm, arm_sum = check_armstrong(num)
    is_pal, rev_num = check_palindrome(num)

    print(f"Digit Power Sum  : {arm_sum} -> {'Armstrong' if is_arm else 'Not Armstrong'}")
    print(f"Reversed Number  : {rev_num} -> {'Palindrome' if is_pal else 'Not Palindrome'}")


def compute_gcd(a: int, b: int) -> int:
    """Compute Greatest Common Divisor using Euclidean algorithm with %."""
    x = abs(a)
    y = abs(b)
    while y != 0:
        remainder = x % y
        x = y
        y = remainder
    return x


def handle_gcd_lcm() -> None:
    """Calculate GCD and LCM of two integers using arithmetic operators."""
    first = read_int("Enter first integer: ")
    second = read_int("Enter second integer: ")

    if first == 0 and second == 0:
        print("GCD(0, 0) is undefined and LCM(0, 0) is 0.")
        return

    gcd_val = compute_gcd(first, second)
    lcm_val = abs(first * second) // gcd_val
    print(f"GCD({first}, {second}) = {gcd_val}")
    print(f"LCM({first}, {second}) = {lcm_val}")


def handle_numeric_pyramid() -> None:
    """Print a centered numeric pyramid pattern using nested for loops."""
    rows = read_int("Enter number of pyramid rows (1 to 15): ", min_val=1, max_val=15)
    print(f"\nNumeric Pyramid ({rows} rows):")
    for row in range(1, rows + 1):
        for _ in range(rows - row):
            print("  ", end="")
        for num in range(1, row + 1):
            print(f"{num} ", end="")
        for num in range(row - 1, 0, -1):
            print(f"{num} ", end="")
        print()


def parse_menu_choice(raw_choice: str) -> int:
    """Parse letter or numeric menu choice into an integer menu ID."""
    cleaned = raw_choice.strip().lower()
    letter_map = {"a": "1", "b": "2", "c": "3", "d": "4", "e": "5", "f": "6", "q": "6"}
    normalized = letter_map.get(cleaned, cleaned)
    return int(normalized)


def print_menu() -> None:
    """Display the main CLI menu."""
    print("\n" + "=" * 54)
    print("  NUMBER THEORY & PATTERN SUITE (UNIT 1 - Q1.1)")
    print("=" * 54)
    print("  1 (a). Prime Check & Prime Factorization")
    print("  2 (b). Armstrong Number & Palindrome Verification")
    print("  3 (c). GCD & LCM Calculation")
    print("  4 (d). Nested-Loop Numeric Pyramid Pattern")
    print("  5 (e). Future Analytics Module (Placeholder)")
    print("  6 (f). Exit")
    print("=" * 54)


def main() -> None:
    """Run the menu-driven loop demonstrating continue, pass, and break."""
    while True:
        print_menu()
        try:
            raw_choice = input("Enter choice (1-6 or a-f): ")
        except EOFError:
            print("\nInput stream closed. Exiting suite.")
            break

        try:
            choice = parse_menu_choice(raw_choice)
        except ValueError:
            print("Invalid choice! Please enter a valid option (1-6 or a-f).")
            continue

        if choice < 1 or choice > 6:
            print("Choice out of range! Select between 1 and 6.")
            continue

        if choice == 1:
            handle_prime_suite()
        elif choice == 2:
            handle_armstrong_palindrome()
        elif choice == 3:
            handle_gcd_lcm()
        elif choice == 4:
            handle_numeric_pyramid()
        elif choice == 5:
            # Reserved for future enhancement
            pass
            print("Option 5 is reserved as a placeholder for a future module.")
        elif choice == 6:
            print("Thank you for using the Number Theory & Pattern Suite. Goodbye!")
            break
        else:
            continue


if __name__ == "__main__":
    main()
