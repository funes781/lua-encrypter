import random
import string

def generate_key(length=8):
    characters = string.ascii_letters + string.digits
    key = ''.join(random.choice(characters) for _ in range(length))
    
    return key
