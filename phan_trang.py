"""Phân trang kết quả tìm chuyến của FUTA."""

KEYS = {"giá tăng": lambda t: t[2], "giờ sớm": lambda t: t[1], "nhiều ghế trống": lambda t: -t[3]}

def normalize(text):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ thường."""
    return text.strip().lower()


def page_count(total, size):
    """Số trang cần để hiện total chuyến, mỗi trang size chuyến (total = 0 thì 0 trang)."""
    if total <= 0:
        return 0
    # Công thức làm tròn lên không dùng số thực: (total + size - 1) // size
    return (total + size - 1) // size


def get_page(trips, criterion, page, size):
    """List dòng "k. FT101 05:30 250 nghìn, 12 ghế" của trang page (đếm từ 1), hoặc list một dòng thông báo."""
    # B1: Kiểm tra kích thước trang (1 đến 50)
    if not isinstance(size, int) or isinstance(size, bool) or not (1 <= size <= 50):
        return ["Kích thước trang phải từ 1 đến 50"]

    # B2: Chuẩn hóa và kiểm tra tiêu chí sắp xếp
    norm_criterion = normalize(criterion)
    if norm_criterion not in KEYS:
        return [f"Tiêu chí không hợp lệ: {norm_criterion}"]

    # B3: Kiểm tra danh sách chuyến rỗng
    if not trips:
        return ["Không có chuyến"]

    # B4: Tính tổng số trang và kiểm tra số trang hợp lệ
    total_pages = page_count(len(trips), size)
    if not isinstance(page, int) or isinstance(page, bool) or not (1 <= page <= total_pages):
        return [f"Trang {page} không tồn tại (có {total_pages} trang)"]

    # B5: Sắp xếp ổn định bằng sorted() để tạo list mới, giữ nguyên thứ tự mở bán khi bằng nhau
    sorted_trips = sorted(trips, key=KEYS[norm_criterion])

    # B6: Tính chỉ số đầu (start) và cuối (end) cho trang hiện tại (đánh chỉ số từ 0)
    start = (page - 1) * size
    end = min(start + size, len(sorted_trips))

    # B7: Định dạng từng dòng kèm số thứ tự tính trên toàn bảng (đếm từ 1)
    lines = []
    for idx in range(start, end):
        code, dep_time, price, seats = sorted_trips[idx]
        lines.append(f"{idx + 1}. {code} {dep_time} {price} nghìn, {seats} ghế")
    return lines


if __name__ == "__main__":
    trips = [("FT105", "13:00", 290, 5), ("FT101", "05:30", 250, 12), ("FT108", "06:30", 290, 12),
             ("FT103", "09:15", 250, 0), ("FT102", "07:00", 310, 20), ("FT110", "10:00", 275, 12),
             ("FT112", "22:00", 250, 8)]
    for page in (1, 2, 3):
        print("Trang", page, "|", " | ".join(get_page(trips, "Giá tăng", page, 3)))
    print(" | ".join(get_page(trips, "nhiều ghế trống", 1, 4)))
    print(get_page(trips, "giá tăng", 4, 3), get_page(trips, "giá tăng", 1, 0))
    print(get_page([], "giờ sớm", 1, 5), get_page(trips, "rẻ nhất", 1, 5))
