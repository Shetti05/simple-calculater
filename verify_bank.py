import unittest
from unittest.mock import patch
import os
import json
import bank

# Setup a test data file
TEST_DATA_FILE = "test_bank_data.json"
bank.DATA_FILE = TEST_DATA_FILE

class TestBankSystem(unittest.TestCase):
    
    def setUp(self):
        # Reset data before each test
        with open(TEST_DATA_FILE, "w") as f:
            json.dump({"accounts": {}}, f)

    def tearDown(self):
        if os.path.exists(TEST_DATA_FILE):
            os.remove(TEST_DATA_FILE)

    @patch('builtins.input', side_effect=["Test User", "password123", "1000"])
    def test_create_account(self, mock_input):
        print("\nTesting Account Creation...")
        bank.create_account()
        
        data = bank.load_data()
        self.assertEqual(len(data["accounts"]), 1)
        acc_no = list(data["accounts"].keys())[0]
        self.assertEqual(data["accounts"][acc_no]["name"], "Test User")
        self.assertEqual(data["accounts"][acc_no]["loan"]["amount"], 0)
        print("✅ Account Creation Passed")

    @patch('builtins.input', side_effect=["Test User", "password123", "1000"])
    def test_profile_update(self, mock_input):
        print("\nTesting Profile Update...")
        bank.create_account()
        data = bank.load_data()
        acc_no = list(data["accounts"].keys())[0]
        
        with patch('builtins.input', side_effect=["New Name", ""]):
            bank.update_profile(acc_no)
            
        data = bank.load_data()
        self.assertEqual(data["accounts"][acc_no]["name"], "New Name")
        print("✅ Profile Update Passed")

    @patch('builtins.input', side_effect=["Test User", "password123", "1000"])
    def test_loan_process(self, mock_input):
        print("\nTesting Loan Process...")
        bank.create_account()
        data = bank.load_data()
        acc_no = list(data["accounts"].keys())[0]

        # Apply for loan
        with patch('builtins.input', side_effect=["500"]):
            bank.apply_loan(acc_no)
        
        data = bank.load_data()
        self.assertEqual(data["accounts"][acc_no]["loan"]["status"], "pending")
        self.assertEqual(data["accounts"][acc_no]["loan"]["amount"], 500)

        # Admin Approve
        with patch('builtins.input', side_effect=[acc_no]):
            bank.manage_loans_admin()
            
        data = bank.load_data()
        self.assertEqual(data["accounts"][acc_no]["loan"]["status"], "approved")
        self.assertEqual(data["accounts"][acc_no]["balance"], 1500) # 1000 + 500

        # Repay Loan
        with patch('builtins.input', side_effect=["500"]):
            bank.repay_loan(acc_no)
        
        data = bank.load_data()
        self.assertEqual(data["accounts"][acc_no]["loan"]["status"], "none")
        self.assertEqual(data["accounts"][acc_no]["loan"]["amount"], 0)
        self.assertEqual(data["accounts"][acc_no]["balance"], 1000)
        print("✅ Loan Process Passed")

    @patch('builtins.input', side_effect=["Test User", "password123", "1000"])
    def test_close_account_and_delete_user(self, mock_input):
        print("\nTesting Account Closure & Admin Delete...")
        bank.create_account()
        data = bank.load_data()
        acc_no = list(data["accounts"].keys())[0]

        # Close Account
        with patch('builtins.input', side_effect=["yes"]):
            bank.close_account(acc_no)
        
        data = bank.load_data()
        self.assertNotIn(acc_no, data["accounts"])
        print("✅ Account Closure Passed")

        # Admin Delete
        # Recreate account
        with patch('builtins.input', side_effect=["Test User 2", "password123", "1000"]):
            bank.create_account()
        data = bank.load_data()
        acc_no_2 = list(data["accounts"].keys())[0]

        with patch('builtins.input', side_effect=[acc_no_2, "yes"]):
            bank.delete_user_admin()
        
        data = bank.load_data()
        self.assertNotIn(acc_no_2, data["accounts"])
        print("✅ Admin Delete User Passed")

if __name__ == '__main__':
    unittest.main()
