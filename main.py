#!/usr/bin/env python3
"""
Reddit Automation Bot - Main Controller
Author: Muhammad Mudasir
Version: 1.0.0
"""

import sys
import os
import logging
import traceback
from datetime import datetime

# Add the reddit_bot directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'reddit_bot'))

from reddit_bot.config.settings import BotSettings, TimingSettings, AccountLimits
# OLD COMPLEX GMAIL SYSTEM REMOVED - MOVED TO BACKUP
# from reddit_bot.gmail_automation.gmail_manager import GmailManager
from reddit_bot.reddit_accounts.account_manager import RedditAccountManager
# from reddit_bot.data_storage.database import SimpleDatabase

# NEW SIMPLE GMAIL + REDDIT SYSTEM
from reddit_bot.accounts.account_manager import AccountManager
from reddit_bot.login.login_manager import LoginManager
from reddit_bot.login.reddit_login_manager import RedditLoginManager
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import time

# PHASE 2 ACTIVITIES INTEGRATION
from reddit_bot.phase2_activities.posting_activities import PostingActivities
from reddit_bot.phase2_activities.commenting_activities import CommentingActivities

class MainBotController:
    """Main entry point for Reddit Automation Bot"""

    def __init__(self):
        self.setup_logging()
        # OLD COMPLEX SYSTEM REMOVED
        # self.database = SimpleDatabase()
        # self.gmail_manager = GmailManager()
        self.reddit_manager = RedditAccountManager()
        self.logger = logging.getLogger(__name__)

        # NEW SIMPLE SYSTEM
        self.account_manager = AccountManager()

        # PHASE 2 ACTIVITIES
        self.posting_activities = PostingActivities()
        self.commenting_activities = CommentingActivities()

    def setup_logging(self):
        """Handle errors and logging"""
        try:
            # Create logs directory
            os.makedirs(BotSettings.LOGS_DIR, exist_ok=True)

            # Setup logging configuration
            log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

            # Configure root logger
            logging.basicConfig(
                level=getattr(logging, BotSettings.LOG_LEVEL),
                format=log_format,
                handlers=[]
            )

            # File handler
            if BotSettings.LOG_TO_FILE:
                log_file = os.path.join(BotSettings.LOGS_DIR, f"bot_{datetime.now().strftime('%Y%m%d')}.log")
                file_handler = logging.FileHandler(log_file)
                file_handler.setFormatter(logging.Formatter(log_format))
                logging.getLogger().addHandler(file_handler)

            # Console handler with UTF-8 encoding
            if BotSettings.LOG_TO_CONSOLE:
                # Use sys.stdout with UTF-8 encoding for Windows compatibility
                import sys
                import io

                # Create UTF-8 compatible stream for Windows
                try:
                    # For Windows, create a UTF-8 wrapper
                    if sys.platform.startswith('win'):
                        utf8_stdout = io.TextIOWrapper(
                            sys.stdout.buffer,
                            encoding='utf-8',
                            errors='replace',
                            newline=None,
                            line_buffering=True
                        )
                        console_handler = logging.StreamHandler(utf8_stdout)
                    else:
                        console_handler = logging.StreamHandler(sys.stdout)
                        if hasattr(console_handler.stream, 'reconfigure'):
                            console_handler.stream.reconfigure(encoding='utf-8')

                except Exception:
                    # Fallback: use default handler without emojis
                    console_handler = logging.StreamHandler()

                console_handler.setFormatter(logging.Formatter(log_format))
                logging.getLogger().addHandler(console_handler)

            print("✅ Logging setup completed")

        except Exception as e:
            print(f"❌ Error setting up logging: {e}")

    def setup_browser(self):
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

    def combined_gmail_reddit_login(self):
        """Combined Gmail + Reddit login workflow"""
        try:
            print("\n🧪 COMBINED GMAIL + REDDIT LOGIN")
            print("=" * 60)

            # Step 1: Show combined account status
            print("\n📧 Step 1: Current account status...")
            combined_accounts = self.account_manager.show_combined_status()

            if not combined_accounts:
                print("❌ No accounts found!")
                return False

            # Step 2: Manual account selection
            print("\n👤 Step 2: Select account for login...")
            print("Choose an account number from the list above:")

            try:
                choice = int(input("Enter account number: ")) - 1
                if 0 <= choice < len(combined_accounts):
                    selected_account = combined_accounts[choice]
                else:
                    print("❌ Invalid selection!")
                    return False
            except ValueError:
                print("❌ Please enter a valid number!")
                return False
            except KeyboardInterrupt:
                print("\n❌ Selection cancelled by user")
                return False

            email = selected_account['email']
            gmail_password = selected_account['gmail_password']
            reddit_password = selected_account['reddit_password']

            print(f"\n✅ Selected account: {email}")
            print(f"📧 Gmail Password: {gmail_password}")
            print(f"🔴 Reddit Password: {reddit_password}")

            # Step 3: Check session status BEFORE login
            print(f"\n📂 Step 3: Session status BEFORE login...")
            gmail_status_before = self.account_manager.check_session_status(email)
            reddit_status_before = self.account_manager.check_reddit_session_status(email)

            print(f"Gmail status BEFORE: {gmail_status_before}")
            print(f"Reddit status BEFORE: {reddit_status_before}")

            # Step 4: Setup browser
            print(f"\n🌐 Step 4: Setting up browser...")
            driver = self.setup_browser()
            if not driver:
                return False

            try:
                # Initialize managers
                gmail_manager = LoginManager(driver, email)
                reddit_manager = RedditLoginManager(driver, email)

                # Step 5: Gmail login process
                print(f"\n📧 Step 5: Gmail login process...")

                # Check if Gmail session already exists
                gmail_loaded = gmail_manager.load_session()
                if gmail_loaded:
                    print("✅ Gmail session already exists and loaded")
                else:
                    print("🔑 Gmail login required...")
                    print("\n📧 GMAIL MANUAL LOGIN:")
                    print("-" * 40)
                    print(f"📧 Email: {email}")
                    print(f"🔑 Password: {gmail_password}")
                    print("📋 Steps:")
                    print("   1. Browser will open Gmail login page")
                    print("   2. Enter your email and password manually")
                    print("   3. Complete any 2FA if required")
                    print("   4. Wait until you see Gmail or Google homepage")
                    print("   5. Then press ENTER here")
                    print("-" * 40)

                    # Navigate to Gmail login
                    driver.get("https://accounts.google.com/signin")
                    time.sleep(2)

                    # Wait for manual login
                    input("\n⏳ Press ENTER after Gmail login complete: ")

                    # Verify and save Gmail session
                    if gmail_manager.verify_login():
                        gmail_manager.save_session()
                        print("✅ Gmail login verified and session saved!")
                    else:
                        print("❌ Gmail login verification failed!")
                        return False

                # Step 6: Reddit login process
                print(f"\n🔴 Step 6: Reddit login process...")

                # Navigate to Reddit first
                driver.get("https://www.reddit.com")
                time.sleep(2)

                # Check if Reddit session already exists
                reddit_loaded = reddit_manager.load_reddit_session()
                if reddit_loaded:
                    print("✅ Reddit session already exists and loaded")
                else:
                    print("🔑 Reddit login/signup required...")

                    # Ask user for Reddit action
                    print("\nChoose Reddit action:")
                    print("1. Signup new Reddit account")
                    print("2. Login existing Reddit account")

                    try:
                        reddit_choice = input("Enter choice (1 or 2): ").strip()
                    except KeyboardInterrupt:
                        print("\n❌ Reddit action cancelled")
                        return False

                    if reddit_choice == "1":
                        print("\n🆕 REDDIT MANUAL SIGNUP:")
                        print("-" * 40)
                        print(f"📧 Email: {email}")
                        print(f"🔑 Reddit Password: {reddit_password}")
                        print("📋 Steps:")
                        print("   1. Go to reddit.com/register (or click Sign Up)")
                        print("   2. Enter your email and Reddit password")
                        print("   3. Choose a username")
                        print("   4. Complete signup process")
                        print("   5. Wait until you see Reddit homepage (logged in)")
                        print("   6. Then press ENTER here")
                        print("-" * 40)

                        # Navigate to signup
                        driver.get("https://www.reddit.com/register")
                        time.sleep(2)

                    else:
                        print("\n🔑 REDDIT MANUAL LOGIN:")
                        print("-" * 40)
                        print(f"📧 Email: {email}")
                        print(f"🔑 Reddit Password: {reddit_password}")
                        print("📋 Steps:")
                        print("   1. Go to reddit.com/login (or click Log In)")
                        print("   2. Enter your email and Reddit password")
                        print("   3. Complete login process")
                        print("   4. Wait until you see Reddit homepage (logged in)")
                        print("   5. Then press ENTER here")
                        print("-" * 40)

                        # Navigate to login
                        driver.get("https://www.reddit.com/login")
                        time.sleep(2)

                    # Wait for manual Reddit login/signup
                    input("\n⏳ Press ENTER after Reddit login/signup complete: ")

                    # Verify and save Reddit session
                    if reddit_manager.verify_reddit_login():
                        reddit_manager.save_reddit_session()
                        print("✅ Reddit login verified and session saved!")
                    else:
                        print("❌ Reddit login verification failed!")
                        return False

                # Step 7: Check session status AFTER login
                print(f"\n📂 Step 7: Session status AFTER login...")
                gmail_status_after = self.account_manager.check_session_status(email)
                reddit_status_after = self.account_manager.check_reddit_session_status(email)

                print(f"Gmail status AFTER: {gmail_status_after}")
                print(f"Reddit status AFTER: {reddit_status_after}")

                # Step 8: Show updated combined status
                print(f"\n📊 Step 8: Updated combined account status...")
                updated_accounts = self.account_manager.show_combined_status()

                # Step 9: Final verification
                print(f"\n🔍 Step 9: Final verification...")

                # Navigate to Reddit and verify both sessions
                driver.get("https://www.reddit.com")
                time.sleep(3)

                gmail_verified = gmail_manager.verify_login()
                reddit_verified = reddit_manager.verify_reddit_login()

                print(f"Final Gmail verification: {'✅ Logged in' if gmail_verified else '❌ Not logged in'}")
                print(f"Final Reddit verification: {'✅ Logged in' if reddit_verified else '❌ Not logged in'}")

                current_url = driver.current_url
                print(f"Current URL: {current_url}")

                # Success check
                both_logged_in = gmail_verified and reddit_verified

                print(f"\n📊 FINAL SUMMARY:")
                print(f"   📧 Gmail: {gmail_status_before} → {gmail_status_after}")
                print(f"   🔴 Reddit: {reddit_status_before} → {reddit_status_after}")
                print(f"   🎯 Both logged in: {'✅ YES' if both_logged_in else '❌ NO'}")

                # Keep browser open for inspection
                print(f"\n🔍 Step 10: Browser inspection...")
                print("Browser is now on Reddit with both sessions")
                print("You can inspect the page to verify login status")
                print("Press Enter to close browser...")
                input("Press Enter to finish...")

                return both_logged_in

            except Exception as e:
                print(f"❌ Error: {e}")
                return False
            finally:
                if driver:
                    driver.quit()
                    print("🧹 Browser closed")

        except Exception as e:
            print(f"❌ Error in combined login: {e}")
            return False

    def start_phase2_automation(self):
        """Start Phase 2: AI Posting & Commenting automation"""
        try:
            print("\n🤖 PHASE 2: AI POSTING & COMMENTING")
            print("=" * 60)

            # Step 1: Load existing accounts (Gmail + Reddit logged in)
            print("\n📋 Step 1: Loading existing accounts...")
            combined_accounts = self.account_manager.show_combined_status()

            if not combined_accounts:
                print("❌ No accounts found!")
                print("💡 Please run 'Combined Gmail + Reddit Login' first to setup accounts")
                return False

            # Filter accounts that have both Gmail and Reddit sessions
            logged_in_accounts = []
            for account in combined_accounts:
                gmail_status = self.account_manager.check_session_status(account['email'])
                reddit_status = self.account_manager.check_reddit_session_status(account['email'])

                # Check if both sessions exist (more flexible matching)
                gmail_logged_in = "Session exists" in gmail_status or "Logged In" in gmail_status
                reddit_logged_in = "Session exists" in reddit_status or "Logged In" in reddit_status

                if gmail_logged_in and reddit_logged_in:
                    logged_in_accounts.append(account)

            if not logged_in_accounts:
                print("❌ No accounts with both Gmail and Reddit sessions found!")
                print("💡 Please run 'Combined Gmail + Reddit Login' first to setup accounts")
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

            # Step 3: Show Phase 2 options (Posting, Commenting, Both)
            print("\n🎯 Step 3: Activity Type Selection")
            print("-" * 40)
            print("1. Posting Only")
            print("2. Commenting Only")
            print("3. Both Posting & Commenting")

            try:
                activity_choice = input("\nSelect activity type (1-3): ").strip()
            except KeyboardInterrupt:
                print("❌ Activity selection cancelled!")
                return False

            # Step 4: Target subreddit selection
            print("\n🎯 Step 4: Target Subreddit Selection")
            print("-" * 40)

            # Predefined safe subreddits for testing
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
                subreddit_choice = input(f"\nSelect subreddit(s) (1-{len(available_subreddits) + 1}, comma-separated for multiple): ").strip()
            except KeyboardInterrupt:
                print("❌ Subreddit selection cancelled!")
                return False

            # Parse subreddit selection
            selected_subreddits = []
            try:
                choices = [int(x.strip()) for x in subreddit_choice.split(',')]
                for choice in choices:
                    if 1 <= choice <= len(available_subreddits):
                        selected_subreddits.append(available_subreddits[choice - 1])
                    elif choice == len(available_subreddits) + 1:
                        custom_subreddit = input("Enter custom subreddit name (without r/): ").strip()
                        if custom_subreddit:
                            selected_subreddits.append(custom_subreddit)
            except ValueError:
                print("❌ Invalid subreddit selection!")
                return False

            if not selected_subreddits:
                print("❌ No subreddits selected!")
                return False

            print(f"✅ Selected subreddits: {selected_subreddits}")

            # Step 5: Execute selected activities
            print("\n🚀 Step 5: Execution and Results")
            print("-" * 40)

            account_data = {
                'email': selected_account['email'],
                'password': selected_account['reddit_password']
            }

            results = {}

            if activity_choice == "1" or activity_choice == "3":
                # Execute posting session
                print("\n📝 Executing Posting Session...")
                posting_result = self.posting_activities.execute_posting_session(
                    account_data, selected_subreddits
                )
                results['posting'] = posting_result

                print(f"\n📊 Posting Results:")
                print(f"   Status: {posting_result['status']}")
                print(f"   Posts Attempted: {posting_result['posts_attempted']}")
                print(f"   Posts Successful: {posting_result['posts_successful']}")
                print(f"   Posts Failed: {posting_result['posts_failed']}")
                print(f"   Success Rate: {posting_result.get('success_rate', 0):.1f}%")

            if activity_choice == "2" or activity_choice == "3":
                # Execute commenting session
                print("\n💬 Executing Commenting Session...")

                # Configure timing for user session (faster than production)
                self.commenting_activities.set_timing_configuration(
                    min_delay=60,  # 1 minute between comments
                    max_delay=120,  # 2 minutes between comments
                    posts_per_subreddit=1  # 1 post per subreddit (for focused testing)
                )

                commenting_result = self.commenting_activities.execute_commenting_session(
                    account_data, selected_subreddits
                )
                results['commenting'] = commenting_result

                print(f"\n📊 Commenting Results:")
                print(f"   Status: {commenting_result['status']}")
                print(f"   Posts Found: {commenting_result['posts_found']}")
                print(f"   Comments Attempted: {commenting_result['comments_attempted']}")
                print(f"   Comments Successful: {commenting_result['comments_successful']}")
                print(f"   Comments Failed: {commenting_result['comments_failed']}")
                print(f"   Success Rate: {commenting_result.get('success_rate', 0):.1f}%")

            # Step 6: Show comprehensive results
            print("\n📈 Step 6: Comprehensive Results")
            print("-" * 40)

            if 'posting' in results:
                print("\n📝 Posting Activity Log:")
                self.posting_activities.log_activity_results()

            if 'commenting' in results:
                print("\n💬 Commenting Activity Log:")
                self.commenting_activities.log_activity_results()

            print("\n✅ Phase 2 automation completed successfully!")
            return True

        except Exception as e:
            print(f"❌ Error in Phase 2 automation: {e}")
            self.logger.error(f"Phase 2 automation error: {e}")
            return False



    def start_warmup_process(self):
        """Start warmup process"""
        try:
            self.logger.info("🚀 Starting warmup process...")
            print("\n" + "="*50)
            print("🚀 REDDIT AUTOMATION BOT - WARMUP PROCESS")
            print("="*50)

            # OLD GMAIL WARMUP REMOVED
            # print("\n📧 Starting Gmail warmup...")
            # gmail_success = self.gmail_manager.manage_multiple_gmail_accounts()
            gmail_success = True  # Placeholder for now

            # Start Reddit warmup
            print("\n🔴 Starting Reddit warmup...")
            reddit_success = self.reddit_manager.manage_multiple_reddit_accounts()

            if reddit_success:
                self.logger.info("✅ Reddit warmup completed successfully")
                print("✅ Reddit warmup completed successfully")
            else:
                self.logger.warning("⚠️ Reddit warmup completed with issues")
                print("⚠️ Reddit warmup completed with issues")

            # Overall result
            if gmail_success and reddit_success:
                self.logger.info("🎉 Warmup process completed successfully")
                print("\n🎉 Warmup process completed successfully!")
                return True
            else:
                self.logger.warning("⚠️ Warmup process completed with some issues")
                print("\n⚠️ Warmup process completed with some issues")
                return False

        except Exception as e:
            self.logger.error(f"❌ Error in warmup process: {e}")
            print(f"❌ Error in warmup process: {e}")
            return False

    def coordinate_all_modules(self):
        """Coordinate all modules"""
        try:
            self.logger.info("🔄 Coordinating all modules...")
            print("\n🔄 Coordinating all modules...")

            # OLD DATABASE STATS REMOVED
            # db_stats = self.database.get_database_stats()
            # print(f"📊 Database: {db_stats.get('total_accounts', 0)} total accounts, {db_stats.get('active_accounts', 0)} active")

            # OLD GMAIL SUMMARY REMOVED
            # gmail_summary = self.gmail_manager.get_accounts_summary()
            # print(f"📧 Gmail: {gmail_summary.get('active_accounts', 0)} active accounts")
            print("📊 Simple system - database stats removed")

            # Coordinate warmup activities
            success = self.start_warmup_process()

            if success:
                self.logger.info("✅ All modules coordinated successfully")
                print("✅ All modules coordinated successfully")
            else:
                self.logger.warning("⚠️ Module coordination completed with issues")
                print("⚠️ Module coordination completed with issues")

            return success

        except Exception as e:
            self.logger.error(f"❌ Error coordinating modules: {e}")
            print(f"❌ Error coordinating modules: {e}")
            return False

    def simple_cli_interface(self):
        """Simple CLI interface"""
        try:
            while True:
                print("\n" + "="*50)
                print("🤖 REDDIT AUTOMATION BOT - MAIN MENU")
                print("="*50)
                # OLD COMPLEX GMAIL OPTIONS REMOVED
                # print("1. Start Full Warmup Process")
                # print("2. Gmail Warmup Only")
                print("1. Reddit Warmup Only")
                print("2. Combined Gmail + Reddit Login")
                print("3. Phase 2: AI Posting & Commenting")
                print("4. Exit")
                print("-"*50)

                choice = input("Enter your choice (1-4): ").strip()

                if choice == "1":
                    print("\n🔴 Starting Reddit warmup only...")
                    self.reddit_manager.manage_multiple_reddit_accounts()

                elif choice == "2":
                    print("\n🧪 Starting Combined Gmail + Reddit Login...")
                    success = self.combined_gmail_reddit_login()
                    if success:
                        print("\n✅ Combined login completed successfully!")
                    else:
                        print("\n❌ Combined login failed!")

                elif choice == "3":
                    print("\n🤖 Starting Phase 2: AI Posting & Commenting...")
                    success = self.start_phase2_automation()
                    if success:
                        print("\n✅ Phase 2 automation completed successfully!")
                    else:
                        print("\n❌ Phase 2 automation failed!")

                elif choice == "4":
                    print("\n👋 Exiting Reddit Automation Bot...")
                    self.logger.info("Bot shutdown by user")
                    break

                else:
                    print("❌ Invalid choice. Please enter 1-4.")

                input("\nPress Enter to continue...")

        except KeyboardInterrupt:
            print("\n\n👋 Bot stopped by user (Ctrl+C)")
            self.logger.info("Bot stopped by user interrupt")
        except Exception as e:
            self.logger.error(f"❌ Error in CLI interface: {e}")
            print(f"❌ Error in CLI interface: {e}")

    # OLD DATABASE STATS METHOD REMOVED
    # def show_database_stats(self):
    #     """Show database statistics"""
    #     # OLD COMPLEX SYSTEM - MOVED TO BACKUP

    # OLD GMAIL ACCOUNT SELECTION MENU REMOVED
    # def gmail_account_selection_menu(self):
    #     """OLD COMPLEX GMAIL SYSTEM - MOVED TO BACKUP"""
    #     pass

    # OLD GMAIL PROCESSING METHODS REMOVED
    # def process_selected_account(self, account_name, account_data, has_session):
    # def process_saved_session_account(self, account_name, account_data):
    # def process_unsaved_session_account(self, account_name, account_data):
    # def process_all_accounts_with_session_check(self):
    # def show_account_health(self):
    #     """OLD COMPLEX GMAIL SYSTEM - MOVED TO BACKUP"""
    #     pass

    def run(self):
        """Main entry point"""
        try:
            self.logger.info(f"🚀 Starting {BotSettings.BOT_NAME} v{BotSettings.BOT_VERSION}")
            print(f"\n🚀 Starting {BotSettings.BOT_NAME} v{BotSettings.BOT_VERSION}")
            print(f"Author: {BotSettings.BOT_AUTHOR}")
            print(f"Debug Mode: {BotSettings.DEBUG_MODE}")

            # Start CLI interface
            self.simple_cli_interface()

        except Exception as e:
            self.logger.error(f"❌ Critical error in main controller: {e}")
            self.logger.error(traceback.format_exc())
            print(f"❌ Critical error: {e}")
            return False

def main():
    """Main function"""
    try:
        # Create and run bot controller
        bot = MainBotController()
        bot.run()

    except Exception as e:
        print(f"❌ Fatal error: {e}")
        logging.error(f"Fatal error: {e}")
        logging.error(traceback.format_exc())
        return 1

    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
