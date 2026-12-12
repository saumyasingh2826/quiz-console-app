from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
import json
from typing import Optional


MONEY_QUANTUM = Decimal("0.01")
MAX_BALANCE = Decimal("9999999999999999.99")
DATA_FILE = Path(__file__).with_name("bank_data.json")


class BankAccount:
    def __init__(self, account_number: int, account_holder: str, balance: Decimal = Decimal("0.00"),
                 transactions: Optional[list[dict]] = None, status: str = "Active"):
        if account_number <= 0:
            raise ValueError("Account number must be positive")
        if not account_holder or not account_holder.strip():
            raise ValueError("Account holder name cannot be empty")
        if not isinstance(balance, Decimal):
            balance = Decimal(str(balance))
        if not balance.is_finite():
            raise ValueError("Balance must be finite")
        try:
            balance = balance.quantize(MONEY_QUANTUM, rounding=ROUND_HALF_UP)
        except InvalidOperation as error:
            raise ValueError("Balance is outside the allowed range") from error
        if balance < 0 or balance > MAX_BALANCE:
            raise ValueError("Balance is outside the allowed range")
        if status not in ("Active", "Closed"):
            raise ValueError("Invalid account status")
        self.__account_number = account_number
        self.__account_holder = account_holder.strip()
        self.__balance = balance
        self.__transactions = transactions or []
        self.__status = status

    @property
    def account_number(self) -> int:
        return self.__account_number

    @property
    def account_holder(self) -> str:
        return self.__account_holder

    @property
    def balance(self) -> Decimal:
        return self.__balance

    @property
    def status(self) -> str:
        return self.__status

    def close(self) -> bool:
        if self.__status == "Closed":
            print("This account is already closed.")
            return False
        if self.__balance != 0:
            print("Account cannot be closed until the balance is zero.")
            return False
        self.__status = "Closed"
        print("Account closed successfully.")
        return True

    def record_transaction(self, transaction_type: str, amount: Decimal,
                           note: str = "") -> None:
        transaction = {
            "type": transaction_type,
            "amount": str(amount.quantize(MONEY_QUANTUM)),
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "balance": str(self.__balance),
            "note": note,
        }
        self.__transactions.append(transaction)

    def ensure_active(self) -> bool:
        if self.__status != "Active":
            print("This account is closed.")
            return False
        return True

    def deposit(self, amount: Decimal) -> bool:
        if not self.ensure_active():
            return False
        try:
            if not isinstance(amount, Decimal):
                amount = Decimal(str(amount))
            if not amount.is_finite():
                raise InvalidOperation
            amount = amount.quantize(MONEY_QUANTUM, rounding=ROUND_HALF_UP)
        except (InvalidOperation, ValueError):
            print("Invalid deposit amount.")
            return False
        if amount <= 0:
            print("Invalid deposit amount.")
            return False
        if self.__balance + amount > MAX_BALANCE:
            print("Deposit exceeds the maximum account balance.")
            return False
        self.__balance = (self.__balance + amount).quantize(MONEY_QUANTUM)
        self.record_transaction("Deposit", amount)
        print(f"Rs. {amount:.2f} deposited successfully!")
        return True

    def withdraw(self, amount: Decimal) -> bool:
        if not self.ensure_active():
            return False
        try:
            if not isinstance(amount, Decimal):
                amount = Decimal(str(amount))
            if not amount.is_finite():
                raise InvalidOperation
            amount = amount.quantize(MONEY_QUANTUM, rounding=ROUND_HALF_UP)
        except (InvalidOperation, ValueError):
            print("Invalid withdrawal amount.")
            return False
        if amount <= 0:
            print("Invalid withdrawal amount.")
            return False
        if amount > self.__balance:
            print("Insufficient balance.")
            return False
        self.__balance = (self.__balance - amount).quantize(MONEY_QUANTUM)
        self.record_transaction("Withdrawal", amount)
        print(f"Rs. {amount:.2f} withdrawn successfully!")
        return True

    def transfer(self, receiver: "BankAccount", amount: Decimal) -> bool:
        if not self.ensure_active() or not receiver.ensure_active():
            return False
        try:
            if not isinstance(amount, Decimal):
                amount = Decimal(str(amount))
            if not amount.is_finite():
                raise InvalidOperation
            amount = amount.quantize(MONEY_QUANTUM, rounding=ROUND_HALF_UP)
        except (InvalidOperation, ValueError):
            print("Invalid transfer amount.")
            return False
        if amount <= 0:
            print("Invalid transfer amount.")
            return False
        if receiver is self:
            print("Cannot transfer to the same account.")
            return False
        if amount > self.__balance:
            print("Insufficient balance.")
            return False
        if receiver.__balance + amount > MAX_BALANCE:
            print("Receiver exceeds the maximum account balance.")
            return False
        self.__balance = (self.__balance - amount).quantize(MONEY_QUANTUM)
        receiver.__balance = (receiver.__balance + amount).quantize(MONEY_QUANTUM)
        reference = f"{datetime.now().strftime('%Y%m%d%H%M%S')}-{receiver.account_number}"
        self.record_transaction("Transfer Sent", amount, f"To account {receiver.account_number}; Ref {reference}")
        receiver.record_transaction("Transfer Received", amount, f"From account {self.account_number}; Ref {reference}")
        print(f"Rs. {amount:.2f} transferred successfully. Reference: {reference}")
        return True

    def show_transactions(self) -> None:
        if not self.__transactions:
            print("No transactions available.")
            return
        print("\nTRANSACTION HISTORY")
        print("=" * 78)
        for transaction in reversed(self.__transactions):
            note = transaction.get("note", "")
            print(f"{transaction['date']} | {transaction['type']:<18} | "
                  f"Rs. {Decimal(transaction['amount']):>10.2f} | "
                  f"Balance Rs. {Decimal(transaction['balance']):>10.2f}")
            if note:
                print(f"  Note: {note}")
        print("=" * 78)

    def display_account(self) -> None:
        print("-" * 45)
        print(f"Account Number : {self.__account_number}")
        print(f"Account Holder : {self.__account_holder}")
        print(f"Balance        : Rs. {self.__balance:.2f}")
        print(f"Status         : {self.__status}")

    def to_dict(self) -> dict:
        return {
            "account_number": self.__account_number,
            "account_holder": self.__account_holder,
            "balance": str(self.__balance),
            "transactions": self.__transactions,
            "status": self.__status,
        }


class Bank:
    def __init__(self, data_file: Path = DATA_FILE):
        self.accounts: dict[int, BankAccount] = {}
        self.data_file = data_file
        self.load()

    def save(self) -> bool:
        try:
            payload = {
                "accounts": [account.to_dict() for account in self.accounts.values()]
            }
            self.data_file.parent.mkdir(parents=True, exist_ok=True)
            temporary_file = self.data_file.with_suffix(".tmp")
            temporary_file.write_text(json.dumps(payload, indent=2), encoding="utf-8")
            temporary_file.replace(self.data_file)
            return True
        except (OSError, TypeError, ValueError) as error:
            print(f"Unable to save data: {error}")
            return False

    def load(self) -> None:
        if not self.data_file.exists():
            return
        try:
            payload = json.loads(self.data_file.read_text(encoding="utf-8"))
            if not isinstance(payload, dict) or not isinstance(payload.get("accounts"), list):
                raise ValueError("invalid data structure")
            loaded_accounts = {}
            for record in payload["accounts"]:
                if not isinstance(record, dict):
                    raise ValueError("invalid account record")
                account_number = int(record["account_number"])
                account_holder = str(record["account_holder"]).strip()
                balance = Decimal(str(record["balance"]))
                transactions = record.get("transactions", [])
                status = record.get("status", "Active")
                if account_number <= 0 or not account_holder:
                    raise ValueError("invalid account details")
                if not isinstance(transactions, list):
                    raise ValueError("invalid transaction history")
                for transaction in transactions:
                    if not isinstance(transaction, dict):
                        raise ValueError("invalid transaction record")
                    for key in ("type", "amount", "date", "balance"):
                        if key not in transaction:
                            raise ValueError("invalid transaction record")
                    transaction_amount = Decimal(str(transaction["amount"]))
                    transaction_balance = Decimal(str(transaction["balance"]))
                    if not transaction_amount.is_finite() or not transaction_balance.is_finite():
                        raise ValueError("invalid transaction amount")
                account = BankAccount(
                    account_number,
                    account_holder,
                    balance,
                    transactions,
                    status,
                )
                if account.account_number in loaded_accounts:
                    raise ValueError("duplicate account number")
                loaded_accounts[account.account_number] = account
            self.accounts = loaded_accounts
        except (json.JSONDecodeError, KeyError, InvalidOperation, OSError, ValueError) as error:
            print(f"Could not load saved accounts: {error}")

    def prompt_account_number(self, prompt: str = "Enter account number") -> Optional[BankAccount]:
        value = input(f"{prompt}: ").strip()
        try:
            number = int(value)
        except ValueError:
            print("Please enter a valid account number.")
            return None
        account = self.find_account(number)
        if account is None:
            print("Account not found.")
        return account

    def prompt_amount(self, prompt: str, allow_zero: bool = False) -> Optional[Decimal]:
        value = input(f"{prompt}: ").strip()
        try:
            amount = Decimal(value)
        except (InvalidOperation, ValueError):
            print("Please enter a valid amount.")
            return None
        if not amount.is_finite():
            print("Please enter a valid amount.")
            return None
        try:
            amount = amount.quantize(MONEY_QUANTUM, rounding=ROUND_HALF_UP)
        except InvalidOperation:
            print("Please enter a valid amount.")
            return None
        if amount < 0 or (amount == 0 and not allow_zero):
            print("Amount must be greater than zero.")
            return None
        if amount > MAX_BALANCE:
            print("Amount exceeds the maximum allowed balance.")
            return None
        return amount

    def create_account(self) -> None:
        account_holder = input("Enter account holder name: ").strip()
        if not account_holder:
            print("Name cannot be empty.")
            return
        if len(account_holder) > 100:
            print("Name is too long.")
            return
        while True:
            value = input("Enter account number or press Enter for automatic number: ").strip()
            if not value:
                number = 100001
                while number in self.accounts:
                    number += 1
                break
            try:
                number = int(value)
                if number <= 0:
                    raise ValueError
                break
            except ValueError:
                print("Account number must be a positive integer.")
        if number in self.accounts:
            print("Account already exists.")
            return
        opening_balance = self.prompt_amount("Enter opening balance", allow_zero=True)
        if opening_balance is None:
            return
        account = BankAccount(number, account_holder)
        if opening_balance > 0:
            account.deposit(opening_balance)
        self.accounts[number] = account
        if self.save():
            print(f"Account created successfully. Account Number: {number}")

    def find_account(self, account_number: int) -> Optional[BankAccount]:
        return self.accounts.get(account_number)

    def deposit_money(self) -> None:
        account = self.prompt_account_number()
        if account is None:
            return
        amount = self.prompt_amount("Enter deposit amount")
        if amount is not None and account.deposit(amount):
            self.save()

    def withdraw_money(self) -> None:
        account = self.prompt_account_number()
        if account is None:
            return
        amount = self.prompt_amount("Enter withdrawal amount")
        if amount is not None and account.withdraw(amount):
            self.save()

    def transfer_money(self) -> None:
        sender = self.prompt_account_number("Enter sender account number")
        if sender is None:
            return
        receiver = self.prompt_account_number("Enter receiver account number")
        if receiver is None:
            return
        amount = self.prompt_amount("Enter transfer amount")
        if amount is not None and sender.transfer(receiver, amount):
            self.save()

    def check_balance(self) -> None:
        account = self.prompt_account_number()
        if account is not None:
            print()
            account.display_account()

    def display_all_accounts(self) -> None:
        if not self.accounts:
            print("No accounts available.")
            return
        query = input("Filter by holder name (press Enter for all): ").strip().lower()
        shown = 0
        for account in sorted(self.accounts.values(), key=lambda item: item.account_number):
            if not query or query in account.account_holder.lower():
                account.display_account()
                shown += 1
        if shown == 0:
            print("No accounts matched the filter.")
        else:
            print("-" * 45)
            print(f"Accounts displayed: {shown}")

    def transaction_history(self) -> None:
        account = self.prompt_account_number()
        if account is not None:
            account.show_transactions()

    def close_account(self) -> None:
        account = self.prompt_account_number("Enter account number to close")
        if account is None:
            return
        confirmation = input("Type YES to confirm account closure: ").strip().upper()
        if confirmation != "YES":
            print("Account closure cancelled.")
            return
        if account.close():
            self.save()

    def banking_summary(self) -> None:
        active = [account for account in self.accounts.values() if account.status == "Active"]
        total = sum((account.balance for account in active), Decimal("0.00"))
        print("\nBANK SUMMARY")
        print("=" * 45)
        print(f"Total accounts : {len(self.accounts)}")
        print(f"Active accounts: {len(active)}")
        print(f"Closed accounts: {len(self.accounts) - len(active)}")
        print(f"Total balance  : Rs. {total:.2f}")
        print("=" * 45)


def main() -> None:
    bank = Bank()
    while True:
        try:
            print("""
========================================
          PYTHON BANKING SYSTEM
========================================
1. Create Account
2. Deposit Money
3. Withdraw Money
4. Check Balance
5. View Accounts
6. Transfer Money
7. Transaction History
8. Close Account
9. Bank Summary
10. Exit
========================================
""")
            choice = input("Enter your choice: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting Python Banking System.")
            break
        try:
            if choice == "1":
                bank.create_account()
            elif choice == "2":
                bank.deposit_money()
            elif choice == "3":
                bank.withdraw_money()
            elif choice == "4":
                bank.check_balance()
            elif choice == "5":
                bank.display_all_accounts()
            elif choice == "6":
                bank.transfer_money()
            elif choice == "7":
                bank.transaction_history()
            elif choice == "8":
                bank.close_account()
            elif choice == "9":
                bank.banking_summary()
            elif choice == "10":
                print("Thank you for using Python Banking System!")
                break
            else:
                print("Invalid choice. Please try again.")
        except (EOFError, KeyboardInterrupt):
            print("\nExiting Python Banking System.")
            break


if __name__ == "__main__":
    main()
