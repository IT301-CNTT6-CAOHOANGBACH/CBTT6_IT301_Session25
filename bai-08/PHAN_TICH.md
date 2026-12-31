# Phân tích và kiểm thử `check_input`

## 1. Mục tiêu và cách kiểm tra

`check_input(func, args)` cần phát hiện sự khác nhau giữa các tham số ngay trước và sau khi gọi `func(*args)`. Với mỗi tham số, hàm tạo bản chụp độc lập nếu đó là `list` hoặc `dict`; các kiểu khác được giữ nguyên. Sau lời gọi (kể cả khi hàm phát sinh ngoại lệ), công cụ so sánh các tham số theo thứ tự và báo tham số đầu tiên bị thay đổi. Số thứ tự bắt đầu từ 1.

## 2. Chạy tay lỗi chụp dữ liệu với `ai_cheapest`

Input:

```python
args = ([30, 10, 20], 2)
before = list(args)
ai_cheapest(*args)
```

`list(args)` chỉ tạo một danh sách ngoài mới. Phần tử đầu của nó vẫn là tham chiếu tới chính danh sách `args[0]`.

| Thời điểm | `before[0]` | `args[0]` | Cùng một danh sách? |
|---|---|---|---|
| Ngay sau `before = list(args)` | `[30, 10, 20]` | `[30, 10, 20]` | Có |
| Sau `ai_cheapest(*args)` | `[10, 20, 30]` | `[10, 20, 30]` | Có |

`ai_cheapest` gọi `prices.sort()`, nên nó sắp xếp trực tiếp danh sách của người gọi. Bản ghi `before[0]` cũng nhìn thấy nội dung đã đổi vì đang trỏ tới cùng object. Vì vậy `old` và `new` cùng là `[10, 20, 30]`; phép `old != new` cho `False`, và công cụ bỏ lọt tác dụng phụ.

Cách chụp đúng là xử lý riêng từng tham số:

```python
before = []
for argument in args:
    if isinstance(argument, list):
        before.append(list(argument))
    elif isinstance(argument, dict):
        before.append(dict(argument))
    else:
        before.append(argument)
```

`list(argument)` và `dict(argument)` tạo bản sao độc lập ở cấp container theo yêu cầu bài. Các kiểu còn lại được giữ nguyên để so sánh.

## 3. Vòng lặp, vị trí trả về và đánh số tham số

Trong mã cũ, `return "giữ nguyên dữ liệu"` thụt lề bên trong vòng `for`, cùng mức với `if old != new`. Vì thế, khi tham số đầu tiên không đổi, hàm trả về ngay sau lần so sánh đó và không kiểm tra tham số tiếp theo. Với hai tham số, thay đổi chỉ ở tham số thứ hai sẽ bị bỏ qua.

Lệnh trả về “giữ nguyên dữ liệu” phải nằm **sau** vòng lặp. Như vậy chỉ trả kết quả này khi mọi tham số đã được kiểm tra và không tìm thấy thay đổi.

Mã cũ dùng `enumerate(...)` mặc định, nên tham số đầu tiên có số thứ tự `0`. Dùng `enumerate(..., start=1)` để tham số đầu tiên được báo là tham số thứ 1.

## 4. Xử lý ngoại lệ và kiểm tra sau lời gọi

`ai_first([])` thực hiện `prices[0]` trên danh sách rỗng nên Python phát sinh `IndexError`. Mã cũ không bắt ngoại lệ, do đó luồng chạy thoát khỏi `check_input` trước khi so sánh dữ liệu và không trả được chuỗi kết quả.

`check_input` bắt ngoại lệ từ lời gọi, lưu `type(error).__name__`, rồi vẫn so sánh các tham số. Nếu không có thay đổi, kết quả là:

```text
giữ nguyên dữ liệu (hàm báo IndexError)
```

Một hàm có thể vừa sửa tham số vừa lỗi:

```python
def drain(codes):
    while True:
        codes.pop()
```

Với input `([1, 2, 3],)`, hàm xóa hết phần tử rồi lần `pop()` tiếp theo gây `IndexError`. Công cụ vẫn so sánh sau lỗi và kết quả mong đợi là:

```text
sửa tham số thứ 1: [1, 2, 3] → [] (hàm báo IndexError)
```

Nếu có cả thay đổi và ngoại lệ, thông báo thay đổi tham số đầu tiên được giữ nguyên định dạng và phần `(hàm báo <tên loại lỗi>)` được thêm vào cuối.

## 5. Phân tích bốn hàm do AI viết

| Hàm | Có tác dụng phụ? | Tham số bị sửa và nguyên nhân | Cách triển khai không sửa dữ liệu đầu vào |
|---|---|---|---|
| `ai_cheapest(prices, k)` | Có | `prices` (tham số 1), do `prices.sort()` sắp xếp ngay trên danh sách truyền vào. | `return sorted(prices)[:k]` |
| `ai_merge(day_orders, night_orders)` | Có khi `night_orders` có phần tử | `day_orders` (tham số 1), do mỗi vòng lặp gọi `day_orders.append(order)`. | `return day_orders + night_orders` |
| `ai_restock(stock, code, quantity)` | Có | `stock` (tham số 1), do gán trực tiếp `stock[code]`. | `updated = dict(stock); updated[code] = updated.get(code, 0) + quantity; return updated` |
| `ai_first(prices)` | Không | Không tham số nào bị sửa; hàm chỉ đọc `prices[0]`. Tuy nhiên danh sách rỗng làm phát sinh `IndexError`. | Nếu quy ước danh sách rỗng trả `None`: `return prices[0] if prices else None` |

Các cách viết lại trên chỉ là đề xuất trong tài liệu; không thay đổi bốn hàm gốc. Với `ai_first`, nếu hợp đồng yêu cầu danh sách phải không rỗng thì có thể giữ phép đọc `prices[0]` và để `check_input` báo ngoại lệ; điều đó vẫn không tạo tác dụng phụ.

## 6. Vì sao `ai_merge([101, 102], [])` giữ nguyên dữ liệu

Với input `([101, 102], [])`, vòng lặp `for order in night_orders` chạy 0 lần. Vì không có `append`, hai tham số không đổi và kết quả đúng là `giữ nguyên dữ liệu`. Hàm có khả năng gây tác dụng phụ nhưng dữ liệu thử này không kích hoạt nhánh tạo thay đổi.

Do đó, một bộ dữ liệu không kích hoạt hành vi sửa đổi có thể làm lọt lỗi. Cần chọn input có khả năng đi qua thao tác gây thay đổi (ở đây là danh sách ca đêm có ít nhất một đơn), đồng thời kiểm thử cả trường hợp rỗng để xác nhận hành vi biên.

## 7. Thuật toán sau khi sửa

1. Tạo bản chụp riêng từng tham số `list`/`dict`; giữ nguyên kiểu khác.
2. Gọi `func(*args)` trong `try/except Exception`; chỉ lưu tên lớp ngoại lệ.
3. Duyệt tất cả cặp giá trị trước/sau theo thứ tự, đánh số từ 1.
4. Khi gặp khác biệt đầu tiên, trả thông báo thay đổi và nối thông tin ngoại lệ nếu có.
5. Nếu duyệt hết mà không có khác biệt, trả `giữ nguyên dữ liệu`, nối thông tin ngoại lệ nếu có.

## 8. Năm bộ thử bổ sung

Các đoạn kiểm thử dưới đây được chạy trực tiếp với bản `check_input` đã sửa. “Thực tế” là kết quả thu được khi chạy từng lời gọi.

### 8.1 Sửa tham số thứ hai

```python
def move(source, target):
    target.append(source[0])

check_input(move, ([7, 8], []))
```

- **Input:** `([7, 8], [])`
- **Mong đợi:** `sửa tham số thứ 2: [] → [7]`
- **Thực tế:** `sửa tham số thứ 2: [] → [7]`
- **Giải thích:** tham số đầu tiên giữ nguyên; vòng lặp tiếp tục và phát hiện thay đổi ở tham số thứ hai.

### 8.2 Sửa cả hai tham số

```python
def change_both(numbers, stock):
    numbers.append(3)
    stock["SP01"] = 5

check_input(change_both, ([1], {}))
```

- **Input:** `([1], {})`
- **Mong đợi:** `sửa tham số thứ 1: [1] → [1, 3]`
- **Thực tế:** `sửa tham số thứ 1: [1] → [1, 3]`
- **Giải thích:** cả hai tham số đổi, nhưng đặc tả yêu cầu chỉ trả về tham số bị sửa đầu tiên.

### 8.3 Tham số không phải `list` hoặc `dict`

```python
check_input(max, (3, 9))
```

- **Input:** `(3, 9)`
- **Mong đợi:** `giữ nguyên dữ liệu`
- **Thực tế:** `giữ nguyên dữ liệu`
- **Giải thích:** các số nguyên được giữ nguyên làm bản chụp; `max` chỉ trả kết quả, không sửa các tham số.

### 8.4 Hàm không có tham số

```python
check_input(lambda: 5, ())
```

- **Input:** `()`
- **Mong đợi:** `giữ nguyên dữ liệu`
- **Thực tế:** `giữ nguyên dữ liệu`
- **Giải thích:** hàm được gọi không đối số; không có tham số để thay đổi, và vòng lặp so sánh không có phần tử.

### 8.5 Sửa dữ liệu rồi trả lại như cũ

```python
def sort_back(prices):
    saved = list(prices)
    prices.sort()
    prices[:] = saved

check_input(sort_back, ([3, 1, 2],))
```

- **Input:** `([3, 1, 2],)`
- **Mong đợi:** `giữ nguyên dữ liệu`
- **Thực tế:** `giữ nguyên dữ liệu`
- **Giải thích:** lúc kết thúc lời gọi, giá trị bằng bản chụp ban đầu. Công cụ so sánh trạng thái trước và sau nên không phát hiện thay đổi tạm thời đã được hoàn tác; đây là giới hạn phù hợp với đặc tả so sánh trạng thái cuối.

## 9. Kết quả kiểm thử kịch bản chính

Đầu ra của `python kiem_tra_tac_dung_phu.py` sau khi sửa:

```text
total      : giữ nguyên dữ liệu
ai_cheapest: sửa tham số thứ 1: [30, 10, 20] → [10, 20, 30]
ai_merge   : sửa tham số thứ 1: [101, 102] → [101, 102, 201]
ai_merge   : giữ nguyên dữ liệu
ai_restock : sửa tham số thứ 1: {'SP01': 5} → {'SP01': 5, 'SP02': 3}
ai_first   : giữ nguyên dữ liệu (hàm báo IndexError)
```
