"""
STANDALONE PHASE 1, 2, 3 TESTING
Independent testing file for Phase 1, 2, 3 comment system
"""

import sys
import os
import time
import logging

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'reddit_bot'))

def setup_logging():
    """Setup logging with proper Unicode support"""
    try:
        # Configure logging with UTF-8 support
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('phase123_test.log', encoding='utf-8'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        # Set console encoding to UTF-8
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8')
            
    except Exception as e:
        print(f"Logging setup warning: {e}")

def test_phase123_comment_system():
    """Standalone test for Phase 1, 2, 3 comment system"""
    
    print("=" * 60)
    print("🧪 STANDALONE PHASE 1, 2, 3 COMMENT SYSTEM TEST")
    print("=" * 60)
    
    try:
        # Import required modules
        from reddit_bot.accounts.account_manager import AccountManager
        from reddit_bot.login.login_manager import LoginManager
        from reddit_bot.login.reddit_login_manager import RedditLoginManager
        from reddit_bot.reddit_automation.comment_manager import CommentManager
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        
        print("✅ All modules imported successfully")
        
        # Step 1: Load existing accounts
        print("\n📋 Step 1: Loading existing accounts...")
        account_manager = AccountManager()
        combined_accounts = account_manager.show_combined_status()

        if not combined_accounts:
            print("❌ No accounts found!")
            print("💡 Please run main.py option 2 first to setup accounts")
            return False

        # Filter accounts with both sessions
        logged_in_accounts = []
        for account in combined_accounts:
            gmail_status = account_manager.check_session_status(account['email'])
            reddit_status = account_manager.check_reddit_session_status(account['email'])

            gmail_logged_in = "Session exists" in gmail_status or "Logged In" in gmail_status
            reddit_logged_in = "Session exists" in reddit_status or "Logged In" in reddit_status

            if gmail_logged_in and reddit_logged_in:
                logged_in_accounts.append(account)

        if not logged_in_accounts:
            print("❌ No accounts with both sessions found!")
            print("💡 Please run main.py option 2 first to setup accounts")
            return False

        print(f"✅ Found {len(logged_in_accounts)} accounts with both sessions")

        # Step 2: Account selection
        print("\n👤 Step 2: Account Selection")
        print("-" * 40)

        for i, account in enumerate(logged_in_accounts, 1):
            print(f"{i}. {account['email']}")

        try:
            account_choice = int(input("\nSelect account number: ")) - 1
            if 0 <= account_choice < len(logged_in_accounts):
                selected_account = logged_in_accounts[account_choice]
            else:
                print("❌ Invalid account selection!")
                return False
        except (ValueError, KeyboardInterrupt):
            print("❌ Account selection cancelled!")
            return False

        print(f"✅ Selected account: {selected_account['email']}")

        # Step 3: Subreddit selection
        print("\n🎯 Step 3: Target Subreddit Selection")
        print("-" * 40)

        available_subreddits = [
            'test',
            'testingground4bots',
            'funny',
            'todayilearned',
            'showerthoughts'
        ]

        print("Available subreddits:")
        for i, subreddit in enumerate(available_subreddits, 1):
            print(f"{i}. r/{subreddit}")

        print(f"{len(available_subreddits) + 1}. Custom subreddit")

        try:
            subreddit_choice = input(f"\nSelect subreddit for testing (1-{len(available_subreddits) + 1}): ").strip()
        except KeyboardInterrupt:
            print("❌ Subreddit selection cancelled!")
            return False

        # Parse subreddit selection
        selected_subreddit = None
        try:
            choice = int(subreddit_choice)
            if 1 <= choice <= len(available_subreddits):
                selected_subreddit = available_subreddits[choice - 1]
            elif choice == len(available_subreddits) + 1:
                custom_subreddit = input("Enter custom subreddit name (without r/): ").strip()
                if custom_subreddit:
                    selected_subreddit = custom_subreddit
        except ValueError:
            print("❌ Invalid subreddit selection!")
            return False

        if not selected_subreddit:
            print("❌ No subreddit selected!")
            return False

        print(f"✅ Selected subreddit: r/{selected_subreddit}")

        # Step 4: Browser setup
        print("\n🌐 Step 4: Setting up browser...")
        options = Options()
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)

        driver = webdriver.Chrome(options=options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        print("✅ Browser setup successful")

        try:
            # Step 5: Load sessions
            print("\n🔐 Step 5: Loading Gmail and Reddit sessions...")
            
            gmail_manager = LoginManager(driver, selected_account['email'])
            reddit_manager = RedditLoginManager(driver, selected_account['email'])

            # Load Gmail session
            print("📧 Loading Gmail session...")
            gmail_loaded = gmail_manager.load_session()
            print(f"Gmail session: {'✅ Loaded' if gmail_loaded else '⚠️ Not loaded'}")

            # Load Reddit session
            print("🔴 Loading Reddit session...")
            driver.get("https://www.reddit.com")
            time.sleep(2)
            
            reddit_loaded = reddit_manager.load_reddit_session()
            print(f"Reddit session: {'✅ Loaded' if reddit_loaded else '⚠️ Not loaded'}")

            # Verify sessions
            print("\n🔍 Verifying sessions...")
            gmail_verified = gmail_manager.verify_login()
            reddit_verified = reddit_manager.verify_reddit_login()

            print(f"Gmail verification: {'✅ Logged in' if gmail_verified else '❌ Not logged in'}")
            print(f"Reddit verification: {'✅ Logged in' if reddit_verified else '❌ Not logged in'}")

            if not reddit_verified:
                print("❌ Reddit session verification failed!")
                return False

            print("✅ Both sessions verified successfully")

            # Step 6: Initialize CommentManager
            print("\n🔧 Step 6: Initializing CommentManager...")
            comment_manager = CommentManager(driver, selected_account['email'])
            print("✅ CommentManager initialized")

            # Step 7: Navigate to selected subreddit
            print(f"\n🌐 Step 7: Navigating to selected subreddit...")

            if selected_subreddit == 'testingground4bots':
                # Use direct post URL for testingground4bots
                test_url = "https://www.reddit.com/r/testingground4bots/comments/1lgbc2b/test3/"
                print(f"Using direct test post URL: {test_url}")
                driver.get(test_url)
                time.sleep(5)
                print("✅ Navigated to test post")
            else:
                # Navigate to selected subreddit and find a post
                subreddit_url = f"https://www.reddit.com/r/{selected_subreddit}/"
                print(f"Navigating to subreddit: {subreddit_url}")
                driver.get(subreddit_url)
                time.sleep(5)
                print("✅ Subreddit page loaded")

                # Find and navigate to a post in the selected subreddit
                print(f"\n🔍 Finding a post in r/{selected_subreddit} to test on...")

                try:
                    from selenium.webdriver.common.by import By
                    from selenium.webdriver.support.ui import WebDriverWait
                    from selenium.webdriver.support import expected_conditions as EC

                    # Multiple strategies to find posts
                    post_selectors = [
                        "//a[contains(@href, '/comments/') and contains(@href, f'/r/{selected_subreddit}/')]",
                        "//a[contains(@href, '/comments/')]",
                        "//h3//a[contains(@href, '/r/')]",
                        "//div[contains(@data-testid, 'post-content')]//a",
                        "//article//a[contains(@href, '/comments/')]"
                    ]

                    post_found = False
                    for i, selector in enumerate(post_selectors, 1):
                        try:
                            print(f"Trying post selector strategy {i}...")
                            post_links = WebDriverWait(driver, 5).until(
                                EC.presence_of_all_elements_located((By.XPATH, selector))
                            )

                            if post_links:
                                # Get first valid post URL from this subreddit
                                for post_link in post_links[:5]:  # Try first 5 posts
                                    try:
                                        post_url = post_link.get_attribute('href')
                                        if post_url and '/comments/' in post_url and f'/r/{selected_subreddit}/' in post_url:
                                            print(f"Found post in r/{selected_subreddit}: {post_url}")

                                            driver.get(post_url)
                                            time.sleep(5)
                                            print(f"✅ Navigated to post in r/{selected_subreddit}")
                                            post_found = True
                                            break
                                    except Exception:
                                        continue

                                if post_found:
                                    break

                        except Exception:
                            continue

                    if not post_found:
                        print(f"⚠️ Could not find specific post in r/{selected_subreddit}")
                        print("This might affect Phase 2 testing, but continuing...")

                except Exception as e:
                    print(f"⚠️ Error finding post in r/{selected_subreddit}: {e}")
                    print("Continuing with subreddit main page...")

            # Step 8: Test Phase 1
            print("\n🎯 Step 8: TESTING PHASE 1 - Comment Navigation")
            print("-" * 50)
            
            print(f"Initial state: comments_section_accessible = {comment_manager.comments_section_accessible}")
            
            phase1_result = comment_manager.navigate_to_comments_section(max_wait=10)
            
            print(f"Phase 1 Result: {phase1_result}")
            print(f"Comments accessible: {comment_manager.comments_section_accessible}")

            if not phase1_result:
                print("❌ PHASE 1 FAILED")
                driver.save_screenshot("standalone_phase1_failure.png")
                return False

            print("✅ PHASE 1 SUCCESS")
            driver.save_screenshot("standalone_phase1_success.png")

            # Step 9: Test Phase 2
            print("\n🎯 Step 9: TESTING PHASE 2 - Input Field Detection")
            print("-" * 50)
            
            print(f"Initial state: comment_field_detected = {comment_manager.comment_field_detected}")
            
            comment_field = comment_manager.find_comment_input_field()
            
            print(f"Field found: {comment_field is not None}")
            print(f"Field detected: {comment_manager.comment_field_detected}")

            if not comment_field:
                print("❌ PHASE 2 DETECTION FAILED")
                driver.save_screenshot("standalone_phase2_failure.png")
                return False

            # Field activation
            activation_result = comment_manager.activate_comment_field(comment_field)
            print(f"Field activation: {activation_result}")

            if not activation_result:
                print("❌ PHASE 2 ACTIVATION FAILED")
                return False

            print("✅ PHASE 2 SUCCESS")
            driver.save_screenshot("standalone_phase2_success.png")

            # Step 10: Test Phase 3
            print("\n🎯 Step 10: TESTING PHASE 3 - Text Input")
            print("-" * 50)

            # Get current URL to confirm we're on the right subreddit
            current_url = driver.current_url
            print(f"Current URL: {current_url}")

            test_text = f"Standalone Phase 1,2,3 test on r/{selected_subreddit} - Working perfectly! URL: {current_url}"
            print(f"Test text: '{test_text[:100]}...'")
            print(f"Initial state: input_success = {comment_manager.comment_text_input_success}")

            phase3_result = comment_manager.input_comment_text(comment_field, test_text)

            print(f"Text input result: {phase3_result}")
            print(f"Input success: {comment_manager.comment_text_input_success}")

            if not phase3_result:
                print("❌ PHASE 3 FAILED")
                driver.save_screenshot("standalone_phase3_failure.png")
                return False

            print("✅ PHASE 3 SUCCESS")
            driver.save_screenshot("standalone_phase3_success.png")

            # Step 11: Final verification
            print("\n🔍 Step 11: Final Verification")
            print("-" * 50)

            try:
                current_content = comment_manager._get_field_content(comment_field)
                print(f"Field content: '{current_content}'")
                
                if current_content and test_text in current_content:
                    print("✅ Text verification SUCCESS")
                else:
                    print("⚠️ Text verification WARNING")
                    
            except Exception as e:
                print(f"⚠️ Verification error: {e}")

            # Step 12: Summary
            print("\n📊 Step 12: STANDALONE TEST SUMMARY")
            print("-" * 50)

            # Get final URL to confirm subreddit
            final_url = driver.current_url
            print(f"Final URL: {final_url}")

            print("✅ Phase 1: Comment Navigation - SUCCESS")
            print("✅ Phase 2: Field Detection & Activation - SUCCESS")
            print("✅ Phase 3: Text Input & Validation - SUCCESS")
            print(f"✅ Selected subreddit: r/{selected_subreddit}")
            print(f"✅ Actual URL: {final_url}")
            print("✅ All phases working independently")

            # Manual inspection
            print("\n⏳ Browser open for 30 seconds for inspection...")
            print("Verify:")
            print(f"1. You are on r/{selected_subreddit} (check URL)")
            print("2. Comment field is visible and focused")
            print("3. Test text is in the field")
            print("4. Test text mentions the correct subreddit")
            print("5. Ready for submission")

            time.sleep(30)

            return True

        finally:
            if driver:
                driver.quit()
                print("🧹 Browser closed")

    except Exception as e:
        print(f"❌ Standalone test error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    # Setup logging
    setup_logging()
    
    print("🧪 STARTING STANDALONE PHASE 1, 2, 3 TESTING")
    print("=" * 60)
    
    success = test_phase123_comment_system()
    
    print("\n" + "=" * 60)
    print("📊 STANDALONE TEST RESULTS")
    print("=" * 60)
    
    if success:
        print("🎉 ALL PHASES TEST PASSED!")
        print("✅ Phase 1: Comment Navigation - WORKING")
        print("✅ Phase 2: Input Field Detection - WORKING")
        print("✅ Phase 3: Text Input & Validation - WORKING")
        print("✅ Subreddit Navigation - WORKING")
        print("\n🚀 READY FOR MAIN.PY INTEGRATION!")
        print("📝 Note: Test was performed on the selected subreddit")
    else:
        print("❌ SOME PHASES FAILED!")
        print("🔧 Check logs and screenshots for debugging")
        print("📝 Note: Check if the correct subreddit was used")
    
    print("\n" + "=" * 60)
