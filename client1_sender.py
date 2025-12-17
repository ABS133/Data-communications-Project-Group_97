# client1_sender.py
# هذا الملف يمثل Client 1 الذي يرسل البيانات مع معلومات التحكم إلى السيرفر

import socket
from error_detection import generate_control_info

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 5000  # يجب أن يطابق رقم المنفذ في السيرفر


def choose_method() -> str:
    # هذه الدالة تعرض للمستخدم قائمة بالطرق المتاحة ثم ترجع الاسم المناسب
    print("Choose error detection method:")
    print("1) PARITY")
    print("2) 2DPARITY")
    print("3) CRC16")
    print("4) HAMMING")
    print("5) CHECKSUM")

    choice = input("Enter method number: ").strip()
    mapping = {
        "1": "PARITY",
        "2": "2DPARITY",
        "3": "CRC16",
        "4": "HAMMING",
        "5": "CHECKSUM",
    }
    # لو المستخدم أدخل شيء غير الأرقام المتاحة نستخدم CRC16 كافتراضي
    return mapping.get(choice, "CRC16")


def main():
    # نقرأ النص من المستخدم
    data = input("Enter the text to send: ")

    # نقرأ طريقة اكتشاف الأخطاء
    method = choose_method()
    print(f"Selected method: {method}")

    # نحسب control information باستخدام ملف error_detection المشترك
    control_info = generate_control_info(data, method)
    print(f"Control Information ({method}) = {control_info}")

    # نبني الـ packet بصيغة DATA|METHOD|CONTROL
    packet = f"{data}|{method}|{control_info}"
    print(f"Packet to be sent: {packet}")

    # نفتح socket ونرسل الباكت إلى السيرفر
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.connect((SERVER_HOST, SERVER_PORT))
        sock.sendall(packet.encode("utf-8"))
        print("Packet sent to server.")


if __name__ == "__main__":
    main()
