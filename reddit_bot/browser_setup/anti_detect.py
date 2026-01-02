import undetected_chromedriver as uc
from selenium.webdriver.chrome.options import Options
import random
from fake_useragent import UserAgent

class AntiDetectBrowser:
    def __init__(self):
        self.ua = UserAgent()

    def get_random_resolution(self):
        """Get random screen resolution"""
        resolutions = [
            (1920, 1080), (1366, 768), (1440, 900),
            (1536, 864), (1280, 720), (1600, 900)
        ]
        return random.choice(resolutions)

    def setup_chrome_options(self):
        """Setup Chrome options with anti-detect features"""
        options = uc.ChromeOptions()

        # Random user agent
        user_agent = self.ua.random
        options.add_argument(f'--user-agent={user_agent}')

        # Random screen resolution
        width, height = self.get_random_resolution()
        options.add_argument(f'--window-size={width},{height}')

        # Disable WebRTC
        options.add_argument('--disable-webrtc')

        # Canvas fingerprint spoofing
        options.add_argument('--disable-blink-features=AutomationControlled')

        # WebGL fingerprint spoofing
        options.add_argument('--disable-webgl')
        options.add_argument('--disable-webgl2')

        # Additional anti-detect options
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--disable-extensions')

        print(f"✅ Chrome options configured with user agent: {user_agent[:50]}...")
        return options

    def create_browser(self):
        """Create and return configured browser instance"""
        try:
            options = self.setup_chrome_options()

            # Create undetected chrome driver with auto version detection
            driver = uc.Chrome(options=options, use_subprocess=False)

            # Execute script to hide webdriver property
            try:
                driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            except:
                pass  # Ignore if script fails

            print("✅ Anti-detect browser created successfully")
            return driver

        except Exception as e:
            print(f"❌ Error creating browser: {e}")
            # Try with minimal Chrome options as fallback
            try:
                print("🔄 Trying with minimal Chrome options...")
                basic_options = uc.ChromeOptions()
                basic_options.add_argument('--no-sandbox')
                basic_options.add_argument('--disable-dev-shm-usage')
                basic_options.add_argument('--disable-gpu')
                driver = uc.Chrome(options=basic_options, use_subprocess=False)
                print("✅ Basic browser created successfully")
                return driver
            except Exception as e2:
                print(f"❌ Fallback browser creation failed: {e2}")
                # Try with regular selenium as last resort
                try:
                    print("🔄 Trying with regular Selenium Chrome...")
                    from selenium import webdriver
                    from selenium.webdriver.chrome.service import Service
                    from webdriver_manager.chrome import ChromeDriverManager

                    service = Service(ChromeDriverManager().install())
                    regular_options = webdriver.ChromeOptions()
                    regular_options.add_argument('--no-sandbox')
                    regular_options.add_argument('--disable-dev-shm-usage')
                    regular_options.add_argument('--disable-gpu')

                    driver = webdriver.Chrome(service=service, options=regular_options)
                    print("✅ Regular Chrome browser created successfully")
                    return driver
                except Exception as e3:
                    print(f"❌ All browser creation methods failed: {e3}")
                    return None

    def get_browser_fingerprint(self, driver):
        """Get browser fingerprint data"""
        try:
            fingerprint = {
                'user_agent': driver.execute_script("return navigator.userAgent;"),
                'screen_resolution': driver.execute_script("return [screen.width, screen.height];"),
                'timezone': driver.execute_script("return Intl.DateTimeFormat().resolvedOptions().timeZone;"),
                'language': driver.execute_script("return navigator.language;"),
                'platform': driver.execute_script("return navigator.platform;")
            }
            return fingerprint
        except Exception as e:
            print(f"❌ Error getting fingerprint: {e}")
            return None
