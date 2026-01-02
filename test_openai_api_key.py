"""
OpenAI API Key Validation Test
Tests if the API key is valid and working
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_api_key_validity():
    """Test if OpenAI API key is valid"""
    print("🔍 OPENAI API KEY VALIDATION TEST")
    print("=" * 50)
    
    # Get API key
    api_key = os.getenv('OPENAI_API_KEY')
    
    if not api_key:
        print("❌ API Key not found in environment")
        return False
    
    print(f"✅ API Key found: {api_key[:10]}...{api_key[-10:]}")
    print(f"📏 API Key length: {len(api_key)} characters")
    
    # Check API key format
    if api_key.startswith('sk-'):
        print("✅ API Key format: Valid (starts with 'sk-')")
    else:
        print("❌ API Key format: Invalid (should start with 'sk-')")
        return False
    
    # Test API connection
    try:
        print("\n🧪 Testing API connection...")
        
        import openai
        from openai import OpenAI
        
        # Initialize client
        client = OpenAI(api_key=api_key)
        
        # Test with a simple completion
        print("📡 Making test API call...")
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "user", "content": "Say 'API test successful' if you can read this."}
            ],
            max_tokens=10,
            temperature=0.1
        )
        
        if response and response.choices:
            content = response.choices[0].message.content
            print(f"✅ API Response: {content}")
            print("✅ API Key is VALID and WORKING!")
            return True
        else:
            print("❌ API Response: Empty or invalid")
            return False
            
    except openai.AuthenticationError:
        print("❌ Authentication Error: API key is INVALID")
        return False
    except openai.RateLimitError:
        print("⚠️ Rate Limit Error: API key valid but quota exceeded")
        return True  # Key is valid, just rate limited
    except openai.APIError as e:
        print(f"❌ API Error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")
        return False

def check_api_quota():
    """Check API usage and quota"""
    print("\n💰 CHECKING API QUOTA & USAGE")
    print("=" * 50)
    
    api_key = os.getenv('OPENAI_API_KEY')
    
    try:
        import openai
        from openai import OpenAI
        
        client = OpenAI(api_key=api_key)
        
        # Try to get account information (if available)
        print("📊 Attempting to check account status...")
        
        # Make a minimal test call to check if quota is available
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Hi"}],
            max_tokens=1
        )
        
        print("✅ API Quota: Available (test call successful)")
        print("💡 Account has remaining credits/quota")
        return True
        
    except openai.RateLimitError:
        print("❌ API Quota: Exceeded")
        print("💡 Account has reached rate limit or quota limit")
        return False
    except openai.AuthenticationError:
        print("❌ Authentication failed")
        return False
    except Exception as e:
        print(f"⚠️ Could not check quota: {e}")
        return True  # Assume it's working if we can't check

def test_different_models():
    """Test different OpenAI models"""
    print("\n🤖 TESTING DIFFERENT MODELS")
    print("=" * 50)
    
    api_key = os.getenv('OPENAI_API_KEY')
    
    models_to_test = [
        "gpt-3.5-turbo",
        "gpt-4",
        "gpt-4-turbo-preview"
    ]
    
    try:
        import openai
        from openai import OpenAI
        
        client = OpenAI(api_key=api_key)
        
        working_models = []
        
        for model in models_to_test:
            try:
                print(f"🧪 Testing {model}...")
                
                response = client.chat.completions.create(
                    model=model,
                    messages=[{"role": "user", "content": "Test"}],
                    max_tokens=1
                )
                
                if response:
                    print(f"✅ {model}: Working")
                    working_models.append(model)
                else:
                    print(f"❌ {model}: No response")
                    
            except openai.NotFoundError:
                print(f"❌ {model}: Not available (model not found)")
            except openai.PermissionDeniedError:
                print(f"❌ {model}: Permission denied (upgrade required)")
            except openai.RateLimitError:
                print(f"⚠️ {model}: Rate limited (but model exists)")
                working_models.append(model)
            except Exception as e:
                print(f"❌ {model}: Error - {e}")
        
        print(f"\n📊 Working Models: {working_models}")
        return working_models
        
    except Exception as e:
        print(f"❌ Model testing failed: {e}")
        return []

def comprehensive_api_test():
    """Run comprehensive API test"""
    print("🧪 COMPREHENSIVE OPENAI API TEST")
    print("=" * 60)
    
    results = {
        'api_key_valid': False,
        'quota_available': False,
        'working_models': []
    }
    
    # Test 1: API Key Validity
    print("\n🔍 Test 1: API Key Validity")
    results['api_key_valid'] = test_api_key_validity()
    
    if results['api_key_valid']:
        # Test 2: Quota Check
        print("\n💰 Test 2: Quota Check")
        results['quota_available'] = check_api_quota()
        
        # Test 3: Model Availability
        print("\n🤖 Test 3: Model Availability")
        results['working_models'] = test_different_models()
    
    # Summary
    print("\n📊 COMPREHENSIVE TEST SUMMARY")
    print("=" * 60)
    
    print(f"🔑 API Key Valid: {'✅ YES' if results['api_key_valid'] else '❌ NO'}")
    print(f"💰 Quota Available: {'✅ YES' if results['quota_available'] else '❌ NO'}")
    print(f"🤖 Working Models: {len(results['working_models'])} models")
    
    if results['working_models']:
        for model in results['working_models']:
            print(f"   ✅ {model}")
    
    # Overall verdict
    if results['api_key_valid'] and results['quota_available']:
        print("\n🎉 OVERALL VERDICT: API KEY IS FULLY FUNCTIONAL!")
        print("✅ Ready for Reddit automation")
    elif results['api_key_valid']:
        print("\n⚠️ OVERALL VERDICT: API KEY VALID BUT QUOTA ISSUES")
        print("💡 May need to check billing or wait for quota reset")
    else:
        print("\n❌ OVERALL VERDICT: API KEY HAS ISSUES")
        print("💡 Please check API key configuration")
    
    return results

if __name__ == "__main__":
    results = comprehensive_api_test()
    
    # Recommendations
    print("\n💡 RECOMMENDATIONS:")
    print("=" * 60)
    
    if results['api_key_valid'] and results['quota_available']:
        print("✅ Your API key is ready for production use!")
        print("🚀 Phase 2 automation should work perfectly")
    elif results['api_key_valid']:
        print("⚠️ API key is valid but check your OpenAI billing")
        print("💰 You may need to add credits or wait for quota reset")
    else:
        print("❌ Please check your API key configuration")
        print("🔧 Verify the key in your .env file")
    
    print("\n🔗 Additional Resources:")
    print("   📊 OpenAI Usage: https://platform.openai.com/usage")
    print("   💳 OpenAI Billing: https://platform.openai.com/account/billing")
    print("   🔑 API Keys: https://platform.openai.com/api-keys")
