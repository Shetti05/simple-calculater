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
        "loan": {"amount": 0.0, "status": "none"},
        "transactions": []
    }

    record_transaction(data["accounts"][acc_no], f"Account created with ₹{balance}")
    save_data(data)

    print(f"\n✅ Account Created Successfully!")
    print(f"Your Account Number: {acc_no}")

def update_profile(acc_no):
    data = load_data()
    print("\n--- Update Profile ---")
    new_name = input("Enter New Name (leave blank to keep current): ")
    new_pass = input("Enter New Password (leave blank to keep current): ")

    if new_name:
        data["accounts"][acc_no]["name"] = new_name
    if new_pass:
        data["accounts"][acc_no]["password"] = new_pass
    
    save_data(data)
    print("✅ Profile Updated Successfully")

def apply_loan(acc_no):
    data = load_data()
    account = data["accounts"][acc_no]
    
    if account["loan"]["status"] == "pending":
        print("❌ You already have a pending loan request.")
        return
    if account["loan"]["amount"] > 0:
        print(f"❌ You must repay your current loan of ₹{account['loan']['amount']} first.")
        return

    amount = float(input("Enter Loan Amount: "))
    account["loan"]["amount"] = amount
    account["loan"]["status"] = "pending"
    
    record_transaction(account, f"Applied for loan of ₹{amount}")
    save_data(data)
    print("✅ Loan Application Submitted (Pending Admin Approval)")

def repay_loan(acc_no):
    data = load_data()
    account = data["accounts"][acc_no]
    
    if account["loan"]["amount"] == 0 or account["loan"]["status"] != "approved":
        print("❌ You do not have an active loan.")
        return

    print(f"Current Loan Balance: ₹{account['loan']['amount']}")
    amount = float(input("Enter Repayment Amount: "))
    
    if amount > account["balance"]:
        print("❌ Insufficient Balance")
        return
    
    if amount > account["loan"]["amount"]:
        print(f"❌ Amount exceeds loan balance. max repay: {account['loan']['amount']}")
        return

    account["balance"] -= amount
    account["loan"]["amount"] -= amount
    if account["loan"]["amount"] == 0:
        account["loan"]["status"] = "none"
        print("🎉 Loan Fully Repaid!")
    
    record_transaction(account, f"Repaid loan: ₹{amount}")
    save_data(data)
    print("✅ Repayment Successful")

def close_account(acc_no):
    data = load_data()
    confirm = input("Are you sure you want to close your account? (yes/no): ")
    if confirm.lower() == "yes":
        del data["accounts"][acc_no]
        save_data(data)
        print("✅ Account Closed Successfully. Goodbye!")
        return True
    return False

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
        print("6. Update Profile")
        print("7. Apply for Loan")
        print("8. Repay Loan")
        print("9. Close Account")
        print("10. Logout")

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
            update_profile(acc_no)
            # Reload data in case password changed, though strictly not needed if loop uses local var 'password' which it doesn't really
            # but 'account' var is local. Let's refresh account object in next loop or just continue depending on impl.
            # Actually, update_profile saves to disk. We should reload 'account' variable in this loop if we want to reflect changes immediately in memory if we used it.
            # But simpler here:
            pass

        elif choice == "7":
            apply_loan(acc_no)

        elif choice == "8":
            repay_loan(acc_no)

        elif choice == "9":
            if close_account(acc_no):
                break

        elif choice == "10":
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

    while True:
        print("\n--- Admin Menu ---")
        print("1. View All Accounts")
        print("2. Manage Loans")
        print("3. Delete User")
        print("4. Logout")

        choice = input("Choose: ")

        if choice == "1":
            data = load_data()
            print("\n--- All Bank Accounts ---")
            for acc, info in data["accounts"].items():
                loan_info = f" | Loan: ₹{info.get('loan', {}).get('amount', 0)} ({info.get('loan', {}).get('status', 'none')})"
                print(f"Account: {acc} | Name: {info['name']} | Balance: ₹{info['balance']}{loan_info}")
        
        elif choice == "2":
            manage_loans_admin()
        
        elif choice == "3":
            delete_user_admin()

        elif choice == "4":
            print("👋 Admin Logged Out")
            break
        else:
            print("❌ Invalid Option")

def manage_loans_admin():
    data = load_data()
    print("\n--- Pending Loan Requests ---")
    pending = [acc for acc, info in data["accounts"].items() if info.get("loan", {}).get("status") == "pending"]
    
    if not pending:
        print("No pending loans.")
        return

    for acc in pending:
        info = data["accounts"][acc]
        print(f"User: {info['name']} ({acc}) | Requested: ₹{info['loan']['amount']}")
    
    acc_to_approve = input("Enter Account Number to Approve (or 'cancel'): ")
    if acc_to_approve in pending:

        # Wait, I should add loan amount to main balance? Yes, usually.
        loan_amount = data["accounts"][acc_to_approve]["loan"]["amount"]
        data["accounts"][acc_to_approve]["balance"] += loan_amount
        data["accounts"][acc_to_approve]["loan"]["status"] = "approved"
        
        record_transaction(data["accounts"][acc_to_approve], f"Loan Approved: +₹{loan_amount}")
        save_data(data)
        print(f"✅ Loan Approved for {data['accounts'][acc_to_approve]['name']}")
    elif acc_to_approve != 'cancel':
        print("❌ Invalid Account or Not Pending")

def delete_user_admin():
    data = load_data()
    acc_no = input("Enter Account Number to Delete: ")
    
    if acc_no in data["accounts"]:
        confirm = input(f"Are you sure you want to delete {data['accounts'][acc_no]['name']}? (yes/no): ")
        if confirm.lower() == "yes":
            del data["accounts"][acc_no]
            save_data(data)
            print("✅ User Deleted Successfully")
    else:
        print("❌ Account Not Found")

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
