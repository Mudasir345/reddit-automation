"""
Test script for Content Generator
Tests content generation for posts and comments
"""

import sys
import os
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from reddit_bot.ai_content.gpt_manager import GPTManager
from reddit_bot.ai_content.content_generator import ContentGenerator

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def test_content_generator():
    """
    Test Content Generator functionality
    """
    print("🧪 Testing Content Generator...")
    print("=" * 50)
    
    # Check API key
    api_key = os.getenv('OPENAI_API_KEY')
    
    if not api_key or api_key == "your-openai-api-key-here":
        print("❌ Please set a real OpenAI API key in .env file")
        print("   Edit .env file and replace 'your-openai-api-key-here' with your actual API key")
        print("   Example: OPENAI_API_KEY=sk-your-actual-key-here")
        print("\n🔧 Testing with mock content generation...")
        test_without_api()
        return False
    
    try:
        # Initialize components
        print("1. Initializing GPT Manager and Content Generator...")
        gpt_manager = GPTManager()
        content_generator = ContentGenerator(gpt_manager)
        print("✅ Components initialized successfully")
        
        # Test post generation
        print("\n2. Testing post generation...")
        test_subreddits = ["funny", "todayilearned", "showerthoughts"]
        test_topics = ["coffee", "cats", "technology"]
        
        for subreddit in test_subreddits:
            topic = test_topics[test_subreddits.index(subreddit)]
            print(f"\n   Testing r/{subreddit} with topic '{topic}'...")
            
            post = content_generator.generate_post(subreddit, topic)
            if post:
                print(f"   ✅ Generated post: {post[:100]}...")
            else:
                print(f"   ❌ Failed to generate post for r/{subreddit}")
        
        # Test comment generation
        print("\n3. Testing comment generation...")
        test_contexts = [
            "Just learned that honey never spoils!",
            "My cat does the weirdest thing every morning",
            "Why do we park in driveways and drive on parkways?"
        ]
        
        comment_types = ["agreement", "question", "story"]
        
        for i, context in enumerate(test_contexts):
            comment_type = comment_types[i]
            print(f"\n   Testing {comment_type} comment for: '{context[:50]}...'")
            
            comment = content_generator.generate_comment(context, comment_type)
            if comment:
                print(f"   ✅ Generated comment: {comment[:100]}...")
            else:
                print(f"   ❌ Failed to generate {comment_type} comment")
        
        # Test human touches
        print("\n4. Testing human touches...")
        test_content = "This is really interesting and I think you should know about it."
        
        for i in range(3):
            enhanced = content_generator.add_human_touches(test_content)
            print(f"   Enhanced {i+1}: {enhanced}")
        
        print("\n🎯 All Content Generator tests completed!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {str(e)}")
        return False

def test_without_api():
    """
    Test Content Generator structure without API calls
    """
    try:
        # Test imports and class structure
        print("\n📋 Testing class structure...")
        
        # Mock GPT Manager for testing
        class MockGPTManager:
            def generate_content(self, prompt, max_tokens=200):
                return "This is mock generated content for testing purposes."
        
        mock_gpt = MockGPTManager()
        content_generator = ContentGenerator(mock_gpt)
        
        print("✅ ContentGenerator class imported and instantiated")
        
        # Test methods exist
        methods = ['generate_post', 'generate_comment', 'add_human_touches']
        for method in methods:
            if hasattr(content_generator, method):
                print(f"✅ Method {method} exists")
            else:
                print(f"❌ Method {method} missing")
        
        # Test prompt templates
        from reddit_bot.ai_content.prompt_templates import POST_PROMPTS, COMMENT_PROMPTS
        print(f"✅ POST_PROMPTS loaded with {len(POST_PROMPTS)} subreddits")
        print(f"✅ COMMENT_PROMPTS loaded with {len(COMMENT_PROMPTS)} types")
        
        # Test mock content generation
        print("\n📝 Testing with mock content...")
        
        mock_post = content_generator.generate_post("funny", "test topic")
        if mock_post:
            print(f"✅ Mock post generated: {mock_post[:50]}...")
        
        mock_comment = content_generator.generate_comment("test context", "agreement")
        if mock_comment:
            print(f"✅ Mock comment generated: {mock_comment[:50]}...")
        
        # Test human touches
        test_text = "This is a test message for enhancement."
        enhanced = content_generator.add_human_touches(test_text)
        print(f"✅ Human touches applied: {enhanced}")
        
        print("\n✅ Structure tests passed! Ready for real API testing.")
        
    except Exception as e:
        print(f"❌ Structure test failed: {str(e)}")

if __name__ == "__main__":
    success = test_content_generator()
    if success:
        print("\n✅ Content Generator is ready for Phase 2!")
    else:
        print("\n⚠️  Content Generator structure is ready, but needs API key for full testing")
