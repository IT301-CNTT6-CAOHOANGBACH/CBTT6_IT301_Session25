"""Bảng test cho hàm lọc hàng sắp hết trên KiotViet, và công cụ đánh giá một bảng test."""

import sys


GROUPS = ["rỗng", "một phần tử", "có trùng", "đã xếp hoặc đảo ngược", "không tồn tại"]


def low_stock(stock, threshold):
    """Có sẵn. Bản đúng: list mã hàng có tồn nhỏ hơn threshold, theo mã tăng dần; stock là list (mã, tồn)."""
    return sorted(code for code, quantity in stock if quantity < threshold)


def low_stock_v1(stock, threshold):
    """Có sẵn. Bản lỗi 1."""
    return sorted(code for code, quantity in stock if quantity <= threshold)


def low_stock_v2(stock, threshold):
    """Có sẵn. Bản lỗi 2."""
    return [code for code, quantity in stock if quantity < threshold]


def low_stock_v3(stock, threshold):
    """Có sẵn. Bản lỗi 3."""
    if min(quantity for code, quantity in stock) >= threshold:
        return []
    return sorted(code for code, quantity in stock if quantity < threshold)


def low_stock_v4(stock, threshold):
    """Có sẵn. Bản lỗi 4."""
    return sorted(code for code, quantity in stock if 0 < quantity < threshold)


BUGGY = [low_stock_v1, low_stock_v2, low_stock_v3, low_stock_v4]
WEAK = [(([("SP01", 2), ("SP02", 9)], 5), ["SP01"]), (([("SP01", 1), ("SP02", 3), ("SP03", 8)], 4), ["SP01", "SP02"])]

CASES = [
    # Rỗng; bắt bản lỗi 3: bản lỗi gọi min() trên stock rỗng.
    (([], 5), []),
    # Một phần tử, không tồn tại: một phần tử và không có mã nào dưới ngưỡng.
    (([("A", 9)], 5), []),
    # Có trùng, đã xếp giảm dần, không tồn tại; bắt bản lỗi 1 ở hàng bằng ngưỡng.
    (([("C", 5), ("B", 5), ("A", 5)], 5), []),
    # Không xếp theo mã; có hàng tồn 0; bắt bản lỗi 2 và bản lỗi 4.
    (([("B", 1), ("A", 0), ("C", 8)], 5), ["A", "B"]),
    # Hai phần tử dưới ngưỡng, mã đã xếp tăng dần; trường hợp bình thường.
    (([("A", 1), ("B", 2), ("C", 9)], 5), ["A", "B"]),
]


def groups_of(case):
    """Các nhóm biên mà một dòng ((stock, threshold), expected) thuộc về, theo thứ tự của GROUPS."""
    (stock, threshold), expected = case
    result = []

    if len(stock) == 0:
        result.append("rỗng")
    elif len(stock) == 1:
        result.append("một phần tử")

    quantities = [quantity for code, quantity in stock]
    if len(set(quantities)) < len(quantities):
        result.append("có trùng")

    if len(stock) >= 2:
        codes = [code for code, quantity in stock]
        if codes == sorted(codes) or codes == sorted(codes, reverse=True):
            result.append("đã xếp hoặc đảo ngược")

    if len(stock) > 0 and len(expected) == 0:
        result.append("không tồn tại")

    return [group for group in GROUPS if group in result]


def missing_groups(cases):
    """Các nhóm biên chưa có dòng nào trong bảng, theo thứ tự của GROUPS."""
    found = set()
    for case in cases:
        found.update(groups_of(case))
    return [group for group in GROUPS if group not in found]


def first_kill(cases, func):
    """Số thứ tự (từ 1) của dòng đầu tiên làm func trả khác kết quả mong đợi hoặc báo lỗi; không có thì None."""
    for line_number, case in enumerate(cases, 1):
        (stock, threshold), expected = case
        stock_copy = list(stock)
        try:
            actual = func(stock_copy, threshold)
        except Exception:
            return line_number
        if actual != expected:
            return line_number
    return None


def table_report(cases, reference, buggy):
    """Các dòng đánh giá bảng test: bản đúng, nhóm còn thiếu, từng bản lỗi bị bắt ở dòng nào."""
    reference_kill = None
    for line_number, case in enumerate(cases, 1):
        (stock, threshold), expected = case
        try:
            actual = reference(list(stock), threshold)
        except Exception:
            reference_kill = line_number
            break
        if actual != expected:
            reference_kill = line_number
            break

    if reference_kill is not None:
        first_line = "{} dòng, bản đúng: sai ở dòng {}".format(len(cases), reference_kill)
    else:
        first_line = "{} dòng, bản đúng: đạt cả".format(len(cases))

    missing = missing_groups(cases)
    if len(missing) == 0:
        missing_line = "nhóm còn thiếu: không"
    else:
        missing_line = "nhóm còn thiếu: " + ", ".join(missing)

    report = [first_line, missing_line]
    for number, func in enumerate(buggy, 1):
        kill_line = first_kill(cases, func)
        if kill_line is None:
            report.append("bản lỗi {}: LỌT".format(number))
        else:
            report.append("bản lỗi {}: bị bắt ở dòng {}".format(number, kill_line))
    return report


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("Bảng của đồng nghiệp:")
    for line in table_report(WEAK, low_stock, BUGGY):
        print(" ", line)
    print("Bảng của bạn:")
    for line in table_report(CASES, low_stock, BUGGY):
        print(" ", line)
