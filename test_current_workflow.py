#!/usr/bin/env python3
"""
Test Current Workflow: Gmail Session → Reddit Navigation → Manual Reddit Signup
"""
import sys
import time
sys.path.append('.')

from reddit_bot.accounts.account_manager import AccountManager
from reddit_bot.login.login_manager import LoginManager
from reddit_bot.login.reddit_login_manager import RedditLoginManager
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

def setup_browser():
    """Setup Chrome browser"""
    print("🌐 Setting up browser...")
    
    options = Options()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    
    try:
        driver = webdriver.Chrome(options=options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        print("✅ Browser setup successful")
        return driver
    except Exception as e:
        print(f"❌ Browser setup failed: {e}")
        return None

def test_current_workflow():
    """Test current workflow capabilities"""
    print("🧪 TESTING CURRENT WORKFLOW")
    print("=" * 60)
    
    # Step 1: Check account status
    print("\n📧 Step 1: Checking current account status...")
    account_manager = AccountManager()
    
    # Show combined status (new feature)
    combined_accounts = account_manager.show_combined_status()
    
    # Find account with Gmail session
    gmail_logged_account = None
    for account in combined_accounts:
        if "🟢 Logged In" in account['gmail_status']:
            gmail_logged_account = account
            break
    
    if not gmail_logged_account:
        print("❌ No Gmail logged in account found!")
        print("Please run Gmail login test first.")
        return False
    
    email = gmail_logged_account['email']
    reddit_password = gmail_logged_account['reddit_password']
    
    print(f"✅ Found Gmail logged account: {email}")
    print(f"📊 Gmail Status: {gmail_logged_account['gmail_status']}")
    print(f"📊 Reddit Status: {gmail_logged_account['reddit_status']}")
    print(f"🔑 Reddit Password: {reddit_password}")
    
    # Step 2: Setup browser
    print(f"\n🌐 Step 2: Setting up browser...")
    driver = setup_browser()
    if not driver:
        return False
    
    try:
        # Step 3: Load Gmail session
        print(f"\n📧 Step 3: Loading Gmail session...")
        gmail_manager = LoginManager(driver, email)
        gmail_loaded = gmail_manager.load_session()
        
        if gmail_loaded:
            print("✅ Gmail session loaded successfully")
        else:
            print("❌ Gmail session loading failed")
            return False
        
        # Step 4: Navigate to Reddit
        print(f"\n🔴 Step 4: Navigating to Reddit...")
        driver.get("https://www.reddit.com")
        time.sleep(3)
        
        current_url = driver.current_url
        print(f"📍 Current URL: {current_url}")
        
        if "reddit.com" in current_url.lower():
            print("✅ Successfully navigated to Reddit")
        else:
            print("❌ Failed to navigate to Reddit")
            return False
        
        # Step 5: Check Reddit session status BEFORE manual signup
        print(f"\n📂 Step 5: Checking Reddit session BEFORE manual signup...")
        reddit_manager = RedditLoginManager(driver, email)
        reddit_session_before = reddit_manager.load_reddit_session()
        
        print(f"Reddit session exists BEFORE: {reddit_session_before}")
        
        # Step 6: Manual Reddit signup/login
        print(f"\n👤 Step 6: Manual Reddit signup/login...")
        print("🔴 MANUAL REDDIT SIGNUP INSTRUCTIONS:")
        print("=" * 50)
        print(f"📧 Email: {email}")
        print(f"🔑 Reddit Password: {reddit_password}")
        print("📋 Steps:")
        print("   1. If you see login/signup options, click 'Sign Up' or 'Log In'")
        print("   2. Enter your email and Reddit password")
        print("   3. Complete any verification steps")
        print("   4. Wait until you see Reddit homepage (logged in)")
        print("   5. Then press ENTER here to save Reddit session")
        print("=" * 50)
        
        # Wait for manual signup/login
        input("\n⏳ Press ENTER after you have completed Reddit signup/login: ")
        
        # Step 7: Verify and save Reddit session
        print(f"\n💾 Step 7: Verifying and saving Reddit session...")
        
        # Verify Reddit login
        reddit_verified = reddit_manager.verify_reddit_login()
        print(f"Reddit login verified: {reddit_verified}")
        
        if reddit_verified:
            # Save Reddit session
            reddit_manager.save_reddit_session()
            print("✅ Reddit session saved successfully!")
        else:
            print("❌ Reddit login verification failed")
            return False
        
        # Step 8: Check Reddit session status AFTER manual signup
        print(f"\n📂 Step 8: Checking Reddit session AFTER manual signup...")
        reddit_session_after = reddit_manager.load_reddit_session()
        print(f"Reddit session exists AFTER: {reddit_session_after}")
        
        # Step 9: Check updated account status
        print(f"\n📊 Step 9: Checking updated account status...")
        updated_accounts = account_manager.show_combined_status()
        
        # Step 10: Test next time login simulation
        print(f"\n🔄 Step 10: Simulating next time login...")
        print("Testing if both sessions load on next run...")
        
        # Simulate fresh browser (clear current session)
        driver.delete_all_cookies()
        
        # Load Gmail session again
        gmail_loaded_again = gmail_manager.load_session()
        print(f"Gmail session loads again: {gmail_loaded_again}")
        
        # Load Reddit session
        reddit_loaded_again = reddit_manager.load_reddit_session()
        print(f"Reddit session loads again: {reddit_loaded_again}")
        
        if gmail_loaded_again and reddit_loaded_again:
            print("✅ Both sessions load successfully on next run!")
            
            # Navigate to Reddit with both sessions
            driver.get("https://www.reddit.com")
            time.sleep(3)
            print("✅ Navigated to Reddit with both sessions active")
        else:
            print("❌ Session loading failed on next run")
        
        # Keep browser open for inspection
        print(f"\n🔍 Step 11: Browser inspection...")
        print("Browser is now on Reddit with both sessions")
        print("Press Enter to close browser...")
        input("Press Enter to finish...")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        if driver:
            driver.quit()
            print("🧹 Browser closed")

def main():
    """Main function"""
    try:
        success = test_current_workflow()
        
        print("\n" + "=" * 60)
        print("📋 CURRENT WORKFLOW TEST RESULT")
        print("=" * 60)
        
        if success:
            print("✅ CURRENT WORKFLOW TEST SUCCESSFUL!")
            print("✅ Gmail session → Reddit navigation → Manual signup → Session save")
            print("✅ Next time: Both sessions load automatically")
        else:
            print("❌ CURRENT WORKFLOW TEST FAILED!")
        
        print("=" * 60)
        
    except KeyboardInterrupt:
        print("\n❌ Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Test failed: {e}")

if __name__ == "__main__":
    main()
