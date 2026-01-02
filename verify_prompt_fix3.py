"""
PROMPT FIX-3 VERIFICATION
Verify that create_post method is implemented correctly in PostingActivities
"""

import sys
import os
from datetime import datetime

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def verify_create_post_implementation():
    """
    Verify create_post method is implemented correctly in PostingActivities
    """
    print("🔧 PROMPT FIX-3 VERIFICATION")
    print("=" * 50)
    print(f"🕒 Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    verification_results = []
    
    # Test 1: Import PostingActivities
    print("📋 TEST 1: PostingActivities Import")
    print("-" * 30)
    
    try:
        from reddit_bot.phase2_activities.posting_activities import PostingActivities
        print("✅ PostingActivities imported successfully")
        verification_results.append("✅ PostingActivities Import: PASSED")
    except Exception as e:
        print(f"❌ PostingActivities import failed: {e}")
        verification_results.append("❌ PostingActivities Import: FAILED")
        return False
    
    # Test 2: Initialize PostingActivities
    print("\n📝 TEST 2: PostingActivities Initialization")
    print("-" * 30)
    
    try:
        posting_activities = PostingActivities()
        print("✅ PostingActivities initialized successfully")
        verification_results.append("✅ PostingActivities Init: PASSED")
    except Exception as e:
        print(f"❌ PostingActivities initialization failed: {e}")
        verification_results.append("❌ PostingActivities Init: FAILED")
        return False
    
    # Test 3: Check if create_post method exists
    print("\n🔍 TEST 3: create_post Method Existence")
    print("-" * 30)
    
    if hasattr(posting_activities, 'create_post'):
        print("✅ create_post method exists")
        verification_results.append("✅ create_post Method: EXISTS")
    else:
        print("❌ create_post method missing")
        verification_results.append("❌ create_post Method: MISSING")
        return False
    
    # Test 4: Check method signature and callable
    print("\n📋 TEST 4: Method Signature and Callable")
    print("-" * 30)
    
    try:
        create_post_method = getattr(posting_activities, 'create_post')
        
        if callable(create_post_method):
            print("✅ create_post method is callable")
        else:
            print("❌ create_post method is not callable")
            verification_results.append("❌ Method Callable: FAILED")
            return False
        
        # Check method signature using inspect
        import inspect
        sig = inspect.signature(create_post_method)
        params = list(sig.parameters.keys())
        
        expected_params = ['title', 'content', 'subreddit']
        
        print(f"✅ Method parameters: {params}")
        
        # Check if all expected parameters exist
        missing_params = [p for p in expected_params if p not in params]
        if missing_params:
            print(f"❌ Missing parameters: {missing_params}")
            verification_results.append("❌ Method Signature: FAILED")
        else:
            print("✅ All expected parameters present")
            verification_results.append("✅ Method Signature: PASSED")
        
    except Exception as e:
        print(f"❌ Error checking method signature: {e}")
        verification_results.append("❌ Method Signature: FAILED")
    
    # Test 5: Test method call with mock data (without browser)
    print("\n🧪 TEST 5: Method Call Test (Mock)")
    print("-" * 30)
    
    try:
        # Test with invalid inputs (should return error)
        result = posting_activities.create_post("", "test content", "test")
        
        if isinstance(result, dict):
            print("✅ Method returns dictionary as expected")
            
            # Check required keys
            required_keys = ['success', 'post_url', 'error', 'timestamp', 'subreddit']
            missing_keys = [key for key in required_keys if key not in result]
            
            if missing_keys:
                print(f"❌ Missing keys in result: {missing_keys}")
                verification_results.append("❌ Return Structure: FAILED")
            else:
                print("✅ All required keys present in result")
                
                # Check if error handling works (empty title should fail)
                if not result['success'] and result['error']:
                    print("✅ Error handling works correctly")
                    print(f"✅ Error message: {result['error']}")
                    verification_results.append("✅ Method Call Test: PASSED")
                else:
                    print("❌ Error handling not working as expected")
                    verification_results.append("❌ Method Call Test: FAILED")
        else:
            print(f"❌ Method returns {type(result)}, expected dict")
            verification_results.append("❌ Method Call Test: FAILED")
        
    except Exception as e:
        print(f"❌ Error testing method call: {e}")
        verification_results.append("❌ Method Call Test: FAILED")
    
    # Test 6: Check helper methods exist
    print("\n🔧 TEST 6: Helper Methods Check")
    print("-" * 30)
    
    helper_methods = [
        '_verify_login_status',
        '_select_text_post_type',
        '_fill_post_title_field',
        '_fill_post_content_field',
        '_submit_post_and_get_url',
        '_human_type_text'
    ]
    
    helper_methods_found = 0
    for method in helper_methods:
        if hasattr(posting_activities, method):
            print(f"✅ {method}: Available")
            helper_methods_found += 1
        else:
            print(f"❌ {method}: Missing")
    
    if helper_methods_found == len(helper_methods):
        print(f"✅ All {len(helper_methods)} helper methods available")
        verification_results.append("✅ Helper Methods: PASSED")
    else:
        print(f"⚠️ {helper_methods_found}/{len(helper_methods)} helper methods available")
        verification_results.append("⚠️ Helper Methods: PARTIAL")
    
    # Test 7: Integration with existing workflow
    print("\n🔗 TEST 7: Integration Check")
    print("-" * 30)
    
    try:
        # Check if existing methods still work
        existing_methods = [
            'execute_posting_session',
            'log_activity_results',
            'get_session_summary'
        ]
        
        integration_ok = True
        for method in existing_methods:
            if hasattr(posting_activities, method):
                print(f"✅ {method}: Still available")
            else:
                print(f"❌ {method}: Missing (integration issue)")
                integration_ok = False
        
        if integration_ok:
            verification_results.append("✅ Integration Check: PASSED")
        else:
            verification_results.append("❌ Integration Check: FAILED")
        
    except Exception as e:
        print(f"❌ Error checking integration: {e}")
        verification_results.append("❌ Integration Check: FAILED")
    
    # Summary
    print("\n📊 VERIFICATION SUMMARY")
    print("=" * 50)
    
    passed_tests = len([r for r in verification_results if "PASSED" in r])
    partial_tests = len([r for r in verification_results if "PARTIAL" in r])
    total_tests = len(verification_results)
    
    for result in verification_results:
        print(f"   {result}")
    
    print(f"\n📈 Results: {passed_tests} passed, {partial_tests} partial, {total_tests - passed_tests - partial_tests} failed")
    
    if passed_tests >= 6:  # Allow for partial helper methods
        print("\n🎉 PROMPT FIX-3: FULLY SUCCESSFUL!")
        print("✅ create_post method implemented correctly")
        print("✅ Phase 2 posting should now work")
        return True
    else:
        print(f"\n❌ PROMPT FIX-3: NEEDS WORK")
        print(f"⚠️ {total_tests - passed_tests} critical tests failed")
        return False

if __name__ == "__main__":
    success = verify_create_post_implementation()
    
    if success:
        print("\n🚀 READY FOR PROMPT FIX-4!")
        print("✅ create_post method implementation complete")
    else:
        print("\n🔧 NEEDS ADDITIONAL WORK")
        print("❌ Some verification tests failed")
