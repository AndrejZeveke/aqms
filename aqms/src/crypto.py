import os
from cryptography.fernet import Fernet


def load_or_create_key(path):
    if os.path.exists(path):
        with open(path, "rb") as f:
            return f.read()
    key = Fernet.generate_key()
    with open(path, "wb") as f:
        f.write(key)
    return key


class Encryptor:
    def __init__(self, key_path):
        self.key = load_or_create_key(key_path)
        self.fernet = Fernet(self.key)

    def encrypt(self, data: bytes) -> bytes:
        return self.fernet.encrypt(data)

    def decrypt(self, token: bytes) -> bytes:
        return self.fernet.decrypt(token)