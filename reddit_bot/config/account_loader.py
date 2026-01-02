import json
import os
from ..data_storage.database import SimpleDatabase

class AccountLoader:
    """Load test accounts from configuration file"""
    
    def __init__(self):
        self.config_file = os.path.join(os.path.dirname(__file__), "test_accounts.json")
        self.database = SimpleDatabase()
    
    def load_test_accounts_to_database(self):
        """Load test accounts from JSON to database"""
        try:
            print("📋 Loading test accounts to database...")
            
            if not os.path.exists(self.config_file):
                print(f"❌ Test accounts file not found: {self.config_file}")
                return False
            
            # Load accounts from JSON
            with open(self.config_file, 'r') as f:
                config_data = json.load(f)
            
            test_accounts = config_data.get('test_accounts', [])
            
            if not test_accounts:
                print("⚠️ No test accounts found in configuration")
                return False
            
            # Add each account to database
            loaded_count = 0
            for account in test_accounts:
                account_name = account.get('account_name')
                gmail = account.get('gmail')
                password = account.get('password')
                status = account.get('status', 'active')
                
                if account_name and gmail and password:
                    # Check if account already exists
                    existing_account = self.database.get_account(account_name)
                    
                    if existing_account:
                        # Update existing account
                        updates = {
                            'gmail': gmail,
                            'password': password,
                            'status': status
                        }
                        self.database.update_account(account_name, updates)
                        print(f"✅ Updated account: {account_name}")
                    else:
                        # Create new account
                        success = self.database.store_account_information(
                            account_name, gmail, password
                        )
                        if success:
                            print(f"✅ Added account: {account_name}")
                        else:
                            print(f"❌ Failed to add account: {account_name}")
                            continue
                    
                    loaded_count += 1
                else:
                    print(f"⚠️ Invalid account data: {account}")
            
            print(f"📊 Loaded {loaded_count} test accounts to database")
            return loaded_count > 0
            
        except Exception as e:
            print(f"❌ Error loading test accounts: {e}")
            return False
    
    def validate_test_accounts(self):
        """Validate test accounts configuration"""
        try:
            print("🔍 Validating test accounts configuration...")
            
            if not os.path.exists(self.config_file):
                print(f"❌ Configuration file missing: {self.config_file}")
                return False
            
            with open(self.config_file, 'r') as f:
                config_data = json.load(f)
            
            test_accounts = config_data.get('test_accounts', [])
            
            if not test_accounts:
                print("❌ No test accounts configured")
                return False
            
            valid_accounts = 0
            for i, account in enumerate(test_accounts):
                account_name = account.get('account_name')
                gmail = account.get('gmail')
                password = account.get('password')
                
                print(f"Account {i+1}: {account_name}")
                
                # Check required fields
                if not account_name:
                    print("  ❌ Missing account_name")
                    continue
                
                if not gmail or '@' not in gmail:
                    print("  ❌ Invalid or missing gmail")
                    continue
                
                if not password:
                    print("  ❌ Missing password")
                    continue
                
                # Check for placeholder values
                if 'your_gmail' in gmail or 'your_password' in password:
                    print("  ⚠️ Placeholder values detected - please update with real credentials")
                    continue
                
                print("  ✅ Valid configuration")
                valid_accounts += 1
            
            print(f"📊 Validation complete: {valid_accounts}/{len(test_accounts)} accounts valid")
            return valid_accounts > 0
            
        except Exception as e:
            print(f"❌ Error validating test accounts: {e}")
            return False
    
    def get_test_accounts(self):
        """Get test accounts from configuration"""
        try:
            if not os.path.exists(self.config_file):
                return []
            
            with open(self.config_file, 'r') as f:
                config_data = json.load(f)
            
            return config_data.get('test_accounts', [])
            
        except Exception as e:
            print(f"❌ Error getting test accounts: {e}")
            return []

# Utility function for easy import
def setup_test_accounts():
    """Setup test accounts for testing"""
    loader = AccountLoader()
    
    print("🚀 Setting up test accounts...")
    
    # Validate configuration
    if not loader.validate_test_accounts():
        print("❌ Test accounts validation failed")
        print("📝 Please update reddit_bot/config/test_accounts.json with your Gmail credentials")
        return False
    
    # Load to database
    if loader.load_test_accounts_to_database():
        print("✅ Test accounts setup completed")
        return True
    else:
        print("❌ Test accounts setup failed")
        return False
