"""
Login and session management for Reddit Bot
Adapted from Google Review Bot approach
"""
import pickle
from pathlib import Path
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class LoginManager:
    def __init__(self, driver, email):
        """Setup session file path using email"""
        self.driver = driver
        self.email = email
        self.sessions_dir = Path("reddit_bot/sessions")
        self.sessions_dir.mkdir(exist_ok=True)
        self.session_file = self.sessions_dir / f"{email.replace('@', '_at_').replace('.', '_dot_')}.session"

    def load_session(self):
        """Load pickle file, apply cookies, verify login"""
        if not self.session_file.exists():
            return False

        try:
            print("📂 Loading saved session...")
            self.driver.get("https://accounts.google.com")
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

            # Verify login - check multiple indicators
            current_url = self.driver.current_url
            page_source = self.driver.page_source.lower()

            # Check if we're logged in
            login_indicators = [
                "myaccount.google.com" in current_url,
                "accounts.google.com/signin" not in current_url,
                "google.com" in current_url and "signin" not in current_url,
                "account_menu" in page_source,
                "sign out" in page_source,
                "profile" in page_source
            ]

            if any(login_indicators):
                print("✅ Session loaded successfully - User appears to be logged in")
                return True
            else:
                print(f"⚠️ Session verification failed - Current URL: {current_url}")
                return False

        except Exception as e:
            print(f"⚠️ Session loading failed: {e}")

        return False

    def fresh_login(self, password):
        """Automatic login with email/password"""
        try:
            print("🌐 Opening Gmail login...")
            self.driver.get("https://accounts.google.com/signin")
            self.human_delay()

            # Email input
            email_input = WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.ID, "identifierId"))
            )

            # Human-like typing
            self.human_type(email_input, self.email)
            self.human_delay()

            # Next button
            next_btn = self.driver.find_element(By.ID, "identifierNext")
            next_btn.click()
            self.human_delay()

            # Password input
            password_input = WebDriverWait(self.driver, 15).until(
                EC.element_to_be_clickable((By.NAME, "password"))
            )

            self.human_type(password_input, password)
            self.human_delay()

            # Password next
            password_next = self.driver.find_element(By.ID, "passwordNext")
            password_next.click()

            # Wait for login completion
            try:
                WebDriverWait(self.driver, 20).until(
                    lambda driver: "accounts.google.com/signin" not in driver.current_url
                )
            except:
                # Check if we're on a different Google page (might be logged in)
                if "google.com" in self.driver.current_url and "signin" not in self.driver.current_url:
                    pass  # Likely logged in successfully
                else:
                    raise

            # Save session
            self.save_session()
            print("✅ Login successful & session saved")
            return True

        except Exception as e:
            print(f"❌ Login failed: {e}")
            return False

    def save_session(self):
        """Save browser cookies to pickle file"""
        try:
            with open(self.session_file, 'wb') as f:
                pickle.dump(self.driver.get_cookies(), f)
            print("💾 Session saved successfully")
        except Exception as e:
            print(f"⚠️ Session save failed: {e}")

    def verify_login(self):
        """Check if login successful"""
        try:
            current_url = self.driver.current_url
            page_source = self.driver.page_source.lower()

            # Check login indicators
            login_indicators = [
                "myaccount.google.com" in current_url,
                "accounts.google.com/signin" not in current_url,
                "google.com" in current_url and "signin" not in current_url,
                "account_menu" in page_source,
                "sign out" in page_source,
                "profile" in page_source
            ]

            if any(login_indicators):
                print("✅ Login verification successful")
                return True
            else:
                print(f"❌ Login verification failed - Current URL: {current_url}")
                return False

        except Exception as e:
            print(f"❌ Login verification error: {e}")
            return False

    def human_delay(self, min_delay=1.0, max_delay=4.0):
        """Random delays between actions"""
        import time
        import random
        delay = random.uniform(min_delay, max_delay)
        time.sleep(delay)

    def human_type(self, element, text):
        """Type with random character delays"""
        import time
        import random
        for char in text:
            element.send_keys(char)
            time.sleep(random.uniform(0.05, 0.2))  # 50-200ms per character
