# Phân tích và thiết kế: EVN Neighborhood Billing CLI (Tổ dân phố 12)

## 1. Input / Output của từng chức năng

Bảng giá bậc thang sử dụng (TIERS):
- Bậc 1: 50 kWh đầu × 1.893đ/kWh
- Bậc 2: 50 kWh tiếp × 1.956đ/kWh
- Bậc 3: 100 kWh tiếp × 2.271đ/kWh
- Bậc 4: 100 kWh tiếp × 2.860đ/kWh
- Bậc 5: 100 kWh tiếp × 3.197đ/kWh
- Bậc 6: Trên 400 kWh (None) × 3.302đ/kWh

| Chức năng | Input (kiểu / thao tác) | Output trường hợp thường | Output trong các bẫy (Edge Cases) |
|---|---|---|---|
| **Chức năng 1.1: Xem tất cả các hộ** | Chọn 1 ở menu chính, sau đó chọn 1 ở menu phụ | In từng dòng theo định dạng: <mã> \| <tên> \| <kWh> kWh \| <tiền> (ví dụ PE001 \| Nguyễn Văn Hòa \| 230 kWh \| 505.350đ) | - Chọn sai ở menu phụ: in Lựa chọn không hợp lệ. và hỏi lại menu phụ.<br>- Hộ 0 kWh (PE004): in PE004 \| Đỗ Khánh Vy \| 0 kWh \| 0đ. |
| **Chức năng 1.2: Chi tiết bậc của một hộ** | Chọn 1 ở menu chính, chọn 2 ở menu phụ, nhập mã khách hàng (str, không phân biệt hoa/thường, có thể có khoảng trắng) | Với mỗi bậc có tiêu thụ (kWh > 0), in Bậc <i>: <kWh> kWh = <tiền> (từ bậc 1 trở đi) | - 0 kWh: in Tháng này không dùng điện.<br>- Mã không tồn tại: in Lỗi: Không có khách hàng <MÃ>.<br>- Ranh giới bậc: 50 kWh chỉ có Bậc 1; 51 kWh có Bậc 1 (50 kWh) và Bậc 2 (1 kWh); > 400 kWh dùng Bậc 6. |
| **Chức năng 2: Ghi chỉ số mới** | Chọn 2 ở menu chính, nhập mã khách hàng (str) và chỉ số mới (str đại diện số nguyên không âm) | Cập nhật chỉ số mới của hộ và in: Đã ghi <mã>: <kWh> kWh, <tiền>. | - Mã không có: Lỗi: Không có khách hàng <MÃ><br>- Không phải số nguyên không âm (ví dụ 1o0, -5, chữ): Lỗi: Chỉ số phải là số nguyên không âm<br>- Chỉ số mới nhỏ hơn chỉ số cũ: Lỗi: Chỉ số mới không được nhỏ hơn chỉ số cũ (<cũ>)<br>- Mọi lỗi đều giữ nguyên dữ liệu cũ. |
| **Chức năng 3: Tổng tiền cả tổ** | Chọn 3 ở menu chính | In Tổng tiền điện cả tổ: <tiền> (cộng đệ quy tiền điện tất cả các hộ, không đổi dữ liệu) | - Danh sách hộ rỗng: tổng tiền là 0đ. |
| **Chức năng 4: Hộ dùng nhiều điện nhất** | Chọn 4 ở menu chính | In Dùng nhiều nhất: <mã> - <tên> (<kWh> kWh) (bằng nhau lấy hộ đứng trước, không dùng max()) | - Danh sách rỗng (top_user([]) trả về None): xử lý an toàn không sập chương trình. |
| **Chức năng 5: Thoát** | Chọn 5 ở menu chính | In Đã chốt sổ ghi điện. Tạm biệt! và kết thúc chương trình | - Nhập sai lựa chọn ở menu chính: in Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5. và hỏi lại menu chính. |

---

## 2. Luồng chương trình

1. Khởi tạo danh sách khách hàng bằng customers = make_customers().
2. Vào vòng lặp chính (main()):
   - Gọi show_menu() để in menu chính (1..5).
   - Đọc chuỗi lựa chọn choice = input("Chọn chức năng (1-5): ").strip().
   - Nếu choice == "1": gọi view_menu(customers):
     - Lặp menu phụ: in 1. Tất cả các hộ  2. Chi tiết bậc của một hộ, đọc sub_choice = input("Chọn cách xem: ").strip().
     - Nếu sub_choice == "1": in từng hộ <mã> | <tên> | <kWh> kWh | <tiền> rồi thoát menu phụ về menu chính.
     - Nếu sub_choice == "2": đọc mã khách hàng, tìm hộ (chuẩn hóa .strip().upper()). Nếu không thấy, in Lỗi: Không có khách hàng <MÃ> và quay lại menu chính. Nếu thấy: tính kwh = usage(cust); nếu kwh == 0 in Tháng này không dùng điện., ngược lại in từng (level, kwh_tier, amount) từ breakdown(kwh, TIERS) dưới dạng Bậc {level}: {kwh_tier} kWh = {money(amount)}; sau đó quay lại menu chính.
     - Nếu sub_choice khác "1" và "2": in Lựa chọn không hợp lệ. và lặp lại menu phụ.
   - Nếu choice == "2":
     - Đọc code và reading_text, gọi update_reading(customers, code, reading_text) trong khối try...except ValueError as err.
     - Nếu thành công: tính kwh = usage(cust) và amount = bill(kwh, TIERS), in Đã ghi {cust[0]}: {kwh} kWh, {money(amount)}..
     - Nếu lỗi ValueError: in Lỗi: {err}.
   - Nếu choice == "3":
     - Tính total = total_bill(customers, TIERS), in Tổng tiền điện cả tổ: {money(total)}.
   - Nếu choice == "4":
     - Tìm best = top_user(customers). Nếu best is not None, in Dùng nhiều nhất: {best[0]} - {best[1]} ({usage(best)} kWh).
   - Nếu choice == "5":
     - In Đã chốt sổ ghi điện. Tạm biệt! và thoát vòng lặp.
   - Các trường hợp khác:
     - In Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5..

---

## 3. Bốn hàm đệ quy

| Hàm | Trường hợp cơ sở | Bước đệ quy | Vì sao dừng |
|---|---|---|---|
| bill(kwh, tiers) | kwh <= 0 hoặc not tiers -> trả về 0; hoặc cap is None hoặc kwh <= cap -> trả về kwh * price | cap * price + bill(kwh - cap, tiers[1:]) | Mỗi bước kwh giảm đi cap > 0 hoặc danh sách tiers[1:] ngắn lại 1 bậc cho đến khi hết kwh hoặc chạm bậc cuối (cap is None). |
| breakdown(kwh, tiers, level=1) | kwh <= 0 hoặc not tiers -> trả về []; hoặc cap is None hoặc kwh <= cap -> trả về [(level, kwh, kwh * price)] | [(level, cap, cap * price)] + breakdown(kwh - cap, tiers[1:], level + 1) | Số lượng bậc trong TIERS hữu hạn và kwh giảm dần sau mỗi bậc nên luôn chạm cơ sở. |
| total_bill(customers, tiers) | not customers (danh sách rỗng) -> trả về 0 | bill(usage(customers[0]), tiers) + total_bill(customers[1:], tiers) | Mỗi bước cắt bỏ phần tử đầu customers[1:], độ dài danh sách giảm 1 đến khi rỗng ([]). |
| top_user(customers) | not customers -> trả về None; len(customers) == 1 -> trả về customers[0] | So sánh usage(customers[0]) với top_user(customers[1:]), trả về hộ có usage lớn hơn (bằng nhau lấy customers[0] đứng trước) | Danh sách customers[1:] thu nhỏ dần về độ dài 1 hoặc 0. |

### Chạy tay bill(230, TIERS) từng tầng

| Tầng | kwh còn lại | Bậc (tiers[0]) | kwh tính ở bậc | Tiền bậc |
|---|---|---|---|---|
| Tầng 1 | 230 | Bậc 1: (50, 1893) | 50 | 50 × 1.893 = 94.650 |
| Tầng 2 | 180 | Bậc 2: (50, 1956) | 50 | 50 × 1.956 = 97.800 |
| Tầng 3 | 130 | Bậc 3: (100, 2271) | 100 | 100 × 2.271 = 227.100 |
| Tầng 4 | 30 | Bậc 4: (100, 2860) | 30 (cơ sở kwh <= cap) | 30 × 2.860 = 85.800 |

Tổng cộng trả về ngược lên Tầng 1: 94.650 + 97.800 + 227.100 + 85.800 = 505.350 (đồng).

---

## 4. Độ sâu đệ quy và bài toán 2.000 hộ

- **Độ sâu đệ quy của bill(kwh, tiers):** Phụ thuộc vào **số bậc** (len(tiers)), **không** phụ thuộc vào kwh. Với TIERS có 6 bậc, độ sâu tối đa luôn <= 6 tầng dù kwh là 0 hay 100.000.
- **Độ sâu đệ quy của total_bill(customers, tiers):** Phụ thuộc vào **số lượng hộ** (len(customers)), cần tối đa len(customers) + 1 khung gọi đệ quy.
- **Nếu tổ có 2.000 hộ:** total_bill cần khoảng 2.001 tầng đệ quy, vượt quá giới hạn đệ quy mặc định của Python (sys.getrecursionlimit(), khoảng 1.000 tầng) và sẽ gây RecursionError nếu gọi trực tiếp trên toàn bộ 2.000 hộ trong một lần đệ quy.
