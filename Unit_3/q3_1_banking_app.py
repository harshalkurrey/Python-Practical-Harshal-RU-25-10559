# Name: Harshal
# Roll Number / ERP: RU-25-10559
# Unit: Unit 3
# Question: Q 3.1 - Multi-Account Banking Application

"""Multi-account CLI banking application demonstrating encapsulation and OOP methods."""

import sys
from datetime import datetime

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


class BankAccount:
    """Represents a bank account with encapsulated balance and class-wide policies."""

    bank_name: str = "RU National Bank"
    total_accounts: int = 0
    interest_rate: float = 4.50

    def __init__(
        self, account_number: str, holder_name: str, initial_balance: float = 0.0
    ) -> None:
        normalized_acc = account_number.strip().upper()
        if not self.validate_account_number(normalized_acc):
            raise ValueError(
                "Invalid account number. Use 6-14 alphanumeric chars with at least one digit (e.g., ACC1001)."
            )
        cleaned_name = holder_name.strip()
        if not cleaned_name:
            raise ValueError("Account holder name cannot be empty.")
        if initial_balance < 0:
            raise ValueError("Initial balance cannot be negative.")

        self._account_number: str = normalized_acc
        self.holder_name: str = cleaned_name
        self.__balance: float = round(float(initial_balance), 2)
        self.transactions: list[str] = []

        BankAccount.total_accounts += 1
        self._log_transaction(f"Account opened with initial balance ₹{self.__balance:,.2f}")

    @property
    def account_number(self) -> str:
        """Return protected account number."""
        return self._account_number

    @property
    def balance(self) -> float:
        """Safely expose private __balance as a read-only property."""
        return self.__balance

    def _log_transaction(self, description: str) -> None:
        """Append a timestamped entry to the account's transaction history."""
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.transactions.append(f"[{stamp}] {description} | Bal: ₹{self.__balance:,.2f}")

    def deposit(self, amount: float, description: str = "Cash Deposit") -> float:
        """Deposit a positive amount and return updated balance."""
        if amount <= 0:
            raise ValueError("Deposit amount must be greater than zero.")
        self.__balance = round(self.__balance + float(amount), 2)
        self._log_transaction(f"{description}: +₹{amount:,.2f}")
        return self.__balance

    def withdraw(self, amount: float, description: str = "Cash Withdrawal") -> float:
        """Withdraw a positive amount with overdraft protection."""
        if amount <= 0:
            raise ValueError("Withdrawal amount must be greater than zero.")
        if amount > self.__balance:
            raise ValueError(
                f"Overdraft denied: requested ₹{amount:,.2f}, available ₹{self.__balance:,.2f}."
            )
        self.__balance = round(self.__balance - float(amount), 2)
        self._log_transaction(f"{description}: -₹{amount:,.2f}")
        return self.__balance

    def transfer(self, target_account: "BankAccount", amount: float) -> None:
        """Transfer funds safely from this account to target_account."""
        if not isinstance(target_account, BankAccount):
            raise TypeError("Target must be a valid BankAccount instance.")
        if target_account is self:
            raise ValueError("Source and destination accounts cannot be the same.")

        self.withdraw(amount, description=f"Transfer Out -> {target_account._account_number}")
        target_account.deposit(amount, description=f"Transfer In <- {self._account_number}")

    @classmethod
    def update_interest_rate(cls, new_rate: float) -> float:
        """Update the bank-wide annual interest rate (%)."""
        if new_rate < 0 or new_rate > 25:
            raise ValueError("Interest rate must be between 0.0% and 25.0%.")
        cls.interest_rate = round(float(new_rate), 2)
        return cls.interest_rate

    @classmethod
    def get_bank_summary(cls) -> str:
        """Return formatted class-level bank policy and account count summary."""
        return (
            f"{cls.bank_name} | Total Accounts: {cls.total_accounts} | "
            f"Annual Interest Rate: {cls.interest_rate:.2f}%"
        )

    @staticmethod
    def validate_account_number(account_number: str) -> bool:
        """Validate that account number is 6-14 alphanumeric chars with >= 1 digit."""
        cleaned = account_number.strip().upper()
        return (
            6 <= len(cleaned) <= 14
            and cleaned.isalnum()
            and any(ch.isdigit() for ch in cleaned)
        )


def read_float(prompt: str) -> float:
    """Read a floating-point number from stdin or raise ValueError."""
    return float(input(prompt).strip())


def select_account(
    accounts: dict[str, BankAccount], prompt: str = "Enter account number: "
) -> BankAccount | None:
    """Look up an account by number (case-insensitive)."""
    acc_no = input(prompt).strip().upper()
    account = accounts.get(acc_no)
    if account is None:
        print(f"Account '{acc_no}' not found.")
    return account


def seed_sample_accounts() -> dict[str, BankAccount]:
    """Create initial sample accounts for immediate testing and demo."""
    acc1 = BankAccount("ACC1001", "Harshal", 15000.00)
    acc2 = BankAccount("ACC1002", "Aarav Sharma", 8500.00)
    return {acc1.account_number: acc1, acc2.account_number: acc2}


def print_menu() -> None:
    """Display interactive banking operations menu."""
    print("\n" + "=" * 60)
    print(f"  {BankAccount.bank_name.upper()} - MULTI-ACCOUNT BANKING")
    print("=" * 60)
    print("  1. Create New Account")
    print("  2. Deposit Funds")
    print("  3. Withdraw Funds (Overdraft Protection)")
    print("  4. Transfer Funds Between Accounts")
    print("  5. View Account Balance & Transaction History")
    print("  6. Update Bank Interest Rate (@classmethod)")
    print("  7. View All Accounts & Bank Summary")
    print("  8. Exit")
    print("=" * 60)


def main() -> None:
    """Run interactive CLI for managing multiple BankAccount instances."""
    accounts = seed_sample_accounts()

    while True:
        print_menu()
        try:
            choice = input("Select an option (1-8): ").strip()
        except EOFError:
            print("\nSession terminated.")
            break

        if choice == "1":
            acc_no = input("Enter new account number (e.g., ACC1003): ").strip().upper()
            if acc_no in accounts:
                print(f"Account '{acc_no}' already exists.")
                continue
            holder = input("Enter account holder name: ").strip()
            try:
                opening = read_float("Enter initial deposit (₹): ")
                new_acc = BankAccount(acc_no, holder, opening)
            except ValueError as err:
                print(f"Account Creation Failed: {err}")
            else:
                accounts[new_acc.account_number] = new_acc
                print(
                    f"Account '{new_acc.account_number}' created for {new_acc.holder_name} "
                    f"with balance ₹{new_acc.balance:,.2f}."
                )

        elif choice == "2":
            acc = select_account(accounts)
            if acc is None:
                continue
            try:
                amount = read_float("Enter deposit amount (₹): ")
                new_bal = acc.deposit(amount)
            except ValueError as err:
                print(f"Deposit Failed: {err}")
            else:
                print(f"Deposit successful! New balance for {acc.account_number}: ₹{new_bal:,.2f}")

        elif choice == "3":
            acc = select_account(accounts)
            if acc is None:
                continue
            try:
                amount = read_float("Enter withdrawal amount (₹): ")
                new_bal = acc.withdraw(amount)
            except ValueError as err:
                print(f"Withdrawal Failed: {err}")
            else:
                print(f"Withdrawal successful! New balance for {acc.account_number}: ₹{new_bal:,.2f}")

        elif choice == "4":
            src = select_account(accounts, "Enter source account number: ")
            if src is None:
                continue
            dst = select_account(accounts, "Enter target account number: ")
            if dst is None:
                continue
            try:
                amount = read_float("Enter transfer amount (₹): ")
                src.transfer(dst, amount)
            except (ValueError, TypeError) as err:
                print(f"Transfer Failed: {err}")
            else:
                print(
                    f"Transferred ₹{amount:,.2f} from {src.account_number} to {dst.account_number}.\n"
                    f"  {src.account_number} Balance: ₹{src.balance:,.2f}\n"
                    f"  {dst.account_number} Balance: ₹{dst.balance:,.2f}"
                )

        elif choice == "5":
            acc = select_account(accounts)
            if acc is None:
                continue
            projected_interest = round(acc.balance * (BankAccount.interest_rate / 100.0), 2)
            print(f"\nAccount Number : {acc.account_number} (protected _account_number)")
            print(f"Holder Name    : {acc.holder_name}")
            print(f"Balance        : ₹{acc.balance:,.2f} (encapsulated __balance)")
            print(
                f"Annual Interest: ₹{projected_interest:,.2f} "
                f"@ {BankAccount.interest_rate:.2f}% p.a."
            )
            print("Transaction History:")
            for entry in acc.transactions:
                print(f"  - {entry}")

        elif choice == "6":
            try:
                rate = read_float("Enter new bank interest rate (%): ")
                updated = BankAccount.update_interest_rate(rate)
            except ValueError as err:
                print(f"Interest Update Failed: {err}")
            else:
                print(f"Bank-wide interest rate updated to {updated:.2f}%.")

        elif choice == "7":
            print("\n" + BankAccount.get_bank_summary())
            print("-" * 60)
            print(f"{'Account No':<14} {'Holder Name':<26} {'Balance (₹)':>18}")
            print("-" * 60)
            for acc in accounts.values():
                print(f"{acc.account_number:<14} {acc.holder_name:<26} {acc.balance:>18,.2f}")
            print("-" * 60)

        elif choice == "8":
            print("Thank you for banking with RU National Bank. Goodbye!")
            break
        else:
            print("Invalid option! Please enter a number between 1 and 8.")


if __name__ == "__main__":
    main()
