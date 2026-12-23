"""Chương trình menu dòng lệnh hợp nhất đơn flash sale Shopee. Chạy: python main.py"""
from Session20.solution07.flash_sale import make_servers, choose, allocate, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== SHOPEE - FLASH SALE 10:00 =====")
    print("1. Xem đơn của hai máy chủ")
    print("2. Chọn giải pháp hợp nhất")
    print("3. Xem danh sách đơn hợp nhất")
    print("4. Phân bổ hàng")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def show_orders(rows):
    """Có sẵn. In từng dòng "1. 10:00:01 | SP10001 | 2 sp"."""
    for k, (time, code, quantity) in enumerate(rows, 1):
        print("%d. %s | %s | %d sp" % (k, time, code, quantity))


def main():
    """Vòng lặp menu; bắt đầu với giải pháp 2; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    server_a, server_b = make_servers()
    solution_id = "2"
    merge_func = choose(solution_id)

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-6): ").strip()

        match choice:
            case "1":
                print("Máy chủ A:")
                show_orders(server_a)
                print("Máy chủ B:")
                show_orders(server_b)

            case "2":
                print("1. Nối rồi Merge sort")
                print("2. Trộn hai danh sách đã xếp")
                sub = input("Chọn giải pháp (1-2): ").strip()
                try:
                    merge_func = choose(sub)
                    solution_id = sub
                    print(f"Đang dùng giải pháp {solution_id}")
                except ValueError as error:
                    print(f"Lỗi: {error}")

            case "3":
                merged, comparisons = merge_func(server_a, server_b)
                show_orders(merged)
                print(f"Giải pháp {solution_id}: {len(merged)} đơn, {comparisons} phép so sánh")

            case "4":
                stock_text = input("Nhập số hàng trong kho: ")
                try:
                    merged, _ = merge_func(server_a, server_b)
                    delivered = allocate(merged, stock_text)
                    for code, received in delivered:
                        print(f"{code} nhận {received} sp")
                    print(f"Giao cho {len(delivered)} đơn")
                except ValueError as error:
                    print(f"Lỗi: {error}")

            case "5":
                rows = benchmark()
                print("n | giải pháp 1 (ms) | giải pháp 2 (ms) | so sánh 1 | so sánh 2")
                for n, ms1, ms2, c1, c2 in rows:
                    print(f"{n} | {ms1} | {ms2} | {c1} | {c2}")

            case "6":
                print("Tạm biệt!")
                break

            case _:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()