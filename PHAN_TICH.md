# Phân tích và thiết kế: phân trang kết quả tìm chuyến

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
| --- | --- | --- | --- |
| `page_count` | `total: int`, `size: int` | Số trang nguyên $\ge 0$ (`(total + size - 1) // size`) | `total == 0` trả về `0` |
| `get_page` | `trips: list[tuple]`, `criterion: str`, `page: int`, `size: int` | `list[str]` các dòng `"k. <mã> <giờ> <giá> nghìn, <ghế> ghế"` của trang `page` | `size` ngoài `[1, 50]` → `["Kích thước trang phải từ 1 đến 50"]`<br>`criterion` sai → `["Tiêu chí không hợp lệ: <tiêu chí>"]`<br>`trips` rỗng → `["Không có chuyến"]`<br>`page` ngoài `[1, total_pages]` → `["Trang <page> không tồn tại (có <total_pages> trang)"]` |

## 2. Công thức số trang và vị trí

* **Số trang (không dùng số thực):**

  $$
  \text{page\_count}(total, size) = \begin{cases} 0 & \text{nếu } total \le 0 \\ (total + size - 1) \mathbin{//} size & \text{nếu } total > 0 \end{cases}
  $$
* **Vị trí đầu và cuối trên mảng đã sắp xếp (chỉ số 0-based):**
  * $\text{start} = (page - 1) \times size$
  * $\text{end} = \min(\text{start} + size,\ total)$
  * Số thứ tự hiển thị cho phần tử thứ `idx` là `idx + 1`.
* **Kiểm tra công thức với `size = 3`:**

| `total` | `(total + 2) // 3` | Số trang | Trang cuối (`start`, `end`) |
| --- | --- | --- | --- |
| 0 | 0 | 0 | không có |
| 1 | 1 | 1 | `(0, 1)` → 1 dòng (`1.`) |
| 3 | 1 | 1 | `(0, 3)` → 3 dòng (`1..3`) |
| 4 | 2 | 2 | `(3, 4)` → 1 dòng (`4.`) |
| 7 | 3 | 3 | `(6, 7)` → 1 dòng (`7.`) |

## 3. Giải thuật `get_page` và lưu đồ

* **B1:** Nếu `size < 1` hoặc `size > 50` (hoặc không phải `int`), trả về `["Kích thước trang phải từ 1 đến 50"]`.
* **B2:** Chuẩn hóa `criterion` bằng `normalize()`. Nếu không nằm trong `KEYS`, trả về `["Tiêu chí không hợp lệ: ..."]`.
* **B3:** Nếu `len(trips) == 0`, trả về `["Không có chuyến"]`.
* **B4:** Tính `total_pages = page_count(len(trips), size)`. Nếu `page < 1` hoặc `page > total_pages`, trả về `["Trang <page> không tồn tại (có <total_pages> trang)"]`.
* **B5:** Gọi `sorted(trips, key=KEYS[norm_criterion])` để tạo danh sách mới đã sắp xếp ổn định, không sửa `trips`.
* **B6:** Cắt đoạn `[start, end)` với `start = (page - 1) * size`, `end = min(start + size, total)` và định dạng từng dòng kèm số thứ tự `idx + 1`.

```plaintext
Bắt đầu -> [B1: Kiểm tra size 1..50] --Sai--> Trả lỗi kích thước
                     | Đúng
           [B2: Kiểm tra criterion]  --Sai--> Trả lỗi tiêu chí
                     | Đúng
           [B3: Kiểm tra trips rỗng] --Đúng-> Trả "Không có chuyến"
                     | Sai
           [B4: Kiểm tra page 1..P]  --Sai--> Trả lỗi số trang
                     | Đúng
           [B5: sorted(trips, key=...)]
                     |
           [B6: Cắt [start, end) & định dạng] -> Trả list kết quả
```

## 4. Vì sao cần cách xếp ổn định

Khi thuật toán sắp xếp **không ổn định**, các chuyến có cùng giá (cùng khóa) có thể bị đổi chỗ tùy ý giữa hai lần gọi hàm.

* **Ví dụ:** Có 3 chuyến cùng giá 250 nghìn: `[A, B, C]`, kích thước trang `size = 2`.
  * Lần gọi lấy **trang 1**: thuật toán trả về `[A, B, C]` → trang 1 hiển thị `A, B`.
  * Lần gọi lấy **trang 2**: thuật toán đổi chỗ thành `[C, A, B]` → trang 2 hiển thị `B`.
  * **Hệ quả:** `B` xuất hiện ở **cả trang 1 lẫn trang 2**, còn `C` **biến mất** khỏi mọi trang.
* Dùng `sorted()` (Timsort, ổn định) đảm bảo thứ tự tương đối của các chuyến cùng khóa luôn giống thứ tự mở bán ban đầu ở mọi lần gọi.

## 5. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
| --- | --- | --- |
| `get_page(trips, "Giá tăng", 1, 3)` | 3 dòng: `1. FT101`, `2. FT103`, `3. FT112` (cùng 250, đúng thứ tự mở bán) | Đúng như mong đợi |
| `get_page(trips, "Giá tăng", 3, 3)` | 1 dòng: `7. FT102 07:00 310 nghìn, 20 ghế` | Đúng như mong đợi |
| `get_page(trips, "giá tăng", 4, 3)` | `['Trang 4 không tồn tại (có 3 trang)']` | Đúng như mong đợi |
| `get_page(trips, "giá tăng", 0, 3)` | `['Trang 0 không tồn tại (có 3 trang)']` | Đúng như mong đợi |
| `get_page([], "rẻ nhất", 1, 5)` | `['Tiêu chí không hợp lệ: rẻ nhất']` | Đúng như mong đợi |
| `get_page([], "giờ sớm", 1, 0)` | `['Kích thước trang phải từ 1 đến 50']` | Đúng như mong đợi |
| `get_page([], "giờ sớm", 1, 5)` | `['Không có chuyến']` | Đúng như mong đợi |
| `get_page(trips, "  GIÁ TĂNG  ", 1, 3)` | Giống `"giá tăng"`, `trips` gốc giữ nguyên thứ tự | Đúng như mong đợi |

## 6. Độ phức tạp

* **Một lần gọi `get_page(trips, criterion, page, size)`** với $n$ chuyến và kích thước trang $s$:
  * Thời gian: **$O(n \log n)$** (chủ yếu do bước `sorted()`), cộng thêm $O(s)$ để định dạng các dòng của trang.
  * Bộ nhớ phụ: **$O(n)$** cho list mới do `sorted()` tạo ra.
* **Khi khách đọc liên tiếp $p$ trang:**
  * Tổng chi phí là **$O(p \cdot n \log n)$** vì mỗi lần lật trang lại sắp xếp toàn bộ $n$ chuyến.
  * **Cách giảm:** Sắp xếp danh sách chuyến **một lần duy nhất** theo từng tiêu chí (hoặc lưu cache kết quả đã sắp xếp); các lần lật trang sau chỉ cần cắt `[start, end)` với chi phí $O(s)$ mỗi trang.