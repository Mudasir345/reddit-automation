#!/usr/bin/env python3
"""
Check Session Status
"""

import sys
import os

# Add project path
sys.path.append(os.path.dirname(__file__))

from reddit_bot.data_storage.database import SimpleDatabase

def check_session_status():
    """Check if accounts have saved sessions"""
    print("🔍 Checking session status...")
    
    # Check database
    db = SimpleDatabase()
    accounts = db.get_all_accounts()
    
    print(f"\n📊 Found {len(accounts)} accounts in database:")
    
    for name, data in accounts.items():
        print(f"\n👤 Account: {name}")
        print(f"   Gmail: {data.get('gmail', 'N/A')}")
        print(f"   Status: {data.get('current_status', 'unknown')}")
        print(f"   Cookies Saved: {data.get('cookies_saved', False)}")
        print(f"   Session Saved: {data.get('session_saved', False)}")
        print(f"   Last Activity: {data.get('last_activity', 'Never')}")
    
    # Check cookie files
    print(f"\n📁 Cookie Files:")
    cookie_dir = "reddit_bot/data_storage/cookies"
    if os.path.exists(cookie_dir):
        cookie_files = os.listdir(cookie_dir)
        if cookie_files:
            for file in cookie_files:
                print(f"   ✅ {file}")
        else:
            print("   ❌ No cookie files found")
    else:
        print("   ❌ Cookie directory not found")
    
    # Check session files
    print(f"\n📁 Session Files:")
    session_dir = "reddit_bot/data_storage/sessions"
    if os.path.exists(session_dir):
        session_files = os.listdir(session_dir)
        if session_files:
            for file in session_files:
                print(f"   ✅ {file}")
        else:
            print("   ❌ No session files found")
    else:
        print("   ❌ Session directory not found")
    
    # Final verdict
    print(f"\n🎯 VERDICT:")
    has_cookies = os.path.exists(cookie_dir) and len(os.listdir(cookie_dir)) > 0
    has_sessions = os.path.exists(session_dir) and len(os.listdir(session_dir)) > 0
    
    if has_cookies and has_sessions:
        print("✅ LOGIN SUCCESSFUL - Sessions saved!")
    elif has_cookies or has_sessions:
        print("⚠️ PARTIAL LOGIN - Some data saved")
    else:
        print("❌ NO LOGIN - No sessions saved")

if __name__ == "__main__":
    check_session_status()
