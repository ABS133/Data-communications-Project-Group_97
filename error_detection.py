# error_detection.py
# هذا الملف يحتوي على جميع دوال اكتشاف الأخطاء المشتركة بين المرسل والمستقبل

def text_to_bits(text: str) -> str:
    # تحويل النص إلى سلسلة بتات (كل حرف → 8 بت)
    return "".join(f"{ord(c):08b}" for c in text)


# ========= 1) PARITY (Even Parity) =========
def compute_parity(text: str) -> str:
    # نحسب عدد الـ 1 في جميع البتات ثم نستخدم even parity
    bits = text_to_bits(text)
    ones = bits.count("1")
    parity_bit = "0" if ones % 2 == 0 else "1"
    return parity_bit


# ========= 2) 2D PARITY (Row/Column) =========
def compute_2d_parity(text: str) -> str:
    # نستخدم كل 8 بت كصف في مصفوفة ثم نحسب parity للصفوف والأعمدة
    bits = text_to_bits(text)
    rows = [bits[i : i + 8] for i in range(0, len(bits), 8)]

    if not rows:
        return ""

    num_cols = 8
    num_rows = len(rows)

    # parity لكل صف
    row_parities = []
    for row in rows:
        ones = row.count("1")
        row_parities.append("0" if ones % 2 == 0 else "1")
    row_parity_str = "".join(row_parities)

    # parity لكل عمود
    col_parities = []
    for col in range(num_cols):
        col_bits = [rows[r][col] for r in range(num_rows)]
        ones = col_bits.count("1")
        col_parities.append("0" if ones % 2 == 0 else "1")
    col_parity_str = "".join(col_parities)

    # نرجع row_parity و col_parity بصيغة موحدة
    # مثال: "0101:1100"
    return f"{row_parity_str}:{col_parity_str}"


# ========= 3) CRC16 =========
def compute_crc16(text: str) -> str:
    # نستخدم CRC-16-CCITT مع initial value = 0xFFFF و polynomial = 0x1021
    data = text.encode("utf-8")
    crc = 0xFFFF
    poly = 0x1021

    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = (crc << 1) ^ poly
            else:
                crc <<= 1
            crc &= 0xFFFF  # نضمن أن الناتج 16 بت فقط

    # نرجع الناتج بصيغة HEX مكونة من 4 خانات
    return f"{crc:04X}"


# ========= 4) INTERNET CHECKSUM =========
def compute_internet_checksum(text: str) -> str:
    # نحسب Internet Checksum مثل المستخدم في IP/TCP/UDP
    data = text.encode("utf-8")

    # لو الطول فردي نضيف بايت صفر
    if len(data) % 2 == 1:
        data += b"\x00"

    total = 0
    for i in range(0, len(data), 2):
        word = (data[i] << 8) + data[i + 1]
        total += word
        # تطبيق 1's complement carry
        total = (total & 0xFFFF) + (total >> 16)

    checksum = ~total & 0xFFFF
    return f"{checksum:04X}"


# ========= 5) HAMMING (simple per nibble) =========
def _hamming_nibble_parity(nibble_bits: str) -> str:
    # نحسب بتات Hamming لنيبل (4 بت) باستخدام مخطط (7,4) مبسط
    if len(nibble_bits) != 4:
        raise ValueError("Nibble length must be 4 bits")

    d3, d2, d1, d0 = [int(b) for b in nibble_bits]

    # P1 يغطي d3, d2, d0
    # P2 يغطي d3, d1, d0
    # P3 يغطي d2, d1, d0
    p1 = d3 ^ d2 ^ d0
    p2 = d3 ^ d1 ^ d0
    p3 = d2 ^ d1 ^ d0

    return f"{p1}{p2}{p3}"


def compute_hamming(text: str) -> str:
    # نستخدم Hamming لحساب parity bits فقط كـ control information
    bits = text_to_bits(text)

    # نضمن أن الطول مضاعف لـ 8 (بايتات كاملة)
    if len(bits) % 8 != 0:
        pad_len = 8 - (len(bits) % 8)
        bits = bits + ("0" * pad_len)

    parity_bits = []

    for i in range(0, len(bits), 8):
        byte_bits = bits[i : i + 8]
        high_nibble = byte_bits[:4]
        low_nibble = byte_bits[4:]
        parity_bits.append(_hamming_nibble_parity(high_nibble))
        parity_bits.append(_hamming_nibble_parity(low_nibble))

    # نرجع جميع parity bits كسلسلة واحدة
    return "".join(parity_bits)


# ========= unified dispatcher =========
def generate_control_info(data: str, method: str) -> str:
    # هذه الدالة تستخدم اسم الطريقة لاختيار الخوارزمية المناسبة
    method = method.upper()

    if method == "PARITY":
        return compute_parity(data)
    if method == "2DPARITY":
        return compute_2d_parity(data)
    if method == "CRC16":
        return compute_crc16(data)
    if method == "HAMMING":
        return compute_hamming(data)
    if method == "CHECKSUM":
        return compute_internet_checksum(data)

    raise ValueError(f"Unknown method: {method}")
