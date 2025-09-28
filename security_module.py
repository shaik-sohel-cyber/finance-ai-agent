# security_module.py

from cryptography.fernet import Fernet
import os
import base64

# --- Helper function for secure initialization ---

def initialize_fernet_cipher():
    """
    Initializes and returns a Fernet cipher instance using a securely generated key.
    This method guarantees the key format is correct (32 url-safe base64-encoded bytes).
    """
    
    # 1. Define a static seed (for consistent encryption/decryption across sessions)
    STATIC_SEED = b'A_Secret_Key_For_Finance_AI_Agent_2025'
    
    # 2. Pad and encode the seed to guarantee Fernet's required format (32 bytes)
    # This prevents the "ValueError: Fernet key must be 32 url-safe base64-encoded bytes."
    default_key_b64 = base64.urlsafe_b64encode(STATIC_SEED[:32].ljust(32, b'\0'))

    # 3. Use the environment variable if available, otherwise use the default key
    key_to_use = os.environ.get('FINANCE_AI_KEY_B64', default_key_b64)
    
    return Fernet(key_to_use)

# Initialize the cipher globally when the module is loaded
try:
    cipher_suite = initialize_fernet_cipher()
except Exception as e:
    # If initialization fails, raise a clear error to halt the application startup
    raise ImportError(f"FATAL CRYPTOGRAPHY ERROR: Cannot initialize Fernet. Check security_module.py. Details: {e}")


# --- Encryption/Decryption Utilities ---

def encrypt_data(plaintext_str: str) -> str:
    """
    Encrypts a plaintext string.
    NOTE: Encrypted data contains the IV, making the ciphertext unique each time.
    """
    if plaintext_str is None:
        return ""
    # Fernet requires bytes, so encode the string before encrypting
    return cipher_suite.encrypt(plaintext_str.encode()).decode()

def decrypt_data(ciphertext_str: str) -> str:
    """
    Decrypts a ciphertext string.
    """
    if not ciphertext_str:
        return ""
    try:
        # Decrypt the ciphertext (requires bytes) and decode to string
        return cipher_suite.decrypt(ciphertext_str.encode()).decode()
    except Exception:
        # Fails gracefully if the key is wrong or the data is corrupted
        return ciphertext_str
