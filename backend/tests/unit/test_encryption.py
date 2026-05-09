import pytest
from core.encryption import EncryptionService


def test_encryption_decryption_cycle():
    """Test that text can be encrypted and then decrypted back to the original"""
    service = EncryptionService()
    original_text = "sk-test-key-12345"

    encrypted = service.encrypt(original_text)
    assert encrypted != original_text
    assert "gAAAAA" in encrypted  # Fernet tokens start with this

    decrypted = service.decrypt(encrypted)
    assert decrypted == original_text


def test_different_keys_produce_different_ciphertexts():
    """Test that encrypting the same text twice produces different outputs (salt/iv)"""
    service = EncryptionService()
    text = "secret"

    enc1 = service.encrypt(text)
    enc2 = service.encrypt(text)

    assert enc1 != enc2
    assert service.decrypt(enc1) == text
    assert service.decrypt(enc2) == text


def test_decrypt_invalid_token():
    """Test handling of invalid tokens"""
    service = EncryptionService()
    # Should raise ValueError for invalid tokens
    with pytest.raises(ValueError):
        service.decrypt("invalid-token-string")


def test_decrypt_empty_string():
    """Test that decrypting an empty string returns None (symmetric with encrypt)"""
    service = EncryptionService()
    assert service.decrypt("") is None
    assert service.decrypt(None) is None


def test_initialize_key_generation():
    """Test that a key is generated if environment variable is missing (mocked)"""
    # This is harder to test without mocking os.getenv, but we can verify the key property
    service = EncryptionService()
    assert isinstance(service.fernet_key, bytes)
    assert len(service.fernet_key) > 0
