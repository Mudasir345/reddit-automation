import time
import random
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from ..human_behavior.timing import TimingManager
from ..human_behavior.scrolling import ScrollingBehavior
from ..human_behavior.mouse_movement import MouseMovement

class RedditAccountWarmup:
    def __init__(self, driver):
        self.driver = driver
        self.timing = TimingManager()
        self.scrolling = ScrollingBehavior(driver)
        self.mouse = MouseMovement(driver)
        self.wait = WebDriverWait(driver, 15)
        
        # Popular subreddits for warmup
        self.popular_subreddits = [
            'funny', 'pics', 'todayilearned', 'worldnews', 'videos',
            'gaming', 'movies', 'music', 'books', 'technology',
            'science', 'sports', 'food', 'travel', 'photography'
        ]
    
    def browse_subreddits_randomly(self):
        """Browse subreddits randomly"""
        try:
            print("🔴 Starting random subreddit browsing...")
            
            # Navigate to Reddit if not already there
            if "reddit.com" not in self.driver.current_url:
                self.driver.get("https://www.reddit.com")
                self.timing.page_load_wait()
            
            # Browse 3-5 random subreddits
            num_subreddits = random.randint(3, 5)
            selected_subreddits = random.sample(self.popular_subreddits, num_subreddits)
            
            for subreddit in selected_subreddits:
                try:
                    print(f"📂 Browsing subreddit: r/{subreddit}")
                    
                    # Navigate to subreddit
                    subreddit_url = f"https://www.reddit.com/r/{subreddit}"
                    self.driver.get(subreddit_url)
                    self.timing.page_load_wait()
                    
                    # Browse the subreddit
                    self.browse_subreddit_content()
                    
                    # Random delay between subreddits
                    self.timing.human_like_timing_patterns("browsing")
                    
                except Exception as e:
                    print(f"⚠️ Error browsing subreddit {subreddit}: {e}")
                    continue
            
            print("✅ Random subreddit browsing completed")
            return True
            
        except Exception as e:
            print(f"❌ Error in random subreddit browsing: {e}")
            return False
    
    def browse_subreddit_content(self):
        """Browse content within a subreddit"""
        try:
            # Scroll through the subreddit
            self.scrolling.simulate_reading_scroll()
            
            # Random mouse movements
            self.mouse.random_mouse_movement()
            
            # Pause as if reading
            self.timing.human_like_timing_patterns("reading")
            
        except Exception as e:
            print(f"❌ Error browsing subreddit content: {e}")
    
    def click_on_posts(self):
        """Click on posts"""
        try:
            print("🖱️ Starting post clicking activity...")
            
            # Find post links
            post_selectors = [
                "a[data-click-id='body']",
                "h3 a",
                "[data-testid='post-content'] a",
                ".Post a",
                "[data-adclicklocation='title'] a"
            ]
            
            posts = []
            for selector in post_selectors:
                try:
                    found_posts = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    posts.extend(found_posts)
                    if len(posts) >= 10:  # Enough posts found
                        break
                except:
                    continue
            
            if posts:
                # Click on 2-4 random posts
                num_clicks = random.randint(2, min(4, len(posts)))
                selected_posts = random.sample(posts, num_clicks)
                
                for i, post in enumerate(selected_posts):
                    try:
                        print(f"🖱️ Clicking post {i+1}/{num_clicks}")
                        
                        # Human-like mouse movement to post
                        self.mouse.human_like_mouse_path(post)
                        self.timing.human_like_timing_patterns("clicking")
                        
                        # Click the post
                        post.click()
                        self.timing.page_load_wait()
                        
                        # Read the post content
                        self.read_post_content()
                        
                        # Go back to subreddit
                        self.driver.back()
                        self.timing.page_load_wait()
                        
                    except Exception as e:
                        print(f"⚠️ Error clicking post {i+1}: {e}")
                        continue
                
                print("✅ Post clicking activity completed")
                return True
            else:
                print("⚠️ No posts found to click")
                return False
                
        except Exception as e:
            print(f"❌ Error in post clicking activity: {e}")
            return False
    
    def read_post_content(self):
        """Read post content"""
        try:
            # Scroll through post content
            self.scrolling.simulate_reading_scroll()
            
            # Random mouse movements while reading
            self.mouse.simulate_reading_behavior()
            
            # Reading time
            reading_time = random.randint(10, 30)
            print(f"📖 Reading post for {reading_time} seconds...")
            time.sleep(reading_time)
            
        except Exception as e:
            print(f"❌ Error reading post content: {e}")
    
    def scroll_through_feeds(self):
        """Scroll through feeds"""
        try:
            print("📜 Starting feed scrolling activity...")
            
            # Navigate to Reddit home if not already there
            if "/r/" in self.driver.current_url:
                self.driver.get("https://www.reddit.com")
                self.timing.page_load_wait()
            
            # Perform different scrolling patterns
            scroll_patterns = [
                self.scrolling.simulate_reading_scroll,
                self.scrolling.scroll_down_then_up,
                self.scrolling.random_direction_scrolls
            ]
            
            # Execute 2-3 random scroll patterns
            num_patterns = random.randint(2, 3)
            selected_patterns = random.sample(scroll_patterns, num_patterns)
            
            for pattern in selected_patterns:
                try:
                    pattern()
                    self.timing.human_like_timing_patterns("scrolling")
                except Exception as e:
                    print(f"⚠️ Error in scroll pattern: {e}")
                    continue
            
            print("✅ Feed scrolling activity completed")
            return True
            
        except Exception as e:
            print(f"❌ Error in feed scrolling activity: {e}")
            return False
    
    def watch_videos(self):
        """Watch videos"""
        try:
            print("📺 Starting video watching activity...")
            
            # Find video posts
            video_selectors = [
                "a[href*='v.redd.it']",
                "a[href*='youtube.com']",
                "a[href*='youtu.be']",
                "[data-testid='outbound-link'][href*='video']",
                ".media-element video"
            ]
            
            videos = []
            for selector in video_selectors:
                try:
                    found_videos = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    videos.extend(found_videos)
                    if len(videos) >= 5:  # Enough videos found
                        break
                except:
                    continue
            
            if videos:
                # Watch 1-3 random videos
                num_videos = random.randint(1, min(3, len(videos)))
                selected_videos = random.sample(videos, num_videos)
                
                for i, video in enumerate(selected_videos):
                    try:
                        print(f"📺 Watching video {i+1}/{num_videos}")
                        
                        # Click on video
                        self.mouse.human_like_mouse_path(video)
                        video.click()
                        self.timing.page_load_wait()
                        
                        # Watch video for random duration
                        watch_time = random.randint(15, 60)
                        print(f"📺 Watching for {watch_time} seconds...")
                        
                        # Simulate watching behavior
                        time.sleep(watch_time / 3)
                        self.mouse.random_mouse_movement()
                        time.sleep(watch_time / 3)
                        self.scrolling.human_like_scroll_down()
                        time.sleep(watch_time / 3)
                        
                        # Go back
                        self.driver.back()
                        self.timing.page_load_wait()
                        
                    except Exception as e:
                        print(f"⚠️ Error watching video {i+1}: {e}")
                        continue
                
                print("✅ Video watching activity completed")
                return True
            else:
                print("⚠️ No videos found to watch")
                return False
                
        except Exception as e:
            print(f"❌ Error in video watching activity: {e}")
            return False
    
    def join_subreddits_gradually(self):
        """Join subreddits gradually"""
        try:
            print("➕ Starting gradual subreddit joining...")
            
            # Select 1-2 subreddits to join
            num_to_join = random.randint(1, 2)
            subreddits_to_join = random.sample(self.popular_subreddits, num_to_join)
            
            for subreddit in subreddits_to_join:
                try:
                    print(f"➕ Attempting to join r/{subreddit}")
                    
                    # Navigate to subreddit
                    subreddit_url = f"https://www.reddit.com/r/{subreddit}"
                    self.driver.get(subreddit_url)
                    self.timing.page_load_wait()
                    
                    # Look for join button
                    join_selectors = [
                        "button[aria-label='Join']",
                        "button[data-testid='join-button']",
                        "button:contains('Join')",
                        ".subscribe-button",
                        "[data-click-id='subreddit']"
                    ]
                    
                    join_button = None
                    for selector in join_selectors:
                        try:
                            if ":contains(" in selector:
                                # XPath for text content
                                xpath_selector = f"//button[contains(text(), 'Join')]"
                                join_button = self.driver.find_element(By.XPATH, xpath_selector)
                            else:
                                join_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                            
                            if join_button and join_button.is_displayed():
                                break
                        except:
                            continue
                    
                    if join_button:
                        # Human-like interaction
                        self.mouse.human_like_mouse_path(join_button)
                        self.timing.human_like_timing_patterns("clicking")
                        
                        # Click join button
                        join_button.click()
                        print(f"✅ Joined r/{subreddit}")
                        
                        # Wait after joining
                        self.timing.human_like_timing_patterns("general")
                    else:
                        print(f"⚠️ Join button not found for r/{subreddit}")
                    
                except Exception as e:
                    print(f"⚠️ Error joining r/{subreddit}: {e}")
                    continue
            
            print("✅ Gradual subreddit joining completed")
            return True
            
        except Exception as e:
            print(f"❌ Error in gradual subreddit joining: {e}")
            return False
    
    def perform_random_warmup_activities(self):
        """Perform random warmup activities"""
        try:
            print("🎲 Starting random Reddit warmup activities...")
            
            # Available activities
            activities = [
                ("browse_subreddits", self.browse_subreddits_randomly),
                ("click_posts", self.click_on_posts),
                ("scroll_feeds", self.scroll_through_feeds),
                ("watch_videos", self.watch_videos),
                ("join_subreddits", self.join_subreddits_gradually)
            ]
            
            # Perform 2-4 random activities
            num_activities = random.randint(2, 4)
            selected_activities = random.sample(activities, num_activities)
            
            for activity_name, activity_func in selected_activities:
                try:
                    print(f"🎯 Performing activity: {activity_name}")
                    
                    success = activity_func()
                    
                    if success:
                        print(f"✅ Activity completed: {activity_name}")
                    else:
                        print(f"⚠️ Activity had issues: {activity_name}")
                    
                    # Random delay between activities
                    self.timing.burst_activity_timing(1)
                    
                except Exception as e:
                    print(f"❌ Error in activity {activity_name}: {e}")
                    continue
            
            print("✅ Random Reddit warmup activities completed")
            return True
            
        except Exception as e:
            print(f"❌ Error in random warmup activities: {e}")
            return False
