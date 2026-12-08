"""Chương trình menu dòng lệnh sao kê MB Bank. Chạy: python main.py"""
from sao_ke import make_txs, money, add_tx, latest_first, capacity_steps, benchmark

SIZES = (20000, 40000, 80000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== MB BANK - SAO KÊ TÀI KHOẢN =====")
    print("1. Xem sao kê gần nhất")
    print("2. Ghi giao dịch")
    print("3. Quan sát dung lượng list")
    print("4. Đo bản cũ và bản mới")
    print("5. Thoát")


def _view_menu(txs):
    """Chức năng 1: xem k giao dịch gần nhất (mới nhất trước)."""
    raw_k = input("Số giao dịch: ").strip()
    if not (raw_k.isascii() and raw_k.isdigit()) or int(raw_k) <= 0:
        print("Lỗi: Số giao dịch phải là số nguyên dương")
        return

    for code, content, amount in latest_first(txs, int(raw_k)):
        print(f"{code} | {content} | {money(amount)}")


def _add_menu(txs):
    """Chức năng 2: ghi giao dịch mới vào cuối lịch sử."""
    content = input("Nội dung: ")
    amount_text = input("Số tiền (âm là tiền ra): ")
    try:
        tx = add_tx(txs, content, amount_text)
        print(f"Đã ghi {tx[0]}: {money(tx[2])}.")
    except ValueError as err:
        print(f"Lỗi: {err}")


def _capacity_menu():
    """Chức năng 3: quan sát các mốc đổi dung lượng list với n từ 1 đến 100."""
    raw_n = input("Số phần tử (1-100): ").strip()
    if not (raw_n.isascii() and raw_n.isdigit()):
        print("Lỗi: Số phần tử phải là số nguyên từ 1 đến 100")
        return
    n = int(raw_n)
    if n < 1 or n > 100:
        print("Lỗi: Số phần tử phải là số nguyên từ 1 đến 100")
        return

    print("số phần tử | getsizeof (byte)")
    for count, mem_bytes in capacity_steps(n):
        print(f"{count} | {mem_bytes}")


def _benchmark_menu():
    """Chức năng 4: đo thời gian statement_slow và latest_first."""
    rows = benchmark(SIZES)
    print("n | insert(0) (ms) | đọc từ cuối (ms)")
    for n, old_ms, new_ms in rows:
        print(f"{n} | {old_ms:.1f} | {new_ms:.2f}")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    txs = make_txs()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            _view_menu(txs)
        elif choice == "2":
            _add_menu(txs)
        elif choice == "3":
            _capacity_menu()
        elif choice == "4":
            _benchmark_menu()
        elif choice == "5":
            print("Cảm ơn quý khách đã sử dụng MB Bank!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
