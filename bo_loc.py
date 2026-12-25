"""Bộ lọc "Sắp xếp theo" nhiều tiêu chí trên trang tìm kiếm của Tiki: xếp nhiều lượt nhờ tính ổn định của sorted."""

FIELDS = {"giá": 2, "đánh giá": 3, "đã bán": 4, "tên": 1}
ALLOWED = ("giá tăng", "giá giảm", "đánh giá giảm", "đã bán giảm", "tên tăng")

# Ánh xạ tiêu chí -> (chỉ số trường, đảo chiều?)
_CRITERIA_SPEC = {
    "giá tăng": (2, False),
    "giá giảm": (2, True),
    "đánh giá giảm": (3, True),
    "đã bán giảm": (4, True),
    "tên tăng": (1, False),
}
# Trường cơ sở của mỗi tiêu chí để phát hiện mâu thuẫn
_CRITERIA_FIELD = {
    "giá tăng": "giá",
    "giá giảm": "giá",
    "đánh giá giảm": "đánh giá",
    "đã bán giảm": "đã bán",
    "tên tăng": "tên",
}


def make_products():
    """Có sẵn. Dữ liệu mẫu: list [mã, tên, giá (nghìn đồng), đánh giá, đã bán] theo thứ tự đăng bán."""
    return [["TK01", "Tai nghe Sony", 890, 4.8, 1200], ["TK02", "Sạc dự phòng Anker", 590, 4.8, 3500],
            ["TK03", "Bình giữ nhiệt Lock&Lock", 350, 4.6, 3500], ["TK04", "Chuột Logitech", 590, 4.7, 2100],
            ["TK05", "Bàn phím Akko", 1290, 4.8, 900], ["TK06", "Đèn bàn Xiaomi", 350, 4.6, 1500]]


def _normalize_token(token):
    """Chuẩn hóa một token: bỏ khoảng trắng thừa, viết thường."""
    return " ".join(token.strip().lower().split())


def parse_criteria(text):
    """Tách chuỗi tiêu chí cách nhau bằng dấu phẩy (bỏ khoảng trắng, không phân biệt hoa thường, bỏ phần rỗng).

    Trả list tiêu chí theo thứ tự ưu tiên (đầu list là tiêu chí chính). Kiểm tra theo thứ tự xuất hiện:
    tiêu chí ngoài ALLOWED, tiêu chí lặp, hai chiều của cùng một trường (mâu thuẫn); cuối cùng list rỗng.
    """
    parts = text.split(",")
    result = []
    seen = set()
    seen_fields = {}
    for part in parts:
        token = _normalize_token(part)
        if token == "":
            # bỏ phần rỗng
            continue
        # kiểm tra hợp lệ
        if token not in _CRITERIA_SPEC:
            raise ValueError(f"Tiêu chí không hợp lệ: {token}")
        # kiểm tra lặp
        if token in seen:
            raise ValueError(f"Tiêu chí bị lặp: {token}")
        # kiểm tra mâu thuẫn (cùng trường, chiều khác)
        field = _CRITERIA_FIELD[token]
        if field in seen_fields:
            raise ValueError(f"Tiêu chí mâu thuẫn: {token}")
        seen.add(token)
        seen_fields[field] = token
        result.append(token)
    if not result:
        raise ValueError("Cần ít nhất một tiêu chí")
    return result


def sort_products(products, criteria):
    """List MỚI xếp theo criteria (list đã kiểm tra); bằng nhau ở mọi tiêu chí thì giữ thứ tự đăng bán.

    Xếp nhiều lượt bằng sorted, mỗi lượt một trường, từ tiêu chí phụ nhất tới tiêu chí chính; không sửa products.
    """
    result = list(products)
    # Xếp từ phụ nhất tới chính nhất => duyệt criteria theo thứ tự ngược
    for criterion in reversed(criteria):
        index, reverse = _CRITERIA_SPEC[criterion]
        result = sorted(result, key=lambda item, idx=index: item[idx], reverse=reverse)
    return result


def _parse_int_text(text, min_value=None, max_value=None):
    """Parse số nguyên từ chuỗi, chỉ chấp nhận dạng số nguyên thuần."""
    text = text.strip()
    if text == "":
        return None
    if text.startswith("-"):
        if len(text) == 1 or not text[1:].isdigit():
            return None
    else:
        if not text.isdigit():
            return None
    value = int(text)
    if min_value is not None and value < min_value:
        return None
    if max_value is not None and value > max_value:
        return None
    return value


def _parse_rating(text):
    """Đánh giá phải có dạng X.Y từ 1.0 đến 5.0."""
    text = text.strip()
    if len(text) != 3:
        return None
    if not (text[0].isdigit() and text[1] == "." and text[2].isdigit()):
        return None
    value = float(text)
    if value < 1.0 or value > 5.0:
        return None
    return value


def _next_code(products):
    """Sinh mã tiếp theo TK07, TK08, ..."""
    max_num = 0
    for item in products:
        code = item[0]
        if code.startswith("TK") and code[2:].isdigit():
            max_num = max(max_num, int(code[2:]))
    return "TK%02d" % (max_num + 1)


def add_product(products, name, price_text, rating_text, sold_text):
    """Thêm sản phẩm vào cuối với mã kế tiếp (TK07, TK08, ...); trả mã."""
    name = name.strip()
    if name == "":
        raise ValueError("Tên sản phẩm không được để trống")
    price = _parse_int_text(price_text, 1, 100000)
    if price is None:
        raise ValueError("Giá phải là số nguyên từ 1 đến 100000 (nghìn đồng)")
    rating = _parse_rating(rating_text)
    if rating is None:
        raise ValueError("Đánh giá phải có dạng X.Y từ 1.0 đến 5.0")
    sold = _parse_int_text(sold_text, 0, None)
    sold_raw = sold_text.strip()
    if sold is None or sold_raw.startswith("-") or not sold_raw.isdigit():
        raise ValueError("Số đã bán phải là số nguyên không âm")
    code = _next_code(products)
    products.append([code, name, price, rating, sold])
    return code
