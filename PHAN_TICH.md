# Phân tích và thiết kế: mã vận đơn J&T

Dữ liệu: danh sách đơn `parcels` là list các đơn `[mã, người nhận]`, khởi tạo bằng `make_parcels()` (3 đơn mẫu).
Mã chuẩn: chuỗi `str` 12 ký tự = `"JT"` + 10 chữ số; chữ số cuối là chữ số kiểm tra Luhn.

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Menu chính | Lựa chọn `str` (bỏ khoảng trắng 2 đầu) | Chạy chức năng 1–5 | Bẫy 5: khác `1`–`5` (vd `0`, `abc`, rỗng) → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |
| 1 — menu phụ | Lựa chọn `str` | Chạy mục 1 hoặc 2 | Bẫy 5: khác `1`, `2` → `Lựa chọn không hợp lệ.` |
| 1.1 Kiểm tra một mã | Mã vận đơn `str` (gõ tự do) | `Mã JT8402193752 hợp lệ.` / `Mã JT8402193753 sai chữ số kiểm tra.` (in mã **đã làm sạch**) | Bẫy 1: `jt 8402-1937-52` → làm sạch thành `JT8402193752` → `hợp lệ`. Bẫy 2: thiếu/thừa chữ số, không bắt đầu bằng JT, có chữ trong phần số (`JT84O2193752`), Bẫy 3: rỗng → `Lỗi: Mã vận đơn phải gồm JT và 10 chữ số` |
| 1.2 Tính chữ số kiểm tra | 9 chữ số đầu `str` (cho phép dấu cách, gạch ngang) | `Mã đầy đủ: JT2604559019` | Không đúng 9 chữ số (`12345`, có chữ, rỗng) → `Lỗi: Cần đúng 9 chữ số` |
| 2 — Nhận đơn | Mã `str`, người nhận `str` (luôn hỏi đủ cả hai rồi mới kiểm tra) | `Đã nhận JT2604559019 cho Phạm Minh Thư. Có 4 đơn.` (tên đã bỏ khoảng trắng 2 đầu) | Bẫy 2: `Lỗi: Mã vận đơn phải gồm JT và 10 chữ số` / `Lỗi: Mã vận đơn sai chữ số kiểm tra`. Bẫy 4: `Lỗi: Mã JT8402193752 đã được nhận` (kể cả gõ `jt8402193752`), tên rỗng/toàn dấu cách → `Lỗi: Người nhận không được để trống`. Có lỗi thì danh sách giữ nguyên |
| 3 — Kiểm tra lô | Chuỗi các mã cách nhau bởi `,` (`str`) | `Hợp lệ 2/4 mã.` rồi `Mã sai: JT12345, JT9999999990` (giữ thứ tự, viết như người dùng gõ, đã bỏ khoảng trắng 2 đầu) | Bẫy 3: lô không có mã sai → chỉ in `Hợp lệ n/n mã.`, **không** in dòng `Mã sai`; không gõ gì → `Hợp lệ 0/0 mã.` |
| 4 — Xem đơn | (không nhập) | `Danh sách đơn đã nhận:` rồi mỗi dòng `4. JT2604559019 \| Phạm Minh Thư` | Danh sách rỗng → `Chưa có đơn nào.` |
| 5 — Thoát | (không nhập) | `Đã đóng ca nhận hàng. Tạm biệt!` và kết thúc | Hết dữ liệu nhập (EOF) / Ctrl+C → cũng in lời chào rồi thoát, không Traceback |

Ghi chú thêm: chuỗi nhập quá dài (hàng nghìn ký tự) làm đệ quy vượt giới hạn của Python → bắt `RecursionError`, in `Lỗi: Dữ liệu nhập quá dài` và quay lại menu.

## 2. Luồng chương trình

Tầng nghiệp vụ (`van_don.py`) chỉ tính toán và `raise ValueError(thông báo)`; tầng giao diện (`main.py`) là nơi duy nhất gọi `input()`/`print()` và đổi lỗi thành dòng `Lỗi: <thông báo>`.

```
parcels ← make_parcels()
lặp mãi:
    in menu chính
    thử:
        choice ← input("Chọn chức năng (1-5): ").strip()
        nếu choice = "1":
            in "1. Kiểm tra một mã  2. Tính chữ số kiểm tra"; sub ← input("Chọn: ")
            nếu sub = "1": code ← normalize(input("Mã vận đơn: "))
                           in "Mã code hợp lệ." nếu is_valid(code) ngược lại "Mã code sai chữ số kiểm tra."
            nếu sub = "2": body ← clean(input("9 chữ số đầu: ")); in "Mã đầy đủ: JT" + body + check_digit(body)
            ngược lại: in "Lựa chọn không hợp lệ."
        nếu choice = "2": code_text ← input(...); name ← input(...)
                          parcel ← receive(parcels, code_text, name); in "Đã nhận ... Có len(parcels) đơn."
        nếu choice = "3": codes ← tách chuỗi theo "," (chuỗi trống → [])
                          wrong ← invalid_codes(codes); in "Hợp lệ (n - len(wrong))/n mã."
                          nếu wrong khác rỗng: in "Mã sai: " + nối wrong bằng ", "
        nếu choice = "4": in từng đơn "i. mã | tên" (hoặc "Chưa có đơn nào.")
        nếu choice = "5": in "Đã đóng ca nhận hàng. Tạm biệt!"; thoát vòng lặp
        ngược lại: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
    bắt ValueError e: in "Lỗi: " + e          → quay lại menu
    bắt RecursionError: in "Lỗi: Dữ liệu nhập quá dài"
    bắt EOFError/KeyboardInterrupt: in lời chào; thoát
```

Các hàm nghiệp vụ:

- `normalize(text)`: `code = clean(text)`; nếu `len(code) ≠ 12` hoặc `code[:2] ≠ "JT"` hoặc `code[2:]` không toàn chữ số 0–9 → `ValueError("Mã vận đơn phải gồm JT và 10 chữ số")`; trả `code`.
- `is_valid(code)`: `luhn_sum(code[2:], False) % 10 == 0` (chữ số cuối không gấp đôi).
- `check_digit(body)`: body phải đúng 9 chữ số, nếu không → `ValueError("Cần đúng 9 chữ số")`. Khi ghép chữ số kiểm tra vào cuối, chữ số cuối của body thành vị trí thứ 2 nên được gấp đôi: `s = luhn_sum(body, True)`, trả `(10 − s % 10) % 10`. Ví dụ `260455901`: s = 31 → 9 → `JT2604559019`.
- `receive(parcels, code_text, name)`: kiểm tra lần lượt dạng mã → chữ số kiểm tra → đã nhận chưa (hàm đệ quy `find_parcel`) → tên rỗng; chỉ khi qua hết mới `append` → lỗi thì danh sách giữ nguyên.

## 3. Ba hàm đệ quy

| Hàm | Trường hợp cơ sở | Bước đệ quy | Vì sao dừng |
|---|---|---|---|
| clean | `text == ""` → trả `""` | `rest = clean(text[1:])`; nếu `text[0]` là dấu cách hoặc `-` thì trả `rest`, ngược lại trả `text[0].upper() + rest` | Mỗi lần gọi chuỗi ngắn đi đúng 1 ký tự, nên sau n lần gọi chuỗi thành `""` (cơ sở) |
| luhn_sum | `digits == ""` → trả `0` | Lấy chữ số cuối `d`; nếu `double` thì `d = 2d` (lớn hơn 9 thì trừ 9); trả `d + luhn_sum(digits[:-1], not double)` — trạng thái gấp đôi đảo xen kẽ | Mỗi lần bỏ đi 1 chữ số cuối; sau n lần còn `""` |
| invalid_codes | `codes == []` → trả `[]` | `raw = codes[0].strip()`; `rest = invalid_codes(codes[1:])`; nếu `raw` sai dạng hoặc sai chữ số kiểm tra thì trả `[raw] + rest`, ngược lại trả `rest` (ghép lên đầu nên giữ thứ tự) | Mỗi lần list ngắn đi 1 phần tử; sau n lần còn `[]`. Lô 301 mã sâu 302 tầng, dưới giới hạn mặc định 1000 của Python |

Chạy tay luhn_sum("8402193752", False) (đi từ chữ số cuối sang trái):

| Tầng | digits nhận vào | Chữ số | Gấp đôi? | Giá trị cộng | Tầng này trả về |
|---|---|---|---|---|---|
| 1 | `"8402193752"` | 2 | Không | 2 | 2 + 38 = **40** |
| 2 | `"840219375"` | 5 | Có | 10 → 10 − 9 = 1 | 1 + 37 = 38 |
| 3 | `"84021937"` | 7 | Không | 7 | 7 + 30 = 37 |
| 4 | `"8402193"` | 3 | Có | 6 | 6 + 24 = 30 |
| 5 | `"840219"` | 9 | Không | 9 | 9 + 15 = 24 |
| 6 | `"84021"` | 1 | Có | 2 | 2 + 13 = 15 |
| 7 | `"8402"` | 2 | Không | 2 | 2 + 11 = 13 |
| 8 | `"840"` | 0 | Có | 0 | 0 + 11 = 11 |
| 9 | `"84"` | 4 | Không | 4 | 4 + 7 = 11 |
| 10 | `"8"` | 8 | Có | 16 → 16 − 9 = 7 | 7 + 0 = 7 |
| 11 | `""` | — | — | cơ sở | 0 |

Tổng = 40, chia hết cho 10 → `JT8402193752` đúng. (Với `JT8402193753`, tầng 1 cộng 3 thay vì 2 → tổng 41 → sai.)

## 4. Chi phí chép chuỗi khi cắt text[1:]

Chuỗi Python là bất biến, nên `text[1:]` của một chuỗi dài k phải chép k − 1 ký tự sang chuỗi mới. Khi `clean` một chuỗi n ký tự, các tầng lần lượt nhận chuỗi dài n, n − 1, …, 1 và cắt ra chuỗi dài n − 1, n − 2, …, 0:

```
(n − 1) + (n − 2) + … + 1 + 0 = n(n − 1) / 2   ký tự
```

→ **O(n²)** thời gian. Bộ nhớ lúc cao nhất cũng O(n²): khi chạm trường hợp cơ sở, n + 1 tầng đang chờ trên ngăn xếp đều còn giữ chuỗi của mình (dài n, n − 1, …, 0). Ngoài ra phép ghép `text[0].upper() + rest` khi quay lui cũng chép tối đa 1 + 2 + … + n = n(n + 1)/2 ký tự, vẫn là O(n²). Độ sâu đệ quy là n + 1 tầng → bộ nhớ ngăn xếp O(n).

Ví dụ: mã gõ `jt 8402-1937-52` (n = 15) chép 15·14/2 = 105 ký tự khi cắt — không đáng kể vì mã vận đơn rất ngắn. Tương tự `luhn_sum` (cắt `digits[:-1]`) và `invalid_codes` (cắt `codes[1:]`, chép tham chiếu phần tử) cũng tốn O(n²); với lô 301 mã là khoảng 45 000 lần chép tham chiếu, vẫn chạy tức thì. Nếu cần xử lý chuỗi rất dài, có thể truyền thêm chỉ số vị trí thay vì cắt chuỗi để giảm về O(n) — nhưng đề yêu cầu giữ nguyên tham số nên bài này dùng cách cắt.
