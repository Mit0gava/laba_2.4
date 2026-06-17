import socket
import threading
import os
import json
import xml.etree.ElementTree as ET
import struct
from crypto import encrypt, decrypt

BINARY_DIR = "binary_files"
os.makedirs(BINARY_DIR, exist_ok=True)

def validate_json(data: bytes) -> bool:
    try:
        json.loads(data.decode('utf-8'))
        return True
    except (json.JSONDecodeError, UnicodeDecodeError):
        return False

def validate_xml(data: bytes) -> bool:
    try:
        ET.fromstring(data)
        return True
    except ET.ParseError:
        return False

def save_encrypted_binary(original_filename: str, data: bytes) -> None:
    encrypted_data = encrypt(data)
    binary_filename = original_filename + ".bin"
    filepath = os.path.join(BINARY_DIR, binary_filename)
    
    with open(filepath, "wb") as f:
        f.write(encrypted_data)
    
    print(f"File saved: {filepath} (encrypted)")

def get_encrypted_binary(binary_filename: str) -> bytes | None:
    filepath = os.path.join(BINARY_DIR, binary_filename)
    if not os.path.exists(filepath):
        return None
    
    with open(filepath, "rb") as f:
        return f.read()

def handle_client(conn: socket.socket) -> None:
    try:
        cmd = conn.recv(1)
        if not cmd:
            return

        if cmd == b'\x01':
            name_len = struct.unpack('!I', conn.recv(4))[0]
            original_filename = conn.recv(name_len).decode()

            file_type_len = struct.unpack('!I', conn.recv(4))[0]
            file_type = conn.recv(file_type_len).decode()

            data_size = struct.unpack('!Q', conn.recv(8))[0]
            file_data = b''
            while len(file_data) < data_size:
                chunk = conn.recv(min(4096, data_size - len(file_data)))
                if not chunk:
                    break
                file_data += chunk

            print(f"Received file: {original_filename} (type: {file_type}, size: {len(file_data)} bytes)")

            valid = False
            if file_type == 'json':
                valid = validate_json(file_data)
            elif file_type == 'xml':
                valid = validate_xml(file_data)
            else:
                print(f"Unknown file type: {file_type}")
                conn.send(b'\x00')
                return

            if not valid:
                print(f"Validation failed for {original_filename}")
                conn.send(b'\x00')
                return

            print(f"Validation successful for {original_filename}")

            save_encrypted_binary(original_filename, file_data)
            conn.send(b'\x01')

        elif cmd == b'\x02':
            name_len = struct.unpack('!I', conn.recv(4))[0]
            bin_filename = conn.recv(name_len).decode()

            print(f"Download requested: {bin_filename}")

            data = get_encrypted_binary(bin_filename)
            if data is None:
                print(f"File not found: {bin_filename}")
                conn.send(b'\x00')
                return

            print(f"Sending file: {bin_filename} (size: {len(data)} bytes)")
            conn.send(b'\x01')
            conn.send(struct.pack('!Q', len(data)))
            conn.sendall(data)

    except Exception as e:
        print(f"Error handling client: {e}")
    finally:
        conn.close()

def start_server(host: str = '127.0.0.1', port: int = 12345) -> None:
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((host, port))
    server.listen(5)
    print(f"Server listening on {host}:{port}")
    print(f"Binary files will be stored in: {BINARY_DIR}")
    
    try:
        while True:
            conn, addr = server.accept()
            print(f"Connected by {addr}")
            threading.Thread(target=handle_client, args=(conn,), daemon=True).start()
    except KeyboardInterrupt:
        print("\nServer shutting down...")
    finally:
        server.close()

if __name__ == "__main__":
    start_server()