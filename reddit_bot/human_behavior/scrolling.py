import random
import time
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains

class ScrollingBehavior:
    def __init__(self, driver):
        self.driver = driver
        self.actions = ActionChains(driver)
    
    def random_delay(self, min_seconds=1, max_seconds=5):
        """Random delays between actions (1-5 seconds)"""
        delay = random.uniform(min_seconds, max_seconds)
        time.sleep(delay)
        print(f"⏱️ Scroll delay: {delay:.2f} seconds")
    
    def human_like_scroll_down(self):
        """Human-like scrolling down patterns"""
        try:
            # Random scroll methods
            scroll_methods = [
                self.scroll_with_wheel,
                self.scroll_with_keys,
                self.scroll_with_javascript
            ]
            
            method = random.choice(scroll_methods)
            method("down")
            
        except Exception as e:
            print(f"❌ Error in scroll down: {e}")
    
    def human_like_scroll_up(self):
        """Human-like scrolling up patterns"""
        try:
            # Random scroll methods
            scroll_methods = [
                self.scroll_with_wheel,
                self.scroll_with_keys,
                self.scroll_with_javascript
            ]
            
            method = random.choice(scroll_methods)
            method("up")
            
        except Exception as e:
            print(f"❌ Error in scroll up: {e}")
    
    def scroll_with_wheel(self, direction):
        """Scroll using mouse wheel"""
        try:
            # Random scroll amount
            scroll_amount = random.randint(100, 500)
            
            if direction == "down":
                self.driver.execute_script(f"window.scrollBy(0, {scroll_amount});")
                print(f"🖱️ Wheel scroll down: {scroll_amount}px")
            else:
                self.driver.execute_script(f"window.scrollBy(0, -{scroll_amount});")
                print(f"🖱️ Wheel scroll up: {scroll_amount}px")
            
            # Random pause between scrolls
            time.sleep(random.uniform(0.5, 2))
            
        except Exception as e:
            print(f"❌ Error in wheel scroll: {e}")
    
    def scroll_with_keys(self, direction):
        """Scroll using keyboard keys"""
        try:
            body = self.driver.find_element("tag name", "body")
            
            if direction == "down":
                # Use Page Down or Arrow Down
                key = random.choice([Keys.PAGE_DOWN, Keys.ARROW_DOWN])
                body.send_keys(key)
                print(f"⌨️ Key scroll down: {key}")
            else:
                # Use Page Up or Arrow Up
                key = random.choice([Keys.PAGE_UP, Keys.ARROW_UP])
                body.send_keys(key)
                print(f"⌨️ Key scroll up: {key}")
            
            # Random pause
            time.sleep(random.uniform(0.3, 1.5))
            
        except Exception as e:
            print(f"❌ Error in key scroll: {e}")
    
    def scroll_with_javascript(self, direction):
        """Scroll using JavaScript"""
        try:
            if direction == "down":
                # Random scroll distance
                distance = random.randint(200, 800)
                self.driver.execute_script(f"window.scrollBy(0, {distance});")
                print(f"📜 JS scroll down: {distance}px")
            else:
                distance = random.randint(200, 800)
                self.driver.execute_script(f"window.scrollBy(0, -{distance});")
                print(f"📜 JS scroll up: {distance}px")
            
            # Random pause
            time.sleep(random.uniform(0.2, 1))
            
        except Exception as e:
            print(f"❌ Error in JS scroll: {e}")
    
    def simulate_reading_scroll(self):
        """Simulate reading behavior with scrolling"""
        try:
            # Scroll down slowly as if reading
            for _ in range(random.randint(3, 8)):
                # Small scroll increments
                scroll_amount = random.randint(50, 200)
                self.driver.execute_script(f"window.scrollBy(0, {scroll_amount});")
                
                # Pause as if reading content
                reading_time = random.uniform(2, 6)
                time.sleep(reading_time)
                print(f"📖 Reading scroll: {scroll_amount}px, pause: {reading_time:.2f}s")
            
        except Exception as e:
            print(f"❌ Error in reading scroll: {e}")
    
    def random_scroll_pattern(self):
        """Perform random scrolling patterns"""
        try:
            patterns = [
                self.scroll_down_then_up,
                self.scroll_to_bottom_then_top,
                self.simulate_reading_scroll,
                self.random_direction_scrolls
            ]
            
            pattern = random.choice(patterns)
            pattern()
            
        except Exception as e:
            print(f"❌ Error in scroll pattern: {e}")
    
    def scroll_down_then_up(self):
        """Scroll down then back up"""
        print("📜 Pattern: Scroll down then up")
        
        # Scroll down 3-5 times
        for _ in range(random.randint(3, 5)):
            self.human_like_scroll_down()
            self.random_delay(1, 3)
        
        # Scroll back up 2-3 times
        for _ in range(random.randint(2, 3)):
            self.human_like_scroll_up()
            self.random_delay(1, 2)
    
    def scroll_to_bottom_then_top(self):
        """Scroll to bottom then to top"""
        print("📜 Pattern: Scroll to bottom then top")
        
        # Scroll to bottom
        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        self.random_delay(2, 4)
        
        # Scroll to top
        self.driver.execute_script("window.scrollTo(0, 0);")
        self.random_delay(1, 3)
    
    def random_direction_scrolls(self):
        """Random direction scrolling"""
        print("📜 Pattern: Random direction scrolls")
        
        for _ in range(random.randint(5, 10)):
            direction = random.choice(["down", "up"])
            if direction == "down":
                self.human_like_scroll_down()
            else:
                self.human_like_scroll_up()
            
            self.random_delay(0.5, 2)
