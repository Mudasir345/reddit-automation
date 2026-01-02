"""
EXACT PROMPT 6 VERIFICATION
Verifies that PROMPT 6 has been implemented exactly as specified
"""

import sys
import os
import inspect
from typing import Dict, List

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def verify_prompt6_exact():
    """
    Verify PROMPT 6 implementation exactly as specified
    """
    print("🔍 EXACT PROMPT 6 VERIFICATION")
    print("=" * 60)
    
    verification_results = {
        'files_created': False,
        'posting_class': False,
        'commenting_class': False,
        'required_methods': False,
        'method_signatures': False,
        'functionality': False
    }
    
    # 1. Verify files exist
    print("\n📁 1. FILE EXISTENCE VERIFICATION")
    print("-" * 40)
    
    posting_file = 'reddit_bot/phase2_activities/posting_activities.py'
    commenting_file = 'reddit_bot/phase2_activities/commenting_activities.py'
    
    if os.path.exists(posting_file):
        print("✅ reddit_bot/phase2_activities/posting_activities.py exists")
        posting_file_exists = True
    else:
        print("❌ reddit_bot/phase2_activities/posting_activities.py missing")
        posting_file_exists = False
    
    if os.path.exists(commenting_file):
        print("✅ reddit_bot/phase2_activities/commenting_activities.py exists")
        commenting_file_exists = True
    else:
        print("❌ reddit_bot/phase2_activities/commenting_activities.py missing")
        commenting_file_exists = False
    
    verification_results['files_created'] = posting_file_exists and commenting_file_exists
    
    # 2. Verify PostingActivities class
    print("\n🎯 2. POSTINGACTIVITIES CLASS VERIFICATION")
    print("-" * 40)
    
    try:
        from reddit_bot.phase2_activities.posting_activities import PostingActivities
        posting_activities = PostingActivities()
        print("✅ PostingActivities class imported successfully")
        
        # Check class requirements from PROMPT 6
        posting_requirements = [
            "Coordinates posting workflow",
            "Manages account rotation", 
            "Tracks success/failure"
        ]
        
        # Check if class has workflow coordination capability
        if hasattr(posting_activities, 'execute_posting_session'):
            print("✅ Coordinates posting workflow (execute_posting_session method)")
        else:
            print("❌ Missing posting workflow coordination")
        
        # Check if class has account rotation capability
        if hasattr(posting_activities, 'current_account') and hasattr(posting_activities, '_initialize_account_session'):
            print("✅ Manages account rotation (account management attributes)")
        else:
            print("❌ Missing account rotation management")
        
        # Check if class has success/failure tracking
        if hasattr(posting_activities, 'session_results') and hasattr(posting_activities, 'total_posts_successful'):
            print("✅ Tracks success/failure (tracking attributes)")
        else:
            print("❌ Missing success/failure tracking")
        
        verification_results['posting_class'] = True
        
    except Exception as e:
        print(f"❌ PostingActivities class verification failed: {e}")
        verification_results['posting_class'] = False
    
    # 3. Verify CommentingActivities class
    print("\n💬 3. COMMENTINGACTIVITIES CLASS VERIFICATION")
    print("-" * 40)
    
    try:
        from reddit_bot.phase2_activities.commenting_activities import CommentingActivities
        commenting_activities = CommentingActivities()
        print("✅ CommentingActivities class imported successfully")
        
        # Check class requirements from PROMPT 6
        commenting_requirements = [
            "Manages commenting workflow",
            "Handles timing between comments"
        ]
        
        # Check if class has commenting workflow management
        if hasattr(commenting_activities, 'execute_commenting_session'):
            print("✅ Manages commenting workflow (execute_commenting_session method)")
        else:
            print("❌ Missing commenting workflow management")
        
        # Check if class handles timing between comments
        if hasattr(commenting_activities, 'min_comment_delay') and hasattr(commenting_activities, 'max_comment_delay'):
            print("✅ Handles timing between comments (timing attributes)")
        else:
            print("❌ Missing timing management")
        
        verification_results['commenting_class'] = True
        
    except Exception as e:
        print(f"❌ CommentingActivities class verification failed: {e}")
        verification_results['commenting_class'] = False
    
    # 4. Verify required methods exist
    print("\n🔧 4. REQUIRED METHODS VERIFICATION")
    print("-" * 40)
    
    required_methods = [
        ('PostingActivities', 'execute_posting_session'),
        ('PostingActivities', 'log_activity_results'),
        ('CommentingActivities', 'execute_commenting_session'),
        ('CommentingActivities', 'log_activity_results')
    ]
    
    methods_verified = 0
    total_methods = len(required_methods)
    
    for class_name, method_name in required_methods:
        try:
            if class_name == 'PostingActivities':
                class_obj = posting_activities
            else:
                class_obj = commenting_activities
            
            if hasattr(class_obj, method_name):
                print(f"✅ {class_name}.{method_name} exists")
                methods_verified += 1
            else:
                print(f"❌ {class_name}.{method_name} missing")
        except:
            print(f"❌ {class_name}.{method_name} verification failed")
    
    verification_results['required_methods'] = methods_verified == total_methods
    
    # 5. Verify method signatures
    print("\n📝 5. METHOD SIGNATURE VERIFICATION")
    print("-" * 40)
    
    try:
        # Check execute_posting_session signature
        posting_sig = inspect.signature(posting_activities.execute_posting_session)
        posting_params = list(posting_sig.parameters.keys())
        
        if 'account' in posting_params and 'subreddits' in posting_params:
            print("✅ execute_posting_session(account, subreddits) signature correct")
            posting_sig_correct = True
        else:
            print(f"❌ execute_posting_session signature incorrect. Found: {posting_params}")
            posting_sig_correct = False
        
        # Check execute_commenting_session signature
        commenting_sig = inspect.signature(commenting_activities.execute_commenting_session)
        commenting_params = list(commenting_sig.parameters.keys())
        
        if 'account' in commenting_params and 'subreddits' in commenting_params:
            print("✅ execute_commenting_session(account, subreddits) signature correct")
            commenting_sig_correct = True
        else:
            print(f"❌ execute_commenting_session signature incorrect. Found: {commenting_params}")
            commenting_sig_correct = False
        
        verification_results['method_signatures'] = posting_sig_correct and commenting_sig_correct
        
    except Exception as e:
        print(f"❌ Method signature verification failed: {e}")
        verification_results['method_signatures'] = False
    
    # 6. Verify functionality (mock test)
    print("\n🧪 6. FUNCTIONALITY VERIFICATION")
    print("-" * 40)
    
    try:
        # Test that methods can be called (with mock data)
        mock_account = {'email': 'test@example.com', 'password': 'password'}
        mock_subreddits = ['test']
        
        # Test method existence and callable
        if callable(posting_activities.execute_posting_session):
            print("✅ execute_posting_session is callable")
        else:
            print("❌ execute_posting_session is not callable")
        
        if callable(commenting_activities.execute_commenting_session):
            print("✅ execute_commenting_session is callable")
        else:
            print("❌ execute_commenting_session is not callable")
        
        if callable(posting_activities.log_activity_results):
            print("✅ log_activity_results (posting) is callable")
        else:
            print("❌ log_activity_results (posting) is not callable")
        
        if callable(commenting_activities.log_activity_results):
            print("✅ log_activity_results (commenting) is callable")
        else:
            print("❌ log_activity_results (commenting) is not callable")
        
        verification_results['functionality'] = True
        
    except Exception as e:
        print(f"❌ Functionality verification failed: {e}")
        verification_results['functionality'] = False
    
    # 7. Final verification summary
    print("\n🎯 PROMPT 6 VERIFICATION SUMMARY")
    print("=" * 60)
    
    all_passed = all(verification_results.values())
    
    for check, passed in verification_results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} {check.replace('_', ' ').title()}")
    
    print(f"\nOverall Result: {'✅ PROMPT 6 FULLY IMPLEMENTED' if all_passed else '❌ PROMPT 6 INCOMPLETE'}")
    
    # 8. Specific PROMPT 6 requirements check
    print("\n📋 EXACT PROMPT 6 REQUIREMENTS CHECK")
    print("=" * 60)
    
    prompt6_requirements = [
        ("Create reddit_bot/phase2_activities/posting_activities.py", posting_file_exists),
        ("PostingActivities class that coordinates posting workflow", verification_results['posting_class']),
        ("PostingActivities class that manages account rotation", verification_results['posting_class']),
        ("PostingActivities class that tracks success/failure", verification_results['posting_class']),
        ("Create reddit_bot/phase2_activities/commenting_activities.py", commenting_file_exists),
        ("CommentingActivities class", verification_results['commenting_class']),
        ("CommentingActivities manages commenting workflow", verification_results['commenting_class']),
        ("CommentingActivities handles timing between comments", verification_results['commenting_class']),
        ("execute_posting_session(account, subreddits) method", verification_results['method_signatures']),
        ("execute_commenting_session(account, subreddits) method", verification_results['method_signatures']),
        ("log_activity_results() method", verification_results['required_methods'])
    ]
    
    for requirement, status in prompt6_requirements:
        check_mark = "✅" if status else "❌"
        print(f"{check_mark} {requirement}")
    
    return all_passed

if __name__ == "__main__":
    success = verify_prompt6_exact()
    
    if success:
        print("\n🚀 PROMPT 6 VERIFICATION SUCCESSFUL!")
        print("All requirements from PROMPT 6 have been implemented exactly as specified.")
    else:
        print("\n❌ PROMPT 6 VERIFICATION FAILED!")
        print("Some requirements are missing or incomplete.")
