"""
Combined Gmail and Reddit login management for Reddit Bot
Handles both Gmail and Reddit sessions together
"""
import time
from pathlib import Path
from .login_manager import LoginManager
from .reddit_login_manager import RedditLoginManager

class CombinedLoginManager:
    def __init__(self, driver, email):
        """Setup both Gmail and Reddit managers"""
        self.driver = driver
        self.email = email
        
        # Initialize both login managers
        self.gmail_manager = LoginManager(driver, email)
        self.reddit_manager = RedditLoginManager(driver, email)
        
        # Track login states
        self.gmail_logged_in = False
        self.reddit_logged_in = False

    def load_all_sessions(self):
        """Load Gmail + Reddit sessions"""
        print("🔐 COMBINED SESSION LOADING")
        print("=" * 50)
        
        # Load Gmail session
        print("\n📧 Step 1: Loading Gmail session...")
        gmail_loaded = self.gmail_manager.load_session()
        self.gmail_logged_in = gmail_loaded
        
        if gmail_loaded:
            print("✅ Gmail session loaded successfully")
        else:
            print("❌ Gmail session not found or expired")
        
        # Load Reddit session
        print("\n🔴 Step 2: Loading Reddit session...")
        reddit_loaded = self.reddit_manager.load_reddit_session()
        self.reddit_logged_in = reddit_loaded
        
        if reddit_loaded:
            print("✅ Reddit session loaded successfully")
        else:
            print("❌ Reddit session not found or expired")
        
        # Summary
        print(f"\n📊 SESSION LOADING SUMMARY:")
        print(f"   📧 Gmail: {'✅ Loaded' if gmail_loaded else '❌ Not loaded'}")
        print(f"   🔴 Reddit: {'✅ Loaded' if reddit_loaded else '❌ Not loaded'}")
        
        return gmail_loaded, reddit_loaded

    def ensure_gmail_login(self, gmail_password=None, manual_login=False):
        """Ensure Gmail is logged in first"""
        print("\n🔐 ENSURING GMAIL LOGIN")
        print("-" * 30)
        
        if self.gmail_logged_in:
            print("✅ Gmail already logged in")
            return True
        
        print("🔑 Gmail login required...")
        
        if manual_login:
            print("👤 Manual Gmail login mode...")
            print("Please login manually in the browser window...")
            print("After successful login, press Enter to continue...")
            
            # Navigate to Gmail login
            self.driver.get("https://accounts.google.com/signin")
            time.sleep(2)
            
            # Wait for manual login
            input("⏳ Press ENTER after Gmail login complete: ")
            
            # Verify and save
            if self.gmail_manager.verify_login():
                self.gmail_manager.save_session()
                self.gmail_logged_in = True
                print("✅ Gmail manual login successful & session saved")
                return True
            else:
                print("❌ Gmail manual login verification failed")
                return False
        else:
            if gmail_password:
                # Automatic login
                success = self.gmail_manager.fresh_login(gmail_password)
                self.gmail_logged_in = success
                return success
            else:
                print("❌ Gmail password required for automatic login")
                return False

    def ensure_reddit_login(self, reddit_password=None, signup_mode=False, manual_login=False):
        """Ensure Reddit is logged in (signup if needed)"""
        print("\n🔴 ENSURING REDDIT LOGIN")
        print("-" * 30)
        
        if self.reddit_logged_in:
            print("✅ Reddit already logged in")
            return True
        
        print("🔑 Reddit login required...")
        
        if manual_login:
            print("👤 Manual Reddit login/signup mode...")
            
            if signup_mode:
                print("🆕 Navigate to Reddit signup page...")
                self.driver.get("https://www.reddit.com/register")
            else:
                print("🔑 Navigate to Reddit login page...")
                self.driver.get("https://www.reddit.com/login")
            
            time.sleep(2)
            
            print(f"📧 Email: {self.email}")
            if reddit_password:
                print(f"🔑 Reddit Password: {reddit_password}")
            
            print("Please complete Reddit login/signup manually...")
            input("⏳ Press ENTER after Reddit login/signup complete: ")
            
            # Verify and save
            if self.reddit_manager.verify_reddit_login():
                self.reddit_manager.save_reddit_session()
                self.reddit_logged_in = True
                print("✅ Reddit manual login/signup successful & session saved")
                return True
            else:
                print("❌ Reddit manual login/signup verification failed")
                return False
        else:
            if reddit_password:
                if signup_mode:
                    # Automatic signup
                    success = self.reddit_manager.fresh_reddit_signup(reddit_password)
                else:
                    # Automatic login
                    success = self.reddit_manager.fresh_reddit_login(reddit_password)
                
                self.reddit_logged_in = success
                return success
            else:
                print("❌ Reddit password required for automatic login/signup")
                return False

    def navigate_to_reddit_logged_in(self):
        """Go to Reddit with both sessions"""
        print("\n🎯 NAVIGATING TO REDDIT")
        print("-" * 30)
        
        if not self.gmail_logged_in:
            print("⚠️ Warning: Gmail not logged in")
        
        if not self.reddit_logged_in:
            print("⚠️ Warning: Reddit not logged in")
        
        print("🔴 Navigating to reddit.com...")
        self.driver.get("https://www.reddit.com")
        time.sleep(3)
        
        # Verify final state
        current_url = self.driver.current_url
        print(f"📍 Current URL: {current_url}")
        
        if "reddit.com" in current_url.lower():
            print("✅ Successfully navigated to Reddit")
            return True
        else:
            print("❌ Failed to navigate to Reddit")
            return False

    def verify_both_logins(self):
        """Check both Gmail and Reddit login status"""
        print("\n🔍 VERIFYING BOTH LOGINS")
        print("-" * 30)
        
        # Verify Gmail
        gmail_verified = self.gmail_manager.verify_login()
        print(f"📧 Gmail verification: {'✅ Logged in' if gmail_verified else '❌ Not logged in'}")
        
        # Verify Reddit
        reddit_verified = self.reddit_manager.verify_reddit_login()
        print(f"🔴 Reddit verification: {'✅ Logged in' if reddit_verified else '❌ Not logged in'}")
        
        # Update states
        self.gmail_logged_in = gmail_verified
        self.reddit_logged_in = reddit_verified
        
        # Summary
        both_logged_in = gmail_verified and reddit_verified
        print(f"\n📊 VERIFICATION SUMMARY:")
        print(f"   📧 Gmail: {'✅ Verified' if gmail_verified else '❌ Failed'}")
        print(f"   🔴 Reddit: {'✅ Verified' if reddit_verified else '❌ Failed'}")
        print(f"   🎯 Both logged in: {'✅ YES' if both_logged_in else '❌ NO'}")
        
        return gmail_verified, reddit_verified

    def get_login_status(self):
        """Get current login status for both services"""
        return {
            'gmail_logged_in': self.gmail_logged_in,
            'reddit_logged_in': self.reddit_logged_in,
            'both_logged_in': self.gmail_logged_in and self.reddit_logged_in
        }

    def full_login_flow(self, gmail_password=None, reddit_password=None, 
                       manual_gmail=False, manual_reddit=False, reddit_signup=False):
        """Complete login flow: Gmail → Reddit → Navigate"""
        print("🚀 STARTING FULL LOGIN FLOW")
        print("=" * 60)
        
        # Step 1: Load existing sessions
        gmail_loaded, reddit_loaded = self.load_all_sessions()
        
        # Step 2: Ensure Gmail login
        if not gmail_loaded:
            gmail_success = self.ensure_gmail_login(gmail_password, manual_gmail)
            if not gmail_success:
                print("❌ Gmail login failed - aborting flow")
                return False
        
        # Step 3: Ensure Reddit login
        if not reddit_loaded:
            reddit_success = self.ensure_reddit_login(reddit_password, reddit_signup, manual_reddit)
            if not reddit_success:
                print("❌ Reddit login failed - aborting flow")
                return False
        
        # Step 4: Navigate to Reddit
        navigation_success = self.navigate_to_reddit_logged_in()
        if not navigation_success:
            print("❌ Navigation failed")
            return False
        
        # Step 5: Final verification
        gmail_verified, reddit_verified = self.verify_both_logins()
        
        # Final result
        success = gmail_verified and reddit_verified and navigation_success
        
        print("\n" + "=" * 60)
        print("🎯 FULL LOGIN FLOW RESULT")
        print("=" * 60)
        
        if success:
            print("✅ FULL LOGIN FLOW SUCCESSFUL!")
            print("✅ Both Gmail and Reddit sessions active")
            print("✅ Successfully on reddit.com")
            print("✅ Ready for Reddit automation!")
        else:
            print("❌ FULL LOGIN FLOW FAILED!")
            print("❌ Check individual login steps above")
        
        print("=" * 60)
        
        return success
