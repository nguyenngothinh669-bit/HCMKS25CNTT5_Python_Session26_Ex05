from abc import ABC, abstractmethod

class Equipment(ABC):
    """Lớp trừu tượng định nghĩa khung chuẩn cho mọi trang bị"""
    
    @abstractmethod
    def calculate_total_damage(self):
        """Bắt buộc các lớp con phải tự định nghĩa công thức sát thương"""
        pass

    def __gt__(self, other):
        """Nạp chồng toán tử > (Thẩm định vũ khí)"""
        if not isinstance(other, Equipment):
            raise TypeError("Chỉ có thể dung hợp/so sánh giữa các trang bị!")
        return self.calculate_total_damage() > other.calculate_total_damage()

class Weapon(Equipment):
    """Lớp vũ khí vật lý cơ bản"""
    
    def __init__(self, name, base_damage, upgrade_level=0):
        self.name = name
        self.base_damage = base_damage
        self.upgrade_level = upgrade_level

    def calculate_total_damage(self):
        """Sát thương = Sát thương gốc + (Cấp cường hóa * 10)"""
        return self.base_damage + (self.upgrade_level * 10)

    def __add__(self, other):
        """Nạp chồng toán tử + (Dung hợp vũ khí)"""
        if not isinstance(other, Equipment):
            raise TypeError("Chỉ có thể dung hợp/so sánh giữa các trang bị!")
        
        new_name = f"Fusion({self.name} + {other.name})"
        new_base = self.base_damage + other.base_damage
        new_upgrade = self.upgrade_level + other.upgrade_level
        
        return Weapon(new_name, new_base, new_upgrade)

class MagicMixin:
    """Lớp Mixin cung cấp thêm thuộc tính phép thuật"""
    
    def __init__(self, magic_power):
        self.magic_power = magic_power

    def cast_glow(self):
        print("✨ Vũ khí đang phát sáng bởi luồng ma lực! ✨")

class MagicSword(Weapon, MagicMixin):
    """Kiếm ma thuật: Đa kế thừa từ Weapon và MagicMixin"""
    
    def __init__(self, name, base_damage, upgrade_level, magic_power):
        # Khởi tạo tường minh để đảm bảo lấy đúng thuộc tính của cả 2 lớp cha (MRO)
        Weapon.__init__(self, name, base_damage, upgrade_level)
        MagicMixin.__init__(self, magic_power)

    def calculate_total_damage(self):
        """Sát thương = Sát thương vật lý + Sức mạnh phép thuật"""
        physical_dmg = super().calculate_total_damage()
        return physical_dmg + self.magic_power



def get_valid_int(prompt):
    """Hàm hỗ trợ ép kiểu và kiểm tra giá trị đầu vào > 0"""
    while True:
        try:
            value = int(input(prompt))
            if value <= 0:
                print("Giá trị phải lớn hơn 0!\n")
                continue
            return value
        except ValueError:
            print("Vui lòng nhập một số nguyên hợp lệ!\n")

def main():
    inventory = []
    
    while True:
        print("\n===== LÒ RÈN VŨ KHÍ RIKKEI STUDIOS ===================")
        print("1. Xem kho vũ khí & Sát thương tổng")
        print("2. Rèn Vũ khí Vật lý (Tạo Weapon)")
        print("3. Rèn Kiếm Ma Thuật (Tạo MagicSword)")
        print("4. Thẩm định vũ khí (So sánh lớn hơn)")
        print("5. Dung hợp vũ khí (Cộng dồn cấp độ)")
        print("6. Thoát game")
        print("======================================================")
        
        choice = input("Chọn chức năng (1-6): ")

        # --- CHỨC NĂNG 1: XEM KHO ---
        if choice == '1':
            print("\n--- KHO VŨ KHÍ CỦA NGƯỜI CHƠI ---")
            if not inventory:
                print("Kho vũ khí hiện đang trống.")
                print("Vui lòng rèn vũ khí bằng Chức năng 2 hoặc Chức năng 3.")
            else:
                print(f"{'STT':<4} | {'Tên vũ khí':<25} | {'Loại':<12} | {'Cấp':<5} | {'Sát thương tổng'}")
                print("-" * 80)
                for i, item in enumerate(inventory, 1):
                    item_type = item.__class__.__name__
                    total_dmg = item.calculate_total_damage()
                    print(f"{i:<4} | {item.name.title():<25} | {item_type:<12} | {item.upgrade_level:<5} | {total_dmg}")

        # --- CHỨC NĂNG 2: RÈN WEAPON ---
        elif choice == '2':
            print("\n--- RÈN VŨ KHÍ VẬT LÝ ---")
            name = input("Nhập tên vũ khí: ")
            base_dmg = get_valid_int("Nhập sát thương gốc: ")
            upgrade_lvl = get_valid_int("Nhập cấp cường hóa: ")
            
            new_weapon = Weapon(name, base_dmg, upgrade_lvl)
            inventory.append(new_weapon)
            
            print("\n>> Rèn vũ khí vật lý thành công!")
            print(f"Tên vũ khí: {new_weapon.name.title()}")
            print("Loại: Weapon")
            print(f"Cấp cường hóa: {new_weapon.upgrade_level}")
            print(f"Sát thương tổng: {new_weapon.calculate_total_damage()}")

        # --- CHỨC NĂNG 3: RÈN MAGIC SWORD ---
        elif choice == '3':
            print("\n--- RÈN KIẾM MA THUẬT ---")
            name = input("Nhập tên kiếm ma thuật: ")
            base_dmg = get_valid_int("Nhập sát thương gốc: ")
            upgrade_lvl = get_valid_int("Nhập cấp cường hóa: ")
            magic_pwr = get_valid_int("Nhập sức mạnh phép thuật: ")
            
            new_magic_sword = MagicSword(name, base_dmg, upgrade_lvl, magic_pwr)
            inventory.append(new_magic_sword)
            
            print("\n>> Rèn kiếm ma thuật thành công!")
            print(f"Tên vũ khí: {new_magic_sword.name.title()}")
            print("Loại: MagicSword")
            print(f"Cấp cường hóa: {new_magic_sword.upgrade_level}")
            print(f"Sát thương gốc: {new_magic_sword.base_damage}")
            print(f"Sức mạnh phép thuật: {new_magic_sword.magic_power}")
            print(f"Sát thương tổng: {new_magic_sword.calculate_total_damage()}")

        # --- CHỨC NĂNG 4: THẨM ĐỊNH ---
        elif choice == '4':
            print("\n--- THẨM ĐỊNH VŨ KHÍ ---")
            if len(inventory) < 2:
                print("Cần ít nhất 2 vũ khí trong kho để thẩm định!")
                continue
            
            wp1 = inventory[0]
            wp2 = inventory[1]
            
            print("Vũ khí thứ nhất:")
            print(f"{wp1.name.title()} | Loại: {wp1.__class__.__name__} | Sát thương: {wp1.calculate_total_damage()}\n")
            print("Vũ khí thứ hai:")
            print(f"{wp2.name.title()} | Loại: {wp2.__class__.__name__} | Sát thương: {wp2.calculate_total_damage()}\n")
            
            try:
                
                if wp1 > wp2:
                    print(f"Kết quả: {wp1.name.title()} mạnh hơn {wp2.name.title()}.")
                elif wp2 > wp1:
                    print(f"Kết quả: {wp2.name.title()} mạnh hơn {wp1.name.title()}.")
                else:
                    print("Kết quả: Hai vũ khí có sức mạnh ngang nhau.")
            except TypeError as e:
                print(f"Lỗi hệ thống: {e}")

        # --- CHỨC NĂNG 5: DUNG HỢP ---
        elif choice == '5':
            print("\n--- DUNG HỢP VŨ KHÍ ---")
            if len(inventory) < 2:
                print("Cần ít nhất 2 vũ khí trong kho để dung hợp!")
                continue
            
            print("Đang dung hợp 2 vũ khí đầu tiên trong kho...\n")
            wp1 = inventory.pop(0)
            wp2 = inventory.pop(0)
            
            print(f"Vũ khí 1: {wp1.name.title()} | Cấp: {wp1.upgrade_level} | Sát thương: {wp1.base_damage} (base_damage)")
            print(f"Vũ khí 2: {wp2.name.title()} | Cấp: {wp2.upgrade_level} | Sát thương: {wp2.base_damage} (base_damage)\n")
            
            try:
                
                new_weapon = wp1 + wp2
                inventory.insert(0, new_weapon)
                
                print(">> Dung hợp vũ khí thành công!")
                print(f"Đã xóa khỏi kho: {wp1.name.title()}")
                print(f"Đã xóa khỏi kho: {wp2.name.title()}\n")
                
                print(f"Vũ khí mới: {new_weapon.name}")
                print("Loại: Weapon")
                print(f"Cấp cường hóa: {new_weapon.upgrade_level}")
                print(f"Sát thương tổng: {new_weapon.calculate_total_damage()}")
            except TypeError as e:
                print(f"Lỗi hệ thống: {e}")
        
                inventory.insert(0, wp2)
                inventory.insert(0, wp1)

        elif choice == '6':
            print("\nThoát Lò Rèn. Hẹn gặp lại Anh hùng!")
            break
            
        else:
            print("\nLựa chọn không hợp lệ, vui lòng chọn từ 1 đến 6.")

if __name__ == "__main__":
    main()