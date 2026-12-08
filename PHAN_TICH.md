# Phân tích và thiết kế: sao kê MB Bank

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1 (Xem sao kê gần nhất)** | `raw_k` (`str` chuyển thành `int > 0`). | Tối đa $k$ dòng (nếu $k > n$ in tất cả, mới nhất trước): `<mã> \| <nội dung> \| <+/-tiền>`. | - `k` không phải số nguyên dương: `Lỗi: Số giao dịch phải là số nguyên dương`<br>- Lịch sử rỗng: không in dòng giao dịch nào. |
| **2 (Ghi giao dịch)** | `content` (`str` khác rỗng sau `.strip()`), `amount_text` (`str` số nguyên khác `0`, có thể có `+`/`-`). | `Đã ghi <mã>: <+/-tiền>.` | - Nội dung trống hoặc chỉ khoảng trắng: `Lỗi: Nội dung không được để trống`<br>- Số tiền là `0`, `-0`, `1.5`, chữ, rỗng, chỉ dấu `-`: `Lỗi: Số tiền phải là số nguyên khác 0 (âm là tiền ra)` |
| **3 (Quan sát dung lượng list)** | `raw_n` (`str` số nguyên từ `1` đến `100`). | Bảng các mốc `(số phần tử, getsizeof)` mỗi khi dung lượng thay đổi. | `n` ngoài `1..100` hoặc không phải số nguyên: `Lỗi: Số phần tử phải là số nguyên từ 1 đến 100` |
| **4 (Đo bản cũ và bản mới)** | Không cần nhập thêm. | Bảng 3 dòng ứng với $n = 20.000, 40.000, 80.000$: `n \| insert(0) (ms) \| đọc từ cuối (ms)`. | Không có bẫy nhập liệu. |
| **5 (Thoát) & Menu chính** | `choice` (`str`: `"1"`..`"5"`). | Chọn `"5"`: `Cảm ơn quý khách đã sử dụng MB Bank!` và thoát. | Nhập ngoài `"1"`..`"5"`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Khởi tạo `txs = make_txs()` (5 giao dịch mẫu).
2. Vào vòng lặp `while True`:
   - In menu chính qua `show_menu()`.
   - Đọc `choice = input("Chọn chức năng (1-5): ").strip()`.
   - `choice == "1"`: gọi `_view_menu(txs)` — kiểm tra `k` nguyên dương, gọi `latest_first(txs, k)` và in từng dòng.
   - `choice == "2"`: gọi `_add_menu(txs)` — đọc `content`, `amount_text`, gọi `add_tx(...)`, bắt `ValueError` in `Lỗi: <thông báo>`.
   - `choice == "3"`: gọi `_capacity_menu()` — kiểm tra `n` trong `1..100`, gọi `capacity_steps(n)` và in các mốc đổi dung lượng.
   - `choice == "4"`: gọi `_benchmark_menu()` — chạy `benchmark((20000, 40000, 80000))` và in bảng thời gian.
   - `choice == "5"`: in `Cảm ơn quý khách đã sử dụng MB Bank!` và `break`.
   - Ngược lại: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

## 3. `insert(0)` và đọc từ cuối

- **Số phần tử bị dịch khi `statement_slow` dựng sao kê $n$ giao dịch**: Với mỗi giao dịch thứ $i$ ($i = 0, 1, \dots, n - 1$), `result.insert(0, tx)` phải dịch toàn bộ $i$ phần tử đang có trong `result` sang phải 1 ô. Tổng số tham chiếu bị dịch là:
  $$\sum_{i=0}^{n-1} i = \frac{n(n-1)}{2}$$
  (ví dụ với $n = 80.000$ là $3.199.960.000$ lần dịch!).
- **Big-O hai cách**:
  - `statement_slow` (`insert(0)`): thời gian $O(n^2)$, bộ nhớ phụ $O(n)$.
  - `latest_first` (đọc từ cuối + `append`): thời gian $O(n)$ (hoặc $O(\min(n, k))$ khi chỉ lấy $k$ giao dịch), bộ nhớ phụ $O(\min(n, k))$.

Phiên bản Python, máy đo: Python 3.14.2 (AMD64, Windows), đo qua `sao_ke.benchmark((20000, 40000, 80000), number=3)`:

| n | insert(0) (ms) | Đọc từ cuối (ms) |
|---|---|---|
| 20.000 | 37.24 | 0.42 |
| 40.000 | 145.61 (x3.9) | 0.91 (x2.2) |
| 80.000 | 577.56 (x4.0) | 2.53 (x2.8) |

Khi $n$ tăng gấp đôi, `insert(0)` tăng xấp xỉ **4 lần** (đặc trưng $O(n^2)$), còn đọc từ cuối + `append` tăng khoảng **2.2–2.8 lần** (tuyến tính $O(n)$) và nhanh hơn bản cũ hơn **220 lần** ở $n = 80.000$.

## 4. Mốc dung lượng list (`n = 40`)

Đo trực tiếp trên Python 3.14.2 (64-bit, mỗi con trỏ 8 byte) qua `capacity_steps(40)`:

| Số phần tử | `getsizeof` (byte) | Tăng thêm |
|---|---|---|
| 0 | 56 | — (header list rỗng) |
| 1 | 88 | +32 byte (+4 chỗ) |
| 5 | 120 | +32 byte (+4 chỗ $\rightarrow$ 8 chỗ) |
| 9 | 184 | +64 byte (+8 chỗ $\rightarrow$ 16 chỗ) |
| 17 | 248 | +64 byte (+8 chỗ $\rightarrow$ 24 chỗ) |
| 25 | 312 | +64 byte (+8 chỗ $\rightarrow$ 32 chỗ) |
| 33 | 376 | +64 byte (+8 chỗ $\rightarrow$ 40 chỗ) |

**Vì sao `append` tính trung bình vẫn nhanh:**
CPython không cấp phát thêm đúng 1 ô mỗi lần `append`, mà cấp phát dư theo công thức tăng trưởng (xấp xỉ $\text{new\_allocated} \approx n + (n \gg 3) + 6$, tương đương tăng theo tỷ lệ phần trăm kích thước hiện tại). Nhờ vậy, số lần phải cấp vùng nhớ mới và chép lại phần tử khi thêm $n$ phần tử chỉ vào khoảng $O(\log n)$, tổng chi phí sao chép trên $n$ lần `append` là $O(n)$, nên chi phí **trung bình (amortized)** cho mỗi lần `append` vẫn là **$O(1)$**.
