# Phân tích lỗi: công cụ chạy bảng test

## Input / Output

- **Input:** `func` là hàm cần kiểm thử; `cases` là bảng các cặp `(args, expected)`, trong đó `args` là tuple tham số.
- **Output:** `run_table` trả về một `list[str]`. Mỗi dòng kết quả có dạng `dòng k: đạt`, `dòng k: không đạt, trả ..., mong đợi ...` hoặc `dòng k: lỗi <TênLỗi>`. Dòng cuối là `<số failed> failed, <số passed> passed`.

Ví dụ một dòng không đạt:

```python
((SHELF, "D4"), 3)
```

được gọi bằng `func(*args)`, tương đương `func(SHELF, "D4")`.

## Phân tích lỗi

### 1. Chạy tay `run_table(find_product_v1, TABLE[1:])` trên mã hiện tại

`TABLE[1:]` gồm năm dòng: `["A1"]`, `SHELF/A1`, `SHELF/D4`, `SHELF/B2`, `SHELF/Z9`.

| number của mã cũ | args | Kết quả `find_product_v1` | expected | Dòng được ghi |
|---|---|---|---|---|
| 0 | `(["A1"], "A1")` | `0` | `0` | `dòng 0: đạt` |
| 1 | `(SHELF, "A1")` | `0` | `0` | `dòng 1: đạt` |
| 2 | `(SHELF, "D4")` | `None` | `3` | `dòng 2: không đạt, trả None, mong đợi 3` |
| 3 | `(SHELF, "B2")` | `1` | `1` | Không được gọi vì vòng lặp đã dừng |
| 4 | `(SHELF, "Z9")` | `None` | `None` | Không được gọi vì vòng lặp đã dừng |

Vòng lặp kết thúc ngay sau dòng có `number == 2`, khi thực thi `break` sau dòng không đạt. Hai vòng lặp kế tiếp không được chạy.

### 2. Lệnh dừng và bước giải thuật bị vi phạm

Trong mã hiện tại, lệnh sau làm dừng toàn bộ vòng lặp:

```python
break
```

nằm trong nhánh `else` của phép so sánh kết quả. Lệnh này trái với đặc tả vì một dòng không đạt phải ghi kết quả rồi quay lại B1 để lấy dòng kế tiếp. `break` vi phạm **B4**: không quay lại B1 và che mất các dòng sau.

### 3. Vì sao dòng đầu tiên bị đánh số 0

Mã cũ dùng:

```python
for number, (args, expected) in enumerate(cases):
```

`enumerate(cases)` mặc định bắt đầu từ `0`, nên dòng đầu được ghi `dòng 0`. Cần dùng `enumerate(cases, start=1)` và dùng `number` để đánh số từ 1.

### 4. Trường hợp `([], "A1")`

`find_product_v1([], "A1")` báo lỗi tại câu lệnh:

```python
if codes[0] == code:
```

vì `codes` rỗng nên truy cập phần tử chỉ số `0` ném `IndexError: list index out of range`. Mã cũ gọi hàm nằm ngoài khối xử lý ngoại lệ, nên `IndexError` lọt ra khỏi `run_table`, làm chương trình dừng. Sau khi sửa, dòng đầu của bảng sáu dòng phải được ghi:

```text
dòng 1: lỗi IndexError
```

rồi vòng lặp tiếp tục dòng kế tiếp.

### 5. Công thức tổng kết

Mã cũ dùng:

```python
f"{failed} failed, {len(lines) - failed} passed"
```

Công thức này tính số dòng đạt bằng số dòng đã ghi trừ đi số dòng không đạt. Khi bỏ `break`, một dòng lỗi hoặc không đạt đều không tăng `passed`, còn dòng tổng kết không phải là dòng kết quả test. Vì vậy công thức không còn chính xác. Cần theo dõi hai biến riêng: `failed` tăng tại mỗi dòng không đạt hoặc lỗi, `passed` tăng chỉ khi kết quả thực tế bằng expected.

Với bảng sáu dòng:

| Dòng | Kết quả |
|---|---|
| 1 | Lỗi `IndexError` |
| 2 | Đạt |
| 3 | Đạt |
| 4 | Không đạt |
| 5 | Đạt |
| 6 | Đạt |

Tổng kết: `failed = 2`, `passed = 4`.

### 6. Hai dòng không đạt của bảng sáu dòng

Dòng 1 thuộc nhóm biên **rỗng**: `find_product_v1` truy cập `codes[0]` rồi ném `IndexError`. Sau khi bắt lỗi, dòng này được tính là không đạt và ghi là `lỗi IndexError`.

Dòng 4 thuộc nhóm biên **cuối** với `D4`: `find_product_v1` trả `None` thay vì chỉ số `3`. Lỗi xảy ra trong vòng lặp nhị phân vì bản đang kiểm thử dùng điều kiện `while lo < hi` nên không luôn xác nhận phần tử cuối; kết quả mong đợi và thực tế là khác nhau.

## Giải thuật

1. Khởi tạo `lines = []`, `failed = 0`, `passed = 0`.
2. Duyệt từng `(args, expected)` bằng `enumerate(cases, start=1)`.
3. Gọi `func(*args)` trong khối `try`.
4. Nếu phát sinh ngoại lệ: tăng `failed`, ghi `dòng k: lỗi <tên loại lỗi>`, rồi chuyển sang dòng kế tiếp.
5. Nếu không phát sinh lỗi và `actual == expected`: tăng `passed`, ghi `dòng k: đạt`.
6. Nếu không bằng: tăng `failed`, ghi `dòng k: không đạt, trả <actual>, mong đợi <expected>`.
7. Sau mỗi dòng, tiếp tục vòng lặp; không dùng `break`.
8. Khi hết bảng, thêm dòng tổng kết và trả `lines`.

## Pseudocode

```text
lines ← []
failed ← 0
passed ← 0

với number, (args, expected) trong cases, bắt đầu number = 1:
    thử:
        actual ← func(*args)
    bắt ngoại lệ error:
        failed ← failed + 1
        lines ← lines + ["dòng " + number + ": lỗi " + loại(error)]
    ngược lại:
        nếu actual bằng expected:
            passed ← passed + 1
            lines ← lines + ["dòng " + number + ": đạt"]
        ngược lại:
            failed ← failed + 1
            lines ← lines + [
                "dòng " + number + ": không đạt, trả " + actual
                + ", mong đợi " + expected
            ]

lines ← lines + [failed + " failed, " + passed + " passed"]
trả lines
```

## Edge cases

- Bảng rỗng không gọi hàm, chỉ tạo tổng kết `0 failed, 0 passed`.
- Dòng có tham số tuple rỗng vẫn được gọi đúng bằng `func(*args)`.
- Ngoại lệ ở một dòng không làm dừng dòng kế tiếp.
- Dòng không đạt và dòng lỗi đều tăng `failed`, không tăng `passed`.
- Giá trị chuỗi dùng `repr` nên output có dấu nháy đúng như kết quả đặc tả.

## Thiết kế và kiểm thử năm bảng độc lập

### Bảng 1: rỗng

- **Dữ liệu đầu vào:** `func = find_product`, `cases = []`
- **Kết quả mong đợi:** `["0 failed, 0 passed"]`
- **Tự chạy:** `run_table(find_product, [])`
- **Kết quả thực tế:** `["0 failed, 0 passed"]`
- **Kết luận:** Đạt.

### Bảng 2: mọi dòng đều đạt

- **Dữ liệu đầu vào:** hàm `spy(x)` trả đúng `x`; cases `[((1,), 1), ((2,), 2), ((3,), 3)]`
- **Kết quả mong đợi:** `["dòng 1: đạt", "dòng 2: đạt", "dòng 3: đạt", "0 failed, 3 passed"]`
- **Tự chạy:** gọi `run_table(spy, [((1,), 1), ((2,), 2), ((3,), 3)])`
- **Kết quả thực tế:** khớp ba dòng mong đợi.
- **Kết luận:** Đạt.

### Bảng 3: mọi dòng đều không đạt

- **Dữ liệu đầu vào:** hàm `zero(x)` luôn trả `0`; cases `[((1,), 1), ((2,), 2)]`
- **Kết quả mong đợi:** `["dòng 1: không đạt, trả 0, mong đợi 1", "dòng 2: không đạt, trả 0, mong đợi 2", "2 failed, 0 passed"]`
- **Tự chạy:** gọi `run_table(zero, [((1,), 1), ((2,), 2)])`
- **Kết quả thực tế:** khớp ba dòng mong đợi.
- **Kết luận:** Đạt.

### Bảng 4: có dòng báo lỗi ở giữa

- **Dữ liệu đầu vào:** hàm `picky` ném `ZeroDivisionError` khi `x == 0`, `ValueError` khi `x < 0`, và ngược lại trả `10 // x`; cases `[((0,), None), ((5,), 2), ((-1,), None), ((3,), 3)]`
- **Kết quả mong đợi:** `["dòng 1: lỗi ZeroDivisionError", "dòng 2: đạt", "dòng 3: lỗi ValueError", "dòng 4: đạt", "2 failed, 2 passed"]`
- **Tự chạy:** gọi `run_table(picky, [((0,), None), ((5,), 2), ((-1,), None), ((3,), 3)])`
- **Kết quả thực tế:** khớp bốn dòng kết quả và dòng tổng kết mong đợi.
- **Kết luận:** Đạt.

### Bảng 5: kết quả trả về là chuỗi

- **Dữ liệu đầu vào:** `func = str.upper`, `cases = [(("sp01",), "SP02")]`
- **Kết quả mong đợi:** `["dòng 1: không đạt, trả 'SP01', mong đợi 'SP02'", "1 failed, 0 passed"]`
- **Tự chạy:** gọi `run_table(str.upper, [(("sp01",), "SP02")])`
- **Kết quả thực tế:** `["dòng 1: không đạt, trả 'SP01', mong đợi 'SP02'", "1 failed, 0 passed"]`
- **Kết luận:** Đạt; giá trị chuỗi được trình bày bằng `repr`, có dấu nháy đơn và không làm thay đổi chuỗi thông báo.

## Kết quả kiểm thử

- `python chay_bang_test.py` chạy khớp đúng đầu ra ba phần trong đề bài.
- Năm bảng thử độc lập đã chạy và cho kết quả thực tế trùng với kết quả mong đợi ở mục trên.
- `pytest -q` chạy được `7 passed`, `1 warning` khi định tuyến executable tới Python 3.12.

## Độ phức tạp

Gọi `n` là số dòng trong `cases`.

- **Thời gian:** `O(n)` để duyệt từng dòng cộng thời gian chạy riêng của `func` cho mỗi dòng.
- **Bộ nhớ:** `O(n)` vì `list lines` lưu một chuỗi kết quả cho mỗi dòng, thêm một dòng tổng kết.
