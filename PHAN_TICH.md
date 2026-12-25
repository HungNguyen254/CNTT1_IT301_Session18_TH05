# PHÂN TÍCH - Bài 5: Bộ lọc "Sắp xếp theo" nhiều tiêu chí (Tiki)

## 1. Input / Output / Luồng

### Chức năng 1 - Xem sản phẩm (thứ tự đăng bán)
- **Input:** Lựa chọn menu `1`.
- **Output:** Danh sách sản phẩm theo đúng thứ tự trong danh sách gốc (thứ tự đăng bán), mỗi dòng dạng `1. TK01 | Tai nghe Sony | 890k | 4.8 sao | 1200 đã bán`.
- **Bình thường:** In 6 sản phẩm mẫu theo đúng thứ tự ban đầu.
- **Bẫy:** Sau khi thực hiện sắp xếp (chức năng 2), chức năng 1 vẫn phải in theo thứ tự đăng bán gốc -> chứng tỏ hàm sắp xếp không được sửa list gốc.

### Chức năng 2 - Sắp xếp theo tiêu chí
- **Input:** Chuỗi tiêu chí cách nhau bởi dấu phẩy (ví dụ `Giá tăng, đánh giá giảm`).
- **Output:** Dòng `Sắp xếp theo: <tc1> > <tc2> ...` rồi danh sách đã xếp.
- **Bình thường:** `Giá tăng, đánh giá giảm` -> xếp giá tăng trước; nếu cùng giá thì đánh giá giảm.
- **Bẫy/ngoại lệ:**
  - Viết hoa, thừa khoảng trắng, dấu phẩy thừa: `  GiÁ  Tăng , đánh giá giảm, ` vẫn hợp lệ sau chuẩn hóa.
  - Tiêu chí không hợp lệ: báo `Lỗi: Tiêu chí không hợp lệ: <tc>`.
  - Tiêu chí lặp: báo `Lỗi: Tiêu chí bị lặp: <tc>`.
  - Mâu thuẫn (cùng trường, hai chiều): `giá tăng, giá giảm` -> `Lỗi: Tiêu chí mâu thuẫn: giá giảm` (theo tiêu chí gặp sau gây mâu thuẫn).
  - Chuỗi rỗng / chỉ dấu phẩy: `Lỗi: Cần ít nhất một tiêu chí`.
  - Kiểm tra theo **thứ tự xuất hiện** trong chuỗi (không kiểm tra loại lỗi khác trước).

### Chức năng 3 - Đăng bán sản phẩm
- **Input:** Tên, giá (nghìn đồng), đánh giá (X.Y), số đã bán.
- **Output:** `Đã đăng bán TKxx` và thêm vào cuối danh sách.
- **Bình thường:** Tên hợp lệ, giá 1-100000, đánh giá dạng `X.Y` 1.0-5.0, đã bán số nguyên không âm.
- **Bẫy/ngoại lệ (kiểm tra theo thứ tự):**
  - Tên trống: `Lỗi: Tên sản phẩm không được để trống`.
  - Giá sai (không phải số nguyên, ngoài 1-100000, dạng `1.5`): `Lỗi: Giá phải là số nguyên từ 1 đến 100000 (nghìn đồng)`.
  - Đánh giá sai (không đúng dạng `X.Y`, ngoài 1.0-5.0, `4`, `4.75`): `Lỗi: Đánh giá phải có dạng X.Y từ 1.0 đến 5.0`.
  - Đã bán sai (âm, không nguyên): `Lỗi: Số đã bán phải là số nguyên không âm`.

### Chức năng 4 - Thoát
- **Input:** `4`.
- **Output:** `Tạm biệt!` và kết thúc vòng lặp.

### Luồng chương trình (main)
1. Tạo danh sách `products = make_products()`.
2. Lặp vô hạn:
   - In menu.
   - Đọc lựa chọn.
   - `1`: in danh sách gốc.
   - `2`: in danh sách tiêu chí cho phép, đọc chuỗi, `parse_criteria` (có thể raise ValueError) -> `sort_products` -> in tiêu đề + kết quả.
   - `3`: đọc 4 trường, gọi `add_product` -> in mã.
   - `4`: in tạm biệt, `break`.
   - Khác: in thông báo lựa chọn không hợp lệ.
3. Mọi lỗi dữ liệu bắt `ValueError` và in `Lỗi: {message}`.

## 2. Xếp nhiều lượt & tính ổn định

### Vì sao phải xếp từ tiêu chí phụ nhất tới tiêu chí chính nhất?
`sorted()` của Python là **ổn định (stable)**: nếu hai phần tử có khóa bằng nhau, thứ tự tương đối ban đầu của chúng được giữ nguyên.

Do đó:
- Lượt xếp **sau** sẽ quyết định tiêu chí quan trọng hơn.
- Nhưng với những phần tử "hòa" theo tiêu chí của lượt sau, thứ tự tương đối do lượt trước tạo ra vẫn được giữ lại.
- Vì vậy để tiêu chí chính thắng cuối cùng, ta phải xếp nó ở **lượt cuối**. Tiêu chí phụ xếp trước, tiêu chí chính xếp sau.

Nếu xếp ngược (chính trước, phụ sau), lượt xếp phụ sẽ phá vỡ trật tự do tiêu chí chính tạo ra.

### Chạy tay: `giá tăng, đánh giá giảm` trên 6 sản phẩm

Dữ liệu ban đầu (thứ tự đăng bán):
1. TK01 Sony 890 4.8 1200
2. TK02 Anker 590 4.8 3500
3. TK03 Lock&Lock 350 4.6 3500
4. TK04 Logitech 590 4.7 2100
5. TK05 Akko 1290 4.8 900
6. TK06 Xiaomi 350 4.6 1500

Tiêu chí chính: `giá tăng` (ưu tiên 1). Tiêu chí phụ: `đánh giá giảm` (ưu tiên 2).
=> Xếp lượt 1 (phụ nhất): `đánh giá giảm`
=> Xếp lượt 2 (chính): `giá tăng`

**Lượt 1 - đánh giá giảm (key = -đánh giá):**
- 4.8: TK01, TK02, TK05 (giữ nguyên thứ tự tương đối vì ổn định)
- 4.7: TK04
- 4.6: TK03, TK06
Kết quả sau lượt 1: `TK01, TK02, TK05, TK04, TK03, TK06`

**Lượt 2 - giá tăng (key = giá), ổn định:**
- 350: TK03, TK06 (trong lượt 1 TK03 đứng trước TK06 -> giữ nguyên)
- 590: TK02, TK04 (trong lượt 1 TK02 đứng trước TK04 -> giữ nguyên)
- 890: TK01
- 1290: TK05
Kết quả cuối: `TK03, TK06, TK02, TK04, TK01, TK05`

Đúng yêu cầu. Nếu xếp giá trước rồi mới đánh giá, lượt đánh giá sẽ kéo TK01/TK02/TK05 (4.8) lên trước TK04 (4.7) và làm hỏng nhóm giá.

## 3. So với một lần `sorted` có khóa tuple

### Khi nào viết được khóa tuple?
Viết được khi có thể biểu diễn toàn bộ thứ tự ưu tiên bằng **một key duy nhất** trả về tuple:
```python
sorted(products, key=lambda p: (p[2], -p[3]))  # giá tăng, đánh giá giảm
```
Python so sánh tuple theo từ điển (phần tử 1 trước, hòa thì phần tử 2...). Cách này gọn, nhanh, rõ khi tiêu chí cố định.

### Vì sao bài này chọn nhiều lượt?
- Chuỗi tiêu chí là **động** do người dùng nhập, số lượng và tổ hợp tùy ý (1..5 tiêu chí).
- Dù vẫn có thể dựng tuple động, nhưng yêu cầu đề bài nhấn mạnh kỹ thuật "xếp nhiều lượt + tính ổn định của sorted" (Session 17) và cần giải thích được cơ chế.
- Nhiều lượt cũng tổng quát: mỗi tiêu chí chỉ cần (field, reverse), dễ mở rộng mà không phải ghép tuple phức tạp.
- Với tiêu chí chỉ tăng/giảm đơn giản thì cả hai cách đều làm được; bài này dùng nhiều lượt để đúng mục tiêu học.

### Big-O
- Có `c` tiêu chí, `n` sản phẩm.
- Mỗi lượt `sorted` là `O(n log n)` (Timsort).
- Tổng: `O(c * n log n)`.
- Bộ nhớ: `O(n)` cho list kết quả mỗi lượt (ta tạo list mới mỗi lượt).
- Với `c` nhỏ (tối đa 5) thì thực chất vẫn cùng bậc với 1 lần sort về độ lớn, chỉ khác hằng số `c`.

## 4. Lưu đồ `parse_criteria` (kiểm tra theo thứ tự xuất hiện)

```
Nhập text
  -> split theo dấu phẩy thành parts
  -> result = [], seen = set(), seen_fields = {}
  -> với mỗi part theo thứ tự:
       token = chuẩn hóa (strip, lower, gộp khoảng trắng)
       nếu token rỗng: bỏ qua (continue)
       nếu token không thuộc ALLOWED:
           raise "Tiêu chí không hợp lệ: <token>"
       nếu token đã có trong seen:
           raise "Tiêu chí bị lặp: <token>"
       field = trường của token (giá/đánh giá/đã bán/tên)
       nếu field đã có trong seen_fields:
           raise "Tiêu chí mâu thuẫn: <token>"
       thêm token vào seen, seen_fields, result
  -> nếu result rỗng:
       raise "Cần ít nhất một tiêu chí"
  -> return result
```

Điểm quan trọng: kiểm tra "không hợp lệ" -> "lặp" -> "mâu thuẫn" được thực hiện **ngay trên từng token theo thứ tự xuất hiện**, nên lỗi nào gặp trước sẽ báo trước (đúng với bẫy `x, giá tăng, giá giảm` -> báo `x` không hợp lệ).
