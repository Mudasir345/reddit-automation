"""
API Dependencies Test
Tests OpenAI API and other dependencies for Phase 2
"""

import sys
import os
from dotenv import load_dotenv

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Load environment variables
load_dotenv()

def test_openai_api():
    """Test OpenAI API connection and functionality"""
    print("🤖 TESTING OPENAI API")
    print("=" * 40)
    
    try:
        # Check if API key is loaded
        api_key = os.getenv('OPENAI_API_KEY')
        if api_key:
            print(f"✅ API Key loaded: {api_key[:10]}...{api_key[-10:]}")
        else:
            print("❌ API Key not found in environment")
            return False
        
        # Test GPT Manager
        from reddit_bot.ai_content.gpt_manager import GPTManager
        
        gpt_manager = GPTManager()
        print("✅ GPTManager initialized successfully")
        
        # Test simple content generation
        print("\n🧪 Testing content generation...")
        test_prompt = "Generate a short funny post about cats for Reddit"
        
        try:
            content = gpt_manager.generate_content(
                prompt=test_prompt,
                max_tokens=100,
                temperature=0.7
            )
            
            if content:
                print("✅ Content generation successful!")
                print(f"📝 Generated content: {content[:100]}...")
                return True
            else:
                print("❌ Content generation returned empty")
                return False
                
        except Exception as e:
            print(f"❌ Content generation failed: {e}")
            return False
            
    except Exception as e:
        print(f"❌ OpenAI API test failed: {e}")
        return False

def test_content_generator():
    """Test Content Generator integration"""
    print("\n📝 TESTING CONTENT GENERATOR")
    print("=" * 40)
    
    try:
        from reddit_bot.ai_content.content_generator import ContentGenerator
        from reddit_bot.ai_content.gpt_manager import GPTManager

        gpt_manager = GPTManager()
        content_gen = ContentGenerator(gpt_manager)
        print("✅ ContentGenerator initialized")
        
        # Test post generation
        try:
            post_content = content_gen.generate_post_content(
                subreddit="funny",
                content_type="humor"
            )
            
            if post_content:
                print("✅ Post content generation successful!")
                print(f"📝 Post content: {post_content[:100]}...")
            else:
                print("❌ Post content generation returned empty")
                return False
                
        except Exception as e:
            print(f"❌ Post content generation failed: {e}")
            return False
        
        # Test comment generation
        try:
            comment_content = content_gen.generate_comment_content(
                post_title="Funny cat video",
                post_content="A cat doing something hilarious",
                subreddit="funny"
            )
            
            if comment_content:
                print("✅ Comment content generation successful!")
                print(f"💬 Comment content: {comment_content[:100]}...")
                return True
            else:
                print("❌ Comment content generation returned empty")
                return False
                
        except Exception as e:
            print(f"❌ Comment content generation failed: {e}")
            return False
            
    except Exception as e:
        print(f"❌ Content Generator test failed: {e}")
        return False

def test_phase2_activities():
    """Test Phase 2 Activities integration"""
    print("\n🚀 TESTING PHASE 2 ACTIVITIES")
    print("=" * 40)
    
    try:
        from reddit_bot.phase2_activities.posting_activities import PostingActivities
        from reddit_bot.phase2_activities.commenting_activities import CommentingActivities
        
        # Test posting activities
        posting = PostingActivities()
        print("✅ PostingActivities initialized")
        
        # Test commenting activities
        commenting = CommentingActivities()
        print("✅ CommentingActivities initialized")
        
        # Test if methods exist
        required_methods = [
            (posting, 'execute_posting_session'),
            (commenting, 'execute_commenting_session'),
            (posting, 'create_post'),
            (commenting, 'create_comment')
        ]
        
        for obj, method_name in required_methods:
            if hasattr(obj, method_name):
                print(f"✅ {method_name}: Available")
            else:
                print(f"❌ {method_name}: Missing")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ Phase 2 Activities test failed: {e}")
        return False

def test_dependencies_summary():
    """Run all dependency tests and provide summary"""
    print("🧪 API DEPENDENCIES COMPREHENSIVE TEST")
    print("=" * 60)
    
    tests = [
        ("OpenAI API", test_openai_api),
        ("Content Generator", test_content_generator),
        ("Phase 2 Activities", test_phase2_activities)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print(f"\n🔍 Running {test_name} test...")
        try:
            result = test_func()
            results[test_name] = result
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results[test_name] = False
    
    # Summary
    print("\n📊 DEPENDENCY TEST SUMMARY")
    print("=" * 60)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
        if result:
            passed += 1
    
    print(f"\n📈 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 ALL DEPENDENCIES WORKING!")
        print("✅ Phase 2 should work without API issues")
    else:
        print("⚠️ SOME DEPENDENCIES HAVE ISSUES")
        print("❌ Phase 2 may fail during execution")
    
    return passed == total

if __name__ == "__main__":
    success = test_dependencies_summary()
    
    if success:
        print("\n🚀 API DEPENDENCIES: ALL GOOD!")
        print("✅ Ready for Phase 2 testing")
    else:
        print("\n❌ API DEPENDENCIES: ISSUES FOUND!")
        print("Please fix the issues before Phase 2 testing")
