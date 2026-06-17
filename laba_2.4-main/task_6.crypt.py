def encrypt(data: bytes) -> bytes:
    result = bytearray(data)
    key = 0xAB
    
    for i in range(len(result)):
        result[i] = ((result[i] << 2) | (result[i] >> 6)) & 0xFF
        result[i] ^= key
    
    return bytes(result)

def decrypt(data: bytes) -> bytes:
    result = bytearray(data)
    key = 0xAB
    
    for i in range(len(result)):
        result[i] ^= key
        result[i] = ((result[i] >> 2) | (result[i] << 6)) & 0xFF
    
    return bytes(result)