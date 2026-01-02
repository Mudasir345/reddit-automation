#!/usr/bin/env python3
"""
Load Gmail Accounts to Database
Simple script to load test accounts
"""

import sys
import os

# Add project path
sys.path.append(os.path.dirname(__file__))

from reddit_bot.data_storage.database import SimpleDatabase

def load_gmail_accounts():
    """Load Gmail accounts manually"""
    print("📧 Loading Gmail accounts to database...")
    
    # Initialize database
    db = SimpleDatabase()
    
    # Gmail accounts (from your provided credentials)
    accounts = [
        {
            "account_name": "arshuuu420_account",
            "gmail": "arshuuu420@gmail.com", 
            "password": "Ali@786786"
        },
        {
            "account_name": "gahalu057_account",
            "gmail": "gahalu057@gmail.com",
            "password": "Ali@786786"
        }
    ]
    
    # Add each account to database
    for account in accounts:
        success = db.store_account_information(
            account["account_name"],
            account["gmail"], 
            account["password"]
        )
        
        if success:
            print(f"✅ Added account: {account['account_name']} ({account['gmail']})")
        else:
            print(f"❌ Failed to add: {account['account_name']}")
    
    # Show database stats
    stats = db.get_database_stats()
    print(f"\n📊 Database Stats:")
    print(f"Total Accounts: {stats['total_accounts']}")
    print(f"Active Accounts: {stats['active_accounts']}")
    
    print("\n✅ Gmail accounts loaded successfully!")
    print("Now you can run: python main.py")

if __name__ == "__main__":
    load_gmail_accounts()
