def find_product(codes, code):
    # Có sẵn. Bản đã sửa: tìm nhị phân mã hàng trong list đã xếp, trả vị trí hoặc None.
    lo, hi = 0, len(codes) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if codes[mid] == code:
            return mid
        elif codes[mid] < code:
            lo = mid + 1
        else:
            hi = mid - 1
    return None


def find_product_v1(codes, code):
    # Có sẵn. Bản đang kiểm thử, còn lỗi: KHÔNG sửa hàm này, nó là dữ liệu để thử run_table.
    if codes[0] == code:
        return 0
    lo, hi = 0, len(codes) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if codes[mid] == code:
            return mid
        elif codes[mid] < code:
            lo = mid + 1
        else:
            hi = mid - 1
    return None


def run_table(func, cases):
    # Chạy từng dòng (args, expected) của bảng; trả list dòng kết quả, dòng cuối là tổng kết.
    lines = []
    failed = 0
    passed = 0
    for number, (args, expected) in enumerate(cases, start=1):
        try:
            actual = func(*args)
        except Exception as error:
            failed += 1
            lines.append(f"dòng {number}: lỗi {type(error).__name__}")
            continue
        if actual == expected:
            lines.append(f"dòng {number}: đạt")
            passed += 1
        else:
            failed += 1
            lines.append(f"dòng {number}: không đạt, trả {actual!r}, mong đợi {expected!r}")
    lines.append(f"{failed} failed, {passed} passed")
    return lines


SHELF = ["A1", "B2", "C3", "D4"]
TABLE = [
    (([], "A1"), None),
    ((["A1"], "A1"), 0),
    ((SHELF, "A1"), 0),
    ((SHELF, "D4"), 3),
    ((SHELF, "B2"), 1),
    ((SHELF, "Z9"), None),
]

if __name__ == "__main__":
    for line in run_table(find_product_v1, TABLE[1:]):
        print(line)
    print("---")
    for line in run_table(find_product_v1, TABLE):
        print(line)
    print("---")
    print(run_table(find_product, TABLE)[-1])
