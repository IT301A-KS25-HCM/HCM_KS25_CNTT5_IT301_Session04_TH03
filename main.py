"""Chương trình menu dòng lệnh kiểm tra mã vận đơn J&T Express. Chạy: python main.py"""
from van_don import make_parcels, normalize, is_valid, check_digit, invalid_codes, receive, clean

TOO_LONG_ERROR = "Dữ liệu nhập quá dài"  # chuỗi quá dài làm đệ quy vượt giới hạn của Python


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== J&T EXPRESS - BƯU CỤC THỦ ĐỨC =====")
    print("1. Kiểm tra mã vận đơn")
    print("2. Nhận đơn")
    print("3. Kiểm tra lô mã của đối tác")
    print("4. Xem đơn đã nhận")
    print("5. Thoát")


def check_menu():
    """Chức năng 1, menu phụ: 1 kiểm tra một mã; 2 tính chữ số kiểm tra cho 9 chữ số đầu."""
    print("1. Kiểm tra một mã  2. Tính chữ số kiểm tra")
    sub_choice = input("Chọn: ").strip()
    if sub_choice == "1":
        code = normalize(input("Mã vận đơn: "))  # sai dạng -> ValueError, main in "Lỗi: ..."
        if is_valid(code):
            print(f"Mã {code} hợp lệ.")
        else:
            print(f"Mã {code} sai chữ số kiểm tra.")
    elif sub_choice == "2":
        body = clean(input("9 chữ số đầu: "))  # cho phép gõ có dấu cách, gạch ngang
        digit = check_digit(body)  # không đủ 9 chữ số -> ValueError
        print(f"Mã đầy đủ: JT{body}{digit}")
    else:
        print("Lựa chọn không hợp lệ.")


def receive_menu(parcels):
    """Chức năng 2: nhập mã và người nhận rồi nhận đơn."""
    code_text = input("Mã vận đơn: ")
    receiver_name = input("Người nhận: ")
    parcel = receive(parcels, code_text, receiver_name)
    print(f"Đã nhận {parcel[0]} cho {parcel[1]}. Có {len(parcels)} đơn.")


def batch_menu():
    """Chức năng 3: kiểm tra lô mã đối tác gửi, các mã cách nhau bởi dấu phẩy."""
    batch_text = input("Các mã (cách nhau bởi dấu phẩy): ")
    # Lô rỗng (không gõ gì) là lô 0 mã, không phải 1 mã rỗng
    codes = batch_text.split(",") if batch_text.strip() != "" else []
    wrong_codes = invalid_codes(codes)
    valid_count = len(codes) - len(wrong_codes)
    print(f"Hợp lệ {valid_count}/{len(codes)} mã.")
    if wrong_codes:  # không có mã sai thì không in dòng này
        print("Mã sai: " + ", ".join(wrong_codes))


def show_parcels(parcels):
    """Chức năng 4: in danh sách đơn đã nhận."""
    if not parcels:
        print("Chưa có đơn nào.")
        return
    print("Danh sách đơn đã nhận:")
    for order_number, parcel in enumerate(parcels, start=1):
        print(f"{order_number}. {parcel[0]} | {parcel[1]}")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    parcels = make_parcels()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "1":
                check_menu()
            elif choice == "2":
                receive_menu(parcels)
            elif choice == "3":
                batch_menu()
            elif choice == "4":
                show_parcels(parcels)
            elif choice == "5":
                print("Đã đóng ca nhận hàng. Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as error:
            print(f"Lỗi: {error}")
        except RecursionError:
            print(f"Lỗi: {TOO_LONG_ERROR}")
        except (EOFError, KeyboardInterrupt):
            # Hết dữ liệu nhập hoặc bấm Ctrl+C: thoát êm, không in Traceback
            print()
            print("Đã đóng ca nhận hàng. Tạm biệt!")
            break


if __name__ == "__main__":
    main()
