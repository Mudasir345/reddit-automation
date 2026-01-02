import random
import time
from datetime import datetime, timedelta

class TimingManager:
    def __init__(self):
        self.action_history = []
        
    def random_delay(self, min_seconds=1, max_seconds=5):
        """Random delays for different actions"""
        delay = random.uniform(min_seconds, max_seconds)
        time.sleep(delay)
        print(f"⏱️ Random delay: {delay:.2f} seconds")
        return delay
    
    def human_like_timing_patterns(self, action_type="general"):
        """Human-like timing patterns for different actions"""
        timing_patterns = {
            "login": (2, 8),           # Login takes time
            "browsing": (1, 4),        # Quick browsing
            "reading": (3, 10),        # Reading takes longer
            "typing": (0.5, 2),        # Typing is quick
            "clicking": (0.3, 1.5),    # Clicks are fast
            "scrolling": (0.5, 3),     # Scrolling varies
            "searching": (1, 5),       # Search thinking time
            "general": (1, 5)          # Default timing
        }
        
        min_time, max_time = timing_patterns.get(action_type, (1, 5))
        delay = random.uniform(min_time, max_time)
        
        print(f"🕐 {action_type.title()} timing: {delay:.2f} seconds")
        time.sleep(delay)
        return delay
    
    def sleep_with_random_intervals(self, base_seconds, variance_percent=30):
        """Sleep functions with random intervals"""
        # Calculate variance
        variance = base_seconds * (variance_percent / 100)
        min_sleep = base_seconds - variance
        max_sleep = base_seconds + variance
        
        # Ensure minimum sleep time
        min_sleep = max(0.1, min_sleep)
        
        sleep_time = random.uniform(min_sleep, max_sleep)
        print(f"😴 Sleeping for {sleep_time:.2f} seconds (base: {base_seconds}s)")
        time.sleep(sleep_time)
        return sleep_time
    
    def action_timing_randomization(self, action_name):
        """Action timing randomization with history tracking"""
        current_time = datetime.now()
        
        # Record action in history
        self.action_history.append({
            'action': action_name,
            'timestamp': current_time
        })
        
        # Keep only last 10 actions
        if len(self.action_history) > 10:
            self.action_history = self.action_history[-10:]
        
        # Calculate delay based on recent actions
        if len(self.action_history) > 1:
            last_action_time = self.action_history[-2]['timestamp']
            time_since_last = (current_time - last_action_time).total_seconds()
            
            # If actions are too frequent, add extra delay
            if time_since_last < 2:
                extra_delay = random.uniform(2, 5)
                print(f"⚠️ Actions too frequent, adding extra delay: {extra_delay:.2f}s")
                time.sleep(extra_delay)
        
        # Get appropriate timing for this action
        delay = self.human_like_timing_patterns(action_name)
        return delay
    
    def burst_activity_timing(self, num_actions=3):
        """Simulate burst of activity followed by longer pause"""
        print(f"🚀 Starting burst activity ({num_actions} actions)")
        
        # Quick actions in burst
        for i in range(num_actions):
            quick_delay = random.uniform(0.5, 2)
            time.sleep(quick_delay)
            print(f"⚡ Burst action {i+1}: {quick_delay:.2f}s delay")
        
        # Longer pause after burst
        pause_delay = random.uniform(5, 15)
        print(f"⏸️ Post-burst pause: {pause_delay:.2f}s")
        time.sleep(pause_delay)
        
        return pause_delay
    
    def natural_pause_patterns(self):
        """Natural pause patterns that humans exhibit"""
        pause_types = [
            ("thinking", 2, 8),        # Thinking pause
            ("distraction", 5, 20),    # Got distracted
            ("break", 10, 60),         # Taking a break
            ("hesitation", 1, 4)       # Brief hesitation
        ]
        
        pause_type, min_time, max_time = random.choice(pause_types)
        pause_duration = random.uniform(min_time, max_time)
        
        print(f"🤔 Natural pause ({pause_type}): {pause_duration:.2f}s")
        time.sleep(pause_duration)
        return pause_duration
    
    def typing_rhythm_delay(self, text_length):
        """Simulate human typing rhythm"""
        # Base typing speed (words per minute)
        wpm = random.randint(30, 80)  # Realistic typing speed range
        
        # Calculate delay based on text length
        chars_per_second = (wpm * 5) / 60  # Average 5 chars per word
        base_time = text_length / chars_per_second
        
        # Add human variation (pauses, corrections, thinking)
        variation = random.uniform(0.5, 2.0)  # 50% to 200% of base time
        total_time = base_time * variation
        
        print(f"⌨️ Typing {text_length} chars at {wpm} WPM: {total_time:.2f}s")
        time.sleep(total_time)
        return total_time
    
    def page_load_wait(self, timeout=30):
        """Wait for page load with human-like patience"""
        start_time = time.time()
        
        # Random initial wait (humans don't react instantly)
        initial_wait = random.uniform(0.5, 2)
        time.sleep(initial_wait)
        
        # Check if we should wait longer (simulate slow connection patience)
        if random.choice([True, False]):  # 50% chance of being patient
            extra_wait = random.uniform(2, 8)
            print(f"⏳ Being patient with page load: {extra_wait:.2f}s")
            time.sleep(extra_wait)
        
        elapsed = time.time() - start_time
        print(f"📄 Page load wait completed: {elapsed:.2f}s")
        return elapsed
    
    def get_random_work_hours_delay(self):
        """Get delay appropriate for work hours vs off hours"""
        current_hour = datetime.now().hour
        
        if 9 <= current_hour <= 17:  # Work hours
            # More active during work hours
            delay = random.uniform(1, 5)
            print(f"🏢 Work hours delay: {delay:.2f}s")
        else:  # Off hours
            # More relaxed timing off hours
            delay = random.uniform(3, 10)
            print(f"🏠 Off hours delay: {delay:.2f}s")
        
        time.sleep(delay)
        return delay

    def action_delay(self, min_seconds=1, max_seconds=3):
        """
        Standard action delay for UI interactions

        Args:
            min_seconds (float): Minimum delay time (default: 1)
            max_seconds (float): Maximum delay time (default: 3)

        Returns:
            float: Actual delay time used
        """
        delay = random.uniform(min_seconds, max_seconds)
        time.sleep(delay)
        print(f"⏱️ Action delay: {delay:.2f} seconds")
        return delay
