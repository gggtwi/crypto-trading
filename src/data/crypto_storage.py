import os
from pathlib import Path
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import base64

class EncryptedStorage:
    """Encrypted storage for sensitive data like API keys."""
    
    def __init__(self, key: bytes = None, key_file: str = "data/.key"):
        self.key = key
        self.key_file = Path(key_file)
        self.fernet = None
        if key:
            self._init_fernet(key)
    
    def _init_fernet(self, key: bytes):
        """Initialize Fernet with the key."""
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b"crypto_trading_salt",
            iterations=100000,
            backend=default_backend()
        )
        derived_key = base64.urlsafe_b64encode(kdf.derive(key))
        self.fernet = Fernet(derived_key)
    
    def generate_key(self) -> bytes:
        """Generate a new encryption key and save to file."""
        self.key = Fernet.generate_key()
        self.key_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.key_file, "wb") as f:
            f.write(self.key)
        self._init_fernet(self.key)
        return self.key
    
    def load_key(self) -> bool:
        """Load encryption key from file."""
        if not self.key_file.exists():
            return False
        with open(self.key_file, "rb") as f:
            self.key = f.read()
        self._init_fernet(self.key)
        return True
    
    def encrypt(self, data: str) -> bytes:
        """Encrypt string data."""
        if not self.fernet:
            raise ValueError("No encryption key set")
        return self.fernet.encrypt(data.encode())
    
    def decrypt(self, data: bytes) -> str:
        """Decrypt data to string."""
        if not self.fernet:
            raise ValueError("No encryption key set")
        return self.fernet.decrypt(data).decode()
    
    def save_encrypted(self, data: str, filepath: str):
        """Save encrypted data to file."""
        encrypted = self.encrypt(data)
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "wb") as f:
            f.write(encrypted)
    
    def load_encrypted(self, filepath: str) -> str:
        """Load and decrypt data from file."""
        with open(filepath, "rb") as f:
            encrypted = f.read()
        return self.decrypt(encrypted)
