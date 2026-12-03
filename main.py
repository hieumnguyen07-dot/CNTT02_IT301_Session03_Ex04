"""Chương trình menu dòng lệnh tiền điện tổ dân phố. Chạy: python main.py"""
from tien_dien import TIERS, make_customers, money, usage, bill, breakdown, total_bill, top_user, update_reading


def show_menu():
    print()
    print("===== EVN HÀ NỘI - TIỀN ĐIỆN TỔ DÂN PHỐ 12 =====")
    print("1. Xem tiền điện")
    print("2. Ghi chỉ số mới")
    print("3. Tổng tiền cả tổ")
    print("4. Hộ dùng nhiều điện nhất")
    print("5. Thoát")


def _find_customer(customers, code):
    target = code.strip().upper()
    for customer in customers:
        if customer[0].strip().upper() == target:
            return customer
    return None, target


def _print_all_customers(customers):
    for customer in customers:
        kwh = usage(customer)
        amount = bill(kwh, TIERS)
        print(f"{customer[0]} | {customer[1]} | {kwh} kWh | {money(amount)}")


def _print_breakdown_lines(items, index=0):
    if index >= len(items):
        return
    level, kwh_tier, amount = items[index]
    print(f"Bậc {level}: {kwh_tier} kWh = {money(amount)}")
    _print_breakdown_lines(items, index + 1)


def view_menu(customers):
    print("1. Tất cả các hộ  2. Chi tiết bậc của một hộ")
    try:
        sub_choice = input("Chọn cách xem: ").strip()
    except EOFError:
        return

    if sub_choice == "1":
        _print_all_customers(customers)
        return

    if sub_choice == "2":
        try:
            code = input("Mã khách hàng: ")
        except EOFError:
            return
        normalized_code = code.strip().upper()
        matched_customer = None
        for customer in customers:
            if customer[0].strip().upper() == normalized_code:
                matched_customer = customer
                break

        if matched_customer is None:
            print(f"Lỗi: Không có khách hàng {normalized_code}")
            return

        kwh = usage(matched_customer)
        if kwh == 0:
            print("Tháng này không dùng điện.")
        else:
            tier_details = breakdown(kwh, TIERS)
            _print_breakdown_lines(tier_details)
        return

    print("Lựa chọn không hợp lệ.")



def main():
    customers = make_customers()

    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except EOFError:
            break

        if choice == "1":
            view_menu(customers)
        elif choice == "2":
            try:
                code = input("Nhập mã khách hàng: ")
                reading_text = input("Nhập chỉ số mới: ")
            except EOFError:
                break

            try:
                updated_customer = update_reading(customers, code, reading_text)
                kwh = usage(updated_customer)
                amount = bill(kwh, TIERS)
                print(f"Đã ghi {updated_customer[0]}: {kwh} kWh, {money(amount)}.")
            except ValueError as err:
                print(f"Lỗi: {err}")
        elif choice == "3":
            total = total_bill(customers, TIERS)
            print(f"Tổng tiền điện cả tổ: {money(total)}")
        elif choice == "4":
            best_customer = top_user(customers)
            if best_customer is not None:
                print(f"Dùng nhiều nhất: {best_customer[0]} - {best_customer[1]} ({usage(best_customer)} kWh)")
        elif choice == "5":
            print("Đã chốt sổ ghi điện. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
