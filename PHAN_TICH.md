# Phân tích và thiết kế đơn thuốc An Khang

## 1. Input / Output

Menu nhận các lựa chọn, số điện thoại, dòng thuốc và mã đơn dưới dạng chuỗi. Chương trình chuyển mã thuốc thành chữ hoa và số lượng thành số nguyên trước khi lưu.

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Tạo đơn | `"1"`, `"0987 654 321"`, `"AMOX x2"` (str) | `Đã tạo đơn DT0004.` | Nếu sai số điện thoại, sai dòng thuốc hoặc trùng mã, in lỗi tương ứng ở bảng dưới và giữ nguyên sổ. |
| 2.1. Danh sách đơn | `"2"`, `"0912345678"`, `"1"` (str) | `Các đơn: DT0001, DT0003` | `Lỗi: Khách 0900000000 chưa có đơn` khi tra số chưa có đơn. |
| 2.2. Thuốc mua nhiều nhất | `"2"`, `"0912345678"`, `"2"` (str) | `Mua nhiều nhất: VITC (4)` | Nếu đã hủy hết đơn, báo khách chưa có đơn. Nếu nhiều mã bằng tổng, lấy mã xuất hiện trước. |
| 3. Hủy đơn | `"3"`, `"dt0001"` (str) | `Đã hủy đơn của khách 0912345678.` | `Lỗi: Không có đơn DT0009` khi mã không tồn tại. Hủy lại một mã đã xóa cũng báo lỗi. |
| 4. Thoát | `"4"` (str) | Sau khi tạo thêm một đơn và hủy một đơn, in `Đang lưu 3 đơn. Tạm biệt!` | Kết thúc vòng lặp. |
| Menu sai | Chọn `"5"` ở menu chính hoặc `"3"` ở menu phụ | Quay lại menu chính | Menu chính in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` Menu phụ in `Lựa chọn không hợp lệ.` |

| Dữ liệu thử | Kết quả mong đợi |
|---|---|
| Số rỗng, sai độ dài, có chữ hoặc không bắt đầu bằng 0 | `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0` |
| `PARA x1, VITC x2, para x3` | `Lỗi: Thuốc lặp trong đơn: PARA` vì đã đổi mã sang chữ hoa trước khi kiểm tra bằng set. |
| `AMOX 2`, `P x1`, `PA-RA x1`, `PARA x0` hoặc `PARA x11` | Báo đúng phần sai, ví dụ `Lỗi: Dòng thuốc sai dạng: AMOX 2`. |
| `PARA x2,,VITC x1` | Báo `Lỗi: Dòng thuốc sai dạng:` với phần sai là chuỗi rỗng. Không lưu phần đã đọc. |
| Hai lần tạo lỗi rồi tạo đúng | Mã hợp lệ tiếp theo vẫn là `DT0004`. |
| Đơn đầu có `B1 x1, B2 x3`, đơn sau có `B1 x2` | Tổng hai mã đều là 3. In `Mua nhiều nhất: B1 (3)` vì B1 xuất hiện trước. |
| Hủy DT0001 và DT0003 của khách 0912345678 | Cả hai chế độ tra đều báo `Lỗi: Khách 0912345678 chưa có đơn`. Hủy lại DT0003 báo `Lỗi: Không có đơn DT0003`. |
| Tạo 30.000 đơn cho 3.000 khách rồi tra từng khách | Mỗi khách có 10 đơn, tổng số mã trả về là 30.000. Cả hai bước phải hoàn thành trong 3 giây. |

## 2. Luồng chương trình

1. Gọi `make_book()` một lần để tạo sổ mẫu. In menu và nhận lựa chọn.
2. **Tạo đơn.** Bỏ khoảng trắng trong số điện thoại, kiểm tra 10 chữ số và chữ số đầu là 0. Tách dòng thuốc theo dấu phẩy, kể cả phần rỗng. Mỗi phần phải có mã gồm 2–8 chữ cái hoặc chữ số và số lượng từ 1 đến 10 sau `x` hoặc `X`. Dùng set `seen` riêng cho mỗi đơn để kiểm tra trùng mã sau khi viết hoa. Nếu mọi phần đều đúng, cấp mã, lưu đơn vào `orders`, gọi `by_phone.setdefault(phone, []).append(order_id)` rồi tăng `next`.
3. **Tra cứu.** Nhập số điện thoại và chọn menu phụ. Tra khóa trong `by_phone` để lấy các mã theo thứ tự tạo. Với lựa chọn 2, chỉ đọc các đơn của khách đó và cộng số lượng theo từng mã thuốc. Dict tổng giữ thứ tự gặp mã lần đầu. `max(totals, key=totals.get)` chọn mã đầu tiên đạt tổng lớn nhất.
4. **Hủy đơn.** Bỏ khoảng trắng hai đầu và viết hoa mã đơn. Nếu tìm thấy, lấy số điện thoại, xóa đơn khỏi `orders`, bỏ mã khỏi list của khách trong `by_phone`. Xóa cả khóa khách nếu list rỗng. Giữ nguyên `next`.
5. **Thoát.** In số đơn còn lưu bằng `len(book["orders"])`. Với lựa chọn khác, xử lý xong thì trở lại menu. Khi hàm nghiệp vụ báo `ValueError`, menu in `Lỗi: <thông báo>` rồi cho nhập tiếp.

## 3. Hai dict sau từng thao tác

`orders` ánh xạ mã đơn tới cặp `(số điện thoại, danh sách thuốc)`. `by_phone` ánh xạ số điện thoại tới list mã đơn đang còn hiệu lực. Dưới đây là sổ ngay sau khi khởi tạo.

```python
orders = {
    "DT0001": ("0912345678", [("PARA", 2), ("VITC", 1)]),
    "DT0002": ("0987654321", [("AMOX", 1)]),
    "DT0003": ("0912345678", [("VITC", 3)]),
}
by_phone = {
    "0912345678": ["DT0001", "DT0003"],
    "0987654321": ["DT0002"],
}
```

Trong bảng, **A** là `0912345678`, **B** là `0987654321`, các số 1–4 lần lượt thay cho `DT0001`–`DT0004`. Ký hiệu `1:A` gộp thông tin của đơn 1 thuộc khách A. Chi tiết thuốc của ba đơn đầu giữ nguyên như trên. Đơn 4 lưu `("0987654321", [("AMOX", 2)])`.

| Thao tác theo thứ tự kịch bản | `orders` (mã → khách) | `by_phone` (khách → mã đơn) | `next` |
|---|---|---|---:|
| Khởi tạo | `{1:A, 2:B, 3:A}` | `{A:[1,3], B:[2]}` | 4 |
| 1. Xem danh sách đơn của A | `{1:A, 2:B, 3:A}` | `{A:[1,3], B:[2]}` | 4 |
| 2. Tra mã có tổng lớn nhất của A, VITC = 1 + 3 | `{1:A, 2:B, 3:A}` | `{A:[1,3], B:[2]}` | 4 |
| 3. Tạo đơn cho B, trùng PARA | `{1:A, 2:B, 3:A}` | `{A:[1,3], B:[2]}` | 4 |
| 4. Tạo đơn cho B, sai dạng AMOX 2 | `{1:A, 2:B, 3:A}` | `{A:[1,3], B:[2]}` | 4 |
| 5. Tạo thành công DT0004 cho B | `{1:A, 2:B, 3:A, 4:B}` | `{A:[1,3], B:[2,4]}` | 5 |
| 6. Tra khách 0900000000 chưa có đơn | `{1:A, 2:B, 3:A, 4:B}` | `{A:[1,3], B:[2,4]}` | 5 |
| 7. Nhập sai menu phụ | `{1:A, 2:B, 3:A, 4:B}` | `{A:[1,3], B:[2,4]}` | 5 |
| 8. Hủy DT0001 | `{2:B, 3:A, 4:B}` | `{A:[3], B:[2,4]}` | 5 |
| 9. Hủy DT0009 không tồn tại | `{2:B, 3:A, 4:B}` | `{A:[3], B:[2,4]}` | 5 |
| 10. Xem lại danh sách đơn của A | `{2:B, 3:A, 4:B}` | `{A:[3], B:[2,4]}` | 5 |
| 11. Nhập sai menu chính | `{2:B, 3:A, 4:B}` | `{A:[3], B:[2,4]}` | 5 |
| 12. Thoát, còn 3 đơn | `{2:B, 3:A, 4:B}` | `{A:[3], B:[2,4]}` | 5 |

## 4. Thời điểm tạo mã đơn và Big-O tra theo khách

Nếu tăng `next` trước khi kiểm tra dữ liệu, hai lần tạo lỗi trong kịch bản sẽ tiêu tốn DT0004 và DT0005. Vì vậy chương trình kiểm tra toàn bộ đơn trước khi cấp mã hoặc ghi vào hai dict. Khi hủy, giữ nguyên bộ đếm để tránh cấp lại mã cũ hoặc trùng mã đang có.

Gọi `n` là tổng số đơn, `k` là số đơn của khách được tra và `m` là tổng số dòng thuốc trong các đơn của khách đó.

| Thao tác | Thời gian trung bình | Giải thích |
|---|---|---|
| Tìm tất cả đơn của một khách trong list chung | O(n) | Phải xét cả các đơn của khách khác. |
| Tra khóa trong `by_phone` | O(1) | Dùng số đã chuẩn hóa để truy cập trực tiếp list mã đơn. |
| `orders_of` | O(k) khi có đơn | Sao chép đúng k mã để người gọi không sửa nhầm list trong sổ. Bộ nhớ cho kết quả là O(k). |
| `top_medicine` | O(k + m) | Đọc k đơn của khách, cộng m dòng, rồi chọn mã có tổng cao nhất. |
| `cancel_order` | O(k) | Tra và xóa theo mã trong dict trung bình O(1), tìm và bỏ mã khỏi list của khách tốn tối đa O(k). |

Với 30.000 đơn và 3.000 lượt tra, cách duyệt list chung phải xét **90.000.000 đơn**. Trong kịch bản gốc, cách dùng dict cần 3.000 lượt tra khóa và sao chép tổng cộng **30.000 mã đơn**. Trên máy thử, trung vị của 5 lần chạy cả bước tạo đơn lẫn tra cứu là **0,208 giây**, dưới giới hạn 3 giây.
