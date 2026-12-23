# Phân tích và thiết kế: hợp nhất đơn flash sale Shopee

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem đơn hai máy chủ** | Chọn `"1"` (`str`). | In danh sách `Máy chủ A:` và `Máy chủ B:` qua `show_orders()`. | Không sửa dữ liệu gốc (**Bẫy 3**). |
| **2. Chọn giải pháp** | Chọn `"2"`, nhập `"1"` hoặc `"2"` (`str`). | `Đang dùng giải pháp <1/2>`. | Nhập sai: `Lỗi: Giải pháp phải là 1 hoặc 2`. |
| **3. Xem đơn hợp nhất** | Chọn `"3"` (`str`). | Danh sách đơn đã hợp nhất và `Giải pháp <g>: <n> đơn, <c> phép so sánh`. | **Bẫy 1:** `10:00:03` đơn của A trước B. **Bẫy 2:** 2 giải pháp cùng kết quả. **Bẫy 3:** trả list mới kể cả khi 1 máy chủ rỗng. |
| **4. Phân bổ hàng** | Chọn `"4"`, nhập số hàng (`str`). | Từng dòng `<mã> nhận <k> sp` và `Giao cho <n> đơn`. | **Bẫy 4:** hết hàng giữa đơn thì nhận phần còn lại, các đơn sau bỏ qua. Sai số: `Lỗi: Số hàng phải là số nguyên từ 1 đến 100000`. |
| **5. Đo so sánh** | Chọn `"5"` (`str`). | Bảng 5 cột `n \| giải pháp 1 (ms) \| giải pháp 2 (ms) \| so sánh 1 \| so sánh 2` (`n = 2000, 4000, 8000`). | **Bẫy 5:** GP2 hợp nhất `200.000` đơn xong `< 2 giây`. |
| **6. Thoát & Menu sai** | Chọn `"6"` hoặc chuỗi ngoài `1..6`. | `Tạm biệt!` và thoát vòng lặp. | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.`. |

## 2. Luồng chương trình

1. Khởi tạo `server_a, server_b = make_servers()`, mặc định `solution_id = "2"`, `merge_func = choose("2")`.
2. Vòng lặp `while True`: in menu, đọc `choice`, rẽ nhánh bằng `match choice:`:
   - `case "1":` in đơn của máy chủ A và máy chủ B.
   - `case "2":` in menu phụ 1–2, gọi `choose(sub)` trong `try...except ValueError`.
   - `case "3":` gọi `merge_func(server_a, server_b)`, in danh sách và số phép so sánh.
   - `case "4":` đọc số hàng, gọi `allocate(merged, stock_text)` trong `try...except ValueError`.
   - `case "5":` gọi `benchmark()` và in bảng 5 cột.
   - `case "6":` in `Tạm biệt!` rồi `break`.
   - `case _:` in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.`.

## 3. Hai giải pháp: ý tưởng, hình, mã giả

- **Giải pháp 1 (`merge_v1` — Nối rồi Merge sort):**
  Nối `server_a + server_b` thành một danh sách chung, sau đó chạy Merge sort tự viết để sắp xếp lại theo thời điểm.
  ```text
  HÀM merge_v1(A, B):
      combined = A + B
      trả về merge_sort_with_count(combined)
  ```

- **Giải pháp 2 (`merge_v2` — Trộn hai danh sách đã xếp):**
  Vì `A` và `B` đã được xếp sẵn theo thời điểm, chỉ cần dùng 2 con trỏ `i, j` đi qua `A` và `B` **đúng 1 lượt** để trộn vào danh sách mới.
  ```text
  HÀM merge_v2(A, B):
      i = 0; j = 0; result = []; count = 0
      trong khi i < len(A) và j < len(B):
          count += 1
          nếu A[i].time <= B[j].time: thêm A[i], i += 1
          ngược lại: thêm B[j], j += 1
      nối phần còn lại của A hoặc B vào result
      trả về (result, count)
  ```

- **Hình hợp nhất 8 đơn mẫu:**
  ```text
  A: [10:00:01(SP10001), 10:00:03(SP10004), 10:00:03(SP10005), 10:00:07(SP10008)]
  B: [10:00:02(SP10002), 10:00:03(SP10003), 10:00:05(SP10006), 10:00:06(SP10007)]
  -> Kết quả: SP10001, SP10002, SP10004, SP10005, SP10003, SP10006, SP10007, SP10008
  ```

## 4. Số phép so sánh; tính ổn định của giải pháp 1

- **Trên 8 đơn mẫu:**
  - **Giải pháp 1 (`merge_v1`):** `15` phép so sánh (chia đôi đến từng phần tử rồi trộn lại qua $\log_2 8 = 3$ tầng).
  - **Giải pháp 2 (`merge_v2`):** `7` phép so sánh (khi `SP10007` của `B` vào, `B` hết trước nên `SP10008` của `A` được chép thẳng không cần so sánh nữa).
- **Tổng quát theo `n` đơn (`n/2` mỗi máy chủ):**
  - Giải pháp 1: **$O(n \log n)$** phép so sánh.
  - Giải pháp 2: tối đa **`n - 1`** phép so sánh (**$O(n)$**).
- **Vì sao giải pháp 1 vẫn giữ `A` trước `B` khi cùng thời điểm?**
  Do nối `server_a` **trước** `server_b`, và trong hàm trộn của Merge sort ta dùng dấu **`<=`** (`left[i][0] <= right[j][0]`). Vì Merge sort ổn định nên mọi đơn cùng `10:00:03` của `A` (`SP10004`, `SP10005`) luôn đứng trước đơn của `B` (`SP10003`).

## 5. So sánh 5 tiêu chí và số đo

| Tiêu chí | Giải pháp 1 (`merge_v1`) | Giải pháp 2 (`merge_v2`) |
|---|---|---|
| **Tốc độ** | $O(n \log n)$ (chậm hơn nhiều khi `n` lớn). | **$O(n)$** (nhanh hơn rõ rệt, chỉ đi 1 lượt). |
| **Bộ nhớ phụ** | $O(n)$ (tạo thêm nhiều list con khi chia đệ quy). | $O(n)$ (chỉ cấp phát đúng 1 list kết quả). |
| **Độ dễ đọc** | Cần cả đệ quy chia và hàm trộn. | Ngắn gọn, trực quan, chỉ 1 vòng lặp `while`. |
| **Dễ bảo trì** | Dài hơn, nhiều lời gọi hàm. | Rất dễ đọc và bảo trì. |
| **Phù hợp bối cảnh** | Lãng phí vì dữ liệu đã xếp sẵn. | Tối ưu cho flash sale hàng trăm nghìn đơn. |

Số đo tham khảo (Python `3.13.18`, máy soạn đề):
- `n = 2000`: `2.1 ms` (`11795` so sánh) vs `0.2 ms` (`1931` so sánh)
- `n = 4000`: `4.2 ms` (`25699` so sánh) vs `0.4 ms` (`3971` so sánh)
- `n = 8000`: `9.8 ms` (`55451` so sánh) vs `0.9 ms` (`7995` so sánh)

## 6. Lựa chọn

- **Chọn Giải pháp 2 (`merge_v2`)** vì hai máy chủ luôn ghi đơn theo thứ tự thời gian tăng dần; trộn một lượt chỉ tốn $O(n)$ thời gian, ít phép so sánh hơn nhiều và xử lý gọn `200.000` đơn dưới `2 giây`.
- **Khi nào Giải pháp 1 vẫn cần?** Khi một trong hai (hoặc cả hai) máy chủ gửi danh sách đơn **chưa được sắp xếp** theo thời điểm (ví dụ do đồng bộ trễ hoặc ghép log từ nhiều luồng không đồng bộ).