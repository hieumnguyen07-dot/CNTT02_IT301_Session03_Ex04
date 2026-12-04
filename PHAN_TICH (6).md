# Phân tích lỗi: số tháng tiết kiệm "Heo đất"

## 1. Chạy tay ví dụ 5 tháng

Lời gọi ban đầu: months_to_goal(1000000, 5000000, 800000).

| Tầng | balance | Gọi tiếp | Giá trị trả về |
| --- | --- | --- | --- |
| 1 | 1.000.000 | months_to_goal(1800000, 5000000, 800000) | None (do thiếu return ở bước đệ quy) |
| 2 | 1.800.000 | months_to_goal(2600000, 5000000, 800000) | None |
| 3 | 2.600.000 | months_to_goal(3400000, 5000000, 800000) | None |
| 4 | 3.400.000 | months_to_goal(4200000, 5000000, 800000) | None |
| 5 | 4.200.000 | months_to_goal(5000000, 5000000, 800000) | None |
| 6 | 5.000.000 | Không gọi tiếp (balance == goal) | 0 |

* Tầng trả về None và lý do: Tầng 6 trả về 0 vì đạt điều kiện balance == goal, nhưng tầng 5 (và các tầng 4, 3, 2, 1) viết months_to_goal(balance + monthly, goal, monthly) + 1 mà quên từ khóa return. Khi tầng 6 trả về 0, tầng 5 tính xong biểu thức 0 + 1 nhưng không trả kết quả về cho tầng 4, nên mặc định trả về None.
* Vì sao lỗi là TypeError: Khi tầng 5 trả về None, tầng 4 thực hiện phép cộng None + 1. Python không hỗ trợ toán tử + giữa NoneType và int, dẫn đến TypeError: unsupported operand type(s) for +: 'NoneType' and 'int'.

## 2. Điều kiện balance == goal và cơ sở đúng

* Với balance = 0, goal = 1.000.000, monthly = 300.000, số dư tăng qua từng tháng: 0 -> 300.000 -> 600.000 -> 900.000 -> 1.200.000. Điều kiện balance == goal không bao giờ đúng vì số dư nhảy từ 900.000 vượt qua 1.000.000 thành 1.200.000 ngay ở tháng thứ 4.
* Chuyện gì xảy ra: Hàm không dừng ở 1.200.000 mà tiếp tục cộng thêm 300.000 vô hạn (1.500.000, 1.800.000, ...), khiến call stack phình to đến giới hạn đệ quy của Python và báo RecursionError (tương tự khi balance ban đầu đã lớn hơn goal).
* Cách sửa cơ sở: Đổi điều kiện dừng thành if balance >= goal: return 0 để xử lý cả trường hợp bằng đúng mục tiêu lẫn vượt mục tiêu (đã có sẵn hoặc vượt ở tháng cuối).

## 3. Góp 0đ: kiểm tra cần thêm

* Khi monthly == 0 (hoặc monthly < 0), balance + monthly không tăng (hoặc giảm), nên lời gọi đệ quy không tiến về cơ sở balance >= goal (nếu ban đầu balance < goal).
* Cần kiểm tra: if monthly <= 0: return None.
* Đặt ở đâu: Đặt ngay sau điều kiện if balance >= goal: return 0 ở đầu hàm (nếu số dư đã đạt mục tiêu thì cần 0 tháng; nếu chưa đạt mà mức góp không dương thì không bao giờ đạt nên trả về None).

## 4. Số tầng với mục tiêu 100 triệu; vì sao vẫn RecursionError

* Với balance = 0, goal = 100.000.000, monthly = 50.000, số tháng cần là $100.000.000 / 50.000 = 2.000$ tháng, tức cần 2.000 tầng đệ quy (từ tầng 1 với balance = 0 đến tầng 2.001 với balance = 100.000.000).
* Vì sao vẫn báo RecursionError: Giới hạn độ sâu đệ quy mặc định của Python (sys.getrecursionlimit()) thường là 1.000 khung ngăn xếp. Với 2.000 tầng đệ quy (hoặc các mục tiêu dài hạn hàng chục nghìn tháng), số khung stack vượt quá 1.000 nên Python báo RecursionError.

## 5. Cách vòng lặp; so sánh bộ nhớ phụ

Hàm viết lại bằng vòng lặp:

```
def months_to_goal(balance, goal, monthly):
    if balance >= goal:
        return 0
    if monthly <= 0:
        return None

    months = 0
    current = balance
    while current < goal:
        current += monthly
        months += 1
    return months
```

| Cách | Bộ nhớ phụ |
| --- | --- |
| Đệ quy | $O(n)$ (mỗi tháng/tầng đệ quy tạo thêm một khung trên call stack) |
| Vòng lặp | $O(1)$ (chỉ dùng một số biến cố định như months và current, không phụ thuộc vào $n$) |

## 6. Vì sao không dùng sys.setrecursionlimit(100000)

* Tăng giới hạn đệ quy chỉ dời ngưỡng lỗi chứ không giải quyết gốc rễ: với mục tiêu dài hạn hơn nữa (ví dụ 100.000+ tháng) vẫn có thể chạm ngưỡng hoặc làm tràn stack C của tiến trình Python, gây sập ứng dụng (Segmentation fault / crash) mà không bắt được ngoại lệ gọn gàng.
* Call stack tốn bộ nhớ tỷ lệ thuận với số tháng $O(n)$, trong khi bài toán đếm số tháng cộng dồn tuyến tính vốn tự nhiên phù hợp với vòng lặp $O(1)$ bộ nhớ phụ.

## 7. Bốn bộ dữ liệu thử và kết quả mong đợi

| Trường hợp | Đầu vào (balance, goal, monthly) | Kết quả mong đợi |
| --- | --- | --- |
| Số dư vượt mục tiêu | (6000000, 5000000, 800000) | 0 |
| Góp vượt ở tháng cuối | (0, 1000000, 300000) | 4 |
| Góp 0đ | (1000000, 5000000, 0) | None |
| Mục tiêu cần 20.000 tháng | (0, 100000000, 5000) | 20000 |
