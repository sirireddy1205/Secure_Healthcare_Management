from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
import base64

BLOCK_SIZE = 16  # AES block size

def pad(data):
    return data + (BLOCK_SIZE - len(data) % BLOCK_SIZE) * chr(BLOCK_SIZE - len(data) % BLOCK_SIZE)

def unpad(data):
    return data[:-ord(data[len(data)-1:])]

def encrypt_data(plain_text, key):
    key = key[:32].ljust(32, '0').encode()   # 256-bit key
    cipher = AES.new(key, AES.MODE_ECB)
    encrypted = cipher.encrypt(pad(plain_text).encode())
    return base64.b64encode(encrypted).decode()

def decrypt_data(cipher_text, key):
    key = key[:32].ljust(32, '0').encode()
    cipher = AES.new(key, AES.MODE_ECB)
    decrypted = cipher.decrypt(base64.b64decode(cipher_text))
    return unpad(decrypted.decode())
