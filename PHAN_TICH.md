# Phân tích và thiết kế: Mobifone Call Queue CLI

## 1. Input / Output của từng chức năng

| Chức năng | Input | Output khi hợp lệ | Trường hợp lỗi / bẫy |
|---|---|---|---|
| 1. Xem hàng chờ | Không có | In lần lượt các cuộc gọi từ đầu đến cuối theo dạng `1. CG001 | 0901234567`; cuối cùng in `Đang chờ: <n> cuộc gọi`. | Hàng rỗng thì không có dòng cuộc gọi, số lượng là `0`. Chức năng này chỉ đọc, không làm thay đổi hàng đợi. |
| 2. Có cuộc gọi đến | Chuỗi số điện thoại | Chuẩn hóa khoảng trắng hai đầu, cấp mã tiếp theo (`CGxxx`), thêm vào cuối hàng và in vị trí mới. | Sai định dạng (không đủ/thừa 10 chữ số, không bắt đầu bằng `0`, có ký tự không phải số) báo `Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`. Số đã có trong hàng chờ báo `Số <số> đang trong hàng chờ`. Không tăng số mã đã cấp khi dữ liệu lỗi hoặc trùng. |
| 3. Nhận cuộc gọi | Không có | Lấy cuộc gọi đầu hàng và in `Đang nghe <mã> (<số>).` | Hàng rỗng báo `Không có cuộc gọi đang chờ`. Lấy cuộc gọi cuối cùng phải đặt cả `head` và `tail` về `None`. |
| 4. Xem cuộc gọi tiếp theo | Không có | Xem phần tử ở `head`, in `Tiếp theo: <mã> (<số>)`. | Hàng rỗng in `Không có cuộc gọi đang chờ.`. Không xóa phần tử, không giảm `_size`. |
| 5. Thoát | Lựa chọn `5` | In `Tổng đài kết thúc ca trực. Tạm biệt!` và dừng vòng lặp. | Không áp dụng. |
| Menu không hợp lệ | Chuỗi lựa chọn ngoài `1` đến `5` | Không áp dụng. | In `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` rồi quay lại menu. |

## 2. Luồng chương trình

### Khởi tạo

1. Tạo một `LinkedQueue` rỗng: `head = None`, `tail = None`, `_size = 0`.
2. Gọi `incoming` ba lần trong `make_queue()` để thêm ba số mẫu. Hàng chờ ban đầu là `CG001`, `CG002`, `CG003`.
3. Trong `main.py`, lặp hiển thị menu và đọc lựa chọn cho đến khi người dùng chọn `5`.

### Luồng từng chức năng

- **Xem hàng chờ:** gọi `waiting(queue)` để lấy các cuộc gọi theo thứ tự liên kết, in từng cuộc gọi; cuối cùng gọi `queue.size()` để in số lượng. Không thay đổi `head`, `tail`, `_size`.
- **Có cuộc gọi đến:** nhận chuỗi số; bỏ khoảng trắng đầu/cuối; kiểm tra chuỗi có đúng 10 ký tự số ASCII và ký tự đầu là `0`; kiểm tra số có trong tập `_waiting_phones` không. Nếu hợp lệ, tạo mã từ `issued + 1`, gọi `enqueue`, tăng `issued` và in vị trí bằng `size()` sau khi thêm.
- **Nhận cuộc gọi:** gọi `answer`; nếu hàng rỗng thì báo `ValueError` theo thông điệp nghiệp vụ. Nếu không rỗng, gọi `dequeue` để lấy `head`, cập nhật đầu hàng, giảm `_size` và loại số điện thoại khỏi tập số đang chờ.
- **Xem cuộc gọi tiếp theo:** gọi `peek`; nếu rỗng thì bắt `IndexError` và in thông báo; nếu có thì chỉ đọc `head.value`.
- **Thoát / nhập sai:** lựa chọn `5` kết thúc vòng lặp; lựa chọn khác in thông báo không hợp lệ và tiếp tục vòng lặp.

Các hàm nghiệp vụ trong `tong_dai.py` không đọc `input()` và không in `print()`. Việc nhập và hiển thị chỉ nằm trong `main.py`.

## 3. Sơ đồ `head`, `tail`

Ký hiệu `A`, `B`, `C`, `D` lần lượt là các cuộc gọi trong thứ tự đến. Mũi tên biểu diễn `next`.

### Hàng ban đầu có ba cuộc gọi

```text
head                         tail
  |                            |
  v                            v
 [A]  ------>  [B]  ------>  [C]  ------> None
_size = 3
```

### Thêm D vào cuối hàng (`enqueue(D)`)

```text
head                                      tail
  |                                         |
  v                                         v
 [A]  ------>  [B]  ------>  [C]  ------>  [D]  ------> None
_size = 4
```

### Nhận A (`dequeue()`)

```text
head                         tail
  |                            |
  v                            v
 [B]  ------>  [C]  ------>  [D]  ------> None
_size = 3
```

### Tiếp tục nhận B rồi C

Sau khi nhận B:

```text
head              tail
  |                 |
  v                 v
 [C]  ------>  [D]  ------> None
_size = 2
```

Sau khi nhận C:

```text
head       tail
  |          |
  v          v
 [D]  ------> None
_size = 1
```

### Nhận D, phần tử cuối cùng

```text
head = None
 tail = None
_size = 0
```

Cả hai con trỏ phải được đặt về `None`. Nếu chỉ đưa `head` về `None` mà giữ `tail` trỏ đến nút cũ, lần thêm tiếp theo có thể nối vào nút cũ nhưng `head` vẫn rỗng, làm hỏng hàng đợi.

### Có cuộc gọi E sau khi hàng đã rỗng

Vì `head` và `tail` đều là `None`, nút mới đồng thời là đầu và cuối:

```text
head, tail
    |
    v
   [E]  ------> None
_size = 1
```

### Vì sao cần cả `head` và `tail`?

- `head` cho biết cuộc gọi đến trước và sẽ được nhận tiếp theo. Nhờ vậy `dequeue()` lấy đầu hàng trực tiếp.
- `tail` cho biết vị trí cuối hàng. Nhờ vậy `enqueue()` nối nút mới vào cuối trực tiếp, không phải đi từ `head` qua từng nút.
- Nếu chỉ có `head`, muốn thêm cuối hàng phải duyệt toàn bộ danh sách để tìm nút cuối, mất `O(n)`.
- `_size` lưu sẵn số phần tử nên `size()` trả kết quả trong `O(1)`, không cần duyệt.

## 4. Big-O và so với `list.pop(0)`

Gọi `n` là số cuộc gọi đang chờ.

| Phương thức | Độ phức tạp | Giải thích |
|---|---:|---|
| `enqueue(value)` | `O(1)` | Tạo một nút và nối trực tiếp qua `tail`. |
| `dequeue()` | `O(1)` | Lấy `head`, chuyển `head` sang nút kế tiếp; không duyệt. |
| `peek()` | `O(1)` | Đọc trực tiếp `head.value`. |
| `is_empty()` | `O(1)` | Kiểm tra `_size`. |
| `size()` | `O(1)` | Trả về `_size` đã lưu. |
| Kiểm tra số đang chờ | `O(1)` trung bình | Tra cứu trong tập hợp `_waiting_phones`; tập hợp được cập nhật khi thêm và lấy cuộc gọi. |
| `waiting(queue)` | `O(n)` | Phải đi qua từng nút để tạo danh sách phục vụ hiển thị. |

`list.pop(0)` không phù hợp với hàng chờ dài vì sau khi xóa phần tử đầu, Python phải dịch chuyển các phần tử còn lại sang trái để lấp vị trí trống. Một lần lấy đầu hàng vì vậy tốn `O(n)`; lấy nhiều cuộc gọi khi hàng dài sẽ gây thêm nhiều công việc. Với hàng đợi liên kết, `dequeue()` chỉ đổi con trỏ `head`, nên luôn là `O(1)` và không phụ thuộc độ dài hàng chờ.

**Lưu ý:** `waiting()` được cung cấp sẵn và tạo list tạm để in danh sách. List này không được dùng làm cấu trúc lưu trữ hàng đợi; dữ liệu hàng chờ thực tế vẫn nằm trong các `Node` liên kết.
