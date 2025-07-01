"""
Utility functions for the personal minions system.
"""

import json
import hashlib
import requests
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from pathlib import Path


def make_request(url: str, method: str = "GET", headers: Optional[Dict] = None, 
                data: Optional[Dict] = None, timeout: int = 30) -> requests.Response:
    """
    Make HTTP request with error handling and retries.
    """
    if headers is None:
        headers = {}
    
    # Add user agent
    headers.setdefault('User-Agent', 'Personal-Minions/1.0')
    
    try:
        if method.upper() == "GET":
            response = requests.get(url, headers=headers, params=data, timeout=timeout)
        elif method.upper() == "POST":
            response = requests.post(url, headers=headers, json=data, timeout=timeout)
        elif method.upper() == "PUT":
            response = requests.put(url, headers=headers, json=data, timeout=timeout)
        elif method.upper() == "DELETE":
            response = requests.delete(url, headers=headers, timeout=timeout)
        else:
            raise ValueError(f"Unsupported HTTP method: {method}")
        
        response.raise_for_status()
        return response
    
    except requests.exceptions.RequestException as e:
        raise Exception(f"HTTP request failed: {e}")


def safe_json_load(file_path: Path) -> Dict[str, Any]:
    """Safely load JSON file with error handling."""
    try:
        if file_path.exists():
            with open(file_path, 'r') as f:
                return json.load(f)
        return {}
    except (json.JSONDecodeError, IOError) as e:
        print(f"Error loading JSON from {file_path}: {e}")
        return {}


def safe_json_save(data: Dict[str, Any], file_path: Path):
    """Safely save data to JSON file."""
    try:
        # Ensure directory exists
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2, default=str)
    except IOError as e:
        print(f"Error saving JSON to {file_path}: {e}")


def generate_id(text: str) -> str:
    """Generate a short hash ID from text."""
    return hashlib.md5(text.encode()).hexdigest()[:8]


def format_datetime(dt: datetime, format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
    """Format datetime object to string."""
    return dt.strftime(format_str)


def parse_datetime(dt_str: str, format_str: str = "%Y-%m-%d %H:%M:%S") -> datetime:
    """Parse datetime string to datetime object."""
    return datetime.strptime(dt_str, format_str)


def time_ago(dt: datetime) -> str:
    """Get human-readable time difference."""
    now = datetime.now()
    diff = now - dt
    
    if diff.days > 0:
        return f"{diff.days} day{'s' if diff.days > 1 else ''} ago"
    elif diff.seconds > 3600:
        hours = diff.seconds // 3600
        return f"{hours} hour{'s' if hours > 1 else ''} ago"
    elif diff.seconds > 60:
        minutes = diff.seconds // 60
        return f"{minutes} minute{'s' if minutes > 1 else ''} ago"
    else:
        return "just now"


def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe file system usage."""
    import re
    # Remove or replace invalid characters
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # Remove leading/trailing spaces and dots
    filename = filename.strip('. ')
    # Limit length
    if len(filename) > 200:
        filename = filename[:200]
    return filename


def chunk_list(lst: List[Any], chunk_size: int) -> List[List[Any]]:
    """Split list into chunks of specified size."""
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


def retry_on_failure(max_retries: int = 3, delay: int = 1):
    """Decorator for retrying functions on failure."""
    def decorator(func):
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_retries - 1:
                        time.sleep(delay * (attempt + 1))  # Exponential backoff
                    continue
            raise last_exception
        return wrapper
    return decorator


class DataCache:
    """Simple file-based cache for agent data."""
    
    def __init__(self, cache_dir: str = "cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
    
    def get(self, key: str, max_age_hours: int = 24) -> Optional[Any]:
        """Get cached data if it exists and is not expired."""
        cache_file = self.cache_dir / f"{generate_id(key)}.json"
        
        if not cache_file.exists():
            return None
        
        try:
            data = safe_json_load(cache_file)
            cached_time = parse_datetime(data.get('timestamp', ''))
            
            if datetime.now() - cached_time > timedelta(hours=max_age_hours):
                cache_file.unlink()  # Remove expired cache
                return None
            
            return data.get('value')
        except Exception:
            return None
    
    def set(self, key: str, value: Any):
        """Cache data with timestamp."""
        cache_file = self.cache_dir / f"{generate_id(key)}.json"
        data = {
            'timestamp': format_datetime(datetime.now()),
            'value': value
        }
        safe_json_save(data, cache_file)
    
    def clear(self, key: str = None):
        """Clear specific cache entry or all cache."""
        if key:
            cache_file = self.cache_dir / f"{generate_id(key)}.json"
            if cache_file.exists():
                cache_file.unlink()
        else:
            for cache_file in self.cache_dir.glob("*.json"):
                cache_file.unlink()