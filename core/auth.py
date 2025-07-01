"""
Authentication and credential management for minions.
Provides secure storage and retrieval of API keys and credentials.
"""

import os
import json
from pathlib import Path
from typing import Dict, Optional, Any
from cryptography.fernet import Fernet
from .config import config_manager


class CredentialManager:
    """Secure credential storage and management."""
    
    def __init__(self):
        self.data_dir = config_manager.get_data_dir()
        self.creds_file = self.data_dir / "credentials.enc"
        self.key_file = self.data_dir / ".key"
        
        # Initialize encryption
        self._init_encryption()
    
    def _init_encryption(self):
        """Initialize encryption key."""
        if self.key_file.exists():
            with open(self.key_file, 'rb') as f:
                self.key = f.read()
        else:
            # Generate new key
            self.key = Fernet.generate_key()
            with open(self.key_file, 'wb') as f:
                f.write(self.key)
            # Secure the key file
            os.chmod(self.key_file, 0o600)
        
        self.cipher = Fernet(self.key)
    
    def _load_credentials(self) -> Dict[str, Any]:
        """Load and decrypt credentials."""
        if not self.creds_file.exists():
            return {}
        
        try:
            with open(self.creds_file, 'rb') as f:
                encrypted_data = f.read()
            
            decrypted_data = self.cipher.decrypt(encrypted_data)
            return json.loads(decrypted_data.decode())
        except Exception as e:
            print(f"Error loading credentials: {e}")
            return {}
    
    def _save_credentials(self, credentials: Dict[str, Any]):
        """Encrypt and save credentials."""
        try:
            json_data = json.dumps(credentials).encode()
            encrypted_data = self.cipher.encrypt(json_data)
            
            with open(self.creds_file, 'wb') as f:
                f.write(encrypted_data)
            
            # Secure the credentials file
            os.chmod(self.creds_file, 0o600)
        except Exception as e:
            print(f"Error saving credentials: {e}")
    
    def store_credential(self, service: str, key: str, value: str):
        """Store a credential for a service."""
        credentials = self._load_credentials()
        
        if service not in credentials:
            credentials[service] = {}
        
        credentials[service][key] = value
        self._save_credentials(credentials)
    
    def get_credential(self, service: str, key: str) -> Optional[str]:
        """Retrieve a credential for a service."""
        # First check environment variables
        env_key = f"{service.upper()}_{key.upper()}"
        env_value = os.getenv(env_key)
        if env_value:
            return env_value
        
        # Then check stored credentials
        credentials = self._load_credentials()
        return credentials.get(service, {}).get(key)
    
    def get_all_credentials(self, service: str) -> Dict[str, str]:
        """Get all credentials for a service."""
        credentials = self._load_credentials()
        return credentials.get(service, {})
    
    def delete_credential(self, service: str, key: str):
        """Delete a specific credential."""
        credentials = self._load_credentials()
        if service in credentials and key in credentials[service]:
            del credentials[service][key]
            if not credentials[service]:  # Remove empty service
                del credentials[service]
            self._save_credentials(credentials)
    
    def list_services(self) -> list:
        """List all services with stored credentials."""
        credentials = self._load_credentials()
        return list(credentials.keys())


# Global credential manager instance
credential_manager = CredentialManager()