import tkinter as tk
from tkinter import ttk, scrolledtext
import socket
import threading
import time
from error_detection import generate_control_info
# سنستورد دوال التخريب من ملف السيرفر الخاص بك
from server_corruptor import apply_random_error

# إعدادات الاتصال
HOST = "127.0.0.1"
PORT = 6000 # غيرنا المنفذ احتياطاً

class NetworkDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Data Comm Project - Error Detection Simulation")
        self.root.geometry("1100x600")
        
        # تقسيم الشاشة إلى 3 أعمدة
        self.create_widgets()
        
        # متغيرات للتحكم في السيرفر
        self.server_running = True
        
        # تشغيل السيرفر والمستقبل في خيوط (Threads) منفصلة لعدم تجميد الواجهة
        self.server_thread = threading.Thread(target=self.run_server_logic, daemon=True)
        self.server_thread.start()

    def create_widgets(self):
        # === Frame 1: Sender (Client 1) ===
        frame_sender = ttk.LabelFrame(self.root, text="Client 1: Sender", padding=10)
        frame_sender.place(relx=0.0, rely=0.0, relwidth=0.33, relheight=1.0)
        
        ttk.Label(frame_sender, text="Enter Text:").pack(anchor="w")
        self.txt_input = ttk.Entry(frame_sender, width=30)
        self.txt_input.pack(fill="x", pady=5)
        
        ttk.Label(frame_sender, text="Select Method:").pack(anchor="w")
        self.combo_method = ttk.Combobox(frame_sender, values=["PARITY", "2DPARITY", "CRC16", "HAMMING", "CHECKSUM"])
        self.combo_method.current(2) # Default CRC16
        self.combo_method.pack(fill="x", pady=5)
        
        self.btn_send = ttk.Button(frame_sender, text="SEND PACKET", command=self.send_packet)
        self.btn_send.pack(pady=20, fill="x")
        
        self.log_sender = scrolledtext.ScrolledText(frame_sender, height=15, state='disabled', bg="#f0f0f0")
        self.log_sender.pack(fill="both", expand=True)

        # === Frame 2: Server (Corruptor) ===
        frame_server = ttk.LabelFrame(self.root, text="Server: Noise & Corruption", padding=10)
        frame_server.place(relx=0.33, rely=0.0, relwidth=0.34, relheight=1.0)
        
        self.log_server = scrolledtext.ScrolledText(frame_server, height=20, state='disabled', bg="#fff0f0") # لون محمر قليلاً
        self.log_server.pack(fill="both", expand=True)

        # === Frame 3: Receiver (Client 2) ===
        frame_receiver = ttk.LabelFrame(self.root, text="Client 2: Receiver", padding=10)
        frame_receiver.place(relx=0.67, rely=0.0, relwidth=0.33, relheight=1.0)
        
        self.log_receiver = scrolledtext.ScrolledText(frame_receiver, height=20, state='disabled', bg="#f0fff0") # لون مخضر قليلاً
        self.log_receiver.pack(fill="both", expand=True)

    def log(self, widget, message):
        # دالة مساعدة للكتابة في مربعات النصوص
        widget.config(state='normal')
        widget.insert(tk.END, message + "\n")
        widget.see(tk.END)
        widget.config(state='disabled')

    def send_packet(self):
        data = self.txt_input.get()
        if not data:
            return
            
        method = self.combo_method.get()
        
        # 1. الحساب عند المرسل
        control_info = generate_control_info(data, method)
        packet = f"{data}|{method}|{control_info}"
        
        self.log(self.log_sender, f"-----------------")
        self.log(self.log_sender, f"Data: {data}")
        self.log(self.log_sender, f"Method: {method}")
        self.log(self.log_sender, f"Calc Control: {control_info}")
        self.log(self.log_sender, f"Sending: {packet}")
        
        # إرسال للسيرفر عبر السوكيت الحقيقي
        threading.Thread(target=self.socket_send, args=(packet,)).start()

    def socket_send(self, packet):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.connect((HOST, PORT))
                s.sendall(packet.encode('utf-8'))
        except Exception as e:
            self.log(self.log_sender, f"Error sending: {e}")

    def run_server_logic(self):
        # محاكاة السيرفر الذي يستقبل ويخرب ويرسل للمستقبل
        # سنقوم بدمج السيرفر والمستقبل في منطق واحد لغرض العرض في الواجهة
        # ولكن سنحافظ على استخدام السوكيت لمحاكاة الشبكة
        
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_sock:
            server_sock.bind((HOST, PORT))
            server_sock.listen(5)
            self.log(self.log_server, "Server listening...")
            
            while self.server_running:
                conn, addr = server_sock.accept()
                try:
                    packet = conn.recv(4096).decode('utf-8')
                    if not packet: continue
                    
                    # === خطوة السيرفر (التخريب) ===
                    self.log(self.log_server, f"Received: {packet}")
                    
                    parts = packet.split("|", 2)
                    if len(parts) == 3:
                        data, method, ctrl = parts
                        
                        # تطبيق التخريب
                        corrupted_data = apply_random_error(data)
                        
                        corrupted_packet = f"{corrupted_data}|{method}|{ctrl}"
                        self.log(self.log_server, f"Corrupting Data...")
                        self.log(self.log_server, f"Original: {data}")
                        self.log(self.log_server, f"Corrupted: {corrupted_data}")
                        self.log(self.log_server, f"Forwarding to Receiver...")
                        
                        # === خطوة المستقبل (مباشرة هنا للعرض) ===
                        # في الواقع يمكن إرسالها لسوكيت آخر، لكن للواجهة سنعرضها مباشرة
                        self.process_receiver(corrupted_packet)
                        
                except Exception as e:
                    print(f"Server error: {e}")
                finally:
                    conn.close()

    def process_receiver(self, packet):
        # هذه الدالة تمثل Client 2
        try:
            data, method, incoming_control = packet.split("|", 2)
            
            self.log(self.log_receiver, "-----------------")
            self.log(self.log_receiver, f"Received Packet: {packet}")
            self.log(self.log_receiver, f"Data: {data}")
            self.log(self.log_receiver, f"Sent Check: {incoming_control}")
            
            # إعادة الحساب
            computed_control = generate_control_info(data, method)
            self.log(self.log_receiver, f"Computed Check: {computed_control}")
            
            if computed_control == incoming_control:
                self.log(self.log_receiver, "STATUS: [ DATA CORRECT ] ✅")
            else:
                self.log(self.log_receiver, "STATUS: [ DATA CORRUPTED ] ❌")
                
        except ValueError:
            self.log(self.log_receiver, "Error: Invalid Packet Format")

if __name__ == "__main__":
    root = tk.Tk()
    app = NetworkDashboard(root)
    root.mainloop()