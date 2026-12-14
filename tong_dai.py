"""Nghiệp vụ hàng chờ cuộc gọi tổng đài chăm sóc khách hàng Mobifone.

Cuộc gọi là tuple (mã, số điện thoại); gọi trước được nghe trước. Hàng chờ là LinkedQueue: danh sách liên kết đơn
có head (cuộc gọi được nhận tiếp theo), tail (cuộc gọi vừa đến) và _size. Không dùng list Python để lưu hàng chờ.
"""


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


# Hai hàm phụ cập nhật tập số điện thoại đang chờ.
# Tập hợp giúp kiểm tra số gọi lại trong O(1) trung bình, không cần duyệt danh sách liên kết.
def _register_phone(queue, value):
    if isinstance(value, tuple) and len(value) == 2:
        phone = value[1]
        if isinstance(phone, str):
            queue._waiting_phones.add(phone)


def _unregister_phone(queue, value):
    if isinstance(value, tuple) and len(value) == 2:
        phone = value[1]
        if isinstance(phone, str):
            queue._waiting_phones.discard(phone)


class LinkedQueue:
    """Hàng đợi: thêm ở tail, lấy ở head."""

    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0
        self.issued = 0
        self._waiting_phones = set()

    def enqueue(self, value):
        """Thêm value vào cuối hàng."""
        new_node = Node(value)

        if self.is_empty():
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node

        self._size += 1
        _register_phone(self, value)

    def dequeue(self):
        """Lấy và trả về phần tử đầu hàng; rỗng báo IndexError("hàng đợi rỗng")."""
        if self.is_empty():
            raise IndexError("hàng đợi rỗng")

        value = self.head.value
        self.head = self.head.next
        self._size -= 1
        _unregister_phone(self, value)

        # Khi lấy phần tử cuối cùng, cả hai đầu đều phải trở về None.
        if self.head is None:
            self.tail = None

        return value

    def peek(self):
        """Trả về phần tử đầu hàng, không lấy ra; rỗng báo IndexError("hàng đợi rỗng")."""
        if self.is_empty():
            raise IndexError("hàng đợi rỗng")
        return self.head.value

    def is_empty(self):
        """True nếu hàng đợi rỗng."""
        return self._size == 0

    def size(self):
        """Số phần tử, không duyệt."""
        return self._size


def incoming(queue, phone_text):
    """Thêm cuộc gọi đến sau khi kiểm tra số điện thoại và số đang chờ."""
    # Chuẩn hóa khoảng trắng; chỉ chấp nhận đúng 10 chữ số ASCII bắt đầu bằng 0.
    if not isinstance(phone_text, str):
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")

    phone = phone_text.strip()
    valid_phone = (
        len(phone) == 10
        and phone[0] == "0"
        and all("0" <= character <= "9" for character in phone)
    )
    if not valid_phone:
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")

    if phone in queue._waiting_phones:
        raise ValueError(f"Số {phone} đang trong hàng chờ")

    # Số lượt chỉ tăng khi cuộc gọi được thêm thành công, không cấp lại mã cũ.
    call_code = f"CG{queue.issued + 1:03d}"
    call = (call_code, phone)
    queue.enqueue(call)
    queue.issued += 1
    return call


def answer(queue):
    """Nhận cuộc gọi đầu hàng; hàng trống báo ValueError."""
    if queue.is_empty():
        raise ValueError("Không có cuộc gọi đang chờ")
    return queue.dequeue()


def make_queue():
    """Có sẵn. Hàng chờ mẫu 3 cuộc gọi."""
    queue = LinkedQueue()
    for phone in ["0901234567", "0912000111", "0388765432"]:
        incoming(queue, phone)
    return queue


def waiting(queue):
    """Có sẵn. List các cuộc gọi đang chờ, đầu hàng trước (chỉ để in)."""
    result, current = [], queue.head
    while current is not None:
        result.append(current.value)
        current = current.next
    return result
