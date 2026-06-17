def process_file(filename, key, mode='encrypt'):
    """
    mode='encrypt' - шифрование
    mode='decrypt' - расшифровка
    """
    with open(filename, 'rb') as f:
        data = bytearray(f.read())
    
    for i in range(len(data)):
        if mode == 'encrypt':
            data[i] = ((data[i] << 2) | (data[i] >> 6)) & 0xFF
        else:
            data[i] = ((data[i] >> 2) | (data[i] << 6)) & 0xFF
        data[i] ^= key

    output_name = f"encrypted_{filename}" if mode == 'encrypt' else f"decrypted_{filename}"
    with open(output_name, 'wb') as f:
        f.write(data)
    
    print(f"{'Зашифрован' if mode == 'encrypt' else 'Расшифрован'}: {output_name}")
key = 0xAB

process_file('data.bin', key, 'encrypt')
process_file('encrypted_data.bin', key, 'decrypt')