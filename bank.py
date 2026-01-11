import json
import os
from datetime import datetime

DATA_FILE = "bank_data.json"

# ------------------ Utility Functions ------------------

def load_data():
    if not os.path.exists(DATA_FILE):
        return {"accounts": {}}
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def generate_account_number(data):
    return str(100000 + len(data["accounts"]) + 1)

def record_transaction(account, message):
    account["transactions"].append(
        f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - {message}"
    )

# ------------------ Banking Operations ------------------

def create_account():
    data = load_data()
    name = input("Enter Name: ")
    password = input("Set Password: ")
    balance = float(input("Initial Deposit: "))

    acc_no = generate_account_number(data)

    data["accounts"][acc_no] = {
        "name": name,
        "password": password,
        "balance": balance,
        "transactions": []
    }

    record_transaction(data["accounts"][acc_no], f"Account created with ₹{balance}")
    save_data(data)

    print(f"\n✅ Account Created Successfully!")
    print(f"Your Account Number: {acc_no}")

def customer_login():
    data = load_data()
    acc_no = input("Enter Account Number: ")
    password = input("Enter Password: ")

    account = data["accounts"].get(acc_no)

    if not account or account["password"] != password:
        print("❌ Invalid Login Credentials")
        return

    while True:
        print("\n--- Customer Menu ---")
        print("1. Check Balance")
        print("2. Deposit")
        print("3. Withdraw")
        print("4. Transfer")
        print("5. Transaction History")
        print("6. Logout")

        choice = input("Choose: ")

        if choice == "1":
            print(f"💰 Balance: ₹{account['balance']}")

        elif choice == "2":
            amt = float(input("Enter Amount: "))
            account["balance"] += amt
            record_transaction(account, f"Deposited ₹{amt}")
            save_data(data)
            print("✅ Deposit Successful")

        elif choice == "3":
            amt = float(input("Enter Amount: "))
            if amt > account["balance"]:
                print("❌ Insufficient Balance")
            else:
                account["balance"] -= amt
                record_transaction(account, f"Withdrew ₹{amt}")
                save_data(data)
                print("✅ Withdrawal Successful")

        elif choice == "4":
            to_acc = input("Enter Receiver Account Number: ")
            amt = float(input("Enter Amount: "))

            if to_acc not in data["accounts"]:
                print("❌ Account Not Found")
            elif amt > account["balance"]:
                print("❌ Insufficient Balance")
            else:
                account["balance"] -= amt
                data["accounts"][to_acc]["balance"] += amt
                record_transaction(account, f"Transferred ₹{amt} to {to_acc}")
                record_transaction(data["accounts"][to_acc], f"Received ₹{amt} from {acc_no}")
                save_data(data)
                print("✅ Transfer Successful")

        elif choice == "5":
            print("\n📜 Transaction History:")
            for t in account["transactions"]:
                print(t)

        elif choice == "6":
            print("👋 Logged Out")
            break

        else:
            print("❌ Invalid Option")

# ------------------ Admin Operations ------------------

def admin_login():
    admin_user = "admin"
    admin_pass = "admin123"

    user = input("Admin Username: ")
    pwd = input("Admin Password: ")

    if user != admin_user or pwd != admin_pass:
        print("❌ Invalid Admin Credentials")
        return

    data = load_data()
    print("\n--- All Bank Accounts ---")
    for acc, info in data["accounts"].items():
        print(f"Account: {acc} | Name: {info['name']} | Balance: ₹{info['balance']}")

# ------------------ Main Menu ------------------

def main():
    while True:
        print("\n===== BANKING MANAGEMENT SYSTEM =====")
        print("1. Create Account")
        print("2. Customer Login")
        print("3. Admin Login")
        print("4. Exit")

        choice = input("Choose: ")

        if choice == "1":
            create_account()
        elif choice == "2":
            customer_login()
        elif choice == "3":
            admin_login()
        elif choice == "4":
            print("Thank You for Using the Bank System 🙏")
            break
        else:
            print("❌ Invalid Choice")

if __name__ == "__main__":
    main()
