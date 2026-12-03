from product import Inventory


def main():
    product = Inventory()
    try:
        while True:
            print("\n1. Products")
            print("2. Add product")
            print("3. Modify product")
            print("4. Report")
            print("5. Exit")
            choose = input("Enter the selection: ").strip()

            if choose == "1":
                while True:
                    print("\n1. View category")
                    print("2. View all products")
                    print("3. Back")
                    choice = input("Enter selection: ").strip()
                    if choice == "1":
                        product.view_category()
                        print("\n1. Electronics")
                        print("2. Non-electronics")
                        category_choice = input("Choose category: ").strip()
                        if category_choice == "1":
                            product.electronic()
                        elif category_choice == "2":
                            product.non_electronics()
                        else:
                            print("Invalid category choice.")
                    elif choice == "2":
                        product.view_product()
                    elif choice == "3":
                        break
                    else:
                        print("Invalid choice.")

            elif choose == "2":
                while True:
                    print("\n1. Add product")
                    print("2. Back")
                    choice = input("Enter the option: ").strip()
                    if choice == "1":
                        product.view_category()
                        product_id = input("Enter product ID: ").strip()
                        product_name = input("Enter product name: ").strip()
                        quantity = input("Enter quantity: ").strip()
                        price = input("Enter price: ").strip()
                        category = input("Enter category: ").strip()
                        product.add_new(product_id, product_name, quantity, price, category)
                    elif choice == "2":
                        break
                    else:
                        print("Invalid choice.")

            elif choose == "3":
                while True:
                    print("\n1. Product name")
                    print("2. Product quantity")
                    print("3. Product price")
                    print("4. Back")
                    choice = input("Enter the option: ").strip()
                    if choice == "1":
                        product_id = input("Enter product ID: ").strip()
                        name = input("Enter product name: ").strip()
                        product.product_name(name, product_id)
                    elif choice == "2":
                        product_id = input("Enter product ID: ").strip()
                        quantity = input("Enter quantity: ").strip()
                        product.product_quantity(quantity, product_id)
                    elif choice == "3":
                        product_id = input("Enter product ID: ").strip()
                        price = input("Enter price: ").strip()
                        product.product_price(price, product_id)
                    elif choice == "4":
                        break
                    else:
                        print("Invalid choice.")

            elif choose == "4":
                while True:
                    print("\n1. Lowest-stock products")
                    print("2. Highest-stock products")
                    print("3. Total sales report")
                    print("4. Back")
                    choice = input("Enter the option: ").strip()
                    if choice == "1":
                        product.highest()
                    elif choice == "2":
                        product.least()
                    elif choice == "3":
                        product.sales()
                    elif choice == "4":
                        break
                    else:
                        print("Invalid choice.")

            elif choose == "5":
                print("Exiting admin menu...")
                break
            else:
                print("Invalid choice. Choose 1 to 5.")
    finally:
        product.close()


if __name__ == "__main__":
    main()
