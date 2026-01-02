"""
Reddit login and session management for Reddit Bot
Adapted from Gmail login manager structure
"""
import pickle
from pathlib import Path
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys

class RedditLoginManager:
    def __init__(self, driver, email):
        """Setup Reddit session file path using email"""
        self.driver = driver
        self.email = email
        self.sessions_dir = Path("reddit_bot/sessions")
        self.sessions_dir.mkdir(exist_ok=True)
        # Reddit session file format: reddit_{email_safe}.session
        safe_email = email.replace('@', '_at_').replace('.', '_dot_')
        self.session_file = self.sessions_dir / f"reddit_{safe_email}.session"

    def load_reddit_session(self):
        """Load Reddit cookies, verify Reddit login"""
        if not self.session_file.exists():
            return False

        try:
            print("📂 Loading saved Reddit session...")
            self.driver.get("https://www.reddit.com")
            self.human_delay()

            # Load cookies from pickle file
            with open(self.session_file, 'rb') as f:
                cookies = pickle.load(f)

            # Apply each cookie to browser
            for cookie in cookies:
                try:
                    self.driver.add_cookie(cookie)
                except:
                    pass

            # Refresh and check
            self.driver.refresh()
            self.human_delay()

            # Verify Reddit login
            if self.verify_reddit_login():
                print("✅ Reddit session loaded successfully - User appears to be logged in")
                return True
            else:
                print(f"⚠️ Reddit session verification failed")
                return False

        except Exception as e:
            print(f"⚠️ Reddit session loading failed: {e}")

        return False

    def save_reddit_session(self):
        """Save Reddit cookies to pickle file"""
        try:
            with open(self.session_file, 'wb') as f:
                pickle.dump(self.driver.get_cookies(), f)
            print("💾 Reddit session saved successfully")
        except Exception as e:
            print(f"⚠️ Reddit session save failed: {e}")

    def fresh_reddit_signup(self, reddit_password):
        """Signup with email/password on Reddit"""
        try:
            print("🆕 Starting Reddit signup...")
            self.driver.get("https://www.reddit.com/register")
            self.human_delay()

            # Wait for page to load
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )

            # Try to find email input field
            try:
                # Look for email input (Reddit signup form)
                email_input = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.NAME, "email"))
                )
                
                # Enter email
                self.human_type(email_input, self.email)
                self.human_delay()

                # Look for password input
                password_input = self.driver.find_element(By.NAME, "password")
                self.human_type(password_input, reddit_password)
                self.human_delay()

                # Generate username from email (before @ symbol)
                username = self.email.split('@')[0]
                try:
                    username_input = self.driver.find_element(By.NAME, "username")
                    self.human_type(username_input, username)
                    self.human_delay()
                except:
                    pass

                # Look for signup/continue button
                signup_buttons = [
                    (By.XPATH, "//button[contains(text(), 'Sign up') or contains(text(), 'Continue') or contains(text(), 'Create account')]"),
                    (By.CSS_SELECTOR, "button[type='submit']"),
                    (By.XPATH, "//input[@type='submit']")
                ]

                for selector_type, selector in signup_buttons:
                    try:
                        signup_btn = self.driver.find_element(selector_type, selector)
                        signup_btn.click()
                        self.human_delay()
                        break
                    except:
                        continue

                # Wait for signup completion or redirect
                self.human_delay(3, 6)

                # Verify signup success
                if self.verify_reddit_login():
                    self.save_reddit_session()
                    print("✅ Reddit signup successful & session saved")
                    return True
                else:
                    print("⚠️ Reddit signup completed but verification failed")
                    return False

            except Exception as e:
                print(f"⚠️ Reddit signup form interaction failed: {e}")
                return False

        except Exception as e:
            print(f"❌ Reddit signup failed: {e}")
            return False

    def fresh_reddit_login(self, reddit_password):
        """Login with email/password on Reddit"""
        try:
            print("🔑 Starting Reddit login...")
            self.driver.get("https://www.reddit.com/login")
            self.human_delay()

            # Wait for page to load
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )

            # Try to find username/email input field
            try:
                # Look for username/email input (Reddit login form)
                login_inputs = [
                    (By.NAME, "username"),
                    (By.NAME, "email"),
                    (By.ID, "loginUsername"),
                    (By.CSS_SELECTOR, "input[placeholder*='username' i]"),
                    (By.CSS_SELECTOR, "input[placeholder*='email' i]")
                ]

                username_input = None
                for selector_type, selector in login_inputs:
                    try:
                        username_input = self.driver.find_element(selector_type, selector)
                        break
                    except:
                        continue

                if not username_input:
                    raise Exception("Could not find username/email input field")

                # Enter email/username
                self.human_type(username_input, self.email)
                self.human_delay()

                # Look for password input
                password_inputs = [
                    (By.NAME, "password"),
                    (By.ID, "loginPassword"),
                    (By.CSS_SELECTOR, "input[type='password']")
                ]

                password_input = None
                for selector_type, selector in password_inputs:
                    try:
                        password_input = self.driver.find_element(selector_type, selector)
                        break
                    except:
                        continue

                if not password_input:
                    raise Exception("Could not find password input field")

                self.human_type(password_input, reddit_password)
                self.human_delay()

                # Look for login button
                login_buttons = [
                    (By.XPATH, "//button[contains(text(), 'Log in') or contains(text(), 'Sign in') or contains(text(), 'Login')]"),
                    (By.CSS_SELECTOR, "button[type='submit']"),
                    (By.XPATH, "//input[@type='submit']")
                ]

                for selector_type, selector in login_buttons:
                    try:
                        login_btn = self.driver.find_element(selector_type, selector)
                        login_btn.click()
                        self.human_delay()
                        break
                    except:
                        continue

                # Wait for login completion
                self.human_delay(3, 6)

                # Verify login success
                if self.verify_reddit_login():
                    self.save_reddit_session()
                    print("✅ Reddit login successful & session saved")
                    return True
                else:
                    print("⚠️ Reddit login completed but verification failed")
                    return False

            except Exception as e:
                print(f"⚠️ Reddit login form interaction failed: {e}")
                return False

        except Exception as e:
            print(f"❌ Reddit login failed: {e}")
            return False

    def verify_reddit_login(self):
        """Check if logged in to Reddit"""
        try:
            current_url = self.driver.current_url
            page_source = self.driver.page_source.lower()

            # Check Reddit login indicators
            login_indicators = [
                "reddit.com" in current_url and "login" not in current_url and "register" not in current_url,
                "logout" in page_source,
                "sign out" in page_source,
                "my profile" in page_source,
                "user menu" in page_source,
                "create post" in page_source,
                "/user/" in page_source
            ]

            if any(login_indicators):
                print("✅ Reddit login verification successful")
                return True
            else:
                print(f"❌ Reddit login verification failed - Current URL: {current_url}")
                return False

        except Exception as e:
            print(f"❌ Reddit login verification error: {e}")
            return False

    def human_delay(self, min_delay=1.0, max_delay=4.0):
        """Random delays between actions for anti-detection"""
        import time
        import random
        delay = random.uniform(min_delay, max_delay)
        time.sleep(delay)

    def human_type(self, element, text):
        """Character-by-character typing with random delays"""
        import time
        import random
        for char in text:
            element.send_keys(char)
            time.sleep(random.uniform(0.05, 0.2))  # 50-200ms per character
