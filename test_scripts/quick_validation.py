#!/usr/bin/env python3
"""
Quick Validation Test - Phase 1 Components
"""

import sys
import os
import json
from datetime import datetime

# Add the project directory to Python path
project_dir = os.path.dirname(os.path.dirname(__file__))
sys.path.append(project_dir)

def test_imports():
    """Test all module imports"""
    print("📦 Testing module imports...")
    
    try:
        from reddit_bot.config.settings import BotSettings, ProxySettings
        print("✅ Settings import successful")
        
        from reddit_bot.data_storage.database import SimpleDatabase
        print("✅ Database import successful")
        
        from reddit_bot.human_behavior.timing import TimingManager
        print("✅ Timing manager import successful")
        
        from reddit_bot.data_storage.cookies_handler import CookiesHandler
        print("✅ Cookies handler import successful")
        
        from reddit_bot.gmail_automation.gmail_manager import GmailManager
        print("✅ Gmail manager import successful")
        
        from reddit_bot.reddit_accounts.account_manager import RedditAccountManager
        print("✅ Reddit manager import successful")
        
        return True
        
    except Exception as e:
        print(f"❌ Import failed: {e}")
        return False

def test_database():
    """Test database functionality"""
    print("\n📊 Testing database functionality...")
    
    try:
        from reddit_bot.data_storage.database import SimpleDatabase
        db = SimpleDatabase()
        
        # Test database stats
        stats = db.get_database_stats()
        print(f"✅ Database stats: {stats}")
        
        # Test account creation
        test_success = db.store_account_information(
            "test_validation_account",
            "test@example.com", 
            "testpass123"
        )
        
        if test_success:
            print("✅ Test account creation successful")
            
            # Test account retrieval
            account = db.get_account("test_validation_account")
            if account:
                print("✅ Account retrieval successful")
                
                # Cleanup test account
                db.delete_account("test_validation_account")
                print("✅ Account cleanup successful")
                return True
        
        return False
        
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

def test_configuration():
    """Test configuration loading"""
    print("\n⚙️ Testing configuration...")
    
    try:
        from reddit_bot.config.settings import BotSettings, TimingSettings, AccountLimits
        
        print(f"✅ Bot Name: {BotSettings.BOT_NAME}")
        print(f"✅ Bot Version: {BotSettings.BOT_VERSION}")
        print(f"✅ Debug Mode: {BotSettings.DEBUG_MODE}")
        print(f"✅ Timing Settings: {TimingSettings.LOGIN_TIMING}")
        print(f"✅ Account Limits: {AccountLimits.MAX_ACCOUNTS_TOTAL}")
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def test_gmail_accounts():
    """Test Gmail accounts configuration"""
    print("\n📧 Testing Gmail accounts configuration...")
    
    try:
        config_file = "reddit_bot/config/test_accounts.json"
        
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                config_data = json.load(f)
            
            accounts = config_data.get('test_accounts', [])
            print(f"✅ Found {len(accounts)} configured accounts")
            
            valid_accounts = 0
            for account in accounts:
                gmail = account.get('gmail', '')
                password = account.get('password', '')
                
                if '@gmail.com' in gmail and len(password) > 5:
                    valid_accounts += 1
                    print(f"✅ Valid account: {gmail}")
                else:
                    print(f"⚠️ Invalid account: {gmail}")
            
            if valid_accounts > 0:
                print(f"✅ {valid_accounts} valid Gmail accounts configured")
                return True
            else:
                print("❌ No valid Gmail accounts found")
                return False
        else:
            print("❌ Gmail accounts configuration file not found")
            return False
            
    except Exception as e:
        print(f"❌ Gmail accounts test failed: {e}")
        return False

def test_project_structure():
    """Test project structure"""
    print("\n📁 Testing project structure...")
    
    required_dirs = [
        "reddit_bot",
        "reddit_bot/config",
        "reddit_bot/gmail_automation", 
        "reddit_bot/browser_setup",
        "reddit_bot/reddit_accounts",
        "reddit_bot/data_storage",
        "reddit_bot/human_behavior",
        "test_scripts"
    ]
    
    required_files = [
        "main.py",
        "requirements.txt",
        "reddit_bot/config/settings.py",
        "reddit_bot/gmail_automation/gmail_manager.py",
        "reddit_bot/reddit_accounts/account_manager.py",
        "reddit_bot/data_storage/database.py"
    ]
    
    missing_items = []
    
    # Check directories
    for directory in required_dirs:
        if os.path.exists(directory):
            print(f"✅ Directory exists: {directory}")
        else:
            print(f"❌ Directory missing: {directory}")
            missing_items.append(directory)
    
    # Check files
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ File exists: {file_path}")
        else:
            print(f"❌ File missing: {file_path}")
            missing_items.append(file_path)
    
    if not missing_items:
        print("✅ Project structure complete")
        return True
    else:
        print(f"❌ Missing {len(missing_items)} items")
        return False

def generate_validation_report():
    """Generate validation report"""
    print("\n" + "="*60)
    print("📋 PHASE 1 VALIDATION REPORT")
    print("="*60)
    
    tests = [
        ("Module Imports", test_imports),
        ("Database Functionality", test_database),
        ("Configuration Loading", test_configuration),
        ("Gmail Accounts Setup", test_gmail_accounts),
        ("Project Structure", test_project_structure)
    ]
    
    results = {}
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🧪 Running: {test_name}")
        try:
            result = test_func()
            results[test_name] = "PASSED" if result else "FAILED"
            if result:
                passed += 1
        except Exception as e:
            results[test_name] = f"ERROR: {e}"
    
    # Summary
    print("\n" + "="*60)
    print("📊 VALIDATION SUMMARY")
    print("="*60)
    print(f"Total Tests: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {total - passed}")
    print(f"Success Rate: {(passed/total*100):.1f}%")
    
    print("\nDetailed Results:")
    for test_name, result in results.items():
        status_icon = "✅" if result == "PASSED" else "❌"
        print(f"{status_icon} {test_name}: {result}")
    
    # Overall status
    if passed == total:
        overall_status = "🎉 PHASE 1 READY FOR DEPLOYMENT!"
        print(f"\n{overall_status}")
    elif passed >= total * 0.8:
        overall_status = "⚠️ PHASE 1 MOSTLY READY - Minor fixes needed"
        print(f"\n{overall_status}")
    else:
        overall_status = "❌ PHASE 1 NEEDS FIXES"
        print(f"\n{overall_status}")
    
    # Save report
    report_data = {
        'timestamp': datetime.now().isoformat(),
        'total_tests': total,
        'passed_tests': passed,
        'failed_tests': total - passed,
        'success_rate': passed/total*100,
        'overall_status': overall_status,
        'test_results': results
    }
    
    try:
        report_file = f"test_scripts/validation_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w') as f:
            json.dump(report_data, f, indent=2)
        print(f"\n💾 Report saved: {report_file}")
    except Exception as e:
        print(f"⚠️ Could not save report: {e}")
    
    print("="*60)
    return passed == total

def main():
    """Main validation function"""
    print("🚀 Reddit Automation Bot - Phase 1 Quick Validation")
    print("Author: Muhammad Mudasir")
    print("="*60)
    
    success = generate_validation_report()
    
    if success:
        print("\n🎯 RECOMMENDATION: Phase 1 is ready for client testing!")
        return 0
    else:
        print("\n🔧 RECOMMENDATION: Fix the failed tests before client delivery")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
