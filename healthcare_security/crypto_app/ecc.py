from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

# Generate ECC private key
def generate_private_key():
    return ec.generate_private_key(ec.SECP256R1())

# Get public key from private key
def get_public_key(private_key):
    return private_key.public_key()

# Generate shared secret
def generate_shared_secret(private_key, peer_public_key):
    shared_key = private_key.exchange(ec.ECDH(), peer_public_key)

    derived_key = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=None,
        info=b'healthcare-secure-key',
    ).derive(shared_key)

    return derived_key
