# client.py
import socket
import struct
import os
from crypto import decrypt

def upload_file(server_host: str, server_port: int, filepath: str) -> None:
    if not os.path.exists(filepath):
        print(f"Error: File {filepath} not found")
        return
    
    file_type = filepath.split('.')[-1].lower()
    if file_type not in ('json', 'xml'):
        print("Error: Only .json or .xml files are supported")
        return

    with open(filepath, 'rb') as f:
        file_data = f.read()

    original_filename = os.path.basename(filepath)

    print(f"Uploading {original_filename} ({len(file_data)} bytes)")

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((server_host, server_port))

    sock.send(b'\x01')

    name_bytes = original_filename.encode()
    sock.send(struct.pack('!I', len(name_bytes)))
    sock.send(name_bytes)

    type_bytes = file_type.encode()
    sock.send(struct.pack('!I', len(type_bytes)))
    sock.send(type_bytes)

    sock.send(struct.pack('!Q', len(file_data)))
    sock.sendall(file_data)

    response = sock.recv(1)
    if response == b'\x01':
        print(f"Success: {original_filename} uploaded and encrypted successfully")
    else:
        print(f"Error: Upload failed - validation error for {original_filename}")
    
    sock.close()

def download_file(server_host: str, server_port: int, binary_filename: str, output_path: str) -> None:
    """
    Скачивание бинарного файла с сервера и его расшифровка
    """
    print(f"Downloading {binary_filename} from server...")

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((server_host, server_port))

    sock.send(b'\x02')
    name_bytes = binary_filename.encode()
    sock.send(struct.pack('!I', len(name_bytes)))
    sock.send(name_bytes)

    status = sock.recv(1)
    if status == b'\x00':
        print(f"Error: File {binary_filename} not found on server")
        sock.close()
        return
    data_size = struct.unpack('!Q', sock.recv(8))[0]
    print(f"Receiving {data_size} bytes of encrypted data...")
    encrypted_data = b''
    while len(encrypted_data) < data_size:
        chunk = sock.recv(min(4096, data_size - len(encrypted_data)))
        if not chunk:
            break
        encrypted_data += chunk

    sock.close()

    decrypted_data = decrypt(encrypted_data)

    with open(output_path, 'wb') as f:
        f.write(decrypted_data)

    print(f"Success: Binary file saved as {output_path} (decrypted to original format)")

def main():
    import sys
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python client.py upload <file.json>")
        print("  python client.py upload <file.xml>")
        print("  python client.py download <binary_name.bin> <output_path>")
        print("\nExamples:")
        print("  python client.py upload data.json")
        print("  python client.py upload document.xml")
        print("  python client.py download data.json.bin downloaded.json")
        sys.exit(1)

    cmd = sys.argv[1]
    HOST = '127.0.0.1'
    PORT = 12345

    if cmd == "upload" and len(sys.argv) == 3:
        upload_file(HOST, PORT, sys.argv[2])
    elif cmd == "download" and len(sys.argv) == 4:
        download_file(HOST, PORT, sys.argv[2], sys.argv[3])
    else:
        print("Invalid arguments")
        print("Use: python client.py upload <file>")
        print(" or: python client.py download <binary_file> <output>")

if __name__ == "__main__":
    main()