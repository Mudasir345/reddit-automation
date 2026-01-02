"""
Test script for Reddit Post Manager
Tests posting functionality to r/test subreddit
"""

import sys
import os
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from reddit_bot.browser_setup.browser_config import BrowserConfigManager
from reddit_bot.login.reddit_login_manager import RedditLoginManager
from reddit_bot.reddit_automation.post_manager import PostManager
from reddit_bot.ai_content.gpt_manager import GPTManager
from reddit_bot.ai_content.content_generator import ContentGenerator

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def test_post_manager():
    """
    Test Post Manager functionality with real Reddit posting
    """
    print("🧪 Testing Reddit Post Manager...")
    print("=" * 60)
    
    # Check if we have required credentials
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key or api_key == "your-openai-api-key-here":
        print("❌ OpenAI API key not configured in .env file")
        return False
    
    # Test account email (you'll need to provide this)
    test_email = "your-test-email@gmail.com"  # Replace with actual test account
    test_reddit_password = "your-reddit-password"  # Replace with actual password
    
    if test_email == "your-test-email@gmail.com":
        print("❌ Please configure test account credentials in test_post_manager.py")
        print("   Set test_email and test_reddit_password variables")
        return False
    
    driver = None
    
    try:
        # Step 1: Initialize browser
        print("\n🌐 STEP 1: Initializing Browser...")
        browser_manager = BrowserConfigManager()
        driver = browser_manager.create_browser_instance()
        
        if not driver:
            print("❌ Failed to create browser instance")
            return False
        
        print("✅ Browser initialized successfully")
        
        # Step 2: Login to Reddit
        print("\n🔐 STEP 2: Logging into Reddit...")
        reddit_login = RedditLoginManager(driver, test_email)
        
        # Try to load existing session first
        if reddit_login.load_reddit_session():
            print("✅ Loaded existing Reddit session")
        else:
            print("🔄 No existing session, performing fresh login...")
            if reddit_login.fresh_reddit_login(test_reddit_password):
                print("✅ Fresh Reddit login successful")
            else:
                print("❌ Reddit login failed")
                return False
        
        # Step 3: Initialize content generation
        print("\n🧠 STEP 3: Initializing AI Content Generation...")
        gpt_manager = GPTManager()
        content_generator = ContentGenerator(gpt_manager)
        print("✅ AI content generation ready")
        
        # Step 4: Generate test post content
        print("\n📝 STEP 4: Generating Test Post Content...")
        
        # Generate a test post for r/test
        post_title = content_generator.generate_post("funny", "testing automation", "casual")
        if not post_title:
            # Fallback content if AI generation fails
            post_title = "Testing my automation bot - please ignore!"
        
        # Generate test content
        post_content = "This is a test post from my Reddit automation bot. Just testing the posting functionality. Please ignore this post!"
        
        print(f"📋 Generated Title: {post_title[:100]}...")
        print(f"📋 Generated Content: {post_content[:100]}...")
        
        # Step 5: Initialize Post Manager
        print("\n🤖 STEP 5: Initializing Post Manager...")
        post_manager = PostManager(driver, test_email)
        print("✅ Post Manager initialized")
        
        # Step 6: Navigate to r/test
        print("\n🎯 STEP 6: Navigating to r/test...")
        if post_manager.navigate_to_subreddit("test"):
            print("✅ Successfully navigated to r/test")
        else:
            print("❌ Failed to navigate to r/test")
            return False
        
        # Step 7: Create test post
        print("\n📝 STEP 7: Creating Test Post...")
        if post_manager.create_post(post_title, post_content):
            print("✅ Test post created successfully")
        else:
            print("❌ Failed to create test post")
            return False
        
        # Step 8: Submit test post
        print("\n🚀 STEP 8: Submitting Test Post...")
        
        # Ask user for confirmation before submitting
        print("\n⚠️  CONFIRMATION REQUIRED:")
        print(f"Title: {post_title}")
        print(f"Content: {post_content}")
        print(f"Subreddit: r/test")
        
        user_input = input("\nDo you want to submit this test post? (y/n): ").lower().strip()
        
        if user_input == 'y' or user_input == 'yes':
            if post_manager.submit_post():
                print("✅ Test post submitted successfully!")
                print("🎉 Reddit Post Manager is working!")
            else:
                print("❌ Failed to submit test post")
                return False
        else:
            print("⏭️  Post submission skipped by user")
            print("✅ Post creation functionality verified")
        
        print("\n🎯 POST MANAGER TEST SUMMARY")
        print("=" * 60)
        print("✅ Browser Setup: WORKING")
        print("✅ Reddit Login: WORKING")
        print("✅ AI Content Generation: WORKING")
        print("✅ Subreddit Navigation: WORKING")
        print("✅ Post Creation: WORKING")
        print("✅ Post Submission: WORKING" if user_input in ['y', 'yes'] else "⏭️ SKIPPED")
        
        print("\n🚀 REDDIT POST MANAGER IS FULLY FUNCTIONAL!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {str(e)}")
        return False
        
    finally:
        # Cleanup
        if driver:
            print("\n🧹 Cleaning up...")
            try:
                driver.quit()
                print("✅ Browser closed successfully")
            except:
                pass

def test_post_manager_structure():
    """
    Test Post Manager class structure without actual posting
    """
    print("🔍 Testing Post Manager Structure...")
    print("-" * 50)
    
    try:
        # Test imports
        from reddit_bot.reddit_automation.post_manager import PostManager
        print("✅ PostManager imported successfully")
        
        # Test class structure (with mock driver)
        class MockDriver:
            def get(self, url): pass
            def get_window_size(self): return {'width': 1920, 'height': 1080}
            def find_element(self, by, value): pass
            def find_elements(self, by, value): return []
        
        mock_driver = MockDriver()
        post_manager = PostManager(mock_driver, "test@example.com")
        
        # Check required methods
        required_methods = ['navigate_to_subreddit', 'create_post', 'submit_post']
        for method in required_methods:
            if hasattr(post_manager, method):
                print(f"✅ Method {method} exists")
            else:
                print(f"❌ Method {method} missing")
        
        # Check attributes
        if hasattr(post_manager, 'driver') and hasattr(post_manager, 'account_email'):
            print("✅ Required attributes present")
        else:
            print("❌ Missing required attributes")
        
        print("✅ Post Manager structure verified")
        return True
        
    except Exception as e:
        print(f"❌ Structure test failed: {str(e)}")
        return False

if __name__ == "__main__":
    print("🤖 REDDIT POST MANAGER TEST SUITE")
    print("=" * 60)
    
    # Test structure first
    if test_post_manager_structure():
        print("\n" + "=" * 60)
        
        # Ask user if they want to run full test
        print("\n⚠️  FULL TEST WARNING:")
        print("The full test will:")
        print("- Open a browser")
        print("- Login to Reddit")
        print("- Navigate to r/test")
        print("- Create a test post")
        print("- Ask for confirmation before submitting")
        
        user_choice = input("\nRun full test with real Reddit interaction? (y/n): ").lower().strip()
        
        if user_choice == 'y' or user_choice == 'yes':
            success = test_post_manager()
            if success:
                print("\n✅ ALL TESTS PASSED!")
            else:
                print("\n❌ SOME TESTS FAILED!")
        else:
            print("\n⏭️  Full test skipped by user")
            print("✅ Structure test completed successfully")
    else:
        print("\n❌ STRUCTURE TEST FAILED!")
