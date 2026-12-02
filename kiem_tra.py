"""Kiểm tra tự viết cho bài định dạng tiền (6 mục)."""
import contextlib
import inspect
import io
import random
import subprocess
import sys

with contextlib.redirect_stdout(io.StringIO()):  # bỏ phần in thử ở cuối dinh_dang_tien.py
    import dinh_dang_tien as dd

results = []


def check(name, condition):
    results.append((name, bool(condition)))
    print(("ĐẠT  " if condition else "TRƯỢT"), name)


def reference(amount):
    # Chuẩn đối chiếu (chỉ dùng trong file kiểm tra, không dùng trong bài làm)
    return f"{amount:,}".replace(",", ".")


check("1. Dưới 1.000 giữ nguyên: 0, 7, 950, 999",
      [dd.format_money(x) for x in (0, 7, 950, 999)] == ["0", "7", "950", "999"])

check("2. Nhóm có chữ số 0: 1000 -> 1.000, 1005 -> 1.005, 1000005 -> 1.000.005, 1005000 -> 1.005.000",
      [dd.format_money(x) for x in (1000, 1005, 1000005, 1005000)] == ["1.000", "1.005", "1.000.005", "1.005.000"])

check("3. Số âm: -1500000 -> -1.500.000, -999 -> -999, -1000 -> -1.000",
      [dd.format_money(x) for x in (-1500000, -999, -1000)] == ["-1.500.000", "-999", "-1.000"])

random.seed(1)
samples = list(range(-20000, 20001)) + [random.randint(-10**18, 10**18) for _ in range(2000)] + [2500000000, 10**12]
check("4. Khớp cách định dạng có sẵn trên 22.000 số (từ -20000 đến 20000 và số lớn tới 10^18)",
      all(dd.format_money(x) == reference(x) for x in samples))

check("5. receipt_line: bỏ dấu cách thừa, tên trống thành 'Không rõ người nhận'",
      dd.receipt_line("  Nguyễn   Văn  An ", 1005000) == "Chuyển tiền cho Nguyễn Văn An: 1.005.000đ"
      and dd.receipt_line("   ", 20000) == "Chuyển tiền cho Không rõ người nhận: 20.000đ"
      and dd.receipt_line("", 5) == "Chuyển tiền cho Không rõ người nhận: 5đ"
      and dd.receipt_line(None, 5) == "Chuyển tiền cho Không rõ người nhận: 5đ"
      and dd.receipt_line("An", -999) == "Chuyển tiền cho An: -999đ")

src = inspect.getsource(dd.format_money)
code = "\n".join(line.split("#")[0] for line in src.splitlines())  # bỏ chú thích
forbidden = ("for ", "while ", "format(", ":,", ".replace(", "reversed(", "[::-1]")
expected = """0
950
1.000
1.005
45.000
1.234.567
1.000.005
2.500.000.000
-1.500.000
Chuyển tiền cho Nguyễn Văn An: 1.005.000đ
Chuyển tiền cho Không rõ người nhận: 20.000đ
"""
out = subprocess.run([sys.executable, "dinh_dang_tien.py"], capture_output=True, text=True).stdout
check("6. format_money đệ quy, không vòng lặp/format()/replace(); python dinh_dang_tien.py in đúng kịch bản",
      code.count("format_money(") >= 3 and not any(w in code for w in forbidden) and out == expected)

passed = sum(ok for _, ok in results)
print(f"\nĐạt {passed}/{len(results)} mục")
sys.exit(0 if passed == len(results) else 1)
