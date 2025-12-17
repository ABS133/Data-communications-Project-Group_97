# server_corruptor.py
# هذا الملف يمثل السيرفر الذي يستقبل الباكت من المرسل ويخرب البيانات ثم يرسلها للمستقبل

import socket
import random

HOST = "127.0.0.1"
PORT = 5000


# ============ error injection helper functions ============

def bit_flip_char(c: str) -> str:
    # نقلب بت واحد عشوائي في الكود الخاص بالحرف
    code = ord(c)
    bit_to_flip = 1 << random.randint(0, 6)  # نختار بت من 0..6
    new_code = code ^ bit_to_flip
    # نضمن أن الناتج حرف قابل للطباعة
    new_code = max(32, min(126, new_code))
    return chr(new_code)


def error_bit_flip(data: str) -> str:
    # نقلب بت واحد في حرف عشوائي داخل السلسلة
    if not data:
        return data
    idx = random.randrange(len(data))
    chars = list(data)
    chars[idx] = bit_flip_char(chars[idx])
    return "".join(chars)


def error_char_substitution(data: str) -> str:
    # نبدل حرف واحد بحرف آخر عشوائي
    if not data:
        return data
    idx = random.randrange(len(data))
    chars = list(data)
    chars[idx] = chr(random.randint(ord("A"), ord("Z")))
    return "".join(chars)


def error_char_deletion(data: str) -> str:
    # نحذف حرف واحد عشوائي
    if len(data) <= 1:
        return data
    idx = random.randrange(len(data))
    return data[:idx] + data[idx + 1 :]


def error_char_insertion(data: str) -> str:
    # نضيف حرف عشوائي في مكان عشوائي داخل السلسلة
    idx = random.randrange(len(data) + 1)
    random_char = chr(random.randint(ord("a"), ord("z")))
    return data[:idx] + random_char + data[idx:]


def error_char_swapping(data: str) -> str:
    # نبدل بين حرفين متجاورين
    if len(data) < 2:
        return data
    idx = random.randrange(len(data) - 1)
    chars = list(data)
    chars[idx], chars[idx + 1] = chars[idx + 1], chars[idx]
    return "".join(chars)


def error_multiple_bit_flips(data: str, flips: int = 3) -> str:
    # نقلب عدة بتات في حروف عشوائية
    if not data:
        return data
    chars = list(data)
    for _ in range(flips):
        idx = random.randrange(len(chars))
        chars[idx] = bit_flip_char(chars[idx])
    return "".join(chars)


def error_burst_error(data: str) -> str:
    # نخرب سلسلة من 3 إلى 8 حروف متتالية
    if len(data) < 3:
        return error_multiple_bit_flips(data, flips=2)

    burst_len = random.randint(3, min(8, len(data)))
    start = random.randint(0, len(data) - burst_len)
    chars = list(data)
    for i in range(start, start + burst_len):
        chars[i] = chr(random.randint(33, 126))
    return "".join(chars)

def error_no_error(data: str) -> str:
    # هذه الدالة لا تفعل شيئاً، تعيد البيانات كما هي وسليمة
    return data


def apply_random_error(data: str) -> str:
    # نختار نوع خطأ عشوائي ونطبقه على الـ DATA
    error_functions = [
        ("Bit Flip", error_bit_flip),
        ("Char Substitution", error_char_substitution),
        ("Char Deletion", error_char_deletion),
        ("Char Insertion", error_char_insertion),
        ("Char Swapping", error_char_swapping),
        ("Multiple Bit Flips", error_multiple_bit_flips),
        ("Burst Error", error_burst_error),
        ("No Error (Clean)", error_no_error),
    ]

    
    name, func = random.choice(error_functions)
    print(f"[SERVER] Selected error type: {name}")
    if name == "Multiple Bit Flips":
        corrupted = func(data, flips=3)
    else:
        corrupted = func(data)
    print(f"[SERVER] Data before error : {data}")
    print(f"[SERVER] Data after  error : {corrupted}")
    return corrupted


# ============ main server logic ============

def main():
    # هنا نبدأ تشغيل السيرفر ونستقبل المرسل ثم المستقبل
    print(f"[SERVER] Starting on {HOST}:{PORT}")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_sock:
        server_sock.bind((HOST, PORT))
        server_sock.listen(2)
        print("[SERVER] Listening for connections...")

        # استقبال اتصال المرسل (Client 1)
        client1_sock, addr1 = server_sock.accept()
        print(f"[SERVER] Connected to sender: {addr1}")

        # استقبال الباكت من المرسل
        packet = client1_sock.recv(4096).decode("utf-8")
        print(f"[SERVER] Packet from sender: {packet}")

        try:
            # نقسم الباكت إلى DATA, METHOD, CONTROL
            data, method, control = packet.split("|", 2)
        except ValueError:
            # في حالة خطأ في الصيغة نتعامل مع النص كما هو
            print("[SERVER] Invalid packet format, forwarding as is.")
            data, method, control = packet, "", ""

        # نطبق خطأ عشوائي على الـ DATA فقط
        corrupted_data = apply_random_error(data)

        # نعيد بناء الباكت بنفس البنية
        corrupted_packet = f"{corrupted_data}|{method}|{control}"
        print(f"[SERVER] Packet to receiver: {corrupted_packet}")

        # انتظار اتصال المستقبل (Client 2)
        print("[SERVER] Waiting for receiver connection...")
        client2_sock, addr2 = server_sock.accept()
        print(f"[SERVER] Connected to receiver: {addr2}")

        # إرسال الباكت المخرب إلى المستقبل
        client2_sock.sendall(corrupted_packet.encode("utf-8"))
        print("[SERVER] Corrupted packet sent to receiver.")

        # إغلاق الاتصالات
        client1_sock.close()
        client2_sock.close()
        print("[SERVER] Connections closed. Server shutting down.")


if __name__ == "__main__":
    main()
