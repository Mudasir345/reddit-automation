import time
import random
import string
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from ..human_behavior.timing import TimingManager
# OLD COMPLEX SYSTEM IMPORTS REMOVED
# from ..data_storage.database import SimpleDatabase
# from ..data_storage.cookies_handler import CookiesHandler
# from ..data_storage.session_handler import SessionHandler

class RedditAccountCreator:
    def __init__(self, driver):
        self.driver = driver
        self.timing = TimingManager()
        # OLD COMPLEX SYSTEM REMOVED
        # self.database = SimpleDatabase()
        # self.cookies_handler = CookiesHandler()
        # self.session_handler = SessionHandler()
        self.wait = WebDriverWait(driver, 20)
    
    def automate_reddit_account_creation(self, gmail_email, gmail_password, account_name):
        """Automate Reddit account creation"""
        try:
            print(f"🚀 Starting Reddit account creation for: {gmail_email}")
            
            # Navigate to Reddit signup
            self.driver.get("https://www.reddit.com/register")
            self.timing.page_load_wait()
            
            # Generate Reddit username and password
            reddit_username = self.generate_reddit_username()
            reddit_password = self.generate_reddit_password()
            
            print(f"👤 Generated username: {reddit_username}")
            
            # Fill signup form
            if not self.fill_signup_form(gmail_email, reddit_username, reddit_password):
                return False
            
            # Handle captcha if needed
            if not self.handle_captcha_basic():
                return False
            
            # Submit registration
            if not self.submit_registration():
                return False
            
            # Verify account creation
            if self.verify_account_creation():
                # OLD SAVE CREDENTIALS REMOVED
                # self.save_account_credentials(account_name, gmail_email, gmail_password,
                #                             reddit_username, reddit_password)
                print(f"✅ Reddit account created successfully: {reddit_username}")
                print("💾 Account credentials saving disabled (old system removed)")
                return True
            else:
                print(f"❌ Reddit account creation failed for: {gmail_email}")
                return False
                
        except Exception as e:
            print(f"❌ Error in Reddit account creation: {e}")
            return False
    
    def use_gmail_credentials(self, gmail_email, gmail_password):
        """Use Gmail credentials for Reddit signup"""
        try:
            print(f"📧 Using Gmail credentials: {gmail_email}")
            
            # Check if we need to verify email
            email_verification_elements = [
                (By.XPATH, "//*[contains(text(), 'verify') and contains(text(), 'email')]"),
                (By.XPATH, "//*[contains(text(), 'check your email')]"),
                (By.XPATH, "//*[contains(text(), 'confirmation')]")
            ]
            
            for selector_type, selector_value in email_verification_elements:
                try:
                    element = self.driver.find_element(selector_type, selector_value)
                    if element.is_displayed():
                        print("📧 Email verification required")
                        print("Please check Gmail and verify email manually...")
                        input("Press Enter after email verification is complete...")
                        return True
                except:
                    continue
            
            print("✅ Gmail credentials processed")
            return True
            
        except Exception as e:
            print(f"❌ Error using Gmail credentials: {e}")
            return False
    
    def fill_signup_form(self, email, username, password):
        """Fill Reddit signup form"""
        try:
            print("📝 Filling signup form...")
            
            # Wait for form to load
            self.timing.page_load_wait()
            
            # Fill email field
            email_selectors = [
                (By.NAME, "email"),
                (By.ID, "regEmail"),
                (By.XPATH, "//input[@type='email']"),
                (By.XPATH, "//input[@placeholder*='email' or @placeholder*='Email']")
            ]
            
            email_field = self.find_element_by_selectors(email_selectors)
            if email_field:
                email_field.clear()
                self.type_human_like(email_field, email)
                print("✅ Email entered")
            else:
                print("❌ Email field not found")
                return False
            
            self.timing.human_like_timing_patterns("typing")
            
            # Fill username field
            username_selectors = [
                (By.NAME, "username"),
                (By.ID, "regUsername"),
                (By.XPATH, "//input[@placeholder*='username' or @placeholder*='Username']")
            ]
            
            username_field = self.find_element_by_selectors(username_selectors)
            if username_field:
                username_field.clear()
                self.type_human_like(username_field, username)
                print("✅ Username entered")
            else:
                print("❌ Username field not found")
                return False
            
            self.timing.human_like_timing_patterns("typing")
            
            # Fill password field
            password_selectors = [
                (By.NAME, "password"),
                (By.ID, "regPassword"),
                (By.XPATH, "//input[@type='password']"),
                (By.XPATH, "//input[@placeholder*='password' or @placeholder*='Password']")
            ]
            
            password_field = self.find_element_by_selectors(password_selectors)
            if password_field:
                password_field.clear()
                self.type_human_like(password_field, password)
                print("✅ Password entered")
            else:
                print("❌ Password field not found")
                return False
            
            print("✅ Signup form filled successfully")
            return True
            
        except Exception as e:
            print(f"❌ Error filling signup form: {e}")
            return False
    
    def handle_captcha_basic(self):
        """Handle captcha (basic)"""
        try:
            print("🤖 Checking for captcha...")
            
            # Wait a bit for captcha to appear
            time.sleep(3)
            
            # Common captcha selectors
            captcha_selectors = [
                (By.CLASS_NAME, "recaptcha"),
                (By.ID, "recaptcha"),
                (By.XPATH, "//*[contains(@class, 'captcha')]"),
                (By.XPATH, "//*[contains(@id, 'captcha')]"),
                (By.XPATH, "//iframe[contains(@src, 'recaptcha')]")
            ]
            
            captcha_found = False
            for selector_type, selector_value in captcha_selectors:
                try:
                    captcha_element = self.driver.find_element(selector_type, selector_value)
                    if captcha_element.is_displayed():
                        captcha_found = True
                        break
                except:
                    continue
            
            if captcha_found:
                print("🤖 Captcha detected - Manual intervention required")
                print("Please solve the captcha manually and press Enter to continue...")
                input("Press Enter after solving captcha...")
                
                # Wait for captcha completion
                self.timing.page_load_wait()
                print("✅ Captcha handled")
            else:
                print("✅ No captcha found")
            
            return True
            
        except Exception as e:
            print(f"❌ Error handling captcha: {e}")
            return False
    
    def submit_registration(self):
        """Submit registration form"""
        try:
            print("📤 Submitting registration...")
            
            # Find submit button
            submit_selectors = [
                (By.XPATH, "//button[@type='submit']"),
                (By.XPATH, "//button[contains(text(), 'Sign up') or contains(text(), 'Register')]"),
                (By.XPATH, "//input[@type='submit']"),
                (By.CLASS_NAME, "signup-button"),
                (By.ID, "register-button")
            ]
            
            submit_button = self.find_element_by_selectors(submit_selectors)
            if submit_button:
                self.timing.human_like_timing_patterns("clicking")
                submit_button.click()
                print("✅ Registration submitted")
                
                # Wait for response
                self.timing.page_load_wait()
                return True
            else:
                print("❌ Submit button not found")
                return False
                
        except Exception as e:
            print(f"❌ Error submitting registration: {e}")
            return False
    
    def verify_account_creation(self):
        """Verify account creation"""
        try:
            print("✅ Verifying account creation...")
            
            # Wait for page to load
            time.sleep(5)
            
            # Check for success indicators
            success_indicators = [
                "reddit.com/user/",
                "Welcome to Reddit",
                "Account created",
                "registration successful"
            ]
            
            current_url = self.driver.current_url
            page_source = self.driver.page_source.lower()
            
            # Check URL for success
            for indicator in success_indicators:
                if indicator.lower() in current_url.lower():
                    print(f"✅ Account creation verified by URL: {indicator}")
                    return True
            
            # Check page content
            for indicator in success_indicators:
                if indicator.lower() in page_source:
                    print(f"✅ Account creation verified by content: {indicator}")
                    return True
            
            # Check if we're redirected to Reddit homepage or user page
            if "reddit.com" in current_url and "register" not in current_url:
                print("✅ Account creation verified - redirected to Reddit")
                return True
            
            print("❌ Account creation verification failed")
            return False
            
        except Exception as e:
            print(f"❌ Error verifying account creation: {e}")
            return False
    
    # OLD SAVE CREDENTIALS METHOD REMOVED
    # def save_account_credentials(self, account_name, gmail_email, gmail_password,
    #                            reddit_username, reddit_password):
    #     """OLD COMPLEX SYSTEM - MOVED TO BACKUP"""
    #     pass
    
    def generate_reddit_username(self):
        """Generate random Reddit username"""
        adjectives = ['Cool', 'Smart', 'Quick', 'Bright', 'Swift', 'Bold', 'Wise', 'Fast']
        nouns = ['Tiger', 'Eagle', 'Wolf', 'Lion', 'Bear', 'Fox', 'Hawk', 'Shark']
        numbers = random.randint(10, 999)
        
        username = f"{random.choice(adjectives)}{random.choice(nouns)}{numbers}"
        return username
    
    def generate_reddit_password(self):
        """Generate secure Reddit password"""
        length = random.randint(12, 16)
        characters = string.ascii_letters + string.digits + "!@#$%"
        password = ''.join(random.choice(characters) for _ in range(length))
        return password
    
    def find_element_by_selectors(self, selectors):
        """Find element using multiple selectors"""
        for selector_type, selector_value in selectors:
            try:
                element = self.wait.until(
                    EC.presence_of_element_located((selector_type, selector_value))
                )
                if element.is_displayed():
                    return element
            except:
                continue
        return None
    
    def type_human_like(self, element, text):
        """Type text in human-like manner"""
        for char in text:
            element.send_keys(char)
            time.sleep(random.uniform(0.05, 0.15))
