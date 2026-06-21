from abc import ABC, abstractmethod


# =========================
# ABSTRACT BASE CLASS
# =========================

class BaseProduct(ABC):
    warehouse_name = "Amazon Logistics"
    base_storage_fee = 5000

    def __init__(self, product_code, product_name):
        self.product_code = product_code
        self.product_name = product_name
        self.__stock_quantity = 0

    @property
    def stock_quantity(self):
        return self.__stock_quantity

    def _set_stock_quantity(self, quantity):
        self.__stock_quantity = quantity

    @property
    def product_name(self):
        return self.__product_name

    @product_name.setter
    def product_name(self, value):
        self.__product_name = " ".join(
            value.strip().upper().split()
        )

    @abstractmethod
    def import_stock(self, quantity):
        pass

    @abstractmethod
    def export_stock(self, quantity):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseProduct):
            return NotImplemented

        return self.stock_quantity + other.stock_quantity

    def __lt__(self, other):
        if not isinstance(other, BaseProduct):
            return NotImplemented

        return self.stock_quantity < other.stock_quantity

    @staticmethod
    def validate_product_code(product_code):
        return (
            len(product_code) == 10
            and product_code[0].isalpha()
        )

    @classmethod
    def update_warehouse_name(cls, new_name):
        cls.warehouse_name = new_name

    def show_info(self):
        print("\n----- PRODUCT INFO -----")
        print(f"Type: {self.__class__.__name__}")
        print(f"Warehouse: {self.warehouse_name}")
        print(f"Code: {self.product_code}")
        print(f"Name: {self.product_name}")
        print(f"Stock: {self.stock_quantity}")


# =========================
# COLD STORAGE
# =========================

class ColdStorageProduct(BaseProduct):

    def __init__(
            self,
            product_code,
            product_name,
            required_temperature
    ):
        super().__init__(
            product_code,
            product_name
        )

        self.required_temperature = required_temperature

    def import_stock(self, quantity):
        self._set_stock_quantity(
            self.stock_quantity + quantity
        )

    def export_stock(self, quantity):

        loss = quantity * 0.05
        total = quantity + loss

        if total > self.stock_quantity:
            raise ValueError(
                "Not enough stock"
            )

        self._set_stock_quantity(
            self.stock_quantity - total
        )

        return loss

    def apply_cooling_cost(self):

        cost = (
            self.stock_quantity
            * 3000
        )

        return cost


# =========================
# HAZARDOUS
# =========================

class HazardousProduct(BaseProduct):

    def __init__(
            self,
            product_code,
            product_name,
            max_safety_limit
    ):
        super().__init__(
            product_code,
            product_name
        )

        self.max_safety_limit = max_safety_limit

    def import_stock(self, quantity):

        if (
            self.stock_quantity + quantity
            > self.max_safety_limit
        ):
            raise ValueError(
                "Exceed max safety limit"
            )

        self._set_stock_quantity(
            self.stock_quantity + quantity
        )

    def export_stock(self, quantity):

        if quantity > self.stock_quantity:
            raise ValueError(
                "Not enough stock"
            )

        self._set_stock_quantity(
            self.stock_quantity - quantity
        )


# =========================
# HYBRID PRODUCT
# =========================

class HybridPremiumProduct(
    ColdStorageProduct,
    HazardousProduct
):

    def __init__(
            self,
            product_code,
            product_name,
            required_temperature,
            max_safety_limit
    ):
        BaseProduct.__init__(
            self,
            product_code,
            product_name
        )

        self.required_temperature = required_temperature
        self.max_safety_limit = max_safety_limit

    def import_stock(self, quantity):

        if (
            self.stock_quantity + quantity
            > self.max_safety_limit
        ):
            raise ValueError(
                "Exceed max safety limit"
            )

        self._set_stock_quantity(
            self.stock_quantity + quantity
        )

    def export_stock(self, quantity):

        loss = quantity * 0.05
        total = quantity + loss

        if total > self.stock_quantity:
            raise ValueError(
                "Not enough stock"
            )

        self._set_stock_quantity(
            self.stock_quantity - total
        )

        return loss


# =========================
# DUCK TYPING
# =========================

class FedExCarrier:

    def ship_package(
            self,
            product,
            quantity
    ):
        product.export_stock(quantity)

        print(
            f"[FedEx] Shipping "
            f"{product.product_code}"
        )


class DHLCarrier:

    def ship_package(
            self,
            product,
            quantity
    ):
        product.export_stock(quantity)

        print(
            f"[DHL] Shipping "
            f"{product.product_code}"
        )


def dispatch_to_carrier(
        carrier_agent,
        product,
        quantity
):
    try:

        carrier_agent.ship_package(
            product,
            quantity
        )

        print(
            "Duck Typing Success"
        )

    except AttributeError:

        print(
            "Đơn vị vận chuyển không hợp lệ hoặc chưa ký kết hợp đồng kỹ thuật"
        )


# =========================
# MENU
# =========================

products = []
current_product = None

while True:

    print("""
===== AMAZON INVENTORY SIMULATOR =====
1. Register Product
2. Show Product Info & MRO
3. Import / Export Stock
4. Cooling Cost
5. Compare Products
6. Dispatch Carrier
7. Exit
======================================
""")

    choice = input("Choose: ")

    # CREATE

    if choice == "1":

        print("""
1. Cold Storage
2. Hazardous
3. Hybrid Premium
""")

        product_type = input(
            "Choose type: "
        )

        code = input(
            "Product Code: "
        )

        if not BaseProduct.validate_product_code(
                code
        ):
            print(
                "Invalid Product Code"
            )
            continue

        name = input(
            "Product Name: "
        )

        if product_type == "1":

            temp = float(
                input(
                    "Temperature: "
                )
            )

            product = ColdStorageProduct(
                code,
                name,
                temp
            )

        elif product_type == "2":

            limit = int(
                input(
                    "Safety Limit: "
                )
            )

            product = HazardousProduct(
                code,
                name,
                limit
            )

        elif product_type == "3":

            temp = float(
                input(
                    "Temperature: "
                )
            )

            limit = int(
                input(
                    "Safety Limit: "
                )
            )

            product = HybridPremiumProduct(
                code,
                name,
                temp,
                limit
            )

        else:
            continue

        products.append(product)
        current_product = product

        print("Register Success")

    # SHOW INFO

    elif choice == "2":

        if not current_product:
            continue

        current_product.show_info()

        if isinstance(
                current_product,
                ColdStorageProduct
        ):
            print(
                f"Required Temp: "
                f"{current_product.required_temperature}"
            )

        if hasattr(
                current_product,
                "max_safety_limit"
        ):
            print(
                f"Safety Limit: "
                f"{current_product.max_safety_limit}"
            )

        print("\nMRO:")

        for cls in current_product.__class__.mro():
            print(cls.__name__)

    # IMPORT EXPORT

    elif choice == "3":

        if not current_product:
            continue

        print("""
1. Import
2. Export
""")

        action = input("Choose: ")

        quantity = float(
            input(
                "Quantity: "
            )
        )

        try:

            if action == "1":

                current_product.import_stock(
                    quantity
                )

            else:

                if isinstance(
                        current_product,
                        ColdStorageProduct
                ):

                    loss = (
                        current_product
                        .export_stock(quantity)
                    )

                    print(
                        f"Loss: {loss}"
                    )

                else:

                    current_product.export_stock(
                        quantity
                    )

            print(
                f"Current Stock: "
                f"{current_product.stock_quantity}"
            )

        except Exception as e:
            print(e)

    # COOLING COST

    elif choice == "4":

        if isinstance(
                current_product,
                ColdStorageProduct
        ):

            cost = (
                current_product
                .apply_cooling_cost()
            )

            print(
                f"Cooling Cost: "
                f"{cost:,.0f} VND"
            )

        else:

            print(
                "Feature Not Supported"
            )

    # OVERLOADING

    elif choice == "5":

        if len(products) < 2:
            print(
                "Need at least 2 products"
            )
            continue

        for i, p in enumerate(products):
            print(
                f"{i+1}. "
                f"{p.product_name}"
            )

        index = int(
            input(
                "Choose Product: "
            )
        ) - 1

        other = products[index]

        print(
            "A < B :",
            current_product < other
        )

        print(
            "A + B :",
            current_product + other
        )

    # DUCK TYPING

    elif choice == "6":

        print("""
1. FedEx
2. DHL
""")

        carrier_choice = input(
            "Choose: "
        )

        quantity = float(
            input(
                "Quantity: "
            )
        )

        carrier = (
            FedExCarrier()
            if carrier_choice == "1"
            else DHLCarrier()
        )

        dispatch_to_carrier(
            carrier,
            current_product,
            quantity
        )

    elif choice == "7":

        print("Goodbye!")
        break