import requests
import json
from typing import Optional, Dict, Any, List

class SupabaseClient:
    """
    A simple client to communicate with a Supabase self-hosted instance.
    """
    
    def __init__(self, supabase_url: str, anon_key: Optional[str] = None, service_role_key: Optional[str] = None):
        """
        Initialize the Supabase client.
        
        Args:
            supabase_url: The URL of your Supabase instance
            anon_key: The anonymous key for public access
            service_role_key: The service role key for admin access
        """
        self.supabase_url = supabase_url.rstrip('/')
        self.anon_key = anon_key
        self.service_role_key = service_role_key
        
        # API endpoints
        self.rest_url = f"{self.supabase_url}/rest/v1"
        self.auth_url = f"{self.supabase_url}/auth/v1"
        
    def _get_headers(self, use_service_role: bool = False) -> Dict[str, str]:
        """
        Generate the appropriate headers for requests.
        
        Args:
            use_service_role: Whether to use the service role key (for admin operations)
            
        Returns:
            Dictionary of headers
        """
        headers = {
            "Content-Type": "application/json",
            "apikey": self.service_role_key if use_service_role and self.service_role_key else self.anon_key
        }
        
        # Add Authorization header
        if use_service_role and self.service_role_key:
            headers["Authorization"] = f"Bearer {self.service_role_key}"
        elif self.anon_key:
            headers["Authorization"] = f"Bearer {self.anon_key}"
            
        return headers
    
    def select(self, table: str, filters: Optional[Dict] = None, 
               select_cols: str = "*", limit: Optional[int] = None,
               use_service_role: bool = False) -> List[Dict]:
        """
        Retrieve data from a table.
        
        Args:
            table: The table name
            filters: Optional filters for the query
            select_cols: Columns to select (default: all)
            limit: Maximum number of rows to return
            use_service_role: Whether to use service role key
            
        Returns:
            List of records
        """
        url = f"{self.rest_url}/{table}"
        
        # Add query parameters
        params = {}
        if select_cols != "*":
            params["select"] = select_cols
        if limit:
            params["limit"] = limit
            
        # Add filters
        if filters:
            params.update(filters)
            
        response = requests.get(
            url,
            headers=self._get_headers(use_service_role),
            params=params
        )
        
        response.raise_for_status()
        return response.json()
    
    def insert(self, table: str, data: Dict[Any, Any] or List[Dict[Any, Any]], 
               use_service_role: bool = False) -> Dict or List[Dict]:
        """
        Insert data into a table.
        
        Args:
            table: The table name
            data: The data to insert (dict for single record, list for multiple)
            use_service_role: Whether to use service role key
            
        Returns:
            The inserted record(s)
        """
        url = f"{self.rest_url}/{table}"
        
        response = requests.post(
            url,
            headers=self._get_headers(use_service_role),
            json=data
        )
        
        response.raise_for_status()
        return response.json()
    
    def update(self, table: str, data: Dict[Any, Any], 
               filters: Optional[Dict] = None,
               use_service_role: bool = True) -> List[Dict]:
        """
        Update data in a table.
        
        Args:
            table: The table name
            data: The data to update
            filters: Filters to specify which records to update
            use_service_role: Whether to use service role key (recommended for updates)
            
        Returns:
            The updated records
        """
        url = f"{self.rest_url}/{table}"
        
        # Add filters as query parameters
        params = {}
        if filters:
            params.update(filters)
            
        headers = self._get_headers(use_service_role)
        # Add Prefer header to get the updated records back
        headers["Prefer"] = "return=representation"
        
        response = requests.patch(
            url,
            headers=headers,
            params=params,
            json=data
        )
        
        response.raise_for_status()
        return response.json()
    
    def delete(self, table: str, filters: Optional[Dict] = None,
               use_service_role: bool = True) -> List[Dict]:
        """
        Delete data from a table.
        
        Args:
            table: The table name
            filters: Filters to specify which records to delete
            use_service_role: Whether to use service role key (recommended for deletes)
            
        Returns:
            The deleted records
        """
        url = f"{self.rest_url}/{table}"
        
        # Add filters as query parameters
        params = {}
        if filters:
            params.update(filters)
            
        headers = self._get_headers(use_service_role)
        # Add Prefer header to get the deleted records back
        headers["Prefer"] = "return=representation"
        
        response = requests.delete(
            url,
            headers=headers,
            params=params
        )
        
        response.raise_for_status()
        return response.json()
    
    def sign_up(self, email: str, password: str) -> Dict:
        """
        Sign up a new user.
        
        Args:
            email: User's email
            password: User's password
            
        Returns:
            User data
        """
        url = f"{self.auth_url}/signup"
        
        data = {
            "email": email,
            "password": password
        }
        
        response = requests.post(
            url,
            headers=self._get_headers(),
            json=data
        )
        
        response.raise_for_status()
        return response.json()
    
    def sign_in(self, email: str, password: str) -> Dict:
        """
        Sign in a user.
        
        Args:
            email: User's email
            password: User's password
            
        Returns:
            User session data
        """
        url = f"{self.auth_url}/token?grant_type=password"
        
        data = {
            "email": email,
            "password": password
        }
        
        response = requests.post(
            url,
            headers=self._get_headers(),
            json=data
        )
        
        response.raise_for_status()
        return response.json()

# Example usage
if __name__ == "__main__":
    # Load configuration from your 99.txt file
    # In practice, you might want to load this from environment variables
    SUPABASE_URL = "http://tgbots-supabase-ea2468-31-220-87-209.traefik.me"
    ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NTc2OTAwOTIsImV4cCI6MTg5MzQ1NjAwMCwiaXNzIjoiZG9rcGxveSJ9.UhBQrnpIDZc0urGv5WwveUJN4FlQip_1ubIGnSdb13o"
    SERVICE_ROLE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NTc2OTAwOTIsImV4cCI6MTg5MzQ1NjAwMCwiaXNzIjoiZG9rcGxveSJ9.UhBQrnpIDZc0urGv5WwveUJN4FlQip_1ubIGnSdb13o"
    
    # Initialize the client
    client = SupabaseClient(SUPABASE_URL, ANON_KEY, SERVICE_ROLE_KEY)
    
    # Example operations:
    # 1. Select data
    # users = client.select("users", select_cols="id,email,created_at", limit=10)
    # print("Users:", users)
    
    # 2. Insert data
    # new_user = client.insert("users", {
    #     "email": "user@example.com",
    #     "name": "Test User"
    # })
    # print("New user:", new_user)
    
    # Note: For actual usage, you would need to implement proper error handling
    # and possibly authentication token management for user-specific operations.