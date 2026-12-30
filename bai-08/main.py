from toc_do_boc_do import make_ships, hours_needed, check_hours, choose, add_ship, benchmark


def show_menu():
    print()
    print("===== GEMADEPT - TỐC ĐỘ BỐC DỠ NHỎ NHẤT =====")
    print("1. Xem hàng chờ cập bến")
    print("2. Thêm tàu")
    print("3. Chọn giải pháp")
    print("4. Tìm tốc độ nhỏ nhất")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    ships = make_ships()
    algo = "2"
    solver = choose(algo)
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-6): ").strip()
        try:
            if choice == "1":
                if not ships:
                    print("Chưa có tàu nào.")
                else:
                    for code, count in ships:
                        print(f"{code} | {count} container")
            elif choice == "2":
                code = input("Mã tàu: ")
                count_text = input("Số container: ")
                added = add_ship(ships, code, count_text)
                print(f"Đã thêm {added}")
            elif choice == "3":
                print("1. Thử lần lượt")
                print("2. Tìm nhị phân trên tốc độ")
                picked = input("Chọn giải pháp (1-2): ").strip()
                new_solver = choose(picked)
                algo = picked
                solver = new_solver
                print(f"Đang dùng giải pháp {algo}")
            elif choice == "4":
                hours = check_hours(input("Số giờ cho phép: "))
                speed, checks = solver(ships, hours)
                for code, count in ships:
                    ship_hours = (count + speed - 1) // speed
                    print(f"{code} | {count} container | {ship_hours} giờ")
                total = hours_needed(ships, speed)
                print(f"Tốc độ nhỏ nhất: {speed} container/giờ, tổng {total}/{hours} giờ")
                print(f"Giải pháp {algo}: {checks} lần kiểm tra")
            elif choice == "5":
                print("n | giải pháp 1 (ms) | giải pháp 2 (ms) | kiểm tra 1 | kiểm tra 2")
                for n, ms1, ms2, c1, c2 in benchmark():
                    print(f"{n} | {ms1:.1f} | {ms2:.1f} | {c1} | {c2}")
            elif choice == "6":
                print("Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")
        except ValueError as err:
            print(f"Lỗi: {err}")


if __name__ == "__main__":
    main()
