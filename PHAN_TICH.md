# Phân tích: định dạng số tiền trên biên lai MoMo

## 1. Input / Output của từng hàm

| Hàm | Input | Output |
|---|---|---|
| `format_money(amount)` | `amount`: int (đồng, có thể âm) | str: các nhóm ba chữ số cách nhau bằng dấu chấm, tính từ phải sang; số âm có `-` ở đầu |
| `receipt_line(name, amount)` | `name`: str (có thể thừa dấu cách, trống hoặc `None`), `amount`: int | str: `Chuyển tiền cho <tên>: <số tiền>đ` |

Các trường hợp:

| Trường hợp | Kết quả |
|---|---|
| Thường: `format_money(1234567)` | `"1.234.567"` |
| Bẫy 1, số dưới 1.000: `0`, `7`, `950` | `"0"`, `"7"`, `"950"` (không có dấu chấm) |
| Bẫy 2, nhóm có chữ số 0: `1005`, `1000005` | `"1.005"`, `"1.000.005"` |
| Bẫy 3, số âm: `-1500000`, `-999` | `"-1.500.000"`, `"-999"` |
| Bẫy 4, số rất lớn: `2500000000` | `"2.500.000.000"` |
| Bẫy 5, tên chỉ gồm dấu cách (hoặc rỗng, `None`) | `Chuyển tiền cho Không rõ người nhận: 20.000đ` |
| Tên thừa dấu cách: `"  Nguyễn   Văn  An "` | `Chuyển tiền cho Nguyễn Văn An: 1.005.000đ` |

## 2. Ba câu hỏi kiểm tra cho `format_money`

1. **Trường hợp cơ sở là gì?** `amount < 1000` thì trả về `str(amount)`, không có dấu chấm (kể cả 0, 7, 950).
2. **Phần ghép từ kết quả nhỏ hơn ra sao?** Với `amount >= 1000`: `format_money(amount // 1000) + "." + ba chữ số cuối`. Ba chữ số cuối là `amount % 1000` **bù số 0 cho đủ ba chữ số** (5 thành `"005"`, 50 thành `"050"`, 0 thành `"000"`).
3. **Mỗi lần gọi tiến về cơ sở thế nào?** `amount // 1000` luôn nhỏ hơn `amount` (với `amount >= 1000`) và mất đúng ba chữ số, nên sau hữu hạn lần gọi số sẽ xuống dưới 1.000 và dừng.

## 3. Chạy tay `format_money(1005000)` và chỗ sinh ra `1.5.0`

| Lời gọi | `amount` | Phần đầu (`// 1000`) | Ba chữ số cuối (`% 1000`) | Khi quay lên trả về |
|---|---|---|---|---|
| 1 | 1005000 | 1005 | 0, bù thành `"000"` | `"1.005"` + `"."` + `"000"` = **`"1.005.000"`** |
| 2 | 1005 | 1 | 5, bù thành `"005"` | `"1"` + `"."` + `"005"` = `"1.005"` |
| 3 | 1 | (không còn, đây là cơ sở) | | `"1"` |

Cách viết nhanh ra `1.5.0` vì **không bù số 0**: lấy thẳng `str(amount % 1000)`.

- Lời gọi 2: ba chữ số cuối là 5, viết nhanh ra `"5"` thay vì `"005"`, được `"1" + "." + "5"` = `"1.5"`.
- Lời gọi 1: ba chữ số cuối là 0, viết nhanh ra `"0"` thay vì `"000"`, được `"1.5" + "." + "0"` = **`"1.5.0"`**.

Lý do: `amount % 1000` là một **số**, mà số thì mất các chữ số 0 ở đầu. Nhóm sau nhóm đầu phải luôn có đúng ba chữ số.

## 4. Số âm xử lý ở đâu?

Xử lý **trước khi đệ quy**, ở đầu hàm: nếu `amount < 0` thì trả về `"-" + format_money(-amount)`.

- **Không để ở phần ghép:** mỗi tầng đệ quy sẽ gắn thêm một dấu `-` hoặc dấu chấm lệch chỗ, dấu `-` bị chen vào giữa các nhóm (kiểu `"-1.-500"`).
- **Không nhét vào trường hợp cơ sở:** phép chia và chia lấy dư của Python với số âm làm tròn về phía âm vô cực, không cho ra các nhóm chữ số mà ta cần. Ví dụ `-1005 // 1000 = -2` và `-1005 % 1000 = 995`, ra `"-2.995"` thay vì `"-1.005"`.
- **Xử lý trước** thì dấu `-` chỉ gắn đúng một lần ở đầu, và mọi lời gọi bên dưới chỉ gặp số không âm nên các câu trả lời ở mục 2 vẫn đúng. Hàm vẫn kết thúc vì `-amount > 0` rồi đi vào nhánh số không âm.

## 5. Số lời gọi và `RecursionError`

Đo bằng chương trình số lời gọi `format_money` theo số chữ số d (số dương):

| d | 1 | 3 | 4 | 6 | 7 | 10 | 19 |
|---|---|---|---|---|---|---|---|
| Số lời gọi | 1 | 1 | 2 | 2 | 3 | 4 | 7 |

Mỗi lời gọi bỏ đi ba chữ số, nên **số lời gọi là ⌈d/3⌉** (số âm thêm 1 lời gọi cho bước bỏ dấu `-`).

**Không cần lo `RecursionError`.** Giới hạn mặc định của Python là khoảng 1.000 lời gọi, tương ứng số có khoảng 3.000 chữ số. Số tiền thực tế chỉ cỡ 10 đến 19 chữ số, nghĩa là tối đa khoảng 7 lời gọi. Mình cũng thử số 2.500 chữ số (khoảng 834 lời gọi) vẫn chạy bình thường.

## 6. Cách `str(amount)` rồi chèn dấu chấm từ phải sang

- **Không cần đệ quy:** có thể dùng vòng lặp, hoặc cắt chuỗi từng đoạn ba ký tự từ phải sang.
- **Ưu điểm:** các nhóm lấy thẳng từ chuỗi nên giữ nguyên chữ số 0, không phải bù số 0, tránh được đúng lỗi `1.5.0`.
- **Nhược điểm:** phải tự xử lý trường hợp độ dài chuỗi không chia hết cho 3 (nhóm đầu chỉ có 1 hoặc 2 chữ số) và dấu `-` ở đầu chuỗi; sai chỗ này thì ra `".123.456"` hoặc `"-.500"`.
- **Cách chia cho 1000** chỉ dùng phép tính số, ngắn và đúng theo ý đệ quy của nhóm, nhưng phải nhớ bù số 0.

## 7. Bộ dữ liệu thử

Kết quả mong đợi tính tay trước khi chạy; kết quả chạy thật là chuỗi mà `format_money` / `receipt_line` trả về (đã kiểm tra khớp trong `kiem_tra.py`).

| # | Bẫy | Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|---|---|
| 1 | 1 | `format_money(0)` | `0` | `0` ✔ |
| 2 | 1 | `format_money(950)` | `950` | `950` ✔ |
| 3 | 2 | `format_money(1005)` | `1.005` | `1.005` ✔ |
| 4 | 2 | `format_money(1000005)` | `1.000.005` | `1.000.005` ✔ |
| 5 | 2 | `format_money(1005000)` | `1.005.000` | `1.005.000` ✔ |
| 6 | 3 | `format_money(-1500000)` | `-1.500.000` | `-1.500.000` ✔ |
| 7 | 3 | `format_money(-999)` | `-999` | `-999` ✔ |
| 8 | 4 | `format_money(2500000000)` | `2.500.000.000` | `2.500.000.000` ✔ |
| 9 | 5 | `receipt_line("   ", 20000)` | `Chuyển tiền cho Không rõ người nhận: 20.000đ` | giống mong đợi ✔ |
| 10 | tên thừa dấu cách | `receipt_line("  Nguyễn   Văn  An ", 1005000)` | `Chuyển tiền cho Nguyễn Văn An: 1.005.000đ` | giống mong đợi ✔ |

Ngoài ra `kiem_tra.py` còn so sánh `format_money` với cách định dạng có sẵn của Python (chỉ dùng để kiểm tra) trên khoảng 22.000 số, gồm mọi số từ -20.000 đến 20.000 và 2.000 số ngẫu nhiên tới 10¹⁸, và tất cả đều khớp.

## 8. Độ phức tạp

- **Theo d (số chữ số):** số lời gọi là ⌈d/3⌉, mỗi lời gọi làm O(1) phép tính (với số nguyên cỡ máy), nên thời gian **O(d)**. Bộ nhớ ngăn xếp cũng O(d).
- **Theo giá trị n của số tiền:** số chữ số d = ⌊log₁₀ n⌋ + 1, nên thời gian **O(log n)**.

Hai cách ghi **đều đúng vì chúng nói về cùng một đại lượng**: d và log n chỉ khác nhau một hằng số. Ghi theo d dễ hình dung hơn (mỗi 3 chữ số một lời gọi), ghi theo n tiện so sánh với các thuật toán khác theo giá trị đầu vào. Điều quan trọng là thời gian **không** tăng theo giá trị n, nên số tiền lớn gấp triệu lần chỉ tốn thêm vài lời gọi.
