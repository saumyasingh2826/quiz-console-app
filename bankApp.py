from datetime import datetime
from typing import Optional


# ==========================================
# BANK ACCOUNT CLASS
# ==========================================

class BankAccount:

    def __init__(self, account_number: int, account_holder: str):
        self.__account_number = account_number
        self.__account_holder = account_holder
        self.__balance = 0.0
        self.__transactions = []

    # Get account number
    @property
    def account_number(self):
        return self.__account_number

    # Get account holder
    @property
    def account_holder(self):
        return self.__account_holder

    # Get balance
    @property
    def balance(self):
        return self.__balance

    # Record transaction
    def record_transaction(self, transaction_type: str, amount: float):
        transaction = {
            "type": transaction_type,
            "amount": amount,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "balance": self.__balance
        }

        self.__transactions.append(transaction)

    # Deposit money
    def deposit(self, amount: float):

        if amount <= 0:
            print("Invalid deposit amount.")
            return False

        self.__balance += amount
        self.record_transaction("Deposit", amount)

        print(f"Rs. {amount:.2f} deposited successfully!")
        return True

    # Withdraw money
    def withdraw(self, amount: float):

        if amount <= 0:
            print("Invalid withdrawal amount.")
            return False

        if amount > self.__balance:
            print("Insufficient balance.")
            return False

        self.__balance -= amount
        self.record_transaction("Withdrawal", amount)

        print(f"Rs. {amount:.2f} withdrawn successfully!")
        return True

    # Transfer money
    def transfer(self, receiver, amount: float):

        if amount <= 0:
            print("Invalid transfer amount.")
            return False

        if amount > self.__balance:
            print("Insufficient balance.")
            return False

        self.__balance -= amount
        receiver.__balance += amount

        self.record_transaction("Transfer Sent", amount)
        receiver.record_transaction("Transfer Received", amount)

        print("Money transferred successfully!")
        return True

    # Transaction history
    def show_transactions(self):

        if not self.__transactions:
            print("No transactions available.")
            return

        print("\n========== TRANSACTION HISTORY ==========")

        for transaction in self.__transactions:
            print(f"""
Type: {transaction['type']}
Amount: Rs. {transaction['amount']:.2f}
Date: {transaction['date']}
Balance: Rs. {transaction['balance']:.2f}
------------------------------------------
""")

    # Account details
    def display_account(self):

        print("\n========== ACCOUNT DETAILS ==========")
        print(f"Account Number : {self.__account_number}")
        print(f"Account Holder : {self.__account_holder}")
        print(f"Balance        : Rs. {self.__balance:.2f}")
        print("======================================")


# ==========================================
# BANK MANAGEMENT CLASS
# ==========================================

class Bank:

    def __init__(self):
        self.accounts = {}

    # Create account
    def create_account(self):

        try:
            account_number = int(input("Enter account number: "))

            if account_number <= 0:
                print("Account number must be positive.")
                return

            if account_number in self.accounts:
                print("Account already exists.")
                return

            account_holder = input("Enter account holder name: ").strip()

            if not account_holder:
                print("Name cannot be empty.")
                return

            account = BankAccount(account_number, account_holder)

            self.accounts[account_number] = account

            print("Account created successfully!")

        except ValueError:
            print("Please enter a valid account number.")

    # Find account
    def find_account(self, account_number: int) -> Optional[BankAccount]:

        return self.accounts.get(account_number)

    # Deposit
    def deposit_money(self):

        try:
            number = int(input("Enter account number: "))

            account = self.find_account(number)

            if account is None:
                print("Account not found.")
                return

            amount = float(input("Enter deposit amount: "))

            account.deposit(amount)

        except ValueError:
            print("Please enter a valid number.")

    # Withdraw
    def withdraw_money(self):

        try:
            number = int(input("Enter account number: "))

            account = self.find_account(number)

            if account is None:
                print("Account not found.")
                return

            amount = float(input("Enter withdrawal amount: "))

            account.withdraw(amount)

        except ValueError:
            print("Please enter a valid number.")

    # Transfer
    def transfer_money(self):

        try:
            sender_number = int(input("Enter sender account number: "))
            receiver_number = int(input("Enter receiver account number: "))

            sender = self.find_account(sender_number)
            receiver = self.find_account(receiver_number)

            if sender is None or receiver is None:
                print("One or both accounts do not exist.")
                return

            if sender_number == receiver_number:
                print("Cannot transfer to the same account.")
                return

            amount = float(input("Enter transfer amount: "))

            sender.transfer(receiver, amount)

        except ValueError:
            print("Please enter valid numbers.")

    # Check balance
    def check_balance(self):

        try:
            number = int(input("Enter account number: "))

            account = self.find_account(number)

            if account is None:
                print("Account not found.")
            else:
                account.display_account()

        except ValueError:
            print("Invalid account number.")

    # Display all accounts
    def display_all_accounts(self):

        if not self.accounts:
            print("No accounts available.")
            return

        for account in self.accounts.values():
            account.display_account()

    # Show transaction history
    def transaction_history(self):

        try:
            number = int(input("Enter account number: "))

            account = self.find_account(number)

            if account is None:
                print("Account not found.")
            else:
                account.show_transactions()

        except ValueError:
            print("Invalid account number.")


# ==========================================
# MAIN APPLICATION
# ==========================================

def main():

    bank = Bank()

    while True:

        print("""
========================================
          PYTHON BANKING SYSTEM
========================================

1. Create Account
2. Deposit Money
3. Withdraw Money
4. Check Balance
5. View All Accounts
6. Transfer Money
7. Transaction History
8. Exit

========================================
""")

        choice = input("Enter your choice: ").strip()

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
            print("Thank you for using Python Banking System!")
            break

        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()