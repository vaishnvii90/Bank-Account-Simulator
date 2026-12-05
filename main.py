import csv
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime


# 1. Custom Exception
class InsufficientBalanceError(Exception):
    pass


# 2. Parent Class
class BankAccount:

    def __init__(self, name, account_number, balance):
        self.name = name
        self.account_number = account_number
        self.balance = balance

    # Deposit Money
    def deposit(self, amount):

        if amount <= 0:
            print("Enter a valid amount!")
            return

        self.balance += amount
        self.save_transaction("Deposit", amount)

        print("Money deposited successfully!")

    # Withdraw Money
    def withdraw(self, amount):

        if amount <= 0:
            print("Enter a valid amount!")
            return

        if amount > self.balance:
            raise InsufficientBalanceError("Insufficient Balance!")

        self.balance -= amount
        self.save_transaction("Withdrawal", amount)

        print("Money withdrawn successfully!")

    # Check Balance
    def check_balance(self):
        print("Your Balance is: Rs.", self.balance)

    # Save Transaction in CSV
    def save_transaction(self, transaction_type, amount):

        try:
            with open("transactions.csv", "r") as file:
                file_exists = True

        except FileNotFoundError:
            file_exists = False

        with open("transactions.csv", "a", newline="") as file:

            writer = csv.writer(file)

            if not file_exists:
                writer.writerow([
                    "Date", "Account Number", "Account Type",
                    "Transaction", "Amount", "Balance"
                ])

            writer.writerow([
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                self.account_number,
                type(self).__name__,
                transaction_type,
                amount,
                self.balance
            ])


# 3. Savings Account
class SavingsAccount(BankAccount):

    def add_interest(self):

        interest = self.balance * 0.05
        self.balance += interest

        self.save_transaction("Interest", interest)

        print("Interest Added: Rs.", round(interest, 2))


# 4. Current Account
class CurrentAccount(BankAccount):

    def __init__(self, name, account_number, balance):
        super().__init__(name, account_number, balance)
        self.overdraft_limit = 5000

    def withdraw(self, amount):

        if amount <= 0:
            print("Enter a valid amount!")
            return

        if amount > self.balance + self.overdraft_limit:
            raise InsufficientBalanceError("Overdraft Limit Exceeded!")

        self.balance -= amount
        self.save_transaction("Withdrawal", amount)

        print("Withdrawal successful!")


# 5. Balance Over Time Graph
def balance_graph():

    try:
        with open("transactions.csv", "r") as file:
            reader = csv.DictReader(file)
            rows = list(reader)

        if len(rows) == 0:
            print("No transaction data available.")
            return

        dates = []
        balances = []

        for row in rows:
            dates.append(row["Date"])
            balances.append(float(row["Balance"]))

        plt.plot(dates, balances, marker="o")
        plt.title("Balance Over Time")
        plt.xlabel("Date")
        plt.ylabel("Balance (Rs.)")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()

    except FileNotFoundError:
        print("Transaction file not found!")


# 6. Monthly Deposits vs Withdrawals Graph
def monthly_graph():

    try:
        with open("transactions.csv", "r") as file:
            reader = csv.DictReader(file)
            rows = list(reader)

        if len(rows) == 0:
            print("No transaction data available.")
            return

        monthly_data = {}

        for row in rows:

            month = row["Date"][:7]
            amount = float(row["Amount"])

            if month not in monthly_data:
                monthly_data[month] = [0, 0]

            if row["Transaction"] == "Deposit":
                monthly_data[month][0] += amount

            elif row["Transaction"] == "Withdrawal":
                monthly_data[month][1] += amount

        months = list(monthly_data.keys())

        deposits = [monthly_data[m][0] for m in months]
        withdrawals = [monthly_data[m][1] for m in months]

        x = np.arange(len(months))
        width = 0.35

        plt.bar(x - width/2, deposits, width, label="Deposits")
        plt.bar(x + width/2, withdrawals, width, label="Withdrawals")

        plt.title("Monthly Deposits vs Withdrawals")
        plt.xlabel("Month")
        plt.ylabel("Amount (Rs.)")
        plt.xticks(x, months, rotation=45)
        plt.legend()
        plt.tight_layout()
        plt.show()

    except FileNotFoundError:
        print("Transaction file not found!")


# 7. Detect Unusual Transactions Using NumPy
def detect_outliers():

    try:
        with open("transactions.csv", "r") as file:
            reader = csv.DictReader(file)
            rows = list(reader)

        if len(rows) < 2:
            print("Not enough transactions!")
            return

        amounts = np.array([
            float(row["Amount"]) for row in rows
        ])

        mean = np.mean(amounts)
        std = np.std(amounts)

        print("Average:", round(mean, 2))
        print("Standard Deviation:", round(std, 2))

        print("\nUnusual Transactions:")

        found = False

        for row in rows:

            amount = float(row["Amount"])

            if amount > mean + 2 * std:
                print(row)
                found = True

        if not found:
            print("No unusual transactions found.")

    except FileNotFoundError:
        print("Transaction file not found!")


# 8. Main Program
print("WELCOME TO BANK ACCOUNT SIMULATOR")

name = input("Enter Account Holder Name: ")
account_number = input("Enter Account Number: ")

print("\n1. Savings Account")
print("2. Current Account")

choice = input("Choose Account Type: ")

if choice == "1":
    account = SavingsAccount(name, account_number, 1000)

elif choice == "2":
    account = CurrentAccount(name, account_number, 1000)

else:
    print("Invalid Account Type!")
    exit()


while True:

    print("\n----- BANK MENU -----")
    print("1. Deposit Money")
    print("2. Withdraw Money")
    print("3. Check Balance")
    print("4. Add Interest")
    print("5. Balance Over Time Graph")
    print("6. Monthly Transaction Graph")
    print("7. Detect Unusual Transactions")
    print("8. Exit")

    try:

        option = int(input("Enter Your Choice: "))

        if option == 1:
            amount = float(input("Enter Deposit Amount: "))
            account.deposit(amount)

        elif option == 2:
            amount = float(input("Enter Withdrawal Amount: "))
            account.withdraw(amount)

        elif option == 3:
            account.check_balance()

        elif option == 4:

            if isinstance(account, SavingsAccount):
                account.add_interest()
            else:
                print("Interest is only for Savings Account.")

        elif option == 5:
            balance_graph()

        elif option == 6:
            monthly_graph()

        elif option == 7:
            detect_outliers()

        elif option == 8:
            print("Thank you for using our Bank!")
            break

        else:
            print("Invalid Choice!")

    except InsufficientBalanceError as e:
        print("Error:", e)

    except ValueError:
        print("Please enter a valid number!")
