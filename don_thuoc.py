"""Gom đơn thuốc theo khách cho Nhà thuốc An Khang: tạo đơn, tra đơn của khách, thuốc mua nhiều nhất, hủy đơn."""


def make_book():
    """Có sẵn. Sổ đơn mẫu: 3 đơn của 2 khách."""
    book = {"orders": {}, "by_phone": {}, "next": 1}
    for phone, items in (("0912345678", "PARA x2, VITC x1"), ("0987654321", "AMOX x1"), ("0912345678", "VITC x3")):
        add_order(book, phone, items)
    return book


def _normalize_phone(text):
    """Bỏ khoảng trắng và kiểm tra số điện thoại trước khi dùng làm khóa."""
    phone = "".join(text.split())
    if (len(phone) != 10 or not phone.startswith("0")
            or not phone.isascii() or not phone.isdigit()):
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")
    return phone


def parse_items(text):
    """List (mã thuốc, số lượng) từ chuỗi kiểu "PARA x2, VITC x1"."""
    items = []
    seen = set()
    for part in text.split(","):
        part = part.strip()
        error = f"Dòng thuốc sai dạng: {part}"
        fields = part.split()
        if len(fields) != 2:
            raise ValueError(error)

        code, quantity = fields
        if not (2 <= len(code) <= 8 and code.isascii() and code.isalnum()):
            raise ValueError(error)

        # Tách x từ trường số lượng để không cắt nhầm chữ X trong mã.
        digits = quantity[1:]
        if quantity[0] not in "xX" or not digits.isascii() or not digits.isdigit():
            raise ValueError(error)
        try:
            count = int(digits)
        except ValueError:
            raise ValueError(error) from None
        if not 1 <= count <= 10:
            raise ValueError(error)

        code = code.upper()
        if code in seen:
            raise ValueError(f"Thuốc lặp trong đơn: {code}")
        seen.add(code)
        items.append((code, count))
    return items


def add_order(book, phone_text, items_text):
    """Tạo đơn mới; trả mã đơn DTxxxx."""
    phone = _normalize_phone(phone_text)
    items = parse_items(items_text)

    # Chỉ cấp mã và cập nhật hai dict khi toàn bộ đơn đã hợp lệ.
    order_id = f"DT{book['next']:04d}"
    book["orders"][order_id] = (phone, items)
    book["by_phone"].setdefault(phone, []).append(order_id)
    book["next"] += 1
    return order_id


def orders_of(book, phone_text):
    """List mã đơn của khách theo thứ tự tạo."""
    phone = _normalize_phone(phone_text)
    order_ids = book["by_phone"].get(phone)
    if not order_ids:
        raise ValueError(f"Khách {phone} chưa có đơn")
    # Trả bản sao để thao tác trên kết quả không làm thay đổi sổ đơn.
    return order_ids.copy()


def top_medicine(book, phone_text):
    """(mã thuốc, tổng số lượng) khách mua nhiều nhất; bằng nhau thì thuốc xuất hiện trước."""
    totals = {}
    for order_id in orders_of(book, phone_text):
        _, items = book["orders"][order_id]
        for code, count in items:
            totals[code] = totals.get(code, 0) + count

    # Dict giữ thứ tự gặp mã lần đầu. max giữ mã đầu tiên khi bằng tổng.
    winner = max(totals, key=totals.get)
    return winner, totals[winner]


def cancel_order(book, order_text):
    """Hủy đơn; trả số điện thoại của đơn."""
    order_id = order_text.strip().upper()
    if order_id not in book["orders"]:
        raise ValueError(f"Không có đơn {order_id}")

    phone, _ = book["orders"].pop(order_id)
    order_ids = book["by_phone"][phone]
    order_ids.remove(order_id)
    if not order_ids:
        del book["by_phone"][phone]
    return phone
