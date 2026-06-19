from abc import ABC, abstractmethod

class BaseProduct(ABC):
    warehouse_name = "Amazon Logistics"
    base_storage_fee = 5000
    
    def __init__(self, product_code, product_name):
        if type(self) == BaseProduct:
            raise TypeError("Cannot instantiate abstract class BaseProduct")
        self.product_code = product_code
        self.product_name = product_name
        self.__stock_quantity = 0
        
    @property
    def product_name(self):
        return self._product_name
        
    @product_name.setter
    def product_name(self, val):
        self._name_raw = val
        self._product_name = " ".join(val.split()).upper()
        
    @property
    def stock_quantity(self):
        return self.__stock_quantity
        
    def _update_stock(self, amount):
        self.__stock_quantity += amount
        
    @abstractmethod
    def import_stock(self, quantity):
        pass
        
    @abstractmethod
    def export_stock(self, quantity):
        pass
        
    def __add__(self, other):
        if isinstance(other, BaseProduct):
            return self.stock_quantity + other.stock_quantity
        return NotImplemented
        
    def __lt__(self, other):
        if isinstance(other, BaseProduct):
            return self.stock_quantity < other.stock_quantity
        return NotImplemented
        
    @staticmethod
    def validate_product_code(product_code):
        return len(product_code) == 10 and product_code[0].isalpha()
        
    @classmethod
    def update_warehouse_name(cls, new_name):
        cls.warehouse_name = new_name

class ColdStorageProduct(BaseProduct):
    def __init__(self, product_code, product_name, required_temperature):
        super().__init__(product_code, product_name)
        self.required_temperature = float(required_temperature)
        
    def import_stock(self, quantity):
        if quantity <= 0:
            raise ValueError("Số lượng nhập phải lớn hơn 0")
        self._update_stock(quantity)
        
    def export_stock(self, quantity):
        if quantity <= 0:
            raise ValueError("Số lượng xuất phải lớn hơn 0")
        loss = quantity * 0.05
        total_deduct = quantity + loss
        if self.stock_quantity >= total_deduct:
            self._update_stock(-total_deduct)
            return loss
        else:
            raise ValueError("Không đủ số lượng hàng tồn kho (tính cả hao hụt 5%)")
            
    def apply_cooling_cost(self):
        return self.stock_quantity * 3000

class HazardousProduct(BaseProduct):
    def __init__(self, product_code, product_name, max_safety_limit):
        super().__init__(product_code, product_name)
        self.max_safety_limit = int(max_safety_limit)
        
    def import_stock(self, quantity):
        if quantity <= 0:
            raise ValueError("Số lượng nhập phải lớn hơn 0")
        if self.stock_quantity + quantity > self.max_safety_limit:
            raise ValueError(f"Giao dịch thất bại! Số lượng nhập vào khiến tồn kho vượt quá hạn mức an toàn cho phép (Tối đa: {self.max_safety_limit}).")
        self._update_stock(quantity)
        
    def export_stock(self, quantity):
        if quantity <= 0:
            raise ValueError("Số lượng xuất phải lớn hơn 0")
        if self.stock_quantity >= quantity:
            self._update_stock(-quantity)
        else:
            raise ValueError("Không đủ số lượng tồn kho để xuất")

class HybridPremiumProduct(ColdStorageProduct, HazardousProduct):
    def __init__(self, product_code, product_name, required_temperature, max_safety_limit):
        ColdStorageProduct.__init__(self, product_code, product_name, required_temperature)
        HazardousProduct.__init__(self, product_code, product_name, max_safety_limit)
        
    def import_stock(self, quantity):
        HazardousProduct.import_stock(self, quantity)
        
    def export_stock(self, quantity):
        return ColdStorageProduct.export_stock(self, quantity)

class FedExCarrier:
    def ship_package(self, product, quantity):
        print(f"[Hệ thống FedEx]: Đang tiếp nhận mã sản phẩm {product.product_code}...")
        product.export_stock(quantity)

class DHLCarrier:
    def ship_package(self, product, quantity):
        print(f"[Hệ thống DHL]: Đang tiếp nhận mã sản phẩm {product.product_code}...")
        product.export_stock(quantity)

def dispatch_to_carrier(carrier_agent, product, quantity):
    if not hasattr(carrier_agent, "ship_package"):
        raise AttributeError("Đơn vị vận chuyển không hợp lệ hoặc chưa ký kết hợp đồng kỹ thuật")
    carrier_agent.ship_package(product, quantity)

def main():
    products = []
    current_product = None
    
    while True:
        print("\n===== AMAZON INVENTORY SIMULATOR PRO =====")
        print("1. Đăng ký mã hàng hóa mới (Chọn loại sản phẩm)")
        print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
        print("3. Giao dịch Nhập / Xuất kho (Đa hình)")
        print("4. Kiểm tra điều kiện bảo quản / Tính chi phí phụ trội")
        print("5. Kiểm tra tính năng gộp lô hàng & So sánh tồn kho (Overloading)")
        print("6. Điều phối vận chuyển qua Đối tác thứ ba (Duck Typing)")
        print("7. Thoát chương trình")
        print("==========================================")
        
        choice = input("Chọn chức năng (1-7): ")
        
        if choice == "1":
            print("\n--- CHỌN LOẠI SẢN PHẨM KHỞI TẠO ---")
            print("1. Cold Storage Product (Hàng Đông Lạnh)")
            print("2. Hazardous Product (Hàng Nguy Hiểm)")
            print("3. Hybrid Premium Product (Hàng Lai Cao Cấp)")
            type_choice = input("Chọn loại sản phẩm (1-3): ")
            
            code = input("Nhập mã sản phẩm 10 ký tự: ")
            if not BaseProduct.validate_product_code(code):
                print("Mã sản phẩm không hợp lệ! Phải gồm đúng 10 ký tự và bắt đầu bằng chữ.")
                continue
                
            name = input("Nhập tên sản phẩm: ")
            
            if type_choice == "1":
                temp = float(input("Nhập nhiệt độ bảo quản yêu cầu (độ C): "))
                current_product = ColdStorageProduct(code, name, temp)
                products.append(current_product)
                print(f"Đăng ký sản phẩm Đông Lạnh thành công!\nTên sản phẩm: {current_product.product_name}")
            elif type_choice == "2":
                limit = int(input("Nhập hạn mức an toàn tối đa: "))
                current_product = HazardousProduct(code, name, limit)
                products.append(current_product)
                print(f"Đăng ký sản phẩm Nguy Hiểm thành công!\nTên sản phẩm: {current_product.product_name}")
            elif type_choice == "3":
                temp = float(input("Nhập nhiệt độ bảo quản yêu cầu (độ C): "))
                limit = int(input("Nhập hạn mức an toàn tối đa: "))
                current_product = HybridPremiumProduct(code, name, temp, limit)
                products.append(current_product)
                print(f"Đăng ký sản phẩm Lai Cao Cấp thành công!\nTên sản phẩm: {current_product.product_name}")
                
        elif choice == "2":
            if current_product is None:
                print("Hệ thống chưa có sản phẩm. Vui lòng tạo sản phẩm ở Chức năng 1 trước.")
                continue
            print("\n--- THÔNG TIN SẢN PHẨM HIỆN TẠI ---")
            print(f"Loại sản phẩm: {type(current_product).__name__}")
            print(f"Chuỗi kho: {current_product.warehouse_name}")
            print(f"Mã sản phẩm: {current_product.product_code}")
            print(f"Tên sản phẩm: {current_product.product_name}")
            print(f"Số lượng tồn kho: {current_product.stock_quantity} đơn vị")
            if hasattr(current_product, "required_temperature"):
                print(f"Nhiệt độ yêu cầu: {current_product.required_temperature} độ C")
            if hasattr(current_product, "max_safety_limit"):
                print(f"Hạn mức an toàn tối đa: {current_product.max_safety_limit} đơn vị")
            print(f"Thứ tự kế thừa (MRO): {[cls.__name__ for cls in type(current_product).__mro__]}")
            
        elif choice == "3":
            if current_product is None:
                print("Hệ thống chưa có sản phẩm. Vui lòng tạo sản phẩm ở Chức năng 1 trước.")
                continue
            print("\n--- GIAO DỊCH NHẬP / XUẤT KHO ---")
            print("1. Nhập kho")
            print("2. Xuất kho")
            tx_choice = input("Chọn giao dịch (1-2): ")
            
            if tx_choice == "1":
                qty = int(input("Nhập số lượng nhập kho: "))
                try:
                    current_product.import_stock(qty)
                    print("Nhập kho thành công!")
                    print(f"Số lượng tồn kho cập nhật: {current_product.stock_quantity} đơn vị")
                except ValueError as e:
                    print(e)
            elif tx_choice == "2":
                qty = int(input("Nhập số lượng cần xuất: "))
                try:
                    loss = current_product.export_stock(qty)
                    print("Xuất kho thành công!")
                    print(f"Số lượng yêu cầu: {qty} đơn vị")
                    if loss is not None:
                        print(f"Số lượng hao hụt bảo quản (5%): {loss} đơn vị")
                        print(f"Tổng số lượng khấu trừ trong kho: {qty + loss} đơn vị")
                    print(f"Số lượng tồn kho còn lại: {current_product.stock_quantity} đơn vị")
                except ValueError as e:
                    print(e)
                    
        elif choice == "4":
            if current_product is None:
                print("Hệ thống chưa có sản phẩm. Vui lòng tạo sản phẩm ở Chức năng 1 trước.")
                continue
            if isinstance(current_product, ColdStorageProduct):
                print("\n--- TÍNH PHÍ BẢO QUẢN ĐÔNG LẠNH ---")
                print(f"Số lượng tồn kho hiện tại: {current_product.stock_quantity} đơn vị")
                print(f"Nhiệt độ yêu cầu: {current_product.required_temperature} độ C")
                cost = current_product.apply_cooling_cost()
                print(f"Chi phí làm lạnh phát sinh trong ngày: +{cost:,.0f} VND")
            else:
                print("Tính năng không hỗ trợ cho loại sản phẩm này.")
                
        elif choice == "5":
            if current_product is None:
                print("Hệ thống chưa có sản phẩm. Vui lòng tạo sản phẩm ở Chức năng 1 trước.")
                continue
            print("\n--- ĐỒNG BỘ & SO SÁNH TỒN KHÓ (OPERATOR OVERLOADING) ---")
            print(f"Sản phẩm hiện tại (A): {current_product.product_name} (Tồn kho: {current_product.stock_quantity} đơn vị)")
            
            other_prods = [p for p in products if p.product_code != current_product.product_code]
            if not other_prods:
                print("Hệ thống không có sản phẩm đối ứng khác để so sánh.")
                continue
                
            print("Danh sách sản phẩm khả dụng:")
            for idx, prod in enumerate(other_prods):
                print(f"{idx}. {prod.product_code} ({prod.product_name} - Tồn kho: {prod.stock_quantity} đơn vị)")
                
            other_idx = int(input("Chọn sản phẩm đối ứng (B) từ danh sách: "))
            other_product = other_prods[other_idx]
            
            is_lt = current_product < other_product
            if is_lt == NotImplemented:
                print("Lỗi kiểu dữ liệu khi thực hiện so sánh.")
            else:
                comp_str = "ÍT HƠN" if is_lt else "NHIỀU HƠN HOẶC BẰNG"
                print(f"[Kết quả So sánh (__lt__)]: Tồn kho sản phẩm A {comp_str} tồn kho sản phẩm B.")
                
            total_sum = current_product + other_product
            if total_sum == NotImplemented:
                print("Lỗi kiểu dữ liệu khi thực hiện cộng gộp.")
            else:
                print(f"[Kết quả Tổng hợp (__add__)]: Tổng số lượng tồn kho của cả 2 mã sản phẩm là: {total_sum} đơn vị.")
                
        elif choice == "6":
            if current_product is None:
                print("Hệ thống chưa có sản phẩm. Vui lòng tạo sản phẩm ở Chức năng 1 trước.")
                continue
            print("\n--- ĐIỀU PHỐI ĐƠN VỊ VẬN CHUYỂN NGOÀI ---")
            print("1. Vận chuyển qua đối tác FedEx")
            print("2. Vận chuyển qua đối tác DHL")
            carrier_choice = input("Chọn đối tác vận chuyển (1-2): ")
            qty = int(input("Nhập số lượng hàng hóa bàn giao: "))
            
            carrier = FedExCarrier() if carrier_choice == "1" else DHLCarrier()
            
            try:
                dispatch_to_carrier(carrier, current_product, qty)
                print("Xác thực đối tác bằng Duck Typing thành công!")
                print(f"Đơn vị vận chuyển đã tiếp nhận đơn hàng số lượng: {qty} đơn vị.")
                print(f"Số lượng tồn kho cập nhật: {current_product.stock_quantity} đơn vị.")
            except (ValueError, AttributeError) as e:
                print(e)
                
        elif choice == "7":
            print("Cảm ơn đã sử dụng hệ thống Amazon Inventory Simulator Pro!")
            break

if __name__ == "__main__":
    main()