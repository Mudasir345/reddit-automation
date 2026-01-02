"""
PROMPT 8 Configuration & Settings Test
Tests Phase2Settings class and configuration loading
"""

import sys
import os
import logging

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def test_prompt8_structure():
    """
    Test PROMPT 8 structure and Phase2Settings class
    """
    print("🔍 PROMPT 8 STRUCTURE TEST")
    print("=" * 60)
    
    try:
        # Test 1: Import Phase2Settings
        print("\n📋 1. PHASE2SETTINGS IMPORT TEST")
        print("-" * 40)
        
        from reddit_bot.config.settings import Phase2Settings
        print("✅ Phase2Settings imported successfully")
        
        # Test 2: Check required settings from PROMPT 8
        print("\n🔧 2. REQUIRED SETTINGS VERIFICATION")
        print("-" * 40)
        
        required_settings = [
            ('OPENAI_API_KEY', ''),
            ('MAX_POSTS_PER_DAY', 3),
            ('MAX_COMMENTS_PER_DAY', 10),
            ('TARGET_SUBREDDITS', ["funny", "todayilearned", "test"]),
            ('CONTENT_LENGTH_RANGE', (50, 300))
        ]
        
        for setting_name, expected_value in required_settings:
            if hasattr(Phase2Settings, setting_name):
                actual_value = getattr(Phase2Settings, setting_name)
                print(f"✅ {setting_name}: {actual_value}")
                
                # Verify expected values match
                if actual_value == expected_value:
                    print(f"   ✅ Value matches expected: {expected_value}")
                else:
                    print(f"   ⚠️ Value differs from expected: {expected_value}")
            else:
                print(f"❌ {setting_name}: Missing")
                return False
        
        # Test 3: Check additional Phase2Settings attributes
        print("\n🎯 3. ADDITIONAL SETTINGS VERIFICATION")
        print("-" * 40)
        
        additional_settings = [
            'OPENAI_MODEL',
            'CONTENT_TYPES',
            'SAFE_SUBREDDITS',
            'MIN_DELAY_BETWEEN_POSTS',
            'MAX_DELAY_BETWEEN_COMMENTS',
            'MIN_SUCCESS_RATE',
            'ACCOUNT_ROTATION'
        ]
        
        for setting in additional_settings:
            if hasattr(Phase2Settings, setting):
                value = getattr(Phase2Settings, setting)
                print(f"✅ {setting}: {value}")
            else:
                print(f"⚠️ {setting}: Not found (optional)")
        
        print("\n✅ PROMPT 8 STRUCTURE TEST PASSED!")
        return True
        
    except Exception as e:
        print(f"❌ PROMPT 8 structure test failed: {e}")
        return False

def test_settings_loading():
    """
    Test settings are loaded correctly
    """
    print("\n📊 SETTINGS LOADING TEST")
    print("=" * 60)
    
    try:
        # Test 1: Load all settings classes
        print("\n📋 1. ALL SETTINGS CLASSES LOADING")
        print("-" * 40)
        
        from reddit_bot.config.settings import (
            BotSettings,
            Phase2Settings,
            TimingSettings,
            AccountLimits,
            RedditSettings
        )
        
        settings_classes = [
            ('BotSettings', BotSettings),
            ('Phase2Settings', Phase2Settings),
            ('TimingSettings', TimingSettings),
            ('AccountLimits', AccountLimits),
            ('RedditSettings', RedditSettings)
        ]
        
        for class_name, settings_class in settings_classes:
            print(f"✅ {class_name}: Loaded successfully")
            
            # Check if class has attributes
            attrs = [attr for attr in dir(settings_class) if not attr.startswith('_')]
            print(f"   📊 Attributes: {len(attrs)}")
        
        # Test 2: Verify Phase2Settings specific values
        print("\n🎯 2. PHASE2SETTINGS VALUES VERIFICATION")
        print("-" * 40)
        
        # OpenAI Configuration
        print(f"🤖 OpenAI API Key: {'Set' if Phase2Settings.OPENAI_API_KEY else 'Empty (needs configuration)'}")
        print(f"🤖 OpenAI Model: {Phase2Settings.OPENAI_MODEL}")
        print(f"🤖 Max Tokens: {Phase2Settings.OPENAI_MAX_TOKENS}")
        
        # Content Settings
        print(f"📝 Content Length Range: {Phase2Settings.CONTENT_LENGTH_RANGE}")
        print(f"📝 Post Title Length Range: {Phase2Settings.POST_TITLE_LENGTH_RANGE}")
        print(f"📝 Comment Length Range: {Phase2Settings.COMMENT_LENGTH_RANGE}")
        
        # Activity Limits
        print(f"📊 Max Posts Per Day: {Phase2Settings.MAX_POSTS_PER_DAY}")
        print(f"📊 Max Comments Per Day: {Phase2Settings.MAX_COMMENTS_PER_DAY}")
        
        # Target Subreddits
        print(f"🎯 Target Subreddits: {Phase2Settings.TARGET_SUBREDDITS}")
        print(f"🎯 Safe Subreddits: {Phase2Settings.SAFE_SUBREDDITS}")
        
        # Timing Settings
        print(f"⏰ Min Delay Between Posts: {Phase2Settings.MIN_DELAY_BETWEEN_POSTS}s")
        print(f"⏰ Max Delay Between Comments: {Phase2Settings.MAX_DELAY_BETWEEN_COMMENTS}s")
        
        # Test 3: Verify settings integration
        print("\n🔗 3. SETTINGS INTEGRATION TEST")
        print("-" * 40)
        
        # Test if settings can be used in practice
        test_scenarios = [
            ("Content Length Check", Phase2Settings.CONTENT_LENGTH_RANGE[0] < Phase2Settings.CONTENT_LENGTH_RANGE[1]),
            ("Daily Limits Reasonable", Phase2Settings.MAX_POSTS_PER_DAY < Phase2Settings.MAX_COMMENTS_PER_DAY),
            ("Timing Delays Valid", Phase2Settings.MIN_DELAY_BETWEEN_POSTS < Phase2Settings.MAX_DELAY_BETWEEN_POSTS),
            ("Target Subreddits Available", len(Phase2Settings.TARGET_SUBREDDITS) > 0),
            ("Safe Subreddits Include Targets", all(sub in Phase2Settings.SAFE_SUBREDDITS for sub in Phase2Settings.TARGET_SUBREDDITS))
        ]
        
        for scenario, condition in test_scenarios:
            if condition:
                print(f"✅ {scenario}: Valid")
            else:
                print(f"❌ {scenario}: Invalid")
                return False
        
        print("\n✅ SETTINGS LOADING TEST PASSED!")
        return True
        
    except Exception as e:
        print(f"❌ Settings loading test failed: {e}")
        return False

def test_settings_usage():
    """
    Test settings can be used in actual code
    """
    print("\n🧪 SETTINGS USAGE TEST")
    print("=" * 60)
    
    try:
        from reddit_bot.config.settings import Phase2Settings
        
        # Test 1: Content generation settings
        print("\n📝 1. CONTENT GENERATION SETTINGS")
        print("-" * 40)
        
        min_length, max_length = Phase2Settings.CONTENT_LENGTH_RANGE
        print(f"✅ Content length range: {min_length}-{max_length} characters")
        
        content_types = Phase2Settings.CONTENT_TYPES
        print(f"✅ Available content types: {content_types}")
        
        # Test 2: Activity limits
        print("\n📊 2. ACTIVITY LIMITS SETTINGS")
        print("-" * 40)
        
        daily_posts = Phase2Settings.MAX_POSTS_PER_DAY
        daily_comments = Phase2Settings.MAX_COMMENTS_PER_DAY
        print(f"✅ Daily posting limit: {daily_posts} posts")
        print(f"✅ Daily commenting limit: {daily_comments} comments")
        
        # Test 3: Subreddit targeting
        print("\n🎯 3. SUBREDDIT TARGETING SETTINGS")
        print("-" * 40)
        
        target_subs = Phase2Settings.TARGET_SUBREDDITS
        safe_subs = Phase2Settings.SAFE_SUBREDDITS
        avoid_subs = Phase2Settings.AVOID_SUBREDDITS
        
        print(f"✅ Target subreddits: {target_subs}")
        print(f"✅ Safe subreddits: {safe_subs}")
        print(f"✅ Avoid subreddits: {avoid_subs}")
        
        # Test 4: Timing configuration
        print("\n⏰ 4. TIMING CONFIGURATION SETTINGS")
        print("-" * 40)
        
        post_delay_min = Phase2Settings.MIN_DELAY_BETWEEN_POSTS
        post_delay_max = Phase2Settings.MAX_DELAY_BETWEEN_POSTS
        comment_delay_min = Phase2Settings.MIN_DELAY_BETWEEN_COMMENTS
        comment_delay_max = Phase2Settings.MAX_DELAY_BETWEEN_COMMENTS
        
        print(f"✅ Post delays: {post_delay_min}-{post_delay_max} seconds")
        print(f"✅ Comment delays: {comment_delay_min}-{comment_delay_max} seconds")
        
        # Test 5: OpenAI configuration
        print("\n🤖 5. OPENAI CONFIGURATION SETTINGS")
        print("-" * 40)
        
        api_key = Phase2Settings.OPENAI_API_KEY
        model = Phase2Settings.OPENAI_MODEL
        max_tokens = Phase2Settings.OPENAI_MAX_TOKENS
        temperature = Phase2Settings.OPENAI_TEMPERATURE
        
        print(f"✅ API Key: {'Configured' if api_key else 'Needs setup'}")
        print(f"✅ Model: {model}")
        print(f"✅ Max Tokens: {max_tokens}")
        print(f"✅ Temperature: {temperature}")
        
        print("\n✅ SETTINGS USAGE TEST PASSED!")
        return True
        
    except Exception as e:
        print(f"❌ Settings usage test failed: {e}")
        return False

def verify_prompt8_requirements():
    """
    Verify exact PROMPT 8 requirements
    """
    print("\n📋 PROMPT 8 REQUIREMENTS VERIFICATION")
    print("=" * 60)
    
    try:
        from reddit_bot.config.settings import Phase2Settings
        
        # Check exact requirements from PROMPT 8
        prompt8_requirements = [
            ("Phase2Settings class", hasattr(Phase2Settings, '__name__')),
            ("OpenAI configuration", hasattr(Phase2Settings, 'OPENAI_API_KEY')),
            ("Content generation settings", hasattr(Phase2Settings, 'CONTENT_LENGTH_RANGE')),
            ("Posting/commenting limits", hasattr(Phase2Settings, 'MAX_POSTS_PER_DAY') and hasattr(Phase2Settings, 'MAX_COMMENTS_PER_DAY')),
            ("Target subreddits list", hasattr(Phase2Settings, 'TARGET_SUBREDDITS')),
            ("Timing settings", hasattr(Phase2Settings, 'MIN_DELAY_BETWEEN_POSTS')),
            ("OPENAI_API_KEY = ''", Phase2Settings.OPENAI_API_KEY == ""),
            ("MAX_POSTS_PER_DAY = 3", Phase2Settings.MAX_POSTS_PER_DAY == 3),
            ("MAX_COMMENTS_PER_DAY = 10", Phase2Settings.MAX_COMMENTS_PER_DAY == 10),
            ("TARGET_SUBREDDITS = ['funny', 'todayilearned', 'test']", Phase2Settings.TARGET_SUBREDDITS == ["funny", "todayilearned", "test"]),
            ("CONTENT_LENGTH_RANGE = (50, 300)", Phase2Settings.CONTENT_LENGTH_RANGE == (50, 300))
        ]
        
        print("📋 PROMPT 8 Requirements Checklist:")
        all_passed = True
        for requirement, status in prompt8_requirements:
            check_mark = "✅" if status else "❌"
            print(f"{check_mark} {requirement}")
            if not status:
                all_passed = False
        
        if all_passed:
            print("\n✅ ALL PROMPT 8 REQUIREMENTS SATISFIED!")
        else:
            print("\n❌ SOME PROMPT 8 REQUIREMENTS MISSING!")
        
        return all_passed
        
    except Exception as e:
        print(f"❌ Requirements verification failed: {e}")
        return False

if __name__ == "__main__":
    print("🧪 PROMPT 8 CONFIGURATION & SETTINGS TEST SUITE")
    print("=" * 60)
    
    # Run all tests
    tests = [
        ("Structure Test", test_prompt8_structure),
        ("Settings Loading Test", test_settings_loading),
        ("Settings Usage Test", test_settings_usage),
        ("Requirements Verification", verify_prompt8_requirements)
    ]
    
    all_passed = True
    for test_name, test_func in tests:
        print(f"\n🧪 Running {test_name}...")
        if not test_func():
            all_passed = False
            print(f"❌ {test_name} FAILED!")
        else:
            print(f"✅ {test_name} PASSED!")
    
    if all_passed:
        print("\n🚀 ALL PROMPT 8 TESTS PASSED!")
        print("✅ Configuration & Settings implementation complete!")
    else:
        print("\n❌ SOME PROMPT 8 TESTS FAILED!")
        print("Please check the implementation.")
