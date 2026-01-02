#!/usr/bin/env python3
"""
Test: Session Load + Automatic Reddit Navigation
"""
import sys
import time
sys.path.append('.')

from reddit_bot.accounts.account_manager import AccountManager
from reddit_bot.login.login_manager import LoginManager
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

def session_load_and_reddit_navigation():
    """Load session and navigate to Reddit"""
    print("🧪 SESSION LOAD + REDDIT NAVIGATION TEST")
    print("=" * 60)
    
    # Step 1: Show accounts and find logged in ones
    print("\n📧 Step 1: Checking account status...")
    account_manager = AccountManager()
    accounts = account_manager.show_accounts_with_status()
    
    # Find logged in accounts
    logged_in_accounts = []
    for account in accounts:
        email = account['email']
        status = account_manager.check_session_status(email)
        if "🟢 Logged In" in status:
            logged_in_accounts.append(account)
    
    if not logged_in_accounts:
        print("❌ No logged in accounts found!")
        print("Please run manual login test first to create a session.")
        return False
    
    print(f"\n✅ Found {len(logged_in_accounts)} logged in account(s)")
    
    # Step 2: Select account (auto-select first logged in account)
    selected_account = logged_in_accounts[0]
    email = selected_account['email']
    print(f"🎯 Auto-selected: {email}")
    
    # Step 3: Setup browser
    print(f"\n🌐 Step 3: Setting up browser...")
    driver = setup_browser()
    if not driver:
        return False
    
    try:
        # Step 4: Initialize LoginManager
        print(f"\n🔐 Step 4: Initializing LoginManager...")
        login_manager = LoginManager(driver, email)
        
        # Step 5: Load session
        print(f"\n📂 Step 5: Loading saved session...")
        print("This should be fast since session exists...")
        
        start_time = time.time()
        session_loaded = login_manager.load_session()
        load_time = time.time() - start_time
        
        print(f"Session loaded: {session_loaded}")
        print(f"Load time: {load_time:.2f} seconds")
        
        if not session_loaded:
            print("❌ Session loading failed!")
            return False
        
        print("✅ Session loaded successfully!")
        
        # Step 6: Current page info
        print(f"\n🔍 Step 6: Current page after session load...")
        current_url = driver.current_url
        print(f"Current URL: {current_url}")
        
        # Step 7: Navigate to Reddit automatically
        print(f"\n🔴 Step 7: Navigating to Reddit.com...")
        print("Bot will automatically navigate to reddit.com...")
        
        driver.get("https://www.reddit.com")
        time.sleep(3)  # Wait for page load
        
        # Step 8: Check Reddit page
        print(f"\n📊 Step 8: Checking Reddit page...")
        reddit_url = driver.current_url
        reddit_title = driver.title
        
        print(f"Reddit URL: {reddit_url}")
        print(f"Reddit Title: {reddit_title}")
        
        # Check if successfully on Reddit
        if "reddit.com" in reddit_url.lower():
            print("✅ Successfully navigated to Reddit!")
            
            # Check if logged in to Reddit (optional)
            page_source = driver.page_source.lower()
            if "log in" in page_source or "sign up" in page_source:
                print("📝 Reddit shows login/signup options (not logged in to Reddit)")
            else:
                print("🔐 Reddit may be showing logged in state")
            
            # Step 9: Keep browser open for inspection
            print(f"\n🔍 Step 9: Browser inspection...")
            print("Browser is now on Reddit.com with Gmail session loaded")
            print("You can inspect the page and see Reddit interface")
            print("Press Enter to close browser...")
            input("Press Enter to finish...")
            
            return True
        else:
            print(f"❌ Failed to navigate to Reddit")
            return False
            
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
        success = session_load_and_reddit_navigation()
        
        print("\n" + "=" * 60)
        print("📋 TEST RESULT")
        print("=" * 60)
        
        if success:
            print("✅ Session load + Reddit navigation SUCCESSFUL!")
            print("✅ Bot can automatically navigate to Reddit after session load")
            print("✅ Ready for Reddit automation features")
        else:
            print("❌ Session load + Reddit navigation FAILED!")
            print("❌ Check if you have a saved session first")
        
        print("=" * 60)
        
    except KeyboardInterrupt:
        print("\n❌ Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Test failed: {e}")

if __name__ == "__main__":
    main()
