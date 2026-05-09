from cryptography.fernet import Fernet
import base64
import hashlib
from typing import Optional
from core.config import settings


class EncryptionService:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(EncryptionService, cls).__new__(cls)
            # Derive a 32-byte key from the ENCRYPTION_KEY for Fernet
            # Fernet requires a URL-safe base64-encoded 32-byte key
            key = hashlib.sha256(settings.ENCRYPTION_KEY.encode()).digest()
            cls._instance.fernet_key = base64.urlsafe_b64encode(key)
            cls._instance.cipher = Fernet(cls._instance.fernet_key)
        return cls._instance

    def encrypt(self, plaintext: str) -> Optional[str]:
        """Encrypt API key"""
        if not plaintext:
            return None
        return self.cipher.encrypt(plaintext.encode()).decode()

    def decrypt(self, ciphertext: str) -> Optional[str]:
        """
        Decrypt API key.

        Args:
            ciphertext: Encrypted string to decrypt

        Returns:
            Decrypted string or None if input is empty

        Raises:
            ValueError: If decryption fails (invalid token)
        """
        if not ciphertext:
            return None
        try:
            return self.cipher.decrypt(ciphertext.encode()).decode()
        except Exception as e:
            raise ValueError(f"Decryption failed: {str(e)}")


# Global instance
encryption_service = EncryptionService()
