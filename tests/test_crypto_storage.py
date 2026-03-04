import pytest
from src.data.crypto_storage import EncryptedStorage

def test_encrypt_decrypt():
    """Test encryption and decryption."""
    storage = EncryptedStorage(key=b"test_key_32_bytes_long_enough!!")
    original = "my_api_key_12345"
    encrypted = storage.encrypt(original)
    decrypted = storage.decrypt(encrypted)
    assert decrypted == original
    assert encrypted != original

def test_save_and_load_key(tmp_path):
    """Test saving and loading encryption key."""
    key_file = tmp_path / ".key"
    storage1 = EncryptedStorage(key_file=str(key_file))
    storage1.generate_key()
    
    storage2 = EncryptedStorage(key_file=str(key_file))
    assert storage2.load_key()

def test_encrypt_without_key():
    """Test that encryption fails without a key."""
    storage = EncryptedStorage()
    with pytest.raises(ValueError):
        storage.encrypt("test")
