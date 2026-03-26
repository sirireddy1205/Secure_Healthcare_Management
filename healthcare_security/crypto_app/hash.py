import hashlib

def generate_hash(data):
    return hashlib.sha256(data.encode()).hexdigest()

def verify_hash(data, hash_value):
    return generate_hash(data) == hash_value
