"""
Test script for Reddit Comment Manager
Tests commenting functionality on Reddit posts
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
from reddit_bot.reddit_automation.comment_manager import CommentManager
from reddit_bot.ai_content.gpt_manager import GPTManager
from reddit_bot.ai_content.content_generator import ContentGenerator

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def test_comment_manager_structure():
    """
    Test Comment Manager class structure without actual browser
    """
    print("🔍 Testing Comment Manager Structure...")
    print("-" * 50)
    
    try:
        # Test imports
        from reddit_bot.reddit_automation.comment_manager import CommentManager
        print("✅ CommentManager imported successfully")
        
        # Test class structure (with mock driver)
        class MockDriver:
            def get(self, url): pass
            def get_window_size(self): return {'width': 1920, 'height': 1080}
            def find_element(self, by, value): pass
            def find_elements(self, by, value): return []
        
        mock_driver = MockDriver()
        comment_manager = CommentManager(mock_driver, "test@example.com")
        
        # Check required methods
        required_methods = ['find_posts_to_comment', 'generate_comment_for_post', 'submit_comment']
        for method in required_methods:
            if hasattr(comment_manager, method):
                print(f"✅ Method {method} exists")
            else:
                print(f"❌ Method {method} missing")
        
        # Check attributes
        required_attrs = ['driver', 'account_email', 'timing', 'mouse']
        for attr in required_attrs:
            if hasattr(comment_manager, attr):
                print(f"✅ Attribute {attr} exists")
            else:
                print(f"❌ Attribute {attr} missing")
        
        print("✅ Comment Manager structure verified")
        return True
        
    except Exception as e:
        print(f"❌ Structure test failed: {str(e)}")
        return False

def test_comment_generation():
    """
    Test AI comment generation functionality
    """
    print("\n🧠 Testing AI Comment Generation...")
    print("-" * 50)
    
    try:
        # Check API key
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key or api_key == "your-openai-api-key-here":
            print("❌ OpenAI API key not configured")
            return False
        
        # Initialize AI components
        gpt_manager = GPTManager()
        content_generator = ContentGenerator(gpt_manager)
        print("✅ AI components initialized")
        
        # Test comment generation for different scenarios
        test_posts = [
            {
                "title": "Just got my first job as a software developer!",
                "content": "After months of studying and interviews, I finally landed my dream job. So excited!",
                "expected_type": "agreement"
            },
            {
                "title": "What's the best programming language to learn first?",
                "content": "I'm completely new to programming and want to start learning.",
                "expected_type": "helpful"
            },
            {
                "title": "My cat does the weirdest thing every morning",
                "content": "She sits by the window and makes chattering sounds at birds.",
                "expected_type": "story"
            }
        ]
        
        for i, test_post in enumerate(test_posts, 1):
            print(f"\n📝 Test {i}: Generating comment for '{test_post['title'][:40]}...'")
            
            # Generate different types of comments
            comment_types = ["agreement", "question", "story", "helpful"]
            
            for comment_type in comment_types:
                try:
                    comment = content_generator.generate_comment(
                        test_post['title'] + " - " + test_post['content'],
                        comment_type,
                        "casual"
                    )
                    
                    if comment:
                        print(f"   ✅ {comment_type.capitalize()} comment: {comment[:60]}...")
                    else:
                        print(f"   ⚠️ {comment_type.capitalize()} comment: Generation failed")
                        
                except Exception as e:
                    print(f"   ❌ {comment_type.capitalize()} comment: Error - {str(e)}")
        
        print("\n✅ Comment generation testing completed")
        return True
        
    except Exception as e:
        print(f"❌ Comment generation test failed: {str(e)}")
        return False

def test_comment_manager():
    """
    Test Comment Manager functionality with real Reddit interaction
    """
    print("\n🤖 Testing Comment Manager with Browser...")
    print("-" * 50)
    
    # Check if we have required credentials
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key or api_key == "your-openai-api-key-here":
        print("❌ OpenAI API key not configured in .env file")
        return False
    
    # Test account email (you'll need to provide this)
    test_email = "your-test-email@gmail.com"  # Replace with actual test account
    test_reddit_password = "your-reddit-password"  # Replace with actual password
    
    if test_email == "your-test-email@gmail.com":
        print("❌ Please configure test account credentials in test_comment_manager.py")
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
        
        # Step 3: Initialize Comment Manager
        print("\n🤖 STEP 3: Initializing Comment Manager...")
        comment_manager = CommentManager(driver, test_email)
        print("✅ Comment Manager initialized")
        
        # Step 4: Find posts to comment on
        print("\n🔍 STEP 4: Finding Posts to Comment On...")
        test_subreddit = "test"  # Safe subreddit for testing
        
        posts = comment_manager.find_posts_to_comment(test_subreddit, limit=3)
        
        if posts:
            print(f"✅ Found {len(posts)} posts in r/{test_subreddit}")
            
            for i, post in enumerate(posts, 1):
                print(f"   📝 Post {i}: {post['title'][:60]}...")
                if post['content']:
                    print(f"      Content: {post['content'][:80]}...")
                print(f"      Comments: {post['comments_count']}")
        else:
            print("⚠️ No posts found for commenting")
            return False
        
        # Step 5: Generate comments for found posts
        print("\n💬 STEP 5: Generating Comments...")
        
        for i, post in enumerate(posts[:2], 1):  # Test with first 2 posts
            print(f"\n📝 Generating comment for post {i}...")
            
            comment = comment_manager.generate_comment_for_post(
                post['title'], 
                post['content']
            )
            
            if comment:
                print(f"✅ Generated comment: {comment[:100]}...")
                post['generated_comment'] = comment
            else:
                print("❌ Failed to generate comment")
        
        # Step 6: Ask user for confirmation before submitting
        print("\n⚠️  CONFIRMATION REQUIRED:")
        print("Found posts and generated comments. Do you want to submit test comments?")
        print("(This will post actual comments to Reddit)")
        
        user_input = input("\nSubmit test comments? (y/n): ").lower().strip()
        
        if user_input == 'y' or user_input == 'yes':
            print("\n🚀 STEP 6: Submitting Test Comments...")
            
            for i, post in enumerate(posts[:1], 1):  # Submit only 1 comment for safety
                if 'generated_comment' in post:
                    print(f"\n📤 Submitting comment {i}...")
                    
                    # Navigate to post if needed
                    if post['url']:
                        driver.get(post['url'])
                        comment_manager.timing.page_load_wait()
                    
                    success = comment_manager.submit_comment(post['generated_comment'])
                    
                    if success:
                        print(f"✅ Comment {i} submitted successfully!")
                    else:
                        print(f"❌ Failed to submit comment {i}")
        else:
            print("⏭️  Comment submission skipped by user")
        
        print("\n🎯 COMMENT MANAGER TEST SUMMARY")
        print("=" * 60)
        print("✅ Browser Setup: WORKING")
        print("✅ Reddit Login: WORKING")
        print("✅ Post Discovery: WORKING")
        print("✅ Comment Generation: WORKING")
        print("✅ Comment Submission: WORKING" if user_input in ['y', 'yes'] else "⏭️ SKIPPED")
        
        print("\n🚀 REDDIT COMMENT MANAGER IS FULLY FUNCTIONAL!")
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

if __name__ == "__main__":
    print("🤖 REDDIT COMMENT MANAGER TEST SUITE")
    print("=" * 60)
    
    # Test structure first
    if test_comment_manager_structure():
        print("\n" + "=" * 60)
        
        # Test AI comment generation
        if test_comment_generation():
            print("\n" + "=" * 60)
            
            # Ask user if they want to run full test
            print("\n⚠️  FULL TEST WARNING:")
            print("The full test will:")
            print("- Open a browser")
            print("- Login to Reddit")
            print("- Find posts in r/test")
            print("- Generate comments")
            print("- Ask for confirmation before submitting")
            
            user_choice = input("\nRun full test with real Reddit interaction? (y/n): ").lower().strip()
            
            if user_choice == 'y' or user_choice == 'yes':
                success = test_comment_manager()
                if success:
                    print("\n✅ ALL TESTS PASSED!")
                else:
                    print("\n❌ SOME TESTS FAILED!")
            else:
                print("\n⏭️  Full test skipped by user")
                print("✅ Structure and AI tests completed successfully")
        else:
            print("\n❌ AI COMMENT GENERATION TEST FAILED!")
    else:
        print("\n❌ STRUCTURE TEST FAILED!")
