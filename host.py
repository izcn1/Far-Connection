import socket
import threading
import pickle
import struct
import cv2
import mss
import numpy as np
import pyautogui
import json
import pyperclip
import os
import time

# Configuration
CONFIG_FILE = "config.json"
HOST_IP = '0.0.0.0'
SCREEN_PORT = 9999
COMMAND_PORT = 9998
FILE_PORT = 9997
JPEG_QUALITY = 70

# Default Config
DEFAULT_PASSWORD = "admin"

def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r") as f:
                return json.load(f)
        except:
            pass
    
    # Create default config if not exists
    config = {"password": DEFAULT_PASSWORD}
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f)
    return config

# Load settings
config = load_config()
PASSWORD = config.get("password", DEFAULT_PASSWORD)

# Disable Fail-Safe
pyautogui.FAILSAFE = False

def authenticate(client_socket):
    try:
        # Receive password
        raw_msglen = client_socket.recv(4)
        if not raw_msglen: return False
        msglen = struct.unpack('I', raw_msglen)[0]
        password = client_socket.recv(msglen).decode('utf-8')
        
        if password == PASSWORD:
            client_socket.sendall(struct.pack('I', 1)) # Success
            return True
        else:
            client_socket.sendall(struct.pack('I', 0)) # Fail
            return False
    except:
        return False

def screen_stream_handler(client_socket):
    with mss.mss() as sct:
        monitor = sct.monitors[1]
        try:
            while True:
                screenshot = sct.grab(monitor)
                img = np.array(screenshot)
                img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
                result, encoded_img = cv2.imencode('.jpg', img, [int(cv2.IMWRITE_JPEG_QUALITY), JPEG_QUALITY])
                
                if result:
                    data = pickle.dumps(encoded_img)
                    client_socket.sendall(struct.pack("Q", len(data)) + data)
        except:
            pass
        finally:
            client_socket.close()

def command_handler(client_socket):
    stop_event = threading.Event()
    threading.Thread(target=clipboard_sync_host, args=(client_socket, stop_event), daemon=True).start()
    
    try:
        while True:
            raw_msglen = client_socket.recv(4)
            if not raw_msglen: break
            msglen = struct.unpack('I', raw_msglen)[0]
            
            data = b''
            while len(data) < msglen:
                packet = client_socket.recv(msglen - len(data))
                if not packet: break
                data += packet
            
            if not data: break
            command = json.loads(data.decode('utf-8'))
            execute_command(command)
    except:
        pass
    finally:
        stop_event.set()
        client_socket.close()

def clipboard_sync_host(sock, stop_event):
    last_clipboard = pyperclip.paste()
    while not stop_event.is_set():
        try:
            current_clipboard = pyperclip.paste()
            if current_clipboard != last_clipboard:
                cmd = {'type': 'clipboard_sync', 'text': current_clipboard}
                data = json.dumps(cmd).encode('utf-8')
                sock.sendall(struct.pack("I", len(data)) + data)
                last_clipboard = current_clipboard
            time.sleep(1)
        except:
            break

def execute_command(command):
    try:
        ctype = command.get('type')
        if ctype == 'mouse_move':
            pyautogui.moveTo(command['x'], command['y'], _pause=False)
        elif ctype == 'mouse_click':
            pyautogui.click(command['x'], command['y'], button=command.get('button', 'left'), _pause=False)
        elif ctype == 'mouse_down':
            pyautogui.mouseDown(command['x'], command['y'], button=command.get('button', 'left'), _pause=False)
        elif ctype == 'mouse_up':
            pyautogui.mouseUp(command['x'], command['y'], button=command.get('button', 'left'), _pause=False)
        elif ctype == 'key_press':
            key = command['key']
            key_map = {'alt_l': 'altleft', 'alt_r': 'altright', 'ctrl_l': 'ctrlleft', 'ctrl_r': 'ctrlright', 'shift_l': 'shiftleft', 'shift_r': 'shiftright', 'caps_lock': 'capslock', 'space': ' '}
            py_key = key_map.get(key, key)
            pyautogui.press(py_key, _pause=False)
        elif ctype == 'clipboard_sync':
            pyperclip.copy(command['text'])
    except:
        pass

def file_transfer_handler(client_socket):
    try:
        if not authenticate(client_socket): return
            
        while True:
            raw_info_len = client_socket.recv(4)
            if not raw_info_len: break
            info_len = struct.unpack('I', raw_info_len)[0]
            info_data = client_socket.recv(info_len).decode('utf-8')
            info = json.loads(info_data)
            
            filename = info['name']
            filesize = info['size']
            
            save_path = os.path.join(os.path.expanduser("~"), "Desktop", filename)
            
            with open(save_path, 'wb') as f:
                remaining = filesize
                while remaining > 0:
                    chunk = client_socket.recv(min(remaining, 4096))
                    if not chunk: break
                    f.write(chunk)
                    remaining -= len(chunk)
            print(f"Dosya kaydedildi: {save_path}")
    except: pass
    finally: client_socket.close()

def get_all_ips():
    ips = []
    try:
        hostname = socket.gethostname()
        for info in socket.getaddrinfo(hostname, None):
            ip = info[4][0]
            if ':' not in ip and ip != '127.0.0.1': ips.append(ip)
    except: pass
    return list(set(ips))

def start_server():
    screen_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM); screen_sock.bind((HOST_IP, SCREEN_PORT)); screen_sock.listen(5)
    cmd_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM); cmd_sock.bind((HOST_IP, COMMAND_PORT)); cmd_sock.listen(5)
    file_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM); file_sock.bind((HOST_IP, FILE_PORT)); file_sock.listen(5)
    
    print("-" * 50)
    print("FAR CONNECTION - HOST BAŞLATILDI")
    print(f"Aktif Şifre: {PASSWORD}")
    print(f"Şifreyi Değiştirmek İçin: {CONFIG_FILE} dosyasını düzenleyin.")
    print("-" * 50)
    
    all_ips = get_all_ips()
    for ip in all_ips:
        tag = "[Tailscale IP]" if ip.startswith("100.") else "[Yerel IP]"
        print(f"{tag}: {ip}")
    
    def accept_screen():
        while True:
            client, _ = screen_sock.accept()
            if authenticate(client):
                threading.Thread(target=screen_stream_handler, args=(client,), daemon=True).start()
    
    def accept_command():
        while True:
            client, _ = cmd_sock.accept()
            if authenticate(client):
                threading.Thread(target=command_handler, args=(client,), daemon=True).start()

    def accept_file():
        while True:
            client, _ = file_sock.accept()
            threading.Thread(target=file_transfer_handler, args=(client,), daemon=True).start()

    threading.Thread(target=accept_screen, daemon=True).start()
    threading.Thread(target=accept_command, daemon=True).start()
    threading.Thread(target=accept_file, daemon=True).start()
    
    try:
        while True: time.sleep(1)
    except KeyboardInterrupt: pass

if __name__ == "__main__":
    start_server()
