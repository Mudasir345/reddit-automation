import os
from datetime import timedelta

class BotSettings:
    """All bot configurations"""

    # Bot Information
    BOT_NAME = "Reddit Automation Bot"
    BOT_VERSION = "1.0.0"
    BOT_AUTHOR = "Muhammad Mudasir"

    # Debug and Logging
    DEBUG_MODE = True
    LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR
    LOG_TO_FILE = True
    LOG_TO_CONSOLE = True

    # Browser Settings
    BROWSER_HEADLESS = False
    BROWSER_TIMEOUT = 30
    PAGE_LOAD_TIMEOUT = 30
    IMPLICIT_WAIT = 10

    # File Paths
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    DATA_DIR = os.path.join(BASE_DIR, "data_storage")
    LOGS_DIR = os.path.join(BASE_DIR, "logs")
    CONFIG_DIR = os.path.join(BASE_DIR, "config")

class ProxySettings:
    """Proxy settings"""

    # Proxy Configuration
    USE_PROXY = False
    PROXY_ROTATION = True
    PROXY_TIMEOUT = 10
    PROXY_RETRY_ATTEMPTS = 3

    # Proxy Types
    SUPPORTED_PROXY_TYPES = ["http", "https", "socks4", "socks5"]
    DEFAULT_PROXY_TYPE = "http"

    # Proxy Testing
    TEST_PROXY_ON_LOAD = True
    PROXY_TEST_URL = "http://httpbin.org/ip"
    PROXY_TEST_TIMEOUT = 10

    # Proxy Files
    PROXY_FILE = os.path.join(BotSettings.CONFIG_DIR, "proxies.json")
    PROXY_BACKUP_FILE = os.path.join(BotSettings.CONFIG_DIR, "proxies_backup.json")

    # Proxy Rotation Settings
    MAX_PROXY_USAGE = 50  # Max requests per proxy before rotation
    PROXY_COOLDOWN_MINUTES = 30  # Minutes to wait before reusing proxy

class TimingSettings:
    """Timing settings"""

    # General Timing
    MIN_ACTION_DELAY = 1  # seconds
    MAX_ACTION_DELAY = 5  # seconds

    # Specific Action Timings (min, max) in seconds
    LOGIN_TIMING = (2, 8)
    BROWSING_TIMING = (1, 4)
    READING_TIMING = (3, 10)
    TYPING_TIMING = (0.5, 2)
    CLICKING_TIMING = (0.3, 1.5)
    SCROLLING_TIMING = (0.5, 3)
    SEARCHING_TIMING = (1, 5)

    # Page Load Timings
    PAGE_LOAD_MIN = 2
    PAGE_LOAD_MAX = 8
    PAGE_LOAD_PATIENCE = 30  # Max wait for slow pages

    # Activity Burst Settings
    BURST_ACTIVITY_COUNT = (2, 5)  # Min, max activities in burst
    BURST_PAUSE_MIN = 5  # seconds
    BURST_PAUSE_MAX = 15  # seconds

    # Natural Pause Patterns (type: (min, max) seconds)
    NATURAL_PAUSES = {
        "thinking": (2, 8),
        "distraction": (5, 20),
        "break": (10, 60),
        "hesitation": (1, 4)
    }

    # Work Hours vs Off Hours
    WORK_HOURS_START = 9
    WORK_HOURS_END = 17
    WORK_HOURS_TIMING = (1, 5)  # More active during work
    OFF_HOURS_TIMING = (3, 10)  # More relaxed timing

class AccountLimits:
    """Account limits"""

    # Account Management
    MAX_ACCOUNTS_TOTAL = 50
    MAX_ACCOUNTS_ACTIVE = 10
    MAX_ACCOUNTS_PER_PROXY = 5

    # Daily Activity Limits
    MAX_DAILY_LOGINS = 3
    MAX_DAILY_POSTS = 5
    MAX_DAILY_COMMENTS = 15
    MAX_DAILY_UPVOTES = 50
    MAX_DAILY_SUBREDDIT_JOINS = 3

    # Session Limits
    MAX_SESSION_DURATION = 120  # minutes
    MIN_SESSION_BREAK = 30  # minutes between sessions
    MAX_CONCURRENT_SESSIONS = 3

    # Account Creation Limits
    MAX_ACCOUNTS_PER_DAY = 2
    MIN_ACCOUNT_AGE_FOR_ACTIVITY = 1  # days

    # Warmup Limits
    MAX_WARMUP_ACTIVITIES_PER_DAY = 10
    MIN_WARMUP_DAYS_BEFORE_POSTING = 7

    # Error Handling
    MAX_LOGIN_FAILURES = 3
    MAX_CAPTCHA_ATTEMPTS = 3
    ACCOUNT_COOLDOWN_HOURS = 24  # Hours to wait after failures

    # Health Monitoring
    MIN_HEALTH_SCORE = 50  # Below this, account is considered unhealthy
    HEALTH_CHECK_INTERVAL = 6  # hours

class WarmupSchedules:
    """Warmup schedules"""

    # Warmup Stages
    WARMUP_STAGES = {
        "beginner": {
            "days": (0, 7),
            "activities_per_day": (2, 4),
            "session_duration": (10, 30),  # minutes
            "allowed_activities": ["browse", "scroll", "click"]
        },
        "intermediate": {
            "days": (7, 14),
            "activities_per_day": (3, 6),
            "session_duration": (20, 45),  # minutes
            "allowed_activities": ["browse", "scroll", "click", "watch", "search"]
        },
        "advanced": {
            "days": (14, 30),
            "activities_per_day": (4, 8),
            "session_duration": (30, 60),  # minutes
            "allowed_activities": ["browse", "scroll", "click", "watch", "search", "join"]
        },
        "mature": {
            "days": (30, 999),
            "activities_per_day": (5, 10),
            "session_duration": (45, 90),  # minutes
            "allowed_activities": ["all"]
        }
    }

    # Daily Schedule Templates
    DAILY_SCHEDULES = {
        "light": {
            "sessions_per_day": (1, 2),
            "total_daily_time": (15, 45),  # minutes
            "activities": ["browse", "scroll"]
        },
        "moderate": {
            "sessions_per_day": (2, 3),
            "total_daily_time": (30, 90),  # minutes
            "activities": ["browse", "scroll", "click", "watch"]
        },
        "intensive": {
            "sessions_per_day": (3, 5),
            "total_daily_time": (60, 180),  # minutes
            "activities": ["browse", "scroll", "click", "watch", "search", "join"]
        }
    }

    # Activity Weights (probability of selection)
    ACTIVITY_WEIGHTS = {
        "browse_subreddits": 0.3,
        "scroll_feeds": 0.25,
        "click_posts": 0.2,
        "watch_videos": 0.15,
        "search_content": 0.05,
        "join_subreddits": 0.05
    }

    # Warmup Progression Rules
    MIN_DAYS_PER_STAGE = 7
    PROGRESSION_SUCCESS_RATE = 0.8  # 80% successful activities to progress

    # Schedule Timing
    SCHEDULE_START_HOUR = 8
    SCHEDULE_END_HOUR = 22
    PREFERRED_ACTIVITY_HOURS = [9, 10, 11, 14, 15, 16, 19, 20, 21]

    # Weekend vs Weekday
    WEEKEND_ACTIVITY_MULTIPLIER = 0.7  # Less activity on weekends
    WEEKDAY_PEAK_HOURS = [9, 10, 11, 14, 15, 16]
    WEEKEND_PEAK_HOURS = [10, 11, 15, 16, 20, 21]

class RedditSettings:
    """Reddit-specific settings"""

    # Reddit URLs
    REDDIT_BASE_URL = "https://www.reddit.com"
    REDDIT_LOGIN_URL = "https://www.reddit.com/login"
    REDDIT_REGISTER_URL = "https://www.reddit.com/register"

    # Subreddit Settings
    DEFAULT_SUBREDDITS = [
        "funny", "pics", "todayilearned", "worldnews", "videos",
        "gaming", "movies", "music", "books", "technology"
    ]

    MAX_SUBREDDITS_TO_JOIN = 20
    MIN_SUBREDDIT_MEMBERS = 1000  # Avoid very small subreddits

    # Content Interaction
    MAX_POSTS_TO_VIEW_PER_SESSION = 50
    MAX_COMMENTS_TO_READ = 20
    VIDEO_WATCH_DURATION = (10, 60)  # seconds

    # Account Creation
    USERNAME_PATTERNS = [
        "{adjective}{noun}{number}",
        "{noun}{adjective}{number}",
        "{word1}{word2}{number}"
    ]

    PASSWORD_LENGTH = (12, 16)
    PASSWORD_COMPLEXITY = True  # Include special characters

class GmailSettings:
    """Gmail-specific settings"""

    # Gmail URLs
    GMAIL_LOGIN_URL = "https://accounts.google.com/signin"
    GMAIL_BASE_URL = "https://mail.google.com"

    # Warmup Activities
    SEARCH_CATEGORIES = {
        'general': ['weather today', 'news', 'technology', 'sports'],
        'shopping': ['best laptop 2024', 'phone reviews', 'deals'],
        'education': ['python tutorial', 'online courses', 'study tips'],
        'entertainment': ['funny videos', 'movie trailers', 'games']
    }

    # Activity Limits
    MAX_SEARCHES_PER_SESSION = 5
    MAX_VIDEOS_TO_WATCH = 4
    MAX_NEWS_ARTICLES = 3
    MAX_SOCIAL_SITES = 2

    # Session Settings
    GMAIL_SESSION_DURATION = (30, 120)  # minutes
    EMAIL_CHECK_FREQUENCY = (2, 6)  # hours

class Phase2Settings:
    """Phase 2 AI Posting & Commenting Settings"""

    # OpenAI Configuration
    OPENAI_API_KEY = ""  # Set this in .env file or update here
    OPENAI_MODEL = "gpt-3.5-turbo"
    OPENAI_MAX_TOKENS = 500
    OPENAI_TEMPERATURE = 0.7

    # Content Generation Settings
    CONTENT_LENGTH_RANGE = (50, 300)  # Min and max characters for content
    POST_TITLE_LENGTH_RANGE = (10, 100)  # Min and max characters for post titles
    COMMENT_LENGTH_RANGE = (20, 200)  # Min and max characters for comments

    # Content Types
    CONTENT_TYPES = ["funny", "todayilearned", "showerthoughts", "casual", "informative"]
    CONTENT_STYLES = ["casual", "formal", "humorous", "informative", "conversational"]

    # Posting/Commenting Limits
    MAX_POSTS_PER_DAY = 3
    MAX_COMMENTS_PER_DAY = 10
    MAX_POSTS_PER_SESSION = 2
    MAX_COMMENTS_PER_SESSION = 5

    # Per Account Limits
    MAX_POSTS_PER_ACCOUNT_PER_DAY = 2
    MAX_COMMENTS_PER_ACCOUNT_PER_DAY = 8

    # Target Subreddits List
    TARGET_SUBREDDITS = ["funny", "todayilearned", "test"]
    SAFE_SUBREDDITS = ["test", "testingground4bots", "funny", "todayilearned", "showerthoughts"]
    AVOID_SUBREDDITS = ["politics", "news", "worldnews", "controversial"]

    # Timing Settings
    MIN_DELAY_BETWEEN_POSTS = 300  # 5 minutes in seconds
    MAX_DELAY_BETWEEN_POSTS = 900  # 15 minutes in seconds
    MIN_DELAY_BETWEEN_COMMENTS = 120  # 2 minutes in seconds
    MAX_DELAY_BETWEEN_COMMENTS = 300  # 5 minutes in seconds

    # Session Timing
    MIN_SESSION_DURATION = 600  # 10 minutes in seconds
    MAX_SESSION_DURATION = 3600  # 60 minutes in seconds
    MIN_BREAK_BETWEEN_SESSIONS = 1800  # 30 minutes in seconds

    # Content Quality Settings
    MIN_CONTENT_QUALITY_SCORE = 0.7  # AI content quality threshold
    MAX_CONTENT_GENERATION_RETRIES = 3
    CONTENT_UNIQUENESS_CHECK = True

    # Activity Distribution
    POSTING_PROBABILITY = 0.3  # 30% chance of posting vs commenting
    COMMENTING_PROBABILITY = 0.7  # 70% chance of commenting vs posting

    # Error Handling
    MAX_CONSECUTIVE_FAILURES = 3
    FAILURE_COOLDOWN_MINUTES = 60
    MAX_RETRIES_PER_ACTION = 2

    # Success Tracking
    MIN_SUCCESS_RATE = 0.6  # 60% minimum success rate
    SUCCESS_RATE_WINDOW = 24  # Hours to calculate success rate over

    # Content Moderation
    AVOID_KEYWORDS = ["spam", "bot", "automated", "fake"]
    REQUIRED_KEYWORDS_FOR_SUBREDDITS = {
        "funny": ["humor", "joke", "laugh", "funny"],
        "todayilearned": ["learned", "fact", "interesting", "knowledge"],
        "showerthoughts": ["thought", "realize", "wonder", "think"]
    }

    # Account Rotation
    ROTATE_ACCOUNTS_AFTER_POSTS = 5
    ROTATE_ACCOUNTS_AFTER_COMMENTS = 15
    MIN_ACCOUNT_REST_TIME = 3600  # 1 hour in seconds

# Export all settings classes
__all__ = [
    'BotSettings',
    'ProxySettings',
    'TimingSettings',
    'AccountLimits',
    'WarmupSchedules',
    'RedditSettings',
    'GmailSettings',
    'Phase2Settings'
]
