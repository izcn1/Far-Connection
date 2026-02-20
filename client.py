import socket
import pickle
import struct
import cv2
import threading
import json
import numpy as np
import sys
import os
import time
import pyperclip
from pynput import keyboard
import tkinter as tk
from tkinter import filedialog

# Configuration
SCREEN_PORT = 9999
COMMAND_PORT = 9998
FILE_PORT = 9997

window_name = "Far Connection - [F: Dosya Gönder, ESC: Çık]"
host_w, host_h = 0, 0
is_fullscreen = False

def send_data(sock, cmd):
    try:
        data = json.dumps(cmd).encode('utf-8')
        sock.sendall(struct.pack("I", len(data)) + data)
    except: pass

def authenticate(sock, password):
    try:
        data = password.encode('utf-8')
        sock.sendall(struct.pack("I", len(data)) + data)
        res = sock.recv(4)
        return struct.unpack('I', res)[0] == 1
    except: return False

def on_mouse_event(event, x, y, flags, param):
    command_sock, scale = param
    real_x, real_y = int(x / scale), int(y / scale)
    
    ctype = None
    btn = 'left'
    if event == cv2.EVENT_MOUSEMOVE: ctype = 'mouse_move'
    elif event == cv2.EVENT_LBUTTONDOWN: ctype = 'mouse_down'
    elif event == cv2.EVENT_LBUTTONUP: ctype = 'mouse_up'
    elif event == cv2.EVENT_RBUTTONDOWN: ctype = 'mouse_down'; btn = 'right'
    elif event == cv2.EVENT_RBUTTONUP: ctype = 'mouse_up'; btn = 'right'

    if ctype:
        send_data(command_sock, {'type': ctype, 'x': real_x, 'y': real_y, 'button': btn})

def clipboard_sync_client(sock, stop_event):
    last_clip = pyperclip.paste()
    while not stop_event.is_set():
        try:
            current = pyperclip.paste()
            if current != last_clip:
                send_data(sock, {'type': 'clipboard_sync', 'text': current})
                last_clip = current
            time.sleep(1)
        except: break

def send_file(ip, password):
    root = tk.Tk()
    root.withdraw()
    file_path = filedialog.askopenfilename()
    root.destroy()
    
    if not file_path: return

    def _upload():
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((ip, FILE_PORT))
            if not authenticate(sock, password):
                print("Dosya transferi: Şifre hatalı!")
                return
                
            fname = os.path.basename(file_path)
            fsize = os.path.getsize(file_path)
            
            info = json.dumps({'name': fname, 'size': fsize}).encode('utf-8')
            sock.sendall(struct.pack("I", len(info)) + info)
            
            with open(file_path, 'rb') as f:
                while True:
                    chunk = f.read(4096)
                    if not chunk: break
                    sock.sendall(chunk)
            print(f"Dosya gönderildi: {fname}")
            sock.close()
        except Exception as e:
            print(f"Transfer hatası: {e}")

    threading.Thread(target=_upload, daemon=True).start()

def start_client():
    global host_w, host_h, is_fullscreen
    
    print("-" * 50)
    print("FAR CONNECTION - PRO CLIENT")
    print("-" * 50)
    ip = input("Bağlanılacak IP: ").strip()
    password = input("Şifre: ").strip()

    cmd_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    scr_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        cmd_sock.connect((ip, COMMAND_PORT))
        if not authenticate(cmd_sock, password):
            print("Hata: Şifre yanlış!")
            return
            
        scr_sock.connect((ip, SCREEN_PORT))
        authenticate(scr_sock, password) # Sync auth

        print("Bağlantı kuruldu. Tam ekran için 'Enter', dosya için 'F', çıkış için 'ESC'.")
        
        cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
        
        stop_event = threading.Event()
        threading.Thread(target=clipboard_sync_client, args=(cmd_sock, stop_event), daemon=True).start()

        def on_press(key):
            try:
                k = key.char if hasattr(key, 'char') else str(key).replace("Key.", "")
                if k == 'f': 
                    send_file(ip, password)
                else:
                    send_data(cmd_sock, {'type': 'key_press', 'key': k})
            except: pass

        kb_listener = keyboard.Listener(on_press=on_press)
        kb_listener.start()

        data = b""
        payload_size = struct.calcsize("Q")
        
        while True:
            while len(data) < payload_size:
                p = scr_sock.recv(4096)
                if not p: break
                data += p
            if not data: break
            
            msg_size = struct.unpack("Q", data[:payload_size])[0]
            data = data[payload_size:]
            while len(data) < msg_size:
                data += scr_sock.recv(4096)
            
            frame = cv2.imdecode(pickle.loads(data[:msg_size]), cv2.IMREAD_COLOR)
            data = data[msg_size:]
            
            # Key commands in window
            key = cv2.waitKey(1) & 0xFF
            if key == 27: break # ESC
            if key == 13: # ENTER for Fullscreen
                is_fullscreen = not is_fullscreen
                cv2.setWindowProperty(window_name, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN if is_fullscreen else cv2.WINDOW_NORMAL)

            # Display
            h, w = frame.shape[:2]
            scale = 0.8
            if not is_fullscreen:
                frame = cv2.resize(frame, (int(w*scale), int(h*scale)))
            else:
                scale = 1.0 # In fullscreen we map 1:1 to window coords

            cv2.imshow(window_name, frame)
            
            # Map mouse based on current scale
            # If fullscreen, we might need a different mapping but OpenCV handles window coords
            # Let's assume window size for mapping
            win_rect = cv2.getWindowImageRect(window_name)
            if win_rect[2] > 0:
                current_scale_x = w / win_rect[2]
                current_scale_y = h / win_rect[3]
                # simplification:
                cv2.setMouseCallback(window_name, on_mouse_event, (cmd_sock, 1/current_scale_x))

    except Exception as e:
        print(f"Hata: {e}")
    finally:
        stop_event.set()
        cv2.destroyAllWindows()
        cmd_sock.close()
        scr_sock.close()
        sys.exit()

if __name__ == "__main__":
    start_client()
