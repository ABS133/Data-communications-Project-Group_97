# client2_receiver.py
# هذا الملف يمثل Client 2 الذي يستقبل الباكت من السيرفر ويفحص صحة البيانات

import socket
from error_detection import generate_control_info

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 5000  # يجب أن يطابق رقم المنفذ في السيرفر


def main():
    # هذا الكلاينت يتصل بالسيرفر ويستقبل الباكت ثم يعيد حساب control information
    print("[CLIENT2] Connecting to server...")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.connect((SERVER_HOST, SERVER_PORT))
        print("[CLIENT2] Connected. Waiting for packet...")

        packet = sock.recv(4096).decode("utf-8")
        print(f"[CLIENT2] Received packet: {packet}")

        try:
            # تقسيم الباكت إلى DATA, METHOD, CONTROL
            data, method, incoming_control = packet.split("|", 2)
        except ValueError:
            print("[CLIENT2] Invalid packet format. Exiting.")
            return

        print(f"Received Data       : {data}")
        print(f"Method              : {method}")
        print(f"Sent Check Bits     : {incoming_control}")

        # نعيد حساب control information باستخدام نفس الطريقة
        computed_control = generate_control_info(data, method)
        print(f"Computed Check Bits : {computed_control}")

        # نحدد حالة البيانات: صحيحة أم تالفة
        if computed_control == incoming_control:
            status = "DATA CORRECT"
        else:
            status = "DATA CORRUPTED"

        print(f"Status              : {status}")


if __name__ == "__main__":
    main()
