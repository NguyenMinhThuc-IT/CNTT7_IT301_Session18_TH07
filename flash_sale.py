"""Hợp nhất đơn flash sale từ hai máy chủ của Shopee: hai giải pháp cùng kết quả, đổi giải pháp, đo so sánh."""
import random
import timeit


def make_servers():
    """Có sẵn. Dữ liệu mẫu: hai máy chủ, mỗi máy chủ là list (thời điểm, mã đơn, số lượng) đã xếp theo thời điểm."""
    server_a = [("10:00:01", "SP10001", 2), ("10:00:03", "SP10004", 1), ("10:00:03", "SP10005", 3), ("10:00:07", "SP10008", 1)]
    server_b = [("10:00:02", "SP10002", 1), ("10:00:03", "SP10003", 2), ("10:00:05", "SP10006", 2), ("10:00:06", "SP10007", 1)]
    return server_a, server_b


def _merge_sorted_with_count(left, right):
    """Trộn hai list đã xếp tăng theo thời điểm (cột 0); trả (list mới, số phép so sánh)."""
    result = []
    comparisons = 0
    i = 0
    j = 0
    len_left = len(left)
    len_right = len(right)

    while i < len_left and j < len_right:
        comparisons += 1
        # Dùng <= để khi cùng thời điểm luôn ưu tiên phần tử bên trái (máy chủ A)
        if left[i][0] <= right[j][0]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    while i < len_left:
        result.append(left[i])
        i += 1
    while j < len_right:
        result.append(right[j])
        j += 1

    return result, comparisons


def _merge_sort_with_count(items):
    """Merge sort tự viết theo thời điểm; trả (list mới, tổng số phép so sánh)."""
    n = len(items)
    if n <= 1:
        return list(items), 0

    mid = n // 2
    left, c_left = _merge_sort_with_count(items[:mid])
    right, c_right = _merge_sort_with_count(items[mid:])
    merged, c_merge = _merge_sorted_with_count(left, right)
    return merged, c_left + c_right + c_merge


def merge_v1(server_a, server_b):
    """Giải pháp 1: nối hai máy chủ (A trước) rồi Merge sort tự viết theo thời điểm; trả (list MỚI, số phép so sánh).

    Cùng thời điểm thì đơn của máy chủ A trước; không sửa hai máy chủ.
    """
    combined = list(server_a) + list(server_b)
    return _merge_sort_with_count(combined)


def merge_v2(server_a, server_b):
    """Giải pháp 2: cùng kết quả với merge_v1 nhưng chỉ đi qua hai máy chủ một lần (không xếp lại); trả (list MỚI, số phép so sánh)."""
    return _merge_sorted_with_count(server_a, server_b)


def choose(which):
    """Trả hàm hợp nhất của giải pháp which ("1" hoặc "2")."""
    choice = str(which).strip()
    if choice == "1":
        return merge_v1
    if choice == "2":
        return merge_v2
    raise ValueError("Giải pháp phải là 1 hoặc 2")


def allocate(merged, stock_text):
    """Phân bổ stock sản phẩm theo thứ tự đơn: mỗi đơn nhận min(số lượng, hàng còn lại); trả list (mã đơn, số nhận) của các đơn được giao."""
    raw = str(stock_text).strip()
    if not raw.isdigit():
        raise ValueError("Số hàng phải là số nguyên từ 1 đến 100000")
    remaining = int(raw)
    if not (1 <= remaining <= 100000):
        raise ValueError("Số hàng phải là số nguyên từ 1 đến 100000")

    delivered = []
    for _, code, quantity in merged:
        if remaining <= 0:
            break
        received = quantity if quantity <= remaining else remaining
        delivered.append((code, received))
        remaining -= received
    return delivered


def benchmark(sizes=(2000, 4000, 8000)):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2, so sánh giải pháp 1, so sánh giải pháp 2); hai máy chủ n/2 đơn, hạt giống 18."""
    results = []
    for n in sizes:
        rng = random.Random(18)
        half = n // 2
        server_a = make_fake_server(rng, half, "A")
        server_b = make_fake_server(rng, half, "B")

        _, c1 = merge_v1(server_a, server_b)
        _, c2 = merge_v2(server_a, server_b)

        t1 = timeit.timeit(lambda: merge_v1(server_a, server_b), number=1) * 1000
        t2 = timeit.timeit(lambda: merge_v2(server_a, server_b), number=1) * 1000
        results.append((n, round(t1, 1), round(t2, 1), c1, c2))
    return results


def make_fake_server(rng, count, prefix):
    """Có sẵn. Máy chủ giả: count đơn, thời điểm tăng dần (mỗi đơn cách đơn trước 0 đến 2 giây)."""
    second, out = 36000, []
    for k in range(count):
        second += rng.randint(0, 2)
        out.append(("%02d:%02d:%02d" % (second // 3600, second // 60 % 60, second % 60), prefix + "%06d" % k, rng.randint(1, 3)))
    return out