import json
import random
import requests
import os
from typing import Dict, List, Optional

class ProxyHandler:
    def __init__(self):
        self.proxy_file = "reddit_bot/config/proxies.json"
        self.proxies = []
        self.current_proxy = None
        
    def load_proxy_list(self) -> List[Dict]:
        """Load proxy list from config/proxies.json"""
        try:
            if os.path.exists(self.proxy_file):
                with open(self.proxy_file, 'r') as f:
                    self.proxies = json.load(f)
                print(f"✅ Loaded {len(self.proxies)} proxies from config")
                return self.proxies
            else:
                print("⚠️ Proxy file not found, creating sample file")
                self.create_sample_proxy_file()
                return []
        except Exception as e:
            print(f"❌ Error loading proxies: {e}")
            return []
    
    def create_sample_proxy_file(self):
        """Create sample proxy file"""
        sample_proxies = [
            {
                "ip": "proxy1.example.com",
                "port": "8080",
                "username": "user1",
                "password": "pass1",
                "type": "http"
            },
            {
                "ip": "proxy2.example.com", 
                "port": "8080",
                "username": "user2",
                "password": "pass2",
                "type": "https"
            }
        ]
        
        os.makedirs(os.path.dirname(self.proxy_file), exist_ok=True)
        with open(self.proxy_file, 'w') as f:
            json.dump(sample_proxies, f, indent=2)
        print(f"📝 Sample proxy file created at {self.proxy_file}")
    
    def rotate_proxy(self) -> Optional[Dict]:
        """Rotate proxies randomly"""
        if not self.proxies:
            self.load_proxy_list()
        
        if self.proxies:
            self.current_proxy = random.choice(self.proxies)
            print(f"🔄 Rotated to proxy: {self.current_proxy['ip']}:{self.current_proxy['port']}")
            return self.current_proxy
        else:
            print("⚠️ No proxies available")
            return None
    
    def test_proxy_connectivity(self, proxy: Dict) -> bool:
        """Test proxy connectivity"""
        try:
            proxy_url = self.format_proxy_url(proxy)
            proxies = {
                'http': proxy_url,
                'https': proxy_url
            }
            
            # Test with a simple request
            response = requests.get(
                'http://httpbin.org/ip', 
                proxies=proxies, 
                timeout=10
            )
            
            if response.status_code == 200:
                print(f"✅ Proxy {proxy['ip']}:{proxy['port']} is working")
                return True
            else:
                print(f"❌ Proxy {proxy['ip']}:{proxy['port']} failed with status {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Proxy {proxy['ip']}:{proxy['port']} connection failed: {e}")
            return False
    
    def format_proxy_url(self, proxy: Dict) -> str:
        """Format proxy URL for requests"""
        if proxy.get('username') and proxy.get('password'):
            return f"{proxy['type']}://{proxy['username']}:{proxy['password']}@{proxy['ip']}:{proxy['port']}"
        else:
            return f"{proxy['type']}://{proxy['ip']}:{proxy['port']}"
    
    def get_working_proxy(self) -> Optional[Dict]:
        """Return working proxy for browser"""
        if not self.proxies:
            self.load_proxy_list()
        
        # Try to find a working proxy
        for _ in range(len(self.proxies) if self.proxies else 1):
            proxy = self.rotate_proxy()
            if proxy and self.test_proxy_connectivity(proxy):
                return proxy
        
        print("⚠️ No working proxy found, using direct connection")
        return None
    
    def get_proxy_for_selenium(self, proxy: Dict) -> str:
        """Format proxy for Selenium Chrome options"""
        if proxy:
            return f"{proxy['ip']}:{proxy['port']}"
        return None
