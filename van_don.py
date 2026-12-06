"""Nghiệp vụ kiểm tra mã vận đơn tại bưu cục J&T Express.

Mã vận đơn gồm "JT" và 10 chữ số; chữ số cuối là chữ số kiểm tra theo thuật toán Luhn:
đi từ chữ số cuối sang trái, gấp đôi các chữ số ở vị trí thứ 2, 4, 6... (nếu được số lớn hơn 9 thì trừ 9), cộng tất cả;
mã đúng khi tổng chia hết cho 10. Các hàm xử lý chuỗi và list viết bằng ĐỆ QUY, không dùng vòng lặp.
"""

SAMPLE_PARCELS = [["JT8402193752", "Nguyễn Hoài An"], ["JT5120064380", "Trần Bảo Ngọc"], ["JT7301182643", "Lê Quốc Huy"]]

# Các thông báo lỗi dùng chung (viết đúng từng chữ theo đề)
FORMAT_ERROR = "Mã vận đơn phải gồm JT và 10 chữ số"
CHECKSUM_ERROR = "Mã vận đơn sai chữ số kiểm tra"
EMPTY_NAME_ERROR = "Người nhận không được để trống"
BODY_ERROR = "Cần đúng 9 chữ số"


def make_parcels():
    """Có sẵn. Trả về bản sao danh sách đơn đã nhận."""
    return [p[:] for p in SAMPLE_PARCELS]


def clean(text):
    """Bỏ mọi dấu cách và dấu gạch ngang, đổi chữ thường thành chữ hoa. Đệ quy, không vòng lặp, không replace()."""
    # Trường hợp cơ sở: chuỗi rỗng thì đã sạch
    if text == "":
        return ""
    first_char = text[0]
    # Bước đệ quy: làm sạch phần còn lại (ngắn hơn 1 ký tự)
    rest_cleaned = clean(text[1:])
    # Dấu cách (kể cả tab) và gạch ngang bị bỏ đi
    if first_char == "-" or first_char.isspace():
        return rest_cleaned
    return first_char.upper() + rest_cleaned


def luhn_sum(digits, double):
    """Tổng Luhn của chuỗi chữ số, xét từ chữ số cuối; double cho biết chữ số cuối có được gấp đôi không. Đệ quy, không vòng lặp."""
    # Trường hợp cơ sở: hết chữ số thì tổng bằng 0
    if digits == "":
        return 0
    last_value = int(digits[-1])
    if double:
        last_value = last_value * 2
        # Gấp đôi được số lớn hơn 9 thì trừ 9
        if last_value > 9:
            last_value = last_value - 9
    # Bước đệ quy: bỏ chữ số cuối, chữ số kế bên trái đổi trạng thái gấp đôi
    return last_value + luhn_sum(digits[:-1], not double)


def is_digit_string(text):
    """Chuỗi khác rỗng chỉ gồm các chữ số 0-9 (không nhận chữ số Unicode khác)."""
    return text != "" and text.isascii() and text.isdigit()


def check_digit(body):
    """Chữ số kiểm tra (0-9) cho 9 chữ số đầu body, để mã body + chữ số đó đúng theo Luhn."""
    if len(body) != 9 or not is_digit_string(body):
        raise ValueError(BODY_ERROR)
    # Khi ghép thêm chữ số kiểm tra vào cuối, chữ số cuối của body thành vị trí thứ 2 -> được gấp đôi
    body_sum = luhn_sum(body, True)
    return (10 - body_sum % 10) % 10


def normalize(text):
    """Làm sạch mã; sai dạng báo ValueError("Mã vận đơn phải gồm JT và 10 chữ số"). Trả về mã đã làm sạch."""
    code = clean(text)
    # Đúng dạng: 12 ký tự, bắt đầu bằng JT, 10 ký tự sau đều là chữ số
    if len(code) != 12 or code[:2] != "JT" or not is_digit_string(code[2:]):
        raise ValueError(FORMAT_ERROR)
    return code


def is_valid(code):
    """Mã (đã làm sạch, đúng dạng) có đúng chữ số kiểm tra không."""
    # Chữ số cuối (chữ số kiểm tra) không gấp đôi
    return luhn_sum(code[2:], False) % 10 == 0


def invalid_codes(codes):
    """List các mã sai (sai dạng hoặc sai chữ số kiểm tra) trong list chuỗi codes, giữ thứ tự, viết như người dùng gõ
    nhưng đã bỏ khoảng trắng hai đầu. Đệ quy, không vòng lặp."""
    # Trường hợp cơ sở: lô rỗng thì không có mã sai
    if len(codes) == 0:
        return []
    raw_code = codes[0].strip()
    # Bước đệ quy: lọc phần còn lại của lô (ít hơn 1 mã)
    rest_invalid = invalid_codes(codes[1:])
    try:
        code_ok = is_valid(normalize(raw_code))
    except ValueError:
        code_ok = False  # sai dạng
    if code_ok:
        return rest_invalid
    # Ghép mã sai lên đầu để giữ đúng thứ tự ban đầu
    return [raw_code] + rest_invalid


def find_parcel(parcels, code, index=0):
    """Vị trí đơn có mã code trong parcels (tìm từ index), -1 nếu không có. Đệ quy, không vòng lặp."""
    if index >= len(parcels):
        return -1
    if parcels[index][0] == code:
        return index
    return find_parcel(parcels, code, index + 1)


def receive(parcels, code_text, name):
    """Nhận đơn mới vào cuối danh sách, trả về đơn. Lỗi (danh sách giữ nguyên): lỗi của normalize,
    "Mã vận đơn sai chữ số kiểm tra", "Mã <MÃ> đã được nhận", "Người nhận không được để trống"."""
    code = normalize(code_text)  # sai dạng -> ValueError của normalize
    if not is_valid(code):
        raise ValueError(CHECKSUM_ERROR)
    if find_parcel(parcels, code) != -1:
        raise ValueError(f"Mã {code} đã được nhận")
    receiver_name = name.strip()
    if receiver_name == "":
        raise ValueError(EMPTY_NAME_ERROR)
    # Mọi kiểm tra đều qua mới thêm vào danh sách
    parcel = [code, receiver_name]
    parcels.append(parcel)
    return parcel
