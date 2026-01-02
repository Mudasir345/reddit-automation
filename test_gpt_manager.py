"""
Test script for GPT Manager
Tests GPT-4 API integration and basic functionality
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

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def test_gpt_manager():
    """
    Test GPT Manager functionality
    """
    print("🧪 Testing GPT Manager...")
    print("=" * 50)
    
    # Get API key from .env file
    api_key = os.getenv('OPENAI_API_KEY')

    if not api_key or api_key == "your-openai-api-key-here":
        print("❌ Please set a real OpenAI API key in .env file")
        print("   Edit .env file and replace 'your-openai-api-key-here' with your actual API key")
        print("   Example: OPENAI_API_KEY=sk-your-actual-key-here")
        return False
    
    try:
        # Initialize GPT Manager (will automatically use .env)
        print("1. Initializing GPT Manager...")
        gpt_manager = GPTManager()  # No need to pass API key, it will read from .env
        print("✅ GPT Manager initialized successfully")
        
        # Test connection
        print("\n2. Testing API connection...")
        if gpt_manager.test_connection():
            print("✅ API connection test passed")
        else:
            print("❌ API connection test failed")
            return False
        
        # Test content generation
        print("\n3. Testing content generation...")
        test_prompt = "Write a short, casual comment about learning something new today."
        
        content = gpt_manager.generate_content(test_prompt, max_tokens=50)
        
        if content:
            print("✅ Content generation successful")
            print(f"Generated content: {content}")
        else:
            print("❌ Content generation failed")
            return False
        
        print("\n🎯 All GPT Manager tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_gpt_manager()
    if success:
        print("\n✅ GPT Manager is ready for Phase 2!")
    else:
        print("\n❌ GPT Manager needs configuration before use")
