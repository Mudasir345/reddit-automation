import random
import time
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By

class MouseMovement:
    def __init__(self, driver):
        self.driver = driver
        self.actions = ActionChains(driver)
    
    def random_delay(self, min_seconds=1, max_seconds=5):
        """Random delays between actions (1-5 seconds)"""
        delay = random.uniform(min_seconds, max_seconds)
        time.sleep(delay)
        print(f"⏱️ Random delay: {delay:.2f} seconds")
    
    def random_mouse_movement(self):
        """Random mouse movements"""
        try:
            # Get window size
            window_size = self.driver.get_window_size()
            width = window_size['width']
            height = window_size['height']
            
            # Generate random coordinates
            x = random.randint(50, width - 50)
            y = random.randint(50, height - 50)
            
            # Move mouse to random position
            self.actions.move_by_offset(x, y).perform()
            print(f"🖱️ Mouse moved to: ({x}, {y})")
            
            # Random delay after movement
            self.random_delay(0.5, 2)
            
        except Exception as e:
            print(f"❌ Error in mouse movement: {e}")
    
    def human_like_mouse_path(self, element):
        """Move mouse in human-like curved path to element"""
        try:
            # Get element location
            location = element.location
            size = element.size
            
            # Calculate target position (center of element)
            target_x = location['x'] + size['width'] // 2
            target_y = location['y'] + size['height'] // 2
            
            # Create curved path with multiple intermediate points
            steps = random.randint(3, 7)
            for i in range(steps):
                # Add some randomness to create curved path
                offset_x = random.randint(-20, 20)
                offset_y = random.randint(-20, 20)
                
                intermediate_x = target_x + offset_x
                intermediate_y = target_y + offset_y
                
                self.actions.move_by_offset(intermediate_x, intermediate_y)
                time.sleep(random.uniform(0.1, 0.3))
            
            # Final move to exact element
            self.actions.move_to_element(element).perform()
            print(f"🎯 Mouse moved to element with human-like path")
            
        except Exception as e:
            print(f"❌ Error in human-like mouse path: {e}")
    
    def random_click_behavior(self):
        """Simulate random clicking behavior"""
        try:
            # Find clickable elements
            clickable_elements = self.driver.find_elements(By.TAG_NAME, "a")
            if not clickable_elements:
                clickable_elements = self.driver.find_elements(By.TAG_NAME, "button")
            
            if clickable_elements:
                # Select random element
                element = random.choice(clickable_elements)
                
                # Move mouse to element with human-like path
                self.human_like_mouse_path(element)
                
                # Random delay before click
                self.random_delay(0.5, 2)
                
                # Sometimes just hover, sometimes click
                if random.choice([True, False]):
                    element.click()
                    print("🖱️ Clicked element")
                else:
                    print("🖱️ Just hovered over element")
                
        except Exception as e:
            print(f"❌ Error in random click behavior: {e}")
    
    def simulate_reading_behavior(self):
        """Simulate human reading behavior with mouse movements"""
        try:
            # Find text elements
            text_elements = self.driver.find_elements(By.TAG_NAME, "p")
            if not text_elements:
                text_elements = self.driver.find_elements(By.TAG_NAME, "div")
            
            if text_elements:
                # Select random text element
                element = random.choice(text_elements)
                
                # Move mouse near text (simulate reading)
                location = element.location
                size = element.size
                
                # Move to different parts of text
                for _ in range(random.randint(2, 5)):
                    x_offset = random.randint(0, size['width'])
                    y_offset = random.randint(0, size['height'])
                    
                    self.actions.move_to_element_with_offset(
                        element, x_offset, y_offset
                    ).perform()
                    
                    # Pause as if reading
                    time.sleep(random.uniform(1, 3))
                
                print("📖 Simulated reading behavior")
                
        except Exception as e:
            print(f"❌ Error in reading behavior: {e}")
    
    def random_mouse_activity(self):
        """Perform random mouse activities"""
        activities = [
            self.random_mouse_movement,
            self.random_click_behavior,
            self.simulate_reading_behavior
        ]
        
        # Perform 2-4 random activities
        num_activities = random.randint(2, 4)
        for _ in range(num_activities):
            activity = random.choice(activities)
            activity()
            self.random_delay(1, 3)
