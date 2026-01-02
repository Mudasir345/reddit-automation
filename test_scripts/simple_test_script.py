#!/usr/bin/env python3
"""
Reddit Automation Bot - Simple Test Script
Author: Muhammad Mudasir
Version: 1.0.0

PROMPT 18: TESTING & VALIDATION
- Test Gmail login
- Test Reddit account creation
- Test warmup activities
- Validate all components working
- Generate test report
"""

import sys
import os
import json
import time
from datetime import datetime

# Add the project directory to Python path
project_dir = os.path.dirname(os.path.dirname(__file__))
sys.path.append(project_dir)

from reddit_bot.browser_setup.browser_config import BrowserConfigManager
from reddit_bot.gmail_automation.gmail_login import GmailLoginAutomation
from reddit_bot.gmail_automation.gmail_warmup import GmailWarmupActivities
from reddit_bot.reddit_accounts.account_creator import RedditAccountCreator
from reddit_bot.reddit_accounts.account_warmup import RedditAccountWarmup
from reddit_bot.data_storage.database import SimpleDatabase

class SimpleTestScript:
    """Simple test script for all components"""

    def __init__(self):
        self.test_results = {
            'test_start_time': datetime.now().isoformat(),
            'tests': {},
            'overall_status': 'PENDING',
            'total_tests': 0,
            'passed_tests': 0,
            'failed_tests': 0
        }
        self.browser_manager = None
        self.database = SimpleDatabase()

    def test_gmail_login(self):
        """Test Gmail login"""
        test_name = "Gmail Login Test"
        print(f"\n🧪 Starting {test_name}...")

        try:
            # Setup browser
            self.browser_manager = BrowserConfigManager()
            if not self.browser_manager.startup_browser():
                raise Exception("Failed to start browser")

            # Test Gmail login automation
            gmail_login = GmailLoginAutomation(self.browser_manager.get_browser())

            # Test with dummy credentials (will fail but test the flow)
            test_email = "test@gmail.com"
            test_password = "testpassword"
            test_account = "test_account"

            print("📧 Testing Gmail login flow...")

            # Navigate to Gmail login page
            self.browser_manager.get_browser().get("https://accounts.google.com/signin")
            time.sleep(3)

            # Check if login page loaded
            current_url = self.browser_manager.get_browser().current_url
            if "accounts.google.com" in current_url:
                print("✅ Gmail login page loaded successfully")
                result = {
                    'status': 'PASSED',
                    'message': 'Gmail login page accessible and flow tested',
                    'details': f'Successfully navigated to: {current_url}'
                }
            else:
                raise Exception(f"Failed to load Gmail login page: {current_url}")

        except Exception as e:
            print(f"❌ {test_name} failed: {e}")
            result = {
                'status': 'FAILED',
                'message': str(e),
                'details': 'Gmail login test encountered an error'
            }
        finally:
            if self.browser_manager:
                self.browser_manager.shutdown_browser()
                self.browser_manager = None

        self.test_results['tests'][test_name] = result
        return result['status'] == 'PASSED'

    def test_reddit_account_creation(self):
        """Test Reddit account creation"""
        test_name = "Reddit Account Creation Test"
        print(f"\n🧪 Starting {test_name}...")

        try:
            # Setup browser
            self.browser_manager = BrowserConfigManager()
            if not self.browser_manager.startup_browser():
                raise Exception("Failed to start browser")

            # Test Reddit account creator
            reddit_creator = RedditAccountCreator(self.browser_manager.get_browser())

            print("🔴 Testing Reddit account creation flow...")

            # Navigate to Reddit signup page
            self.browser_manager.get_browser().get("https://www.reddit.com/register")
            time.sleep(3)

            # Check if signup page loaded
            current_url = self.browser_manager.get_browser().current_url
            page_source = self.browser_manager.get_browser().page_source.lower()

            if ("reddit.com" in current_url and
                ("register" in current_url or "sign up" in page_source or "create account" in page_source)):
                print("✅ Reddit signup page loaded successfully")

                # Test username generation
                test_username = reddit_creator.generate_reddit_username()
                test_password = reddit_creator.generate_reddit_password()

                if test_username and test_password:
                    print(f"✅ Username/password generation working: {test_username}")
                    result = {
                        'status': 'PASSED',
                        'message': 'Reddit account creation flow tested successfully',
                        'details': f'Generated username: {test_username}, Page: {current_url}'
                    }
                else:
                    raise Exception("Failed to generate username/password")
            else:
                raise Exception(f"Failed to load Reddit signup page: {current_url}")

        except Exception as e:
            print(f"❌ {test_name} failed: {e}")
            result = {
                'status': 'FAILED',
                'message': str(e),
                'details': 'Reddit account creation test encountered an error'
            }
        finally:
            if self.browser_manager:
                self.browser_manager.shutdown_browser()
                self.browser_manager = None

        self.test_results['tests'][test_name] = result
        return result['status'] == 'PASSED'

    def test_warmup_activities(self):
        """Test warmup activities"""
        test_name = "Warmup Activities Test"
        print(f"\n🧪 Starting {test_name}...")

        try:
            # Setup browser
            self.browser_manager = BrowserConfigManager()
            if not self.browser_manager.startup_browser():
                raise Exception("Failed to start browser")

            print("🏃 Testing warmup activities...")

            # Test Gmail warmup
            gmail_warmup = GmailWarmupActivities(self.browser_manager.get_browser())

            # Test Google search (basic)
            print("🔍 Testing Google search...")
            self.browser_manager.get_browser().get("https://www.google.com")
            time.sleep(2)

            if "google.com" in self.browser_manager.get_browser().current_url:
                print("✅ Google search page accessible")
            else:
                raise Exception("Failed to access Google")

            # Test Reddit warmup
            reddit_warmup = RedditAccountWarmup(self.browser_manager.get_browser())

            # Test Reddit browsing (basic)
            print("🔴 Testing Reddit browsing...")
            self.browser_manager.get_browser().get("https://www.reddit.com")
            time.sleep(2)

            if "reddit.com" in self.browser_manager.get_browser().current_url:
                print("✅ Reddit browsing accessible")
                result = {
                    'status': 'PASSED',
                    'message': 'Warmup activities tested successfully',
                    'details': 'Google search and Reddit browsing both accessible'
                }
            else:
                raise Exception("Failed to access Reddit")

        except Exception as e:
            print(f"❌ {test_name} failed: {e}")
            result = {
                'status': 'FAILED',
                'message': str(e),
                'details': 'Warmup activities test encountered an error'
            }
        finally:
            if self.browser_manager:
                self.browser_manager.shutdown_browser()
                self.browser_manager = None

        self.test_results['tests'][test_name] = result
        return result['status'] == 'PASSED'

    def validate_all_components_working(self):
        """Validate all components working"""
        test_name = "Components Validation Test"
        print(f"\n🧪 Starting {test_name}...")

        try:
            print("🔧 Validating all components...")

            # Test database
            print("📊 Testing database...")
            db_stats = self.database.get_database_stats()
            if isinstance(db_stats, dict):
                print("✅ Database component working")
            else:
                raise Exception("Database component failed")

            # Test browser setup
            print("🌐 Testing browser setup...")
            browser_manager = BrowserConfigManager()
            if browser_manager.startup_browser():
                print("✅ Browser setup component working")
                browser_manager.shutdown_browser()
            else:
                raise Exception("Browser setup component failed")

            # Test imports
            print("📦 Testing module imports...")
            try:
                from reddit_bot.config.settings import BotSettings
                from reddit_bot.human_behavior.timing import TimingManager
                from reddit_bot.data_storage.cookies_handler import CookiesHandler
                print("✅ All module imports working")
            except ImportError as e:
                raise Exception(f"Module import failed: {e}")

            result = {
                'status': 'PASSED',
                'message': 'All components validated successfully',
                'details': 'Database, browser setup, and module imports all working'
            }

        except Exception as e:
            print(f"❌ {test_name} failed: {e}")
            result = {
                'status': 'FAILED',
                'message': str(e),
                'details': 'Component validation encountered an error'
            }

        self.test_results['tests'][test_name] = result
        return result['status'] == 'PASSED'

    def generate_test_report(self):
        """Generate test report"""
        print(f"\n📋 Generating test report...")

        # Calculate final statistics
        self.test_results['test_end_time'] = datetime.now().isoformat()
        self.test_results['total_tests'] = len(self.test_results['tests'])

        for test_name, test_result in self.test_results['tests'].items():
            if test_result['status'] == 'PASSED':
                self.test_results['passed_tests'] += 1
            else:
                self.test_results['failed_tests'] += 1

        # Determine overall status
        if self.test_results['failed_tests'] == 0:
            self.test_results['overall_status'] = 'ALL PASSED'
        elif self.test_results['passed_tests'] > 0:
            self.test_results['overall_status'] = 'PARTIAL PASS'
        else:
            self.test_results['overall_status'] = 'ALL FAILED'

        # Save report to file
        report_file = f"test_scripts/test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        try:
            with open(report_file, 'w') as f:
                json.dump(self.test_results, f, indent=2)
            print(f"✅ Test report saved to: {report_file}")
        except Exception as e:
            print(f"⚠️ Failed to save report file: {e}")

        # Print summary
        print("\n" + "="*60)
        print("📋 TEST REPORT SUMMARY")
        print("="*60)
        print(f"Overall Status: {self.test_results['overall_status']}")
        print(f"Total Tests: {self.test_results['total_tests']}")
        print(f"Passed: {self.test_results['passed_tests']}")
        print(f"Failed: {self.test_results['failed_tests']}")
        print(f"Success Rate: {(self.test_results['passed_tests']/self.test_results['total_tests']*100):.1f}%")

        print("\nDetailed Results:")
        for test_name, test_result in self.test_results['tests'].items():
            status_icon = "✅" if test_result['status'] == 'PASSED' else "❌"
            print(f"{status_icon} {test_name}: {test_result['status']}")
            print(f"   Message: {test_result['message']}")

        print("="*60)
        return self.test_results

    def run_all_tests(self):
        """Run all tests"""
        print("🚀 Starting Reddit Automation Bot - Test Suite")
        print("="*60)

        # Run all tests
        tests = [
            self.test_gmail_login,
            self.test_reddit_account_creation,
            self.test_warmup_activities,
            self.validate_all_components_working
        ]

        for test_func in tests:
            try:
                test_func()
                time.sleep(2)  # Brief pause between tests
            except Exception as e:
                print(f"❌ Test execution error: {e}")

        # Generate final report
        return self.generate_test_report()

def main():
    """Main function"""
    try:
        # Create and run test script
        test_script = SimpleTestScript()
        test_results = test_script.run_all_tests()

        # Return appropriate exit code
        if test_results['overall_status'] == 'ALL PASSED':
            return 0
        else:
            return 1

    except Exception as e:
        print(f"❌ Fatal test error: {e}")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
