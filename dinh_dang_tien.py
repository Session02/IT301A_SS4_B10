def format_money(amount):
    # Số nguyên -> chuỗi có dấu chấm ngăn cách mỗi nhóm ba chữ số: 1234567 -> "1.234.567".
    # Viết bằng đệ quy; không dùng vòng lặp, f"{x:,}", format() hay replace().

    # Số âm xử lý TRƯỚC khi đệ quy, đúng một lần: bỏ dấu, định dạng phần dương rồi gắn "-" vào đầu.
    # Nhờ vậy dấu chấm không bao giờ chen giữa "-" và chữ số, và các lời gọi bên dưới chỉ gặp số không âm.
    if amount < 0:
        return "-" + format_money(-amount)

    # Trường hợp cơ sở: dưới 1.000 thì giữ nguyên, không có dấu chấm (0, 7, 950)
    if amount < 1000:
        return str(amount)

    # Phần ghép: phần đầu (bỏ ba chữ số cuối) đã định dạng + "." + ba chữ số cuối.
    # Phần đầu amount // 1000 nhỏ hơn amount nên mỗi lần gọi luôn tiến về trường hợp cơ sở.
    head = amount // 1000
    tail = str(amount % 1000)
    # Nhóm sau nhóm đầu luôn đủ ba chữ số: bù số 0 ở đầu (5 -> "005", 50 -> "050", 0 -> "000").
    # Quên bước này chính là lỗi "1.5.0" của bản viết nhanh.
    if len(tail) == 1:
        tail = "00" + tail
    elif len(tail) == 2:
        tail = "0" + tail
    return format_money(head) + "." + tail


def receipt_line(name, amount):
    # Dòng biên lai: Chuyển tiền cho <tên>: <số tiền>đ
    # Tên từ danh bạ có thể thừa dấu cách (đầu, cuối, giữa các từ) hoặc để trống (None hoặc "").
    # split() không đối số tách theo mọi khoảng trắng và bỏ phần rỗng, join gộp lại bằng đúng một dấu cách
    clean_name = " ".join((name or "").split())
    if clean_name == "":
        clean_name = "Không rõ người nhận"
    return "Chuyển tiền cho " + clean_name + ": " + format_money(amount) + "đ"


for value in (0, 950, 1000, 1005, 45000, 1234567, 1000005, 2500000000, -1500000):
    print(format_money(value))
print(receipt_line("  Nguyễn   Văn  An ", 1005000))
print(receipt_line("   ", 20000))
