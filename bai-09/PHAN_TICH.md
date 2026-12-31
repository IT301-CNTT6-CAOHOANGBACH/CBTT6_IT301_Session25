# Phân tích và thiết kế: bảng test cho hàm lọc hàng sắp hết

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `groups_of` | `case = ((stock, threshold), expected)`; `stock` là list tuple `(mã, tồn)`, `threshold` là số, `expected` là list mã. | Danh sách tên nhóm thuộc `GROUPS`, theo đúng thứ tự. | Danh sách rỗng nếu không thuộc nhóm nào. Một dòng có thể thuộc nhiều nhóm. |
| `missing_groups` | `cases`: danh sách các dòng test. | Danh sách nhóm chưa xuất hiện trong toàn bộ bảng, theo thứ tự `GROUPS`. | Nếu `cases` rỗng, trả về đủ 5 tên nhóm. Nếu đủ nhóm, trả về `[]`. |
| `first_kill` | `cases`: bảng test; `func`: hàm nhận `(stock, threshold)` và trả list mã. | Số thứ tự dòng từ 1 làm hàm sai hoặc `None` nếu không dòng nào sai. | Nếu `func` ném `Exception`, coi dòng đó bắt được lỗi và dừng ở dòng đó. |
| `table_report` | `cases`, hàm tham chiếu `reference`, danh sách hàm lỗi `buggy`. | Danh sách chuỗi báo cáo theo mẫu: số dòng, trạng thái bản đúng, nhóm còn thiếu, từng bản lỗi. | Nếu expected sai hoặc `reference` báo lỗi, ghi `sai ở dòng k`; lỗi của từng `buggy` không làm dừng đánh giá. |

Trường hợp thường: `groups_of` kiểm tra độ dài, tồn lặp, thứ tự mã và expected rỗng; `missing_groups` gom các nhóm đã thấy; `first_kill` so sánh lần lượt; `table_report` chạy kiểm tra tham chiếu rồi đánh giá từng bản lỗi.

Các trường hợp biên: stock rỗng; đúng một phần tử; ít nhất hai phần tử cùng số tồn; mã tăng hoặc giảm; stock khác rỗng nhưng không có kết quả; hàm thử ném lỗi; hàm thử sửa stock; expected sai. `table_report` phải tiếp tục xử lý các bản lỗi độc lập với nhau.

## 2. Bốn bản lỗi

| Bản lỗi | Dòng lệnh sai | Nhóm biên | Dữ liệu nhỏ nhất làm lộ lỗi | Kết quả sai / kết quả đúng |
|---|---|---|---|---|
| 1 | `if quantity <= threshold` thay cho `if quantity < threshold`. | Không tồn tại; có trùng; đã xếp hoặc đảo ngược cũng có thể làm lộ. | `([("A", 5)], 5)`, expected `[]`. | Đúng: `[]`; bản lỗi 1: `["A"]`. |
| 2 | `return [code for ...]` bỏ `sorted(...)`. | Không thuộc nhóm nào cũng có thể làm lộ; dữ liệu mã nhập đảo thứ tự là đủ. | `([("B", 1), ("A", 1)], 5)`, expected `["A", "B"]`. | Đúng: `["A", "B"]`; bản lỗi 2: `["B", "A"]`. |
| 3 | `if min(quantity for code, quantity in stock) >= threshold:` chạy `min()` trước và không xử lý stock rỗng. | Rỗng. | `([], 5)`, expected `[]`. | Đúng: `[]`; bản lỗi 3: ném `ValueError: min() arg is an empty sequence`. |
| 4 | `if 0 < quantity < threshold` thay cho `if quantity < threshold`. | Có hàng tồn bằng 0; không tồn tại nếu mọi tồn âm hoặc bằng 0. | `([("A", 0)], 5)`, expected `["A"]`. | Đúng: `["A"]`; bản lỗi 4: `[]`. |

**Giải thích theo CASES thực tế**

- Bản lỗi 1 thêm mã có tồn đúng bằng ngưỡng. Trong dòng 3, `[("C",5),("B",5),("A",5)]` và threshold `5`, kết quả đúng `[]`, còn bản lỗi 1 trả `["A","B","C"]`.
- Bản lỗi 2 giữ thứ tự nhập thay vì xếp mã tăng dần. Dòng 4 nhập `B, A, C`, kết quả đúng `["A","B"]`, còn bản lỗi 2 trả `["B","A"]`.
- Bản lỗi 3 gọi `min()` trên stock rỗng ở dòng 1, nên ném `ValueError`; `first_kill` coi đây là lỗi bắt được thay vì dừng công cụ.
- Bản lỗi 4 loại bỏ tồn bằng `0`. Dòng 4 có `("A",0)` và `("B",1)`, kết quả đúng `["A","B"]`; bản lỗi 4 chỉ trả `["B"]`.

Trong bảng WEAK, cả hai dòng đều có stock không rỗng và tồn dưới ngưỡng không bằng threshold, không có tồn `0`, không có mã đảo thứ tự. Vì vậy WEAK không có tie để lộ bản lỗi 1, không có danh sách mất thứ tự để lộ bản lỗi 2, không có stock rỗng để lộ bản lỗi 3 và không có tồn `0` để lộ bản lỗi 4.

## 3. Thiết kế bảng CASES

| Dòng | stock, threshold | Kết quả mong đợi (tính tay) | Nhóm biên | Bắt bản lỗi |
|---|---|---|---|---|
| 1 | `[]`, `5` | `[]` | rỗng | 3 |
| 2 | `[("A",9)]`, `5` | `[]` | một phần tử, không tồn tại | Không bắt thêm bản lỗi |
| 3 | `[("C",5),("B",5),("A",5)]`, `5` | `[]` | có trùng, đã xếp hoặc đảo ngược, không tồn tại | 1 |
| 4 | `[("B",1),("A",0),("C",8)]`, `5` | `["A","B"]` | không thuộc nhóm nào | 2 và 4 |
| 5 | `[("A",1),("B",2),("C",9)]`, `5` | `["A","B"]` | đã xếp hoặc đảo ngược | Không bắt thêm bản lỗi |

Tính tay từng dòng:

1. Không có phần tử, nên không có mã nào thỏa; expected `[]`.
2. Tồn `9` không nhỏ hơn `5`, nên expected `[]`.
3. Ba tồn đều bằng `5`, điều kiện đúng `< 5` không thỏa, nên expected `[]`.
4. `A=0` và `B=1` đều nhỏ hơn `5`; `C=8` không thỏa. Sắp mã tăng dần cho `["A","B"]`.
5. `A=1` và `B=2` nhỏ hơn `5`; `C=9` không thỏa; kết quả đã sắp là `["A","B"]`.

Năm nhóm đều có dòng thuộc: rỗng ở dòng 1; một phần tử ở dòng 2; có trùng ở dòng 3; đã xếp hoặc đảo ngược ở dòng 3 và dòng 5; không tồn tại ở dòng 2 và dòng 3.

## 4. Giải thuật first_kill và lưu đồ

B1: Duyệt `cases` theo thứ tự, lấy số thứ tự dòng bắt đầu từ 1.

B2: Tách `(stock, threshold)` và `expected` từ case.

B3: Tạo bản sao độc lập của `stock` bằng `list(stock)` trước khi gọi hàm đang thử.

B4: Gọi `func(stock_copy, threshold)` trong khối bắt ngoại lệ.

B5: Nếu hàm ném `Exception`, xem dòng này đã bắt được lỗi và trả số thứ tự dòng.

B6: Nếu hàm trả kết quả khác `expected`, trả số thứ tự dòng.

B7: Tiếp tục sang dòng kế tiếp khi kết quả đúng và không có lỗi.

B8: Nếu duyệt hết bảng mà không phát hiện sai, trả `None`.

Việc truyền bản sao bảo đảm việc `stock.clear()` hoặc các thao tác sửa dữ liệu của hàm thử không làm thay đổi dữ liệu gốc trong `CASES`.

```mermaid
flowchart TD
    A[Bat dau] --> B[Duyet case tu 1]
    B --> C[Tao ban sao stock]
    C --> D[Goi func voi stock copy va threshold]
    D --> E{Func bao loi?}
    E -->|Co| F[Tra so thu tu dong]
    E -->|Khong| G{Ket qua khac expected?}
    G -->|Co| F
    G -->|Khong| H{Con case?}
    H -->|Co| B
    H -->|Khong| I[Tra None]
```

## 5. Đánh giá độ phức tạp

### `groups_of`
- Thời gian: `O(n)`, với `n` là số phần tử trong `stock`. Các phép tạo danh sách mã/tồn, tạo tập quantity và sắp danh sách mã đều thực hiện trên `n`; `sorted(codes)` là `O(n log n)` nên thao tác chính có thể làm trường hợp này chậm hơn. Về mặt hàm khi tính tổng, có thể ghi `O(n log n)` thời gian do hai lần `sorted`.
- Bộ nhớ: `O(n)` do danh sách quantities/codes và danh sách kết quả.

### `missing_groups`
- Thời gian: `O(m * n log n)` trong trường hợp xấu vì gọi `groups_of` cho mỗi dòng; `m` là số dòng và `n` là độ dài stock lớn nhất. Với kích thước nhỏ của CASES, đây là vòng lặp qua tối đa 8 dòng.
- Bộ nhớ: `O(G + n)`; `G` là số nhóm cố định (5), ngoài danh sách trung gian do `groups_of`.

### `first_kill`
- Thời gian: tốt nhất `O(1)` nếu dòng đầu sai; trường hợp xấu `O(m * T(n))`, trong đó `m` là số dòng và `T(n)` là thời gian hàm `func` xử lý một stock. Việc copy stock tốn `O(n)` cho mỗi dòng.
- Bộ nhớ: `O(n)` cho bản sao stock trong mỗi lần gọi.

### `table_report`
- Thời gian: kiểm tra reference mất `O(m * T_ref(n))` theo cách duyệt đầu; đánh giá `k` bản lỗi mỗi bản gọi `first_kill`, nên `O(k * m * T_buggy(n))`. Nếu reference sai sớm, vòng lặp dừng ở dòng sai.
- Bộ nhớ: `O(n + k + m)` do bản sao stock, báo cáo và dữ liệu truyền vào các hàm.
