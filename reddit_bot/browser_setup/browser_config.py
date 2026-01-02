import json
import os
from datetime import datetime
from .anti_detect import AntiDetectBrowser
from .proxy_handler import ProxyHandler

class BrowserConfigManager:
    def __init__(self):
        self.anti_detect = AntiDetectBrowser()
        self.proxy_handler = ProxyHandler()
        self.driver = None
        self.current_proxy = None
        self.fingerprint_file = "reddit_bot/data_storage/fingerprints.json"

    def create_browser_instance(self):
        """Create browser instance with all settings (anti-detect + proxy)"""
        try:
            print("🚀 Creating browser instance...")

            # Skip proxy for testing
            self.current_proxy = None
            print("🔗 Using direct connection (no proxy for testing)")

            # Setup Chrome options with anti-detect
            options = self.anti_detect.setup_chrome_options()

            # Create browser with all settings
            self.driver = self.anti_detect.create_browser()

            if self.driver:
                print("✅ Browser instance created successfully")
                # Save fingerprint data
                self.save_browser_fingerprint()
                return self.driver
            else:
                print("❌ Failed to create browser instance")
                return None

        except Exception as e:
            print(f"❌ Error creating browser instance: {e}")
            return None

    def startup_browser(self):
        """Handle browser startup"""
        try:
            if not self.driver:
                self.driver = self.create_browser_instance()

            if self.driver:
                # Navigate to a test page to verify everything works
                self.driver.get("https://httpbin.org/ip")
                print("✅ Browser startup successful")
                return True
            else:
                print("❌ Browser startup failed")
                return False

        except Exception as e:
            print(f"❌ Browser startup error: {e}")
            return False

    def shutdown_browser(self):
        """Handle browser shutdown"""
        try:
            if self.driver:
                self.driver.quit()
                self.driver = None
                print("✅ Browser shutdown successful")
                return True
            else:
                print("⚠️ No browser instance to shutdown")
                return True

        except Exception as e:
            print(f"❌ Browser shutdown error: {e}")
            return False

    def save_browser_fingerprint(self):
        """Save browser fingerprint data"""
        try:
            if not self.driver:
                print("⚠️ No browser instance to get fingerprint from")
                return

            # Get fingerprint data
            fingerprint = self.anti_detect.get_browser_fingerprint(self.driver)

            if fingerprint:
                # Add timestamp and proxy info
                fingerprint_data = {
                    'timestamp': datetime.now().isoformat(),
                    'proxy': self.current_proxy,
                    'fingerprint': fingerprint
                }

                # Load existing fingerprints
                fingerprints = self.load_fingerprints()
                fingerprints.append(fingerprint_data)

                # Save to file
                os.makedirs(os.path.dirname(self.fingerprint_file), exist_ok=True)
                with open(self.fingerprint_file, 'w') as f:
                    json.dump(fingerprints, f, indent=2)

                print("✅ Browser fingerprint saved")
            else:
                print("❌ Failed to get browser fingerprint")

        except Exception as e:
            print(f"❌ Error saving fingerprint: {e}")

    def load_fingerprints(self):
        """Load existing fingerprints"""
        try:
            if os.path.exists(self.fingerprint_file):
                with open(self.fingerprint_file, 'r') as f:
                    return json.load(f)
            return []
        except Exception as e:
            print(f"❌ Error loading fingerprints: {e}")
            return []

    def get_browser(self):
        """Get current browser instance"""
        return self.driver

    def restart_browser(self):
        """Restart browser with new settings"""
        print("🔄 Restarting browser...")
        self.shutdown_browser()
        return self.startup_browser()
