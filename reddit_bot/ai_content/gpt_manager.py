"""
GPT-4 Manager for Reddit Automation Bot
Handles OpenAI API integration and content generation
"""

import openai
import time
import logging
import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class GPTManager:
    """
    Manages GPT-4 API interactions for content generation
    """
    
    def __init__(self, api_key: str = None):
        """
        Initialize GPT Manager with API key

        Args:
            api_key (str): OpenAI API key (optional, will use .env if not provided)
        """
        # Use provided API key or get from environment
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')

        if not self.api_key:
            raise ValueError("OpenAI API key not found. Please set OPENAI_API_KEY in .env file or pass api_key parameter.")

        self.client = openai.OpenAI(api_key=self.api_key)
        
        # Basic configuration
        self.model = "gpt-4"
        self.temperature = 0.7
        self.max_tokens = 200
        
        # Setup logging
        self.logger = logging.getLogger(__name__)
        
    def generate_content(self, prompt: str, max_tokens: int = 200) -> Optional[str]:
        """
        Generate content using GPT-4
        
        Args:
            prompt (str): The prompt to send to GPT-4
            max_tokens (int): Maximum tokens for response (default: 200)
            
        Returns:
            str: Generated content or None if failed
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                max_tokens=max_tokens
            )
            
            content = response.choices[0].message.content
            self.logger.info(f"Content generated successfully. Length: {len(content) if content else 0}")
            return content
            
        except Exception as e:
            self.logger.error(f"Error generating content: {str(e)}")
            return self._retry_generate_content(prompt, max_tokens)
    
    def _retry_generate_content(self, prompt: str, max_tokens: int, max_retries: int = 3) -> Optional[str]:
        """
        Retry content generation with simple retry logic
        
        Args:
            prompt (str): The prompt to send to GPT-4
            max_tokens (int): Maximum tokens for response
            max_retries (int): Maximum number of retries
            
        Returns:
            str: Generated content or None if all retries failed
        """
        for attempt in range(max_retries):
            try:
                self.logger.info(f"Retry attempt {attempt + 1}/{max_retries}")
                time.sleep(2 ** attempt)  # Exponential backoff
                
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "user", "content": prompt}
                    ],
                    temperature=self.temperature,
                    max_tokens=max_tokens
                )
                
                content = response.choices[0].message.content
                self.logger.info(f"Content generated on retry {attempt + 1}")
                return content
                
            except Exception as e:
                self.logger.error(f"Retry {attempt + 1} failed: {str(e)}")
                if attempt == max_retries - 1:
                    self.logger.error("All retries failed")
                    return None
                    
        return None
    
    def test_connection(self) -> bool:
        """
        Test connection to OpenAI API
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        try:
            test_prompt = "Say 'Hello' in one word."
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": test_prompt}
                ],
                temperature=0.1,
                max_tokens=10
            )
            
            if response.choices[0].message.content:
                self.logger.info("GPT-4 API connection test successful")
                return True
            else:
                self.logger.error("GPT-4 API connection test failed - no content returned")
                return False
                
        except Exception as e:
            self.logger.error(f"GPT-4 API connection test failed: {str(e)}")
            return False
