"""Nghiệp vụ tính tiền điện bậc thang cho một tổ dân phố, Điện lực EVN Hà Nội.

Mỗi hộ là một list: [mã khách hàng, tên chủ hộ, chỉ số cũ, chỉ số mới] (kWh). Điện tiêu thụ = chỉ số mới - chỉ số cũ.
Bảng giá bậc thang (minh họa, chưa gồm VAT) là list các bộ (số kWh của bậc, đơn giá đồng/kWh); bậc cuối có số kWh None (không giới hạn).
Các hàm tính toán viết bằng ĐỆ QUY, không dùng vòng lặp.
"""

TIERS = [(50, 1893), (50, 1956), (100, 2271), (100, 2860), (100, 3197), (None, 3302)]
SAMPLE_CUSTOMERS = [
    ["PE001", "Nguyễn Văn Hòa", 1200, 1430],
    ["PE002", "Trần Thị Lan", 880, 920],
    ["PE003", "Lê Minh Tâm", 5040, 5440],
    ["PE004", "Đỗ Khánh Vy", 300, 300],
]


def make_customers():
    return [c[:] for c in SAMPLE_CUSTOMERS]


def money(amount):
    return f"{amount:,}".replace(",", ".") + "đ"


def usage(customer):
    return customer[3] - customer[2]


def bill(kwh, tiers):
    if kwh <= 0 or not tiers:
        return 0

    tier_cap, unit_price = tiers[0]
    if tier_cap is None or kwh <= tier_cap:
        return kwh * unit_price

    return tier_cap * unit_price + bill(kwh - tier_cap, tiers[1:])


def breakdown(kwh, tiers, level=1):
    if kwh <= 0 or not tiers:
        return []

    tier_cap, unit_price = tiers[0]
    if tier_cap is None or kwh <= tier_cap:
        return [(level, kwh, kwh * unit_price)]

    current_item = (level, tier_cap, tier_cap * unit_price)
    return [current_item] + breakdown(kwh - tier_cap, tiers[1:], level + 1)


def total_bill(customers, tiers):
    if not customers:
        return 0

    first_amount = bill(usage(customers[0]), tiers)
    return first_amount + total_bill(customers[1:], tiers)


def top_user(customers):
    if not customers:
        return None
    if len(customers) == 1:
        return customers[0]

    best_rest = top_user(customers[1:])
    if usage(customers[0]) >= usage(best_rest):
        return customers[0]
    return best_rest


def _find_customer_by_code(customers, normalized_code, index=0):
    if index >= len(customers):
        return None
    if customers[index][0].strip().upper() == normalized_code:
        return customers[index]
    return _find_customer_by_code(customers, normalized_code, index + 1)


def update_reading(customers, code, reading_text):
    normalized_code = code.strip().upper()
    customer = _find_customer_by_code(customers, normalized_code)
    if customer is None:
        raise ValueError(f"Không có khách hàng {normalized_code}")

    cleaned_reading = reading_text.strip()
    if not cleaned_reading.isdigit():
        raise ValueError("Chỉ số phải là số nguyên không âm")

    new_reading = int(cleaned_reading)
    old_reading = customer[2]
    if new_reading < old_reading:
        raise ValueError(f"Chỉ số mới không được nhỏ hơn chỉ số cũ ({old_reading})")

    customer[3] = new_reading
    return customer
