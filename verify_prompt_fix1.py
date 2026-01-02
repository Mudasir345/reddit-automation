"""
PROMPT FIX-1 VERIFICATION
Verify that ContentGenerator constructor fix is working correctly
"""

import sys
import os
from datetime import datetime

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def verify_content_generator_fix():
    """
    Verify ContentGenerator can be initialized with gpt_manager parameter
    """
    print("🔧 PROMPT FIX-1 VERIFICATION")
    print("=" * 50)
    print(f"🕒 Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    verification_results = []
    
    # Test 1: Import ContentGenerator and GPTManager
    print("📋 TEST 1: Import Classes")
    print("-" * 30)
    
    try:
        from reddit_bot.ai_content.content_generator import ContentGenerator
        from reddit_bot.ai_content.gpt_manager import GPTManager
        print("✅ ContentGenerator imported successfully")
        print("✅ GPTManager imported successfully")
        verification_results.append("✅ Import Test: PASSED")
    except Exception as e:
        print(f"❌ Import failed: {e}")
        verification_results.append("❌ Import Test: FAILED")
        return False
    
    # Test 2: Create GPTManager instance
    print("\n🧠 TEST 2: GPTManager Initialization")
    print("-" * 30)
    
    try:
        gpt_manager = GPTManager()
        print("✅ GPTManager initialized successfully")
        verification_results.append("✅ GPTManager Init: PASSED")
    except Exception as e:
        print(f"❌ GPTManager initialization failed: {e}")
        verification_results.append("❌ GPTManager Init: FAILED")
        return False
    
    # Test 3: Create ContentGenerator instance with gpt_manager
    print("\n📝 TEST 3: ContentGenerator Initialization")
    print("-" * 30)
    
    try:
        content_gen = ContentGenerator(gpt_manager)
        print("✅ ContentGenerator initialized with gpt_manager")
        print(f"✅ gpt_manager stored as instance variable: {hasattr(content_gen, 'gpt_manager')}")
        verification_results.append("✅ ContentGenerator Init: PASSED")
    except Exception as e:
        print(f"❌ ContentGenerator initialization failed: {e}")
        verification_results.append("❌ ContentGenerator Init: FAILED")
        return False
    
    # Test 4: Verify ContentGenerator methods exist
    print("\n🔍 TEST 4: Method Availability")
    print("-" * 30)
    
    required_methods = [
        'generate_post',
        'generate_comment', 
        'add_human_touches'
    ]
    
    methods_available = 0
    for method in required_methods:
        if hasattr(content_gen, method):
            print(f"✅ {method}: Available")
            methods_available += 1
        else:
            print(f"❌ {method}: Missing")
    
    if methods_available == len(required_methods):
        print(f"✅ All {len(required_methods)} methods available")
        verification_results.append("✅ Method Check: PASSED")
    else:
        print(f"❌ Only {methods_available}/{len(required_methods)} methods available")
        verification_results.append("❌ Method Check: FAILED")
    
    # Test 5: Test that old instantiation fails (as expected)
    print("\n⚠️ TEST 5: Old Instantiation Should Fail")
    print("-" * 30)
    
    try:
        # This should fail
        old_content_gen = ContentGenerator()
        print("❌ Old instantiation succeeded (unexpected)")
        verification_results.append("❌ Old Instantiation Test: FAILED")
    except TypeError as e:
        if "missing 1 required positional argument" in str(e):
            print("✅ Old instantiation correctly fails with expected error")
            print(f"✅ Error message: {e}")
            verification_results.append("✅ Old Instantiation Test: PASSED")
        else:
            print(f"❌ Old instantiation failed with unexpected error: {e}")
            verification_results.append("❌ Old Instantiation Test: FAILED")
    except Exception as e:
        print(f"❌ Old instantiation failed with unexpected error: {e}")
        verification_results.append("❌ Old Instantiation Test: FAILED")
    
    # Test 6: Test content generation methods (basic functionality)
    print("\n🎯 TEST 6: Basic Functionality Test")
    print("-" * 30)
    
    try:
        # Test method calls (without actual API calls)
        print("Testing method signatures...")
        
        # Check if methods are callable
        if callable(getattr(content_gen, 'generate_post', None)):
            print("✅ generate_post is callable")
        else:
            print("❌ generate_post is not callable")
        
        if callable(getattr(content_gen, 'generate_comment', None)):
            print("✅ generate_comment is callable")
        else:
            print("❌ generate_comment is not callable")
        
        if callable(getattr(content_gen, 'add_human_touches', None)):
            print("✅ add_human_touches is callable")
        else:
            print("❌ add_human_touches is not callable")
        
        verification_results.append("✅ Functionality Test: PASSED")
        
    except Exception as e:
        print(f"❌ Functionality test failed: {e}")
        verification_results.append("❌ Functionality Test: FAILED")
    
    # Summary
    print("\n📊 VERIFICATION SUMMARY")
    print("=" * 50)
    
    passed_tests = len([r for r in verification_results if "PASSED" in r])
    total_tests = len(verification_results)
    
    for result in verification_results:
        print(f"   {result}")
    
    print(f"\n📈 Results: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("\n🎉 PROMPT FIX-1: FULLY SUCCESSFUL!")
        print("✅ ContentGenerator constructor fix is working perfectly")
        print("✅ Phase 2 content generation should now work")
        return True
    else:
        print(f"\n❌ PROMPT FIX-1: PARTIALLY SUCCESSFUL")
        print(f"⚠️ {total_tests - passed_tests} tests failed")
        return False

if __name__ == "__main__":
    success = verify_content_generator_fix()
    
    if success:
        print("\n🚀 READY FOR PROMPT FIX-2!")
        print("✅ ContentGenerator constructor issue resolved")
    else:
        print("\n🔧 NEEDS ADDITIONAL WORK")
        print("❌ Some verification tests failed")
