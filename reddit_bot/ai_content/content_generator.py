"""
Content Generator for Reddit Automation Bot
Generates posts and comments for different subreddits with human-like touches
"""

import random
import re
import logging
from typing import Optional, Dict, List
from .gpt_manager import GPTManager
from .prompt_templates import POST_PROMPTS, COMMENT_PROMPTS, TONE_MODIFIERS, HUMAN_TOUCH_GUIDELINES


class ContentGenerator:
    """
    Generates Reddit content with human-like characteristics
    """
    
    def __init__(self, gpt_manager: GPTManager):
        """
        Initialize Content Generator
        
        Args:
            gpt_manager (GPTManager): GPT manager instance for content generation
        """
        self.gpt_manager = gpt_manager
        self.logger = logging.getLogger(__name__)
        
    def generate_post(self, subreddit: str, topic: str, tone: str = "casual") -> Optional[str]:
        """
        Generate a post for specific subreddit
        
        Args:
            subreddit (str): Target subreddit (funny, todayilearned, showerthoughts)
            topic (str): Topic or theme for the post
            tone (str): Tone of the content (casual, friendly, informative)
            
        Returns:
            str: Generated post content or None if failed
        """
        try:
            # Get appropriate prompt template
            if subreddit not in POST_PROMPTS:
                self.logger.error(f"Unsupported subreddit: {subreddit}")
                return None
                
            subreddit_prompts = POST_PROMPTS[subreddit]
            
            # Select tone (fallback to available tones if requested tone not available)
            available_tones = list(subreddit_prompts.keys())
            if tone not in available_tones:
                tone = available_tones[0]
                self.logger.warning(f"Tone '{tone}' not available for {subreddit}, using '{tone}'")
            
            # Select random prompt template
            prompt_templates = subreddit_prompts[tone]
            selected_prompt = random.choice(prompt_templates)
            
            # Format prompt with topic
            formatted_prompt = selected_prompt.format(topic=topic)
            
            # Add tone modifier
            tone_modifier = TONE_MODIFIERS.get(tone, TONE_MODIFIERS["casual"])
            full_prompt = f"{formatted_prompt}\n\nStyle: {tone_modifier['style']}\nLanguage: {tone_modifier['language']}\nLength: {tone_modifier['length']}"
            
            # Generate content
            content = self.gpt_manager.generate_content(full_prompt, max_tokens=250)
            
            if content:
                # Add human touches
                enhanced_content = self.add_human_touches(content)
                self.logger.info(f"Generated post for r/{subreddit} with topic '{topic}'")
                return enhanced_content
            else:
                self.logger.error("Failed to generate post content")
                return None
                
        except Exception as e:
            self.logger.error(f"Error generating post: {str(e)}")
            return None
    
    def generate_comment(self, post_context: str, comment_type: str = "agreement", tone: str = "casual") -> Optional[str]:
        """
        Generate a comment for a post
        
        Args:
            post_context (str): Context or content of the post to comment on
            comment_type (str): Type of comment (agreement, question, story, helpful)
            tone (str): Tone of the comment (casual, friendly, informative)
            
        Returns:
            str: Generated comment content or None if failed
        """
        try:
            # Get appropriate prompt template
            if comment_type not in COMMENT_PROMPTS:
                self.logger.error(f"Unsupported comment type: {comment_type}")
                return None
                
            comment_prompts = COMMENT_PROMPTS[comment_type]
            
            # Select tone (fallback to available tones if requested tone not available)
            available_tones = list(comment_prompts.keys())
            if tone not in available_tones:
                tone = available_tones[0]
                self.logger.warning(f"Tone '{tone}' not available for {comment_type}, using '{tone}'")
            
            # Select random prompt template
            prompt_templates = comment_prompts[tone]
            selected_prompt = random.choice(prompt_templates)
            
            # Format prompt with post context
            formatted_prompt = selected_prompt.format(post_context=post_context)
            
            # Add tone modifier
            tone_modifier = TONE_MODIFIERS.get(tone, TONE_MODIFIERS["casual"])
            full_prompt = f"{formatted_prompt}\n\nStyle: {tone_modifier['style']}\nLanguage: {tone_modifier['language']}\nLength: {tone_modifier['length']}"
            
            # Generate content
            content = self.gpt_manager.generate_content(full_prompt, max_tokens=150)
            
            if content:
                # Add human touches
                enhanced_content = self.add_human_touches(content)
                self.logger.info(f"Generated {comment_type} comment with {tone} tone")
                return enhanced_content
            else:
                self.logger.error("Failed to generate comment content")
                return None
                
        except Exception as e:
            self.logger.error(f"Error generating comment: {str(e)}")
            return None
    
    def add_human_touches(self, content: str) -> str:
        """
        Add human-like touches to content (typos, emojis, casual phrases)
        
        Args:
            content (str): Original content
            
        Returns:
            str: Enhanced content with human touches
        """
        try:
            enhanced_content = content
            
            # Add occasional typos (20% chance)
            if random.random() < 0.2:
                enhanced_content = self._add_typos(enhanced_content)
            
            # Add emoji (30% chance)
            if random.random() < 0.3:
                enhanced_content = self._add_emoji(enhanced_content)
            
            # Add casual phrases (25% chance)
            if random.random() < 0.25:
                enhanced_content = self._add_casual_phrases(enhanced_content)
            
            return enhanced_content
            
        except Exception as e:
            self.logger.error(f"Error adding human touches: {str(e)}")
            return content
    
    def _add_typos(self, content: str) -> str:
        """Add realistic typos to content"""
        typo_rules = HUMAN_TOUCH_GUIDELINES["typos"]
        
        # Apply random typo rule
        typo_rule = random.choice(typo_rules)
        
        if "you" in typo_rule and "you" in content.lower():
            content = re.sub(r'\byou\b', 'u', content, count=1)
        elif "apostrophes" in typo_rule:
            content = re.sub(r"don't", "dont", content, count=1)
            content = re.sub(r"can't", "cant", content, count=1)
            content = re.sub(r"won't", "wont", content, count=1)
        elif "double letters" in typo_rule:
            # Add double letters occasionally
            words_to_extend = ["so", "really", "good", "bad", "cool"]
            for word in words_to_extend:
                if word in content.lower():
                    extended = word + word[-1]  # double last letter
                    content = re.sub(r'\b' + word + r'\b', extended, content, count=1)
                    break
        elif "tho" in typo_rule:
            content = re.sub(r'\bthough\b', 'tho', content, count=1)
        elif "lowercase i" in typo_rule:
            content = re.sub(r'\bI\b', 'i', content, count=1)
        
        return content
    
    def _add_emoji(self, content: str) -> str:
        """Add appropriate emoji to content"""
        emojis = HUMAN_TOUCH_GUIDELINES["emojis"]
        
        # Select random emoji
        emoji = random.choice(emojis)
        
        # Add emoji at the end (80% chance) or randomly in middle (20% chance)
        if random.random() < 0.8:
            content = content.rstrip() + f" {emoji}"
        else:
            # Insert emoji after a sentence
            sentences = content.split('. ')
            if len(sentences) > 1:
                insert_pos = random.randint(0, len(sentences) - 2)
                sentences[insert_pos] += f" {emoji}"
                content = '. '.join(sentences)
        
        return content
    
    def _add_casual_phrases(self, content: str) -> str:
        """Add casual internet phrases to content"""
        phrases = HUMAN_TOUCH_GUIDELINES["casual_phrases"]
        
        # Select random phrase
        phrase = random.choice(phrases)
        
        # Add phrase at beginning (40%) or end (60%)
        if random.random() < 0.4:
            content = f"{phrase}, {content}"
        else:
            content = f"{content} {phrase}"
        
        return content
