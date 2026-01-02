#!/usr/bin/env python3
"""
Test Session Load and Reddit Navigation
"""
import sys
import time
from pathlib import Path
sys.path.append('.')

from reddit_bot.accounts.account_manager import AccountManager
from reddit_bot.login.login_manager import LoginManager
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

def setup_browser():
    """Setup Chrome browser with basic options"""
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

def test_session_load_and_reddit():
    """Test session loading and Reddit navigation"""
    print("🧪 TESTING SESSION LOAD & REDDIT NAVIGATION")
    print("=" * 60)
    
    # Step 1: Check current account status
    print("\n📧 Step 1: Checking current account status...")
    account_manager = AccountManager()
    accounts = account_manager.show_accounts_with_status()
    
    # Find logged in account
    logged_in_account = None
    for account in accounts:
        email = account['email']
        status = account_manager.check_session_status(email)
        if "🟢 Logged In" in status:
            logged_in_account = account
            break
    
    if not logged_in_account:
        print("❌ No logged in account found! Please run login test first.")
        return False
    
    email = logged_in_account['email']
    print(f"✅ Found logged in account: {email}")
    
    # Step 2: Check session file details
    print(f"\n📂 Step 2: Checking session file details...")
    safe_email = email.replace('@', '_at_').replace('.', '_dot_')
    session_file = Path(f"reddit_bot/sessions/{safe_email}.session")
    
    print(f"Session file: {session_file}")
    print(f"File exists: {session_file.exists()}")
    if session_file.exists():
        print(f"File size: {session_file.stat().st_size} bytes")
    
    # Step 3: Setup browser
    print(f"\n🌐 Step 3: Setting up browser...")
    driver = setup_browser()
    if not driver:
        return False
    
    try:
        # Step 4: Initialize LoginManager
        print(f"\n🔐 Step 4: Initializing LoginManager...")
        login_manager = LoginManager(driver, email)
        
        # Step 5: Try to load session
        print(f"\n📂 Step 5: Attempting to load session...")
        print("This should be fast if session is valid...")
        
        start_time = time.time()
        session_loaded = login_manager.load_session()
        load_time = time.time() - start_time
        
        print(f"Session loaded: {session_loaded}")
        print(f"Load time: {load_time:.2f} seconds")
        
        if session_loaded:
            print("✅ Session loaded successfully!")
            
            # Step 6: Verify current page
            print(f"\n🔍 Step 6: Verifying current page...")
            current_url = driver.current_url
            print(f"Current URL: {current_url}")
            
            # Step 7: Navigate to Reddit
            print(f"\n🔴 Step 7: Navigating to Reddit...")
            print("Navigating to https://www.reddit.com...")
            
            driver.get("https://www.reddit.com")
            time.sleep(3)  # Wait for page load
            
            final_url = driver.current_url
            page_title = driver.title
            
            print(f"Final URL: {final_url}")
            print(f"Page title: {page_title}")
            
            # Check if we're on Reddit
            if "reddit.com" in final_url.lower():
                print("✅ Successfully navigated to Reddit!")
                
                # Step 8: Keep browser open for inspection
                print(f"\n🔍 Step 8: Browser inspection...")
                print("Browser is now on Reddit.com")
                print("You can inspect the page and session.")
                print("Press Enter to close browser...")
                input("Press Enter to finish...")
                
                return True
            else:
                print(f"❌ Navigation failed - not on Reddit")
                return False
        else:
            print("❌ Session loading failed!")
            print("This means the session has expired or is invalid.")
            return False
            
    except Exception as e:
        print(f"❌ Test error: {e}")
        return False
    finally:
        # Cleanup
        if driver:
            driver.quit()
            print("🧹 Browser closed")

def main():
    """Main test function"""
    try:
        success = test_session_load_and_reddit()
        
        print("\n" + "=" * 60)
        print("📋 SESSION LOAD & REDDIT TEST SUMMARY")
        print("=" * 60)
        
        if success:
            print("✅ Session load and Reddit navigation test PASSED")
            print("✅ Session is working correctly")
            print("✅ Reddit navigation successful")
            print("✅ System ready for Phase 3!")
        else:
            print("❌ Session load and Reddit navigation test FAILED")
            print("❌ Session may have expired or be invalid")
            print("❌ May need fresh login")
        
        print("=" * 60)
        
    except KeyboardInterrupt:
        print("\n❌ Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")

if __name__ == "__main__":
    main()
