# Báo Cáo Phân Tích & Thiết Kế Hệ Thống: Lò Rèn Vũ Khí Rikkei Studios (Blacksmith System)

## 1. Abstract Base Class — Vai trò của lớp `Equipment`

### Vai trò trong kiến trúc

`Equipment` đóng vai trò là **hợp đồng (contract)** chung cho mọi loại trang bị trong game. Nó không chứa logic nghiệp vụ cụ thể nào, mà chỉ định nghĩa **một abstract method duy nhất**: `calculate_total_damage()`. Đây là điểm neo để toàn bộ hệ thống — từ kho đồ (`inventory`), đến menu hiển thị, đến các phép so sánh/dung hợp — có thể xử lý mọi loại vũ khí (`Weapon`, `MagicSword`, và cả những loại tương lai) một cách **đồng nhất**, mà không cần biết chi tiết bên trong từng loại.

Nói cách khác, `Equipment` không phải là "khuôn vũ khí cụ thể" mà là **lời cam kết**: "bất kỳ thứ gì tự xưng là Equipment thì chắc chắn có khả năng tự tính sát thương của chính nó."

### `@abstractmethod` ngăn chặn lỗi gì cho lập trình viên hậu bối?

Giả sử sau này có một lập trình viên mới thêm lớp `Bow` (Cung tên) kế thừa từ `Equipment`, nhưng **vô tình quên** viết hàm `calculate_total_damage()` cho nó (có thể vì copy-paste lớp khác rồi xóa thiếu, hoặc đơn giản là quên).

- **Nếu không có `@abstractmethod`:** Python vẫn cho phép khởi tạo `Bow(...)` bình thường. Lỗi sẽ "ngủ yên" cho đến khi có đoạn code nào đó gọi `bow_instance.calculate_total_damage()` — ví dụ ở Chức năng 1 khi duyệt kho đồ. Lúc đó chương trình mới ném ra `AttributeError`, **giữa lúc server đang chạy thực tế**, có thể là khi người chơi đang xem kho đồ của họ — một lỗi runtime khó dự đoán và khó tái hiện trong giai đoạn test.
- **Nếu có `@abstractmethod`:** lỗi bị chặn **ngay từ lúc khởi tạo** — `Bow(...)` sẽ ném `TypeError: Can't instantiate abstract class Bow without an implementation for abstract method 'calculate_total_damage'`. Lập trình viên phát hiện lỗi **ngay khi viết code/chạy thử**, trước khi đoạn code đó kịp được đưa vào production.

→ Đây là nguyên lý **Fail Fast**: biến một lỗi tiềm ẩn, chỉ phát hiện được khi đúng nhánh code chạy tới, thành một lỗi tường minh, phát hiện được ngay tại thời điểm khởi tạo object.

---

## 2. Multiple Inheritance & MRO — Lớp `MagicSword`

### Thứ tự phân giải phương thức (MRO) của `MagicSword`

Với khai báo `class MagicSword(Weapon, MagicMixin)`, trong đó `Weapon(Equipment)` và `Equipment(ABC)`, MRO thực tế mà Python tính toán (theo giải thuật C3 linearization) là:

```
MagicSword → Weapon → Equipment → ABC → MagicMixin → object
```

**Điểm đáng lưu ý:** `MagicMixin` bị đẩy xuống **sau** `ABC`, không nằm ngay sau `Weapon` như nhiều người trực giác nghĩ. Điều này xảy ra vì `MagicMixin` là một lớp độc lập (chỉ kế thừa từ `object`), không có quan hệ "họ hàng" với nhánh `Weapon → Equipment → ABC`, nên giải thuật C3 đặt nó vào vị trí cuối cùng có thể, ngay trước `object`. Đây là lý do tài liệu thiết kế **luôn phải in/kiểm tra MRO thật** (qua `ClassName.__mro__`) trước khi viết `__init__`, vì trực giác có thể đánh lừa lập trình viên.

### Cách viết `__init__` để cả `Weapon` và `MagicMixin` được khởi tạo đầy đủ

Chiến lược dùng là **cooperative multiple inheritance** với `**kwargs`:

- `Weapon.__init__(self, name, base_damage, upgrade_level=0, **kwargs)`: tự gán 3 thuộc tính riêng của mình, sau đó gọi `super().__init__(**kwargs)` để đẩy phần tham số còn lại (nếu có) tiếp tục đi theo MRO.
- `MagicMixin.__init__(self, magic_power, **kwargs)`: tự gán `magic_power`, rồi cũng gọi `super().__init__(**kwargs)` để đi tiếp.
- `MagicSword.__init__(self, name, base_damage, upgrade_level, magic_power)`: **không** tự gán thuộc tính nào cả, mà gọi một lệnh `super().__init__(...)` duy nhất, truyền **toàn bộ 4 tham số dưới dạng keyword argument** (`name=name, base_damage=base_damage, upgrade_level=upgrade_level, magic_power=magic_power`).

Khi `MagicSword(...)` được gọi, luồng thực thi đi như sau theo đúng MRO đã xác định ở trên:

1. `MagicSword.__init__` gọi `super().__init__(**toàn bộ 4 tham số)` → theo MRO, lệnh `super()` này trỏ đến **`Weapon`** (lớp tiếp theo trong MRO, không phải `MagicMixin`).
2. `Weapon.__init__` nhận được cả 4 tham số, **rút riêng** `name`, `base_damage`, `upgrade_level` cho mình, còn `magic_power` thì nằm gọn trong `**kwargs` (vì `Weapon.__init__` không có tham số tên `magic_power` được khai báo rõ). Sau đó gọi `super().__init__(**kwargs)` — kwargs lúc này chỉ còn `magic_power`.
3. Theo MRO, `super()` ở bước này không nhảy thẳng đến `MagicMixin` ngay, mà đi qua **`Equipment`** trước (vì `Equipment` đứng giữa `Weapon` và `MagicMixin` trong MRO). Vì `Equipment` (ABC) không tự định nghĩa `__init__` riêng, nó kế thừa hành vi `__init__` mặc định và việc gọi `super().__init__(**kwargs)` tiếp tục được chuyển tiếp đến lớp kế tiếp trong MRO — **`MagicMixin`**.
4. `MagicMixin.__init__` nhận được `magic_power` còn sót lại trong `kwargs`, gán cho `self.magic_power`, rồi gọi `super().__init__()` (kwargs giờ đã rỗng) để kết thúc chuỗi tại `object`.

**Kết quả:** đối tượng `MagicSword` cuối cùng có đầy đủ cả 4 thuộc tính: `name`, `base_damage`, `upgrade_level` (từ `Weapon`) và `magic_power` (từ `MagicMixin`) — không bị rơi rớt thuộc tính nào, vì mỗi lớp chỉ "lấy phần của mình" và luôn đẩy phần dư qua `**kwargs` cho lớp tiếp theo trong MRO xử lý. Đây chính là cách giải quyết **Bẫy 3**.

---

## 3. Polymorphism — Tính đa hình ở Chức năng 1

Khi duyệt qua `inventory` (danh sách có thể chứa lẫn cả `Weapon` và `MagicSword`), vòng lặp chỉ cần viết:

```
for item in inventory:
    print(item.name, item.upgrade_level, item.calculate_total_damage())
```

Đây thể hiện Đa hình theo đúng tinh thần **Duck Typing**:

- Vòng lặp **không cần if/else** để kiểm tra "nếu đây là `Weapon` thì tính kiểu A, nếu là `MagicSword` thì tính kiểu B" — nó chỉ tin tưởng rằng bất kỳ object nào trong `inventory` cũng có hàm `calculate_total_damage()` (vì tất cả đều là con cháu của `Equipment`, vốn ép buộc điều này qua `@abstractmethod`).
- Khi gọi `item.calculate_total_damage()`, **hành vi thực thi khác nhau tùy theo kiểu thực sự của object** tại runtime: với `Weapon` là công thức `base_damage + upgrade_level*10`, với `MagicSword` là công thức có cộng thêm `magic_power`. Cùng một lời gọi hàm, hai kết quả tính toán khác nhau, tùy vào "con vật" thực sự đứng sau biến `item` — đúng bản chất của Đa hình.
- Lợi ích thực tế: nếu Studio sau này thêm `Bow` hay bất kỳ loại vũ khí mới nào kế thừa `Equipment` và tự định nghĩa `calculate_total_damage()` riêng, **toàn bộ logic ở Chức năng 1 không cần sửa một dòng nào** — đúng tinh thần Open/Closed Principle.

---

## 4. Operator Overloading — Mã giả (Pseudocode) cho `__add__` trong `Weapon`

```
HÀM __add__(self, other):
    NẾU other KHÔNG PHẢI là instance của Equipment:
        RAISE TypeError("Chỉ có thể dung hợp/so sánh giữa các trang bị!")

    new_name      = "Fusion(" + self.name + " + " + other.name + ")"
    new_base      = self.base_damage + other.base_damage
    new_level     = self.upgrade_level + other.upgrade_level

    TRẢ VỀ Weapon(new_name, new_base, new_level)
```

### Tham số nhận vào
- `self`: đối tượng `Weapon` đứng **bên trái** dấu `+` (ví dụ `inventory[0]`).
- `other`: đối tượng đứng **bên phải** dấu `+` (ví dụ `inventory[1]`) — có thể là `Weapon`, `MagicSword`, hoặc bất kỳ giá trị nào người chơi vô tình truyền vào (số, chuỗi...).

### Kiểu dữ liệu trả về
- Hàm trả về **một đối tượng `Weapon` mới** (luôn luôn là `Weapon`, **không bao giờ** là `MagicSword`, đúng như yêu cầu đề bài) — vì công thức tính sát thương của vũ khí dung hợp chỉ dựa trên `base_damage` và `upgrade_level` cộng dồn, không có khái niệm `magic_power` cộng dồn trong phép dung hợp này. Ngay cả khi `other` là một `MagicSword`, phép `__add__` vẫn chỉ đọc hai thuộc tính `base_damage`/`upgrade_level` chung mà `MagicSword` kế thừa từ `Weapon`, rồi tạo ra một `Weapon` thuần.
- Nếu `other` không phải `Equipment` (ví dụ một số nguyên), hàm **không trả về gì cả** mà `raise TypeError` ngay từ đầu — đây chính là cơ chế chống **Bẫy 2**. Logic tương tự cũng được áp dụng cho `__gt__`: kiểm tra `isinstance(other, Equipment)` trước khi so sánh `calculate_total_damage()` giữa hai bên.

---

## 5. Tổng kết cơ chế chống bẫy

| Bẫy | Nguyên nhân nếu thiết kế sai | Giải pháp kiến trúc |
|---|---|---|
| Bẫy 1 — Khởi tạo `Equipment()` trực tiếp | Quên kế thừa `ABC` hoặc quên `@abstractmethod` | `class Equipment(ABC)` + `@abstractmethod def calculate_total_damage()` → Python tự chặn khởi tạo |
| Bẫy 2 — `weapon + 10` hoặc `weapon > 10` | `__add__`/`__gt__` không kiểm tra kiểu của `other` | Kiểm tra `isinstance(other, Equipment)` ngay đầu mỗi magic method, `raise TypeError(...)` nếu sai |
| Bẫy 3 — `MagicSword` thiếu `magic_power` (hoặc thiếu thuộc tính của `Weapon`) | `__init__` không hợp tác (không dùng `**kwargs` + `super()`), khiến chuỗi khởi tạo bị đứt giữa MRO | Mỗi lớp (`Weapon`, `MagicMixin`) tự rút đúng phần tham số mình cần, đẩy phần còn lại qua `**kwargs` và `super().__init__(**kwargs)`, đi đúng theo MRO thật của `MagicSword` (`MagicSword → Weapon → Equipment → ABC → MagicMixin → object`) |
