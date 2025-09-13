import os
from typing import Optional

class SupabaseConfig:
    """
    Configuration class for Supabase client.
    Loads configuration from environment variables or uses default values.
    """
    
    def __init__(self):
        # Load from environment variables or use defaults from your 99.txt
        self.SUPABASE_URL = os.getenv(
            "SUPABASE_URL", 
            "http://tgbots-supabase-ea2468-31-220-87-209.traefik.me"
        )
        
        self.ANON_KEY = os.getenv(
            "SUPABASE_ANON_KEY", 
            "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NTc2OTAwOTIsImV4cCI6MTg5MzQ1NjAwMCwiaXNzIjoiZG9rcGxveSJ9.UhBQrnpIDZc0urGv5WwveUJN4FlQip_1ubIGnSdb13o"
        )
        
        self.SERVICE_ROLE_KEY = os.getenv(
            "SUPABASE_SERVICE_ROLE_KEY", 
            "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NTc2OTAwOTIsImV4cCI6MTg5MzQ1NjAwMCwiaXNzIjoiZG9rcGxveSJ9.UhBQrnpIDZc0urGv5WwveUJN4FlQip_1ubIGnSdb13o"
        )
        
    @classmethod
    def from_env(cls) -> "SupabaseConfig":
        """
        Create configuration from environment variables.
        """
        config = cls()
        return config

# Example usage
if __name__ == "__main__":
    # Load configuration
    config = SupabaseConfig()
    
    print(f"Supabase URL: {config.SUPABASE_URL}")
    print(f"Anon Key: {config.ANON_KEY[:10]}...")  # Print only first 10 chars for security
    print(f"Service Role Key: {config.SERVICE_ROLE_KEY[:10]}...")  # Print only first 10 chars for security