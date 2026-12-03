from product import Inventory


def valid_signup_email(email):
    email = email.strip().lower()
    return email.endswith(("@gmail.com", "@email.com"))


def valid_password(password):
    special = "@#$%!,?"
    return (
        len(password) >= 8
        and any(ch.isupper() for ch in password)
        and any(ch.isdigit() for ch in password)
        and any(ch in special for ch in password)
    )


def main():
    product = Inventory()
    print("Welcome")
    print("Laasya Management")

    try:
        print("\n1. Login")
        print("2. Signup")
        choose = input("Enter the option: ").strip()

        if choose == "1":
            attempts = 0
            while attempts < 3:
                user = input("Enter username: ").strip()
                password = input("Enter password: ")
                login, customer_row = product.profile(user, password)

                if not login:
                    attempts += 1
                    print(f"Invalid login. Attempts remaining: {3 - attempts}")
                    continue

                customer_id = customer_row[0]
                while True:
                    print("\n1. Product")
                    print("2. Profile")
                    print("3. History")
                    print("4. Exit")
                    choice = input("Enter the option: ").strip()

                    if choice == "1":
                        while True:
                            print("\n1. View product")
                            print("2. Buy product")
                            print("3. Back")
                            sub_choice = input("Enter the option: ").strip()

                            if sub_choice == "1":
                                product.view_product()
                            elif sub_choice == "2":
                                product.view_product()
                                order_id = input("Enter the order ID: ").strip()
                                product_id = input("Enter the product ID: ").strip()
                                quantity = input("Enter the quantity: ").strip()
                                product.buy_product(order_id, product_id, customer_id, quantity)
                            elif sub_choice == "3":
                                break
                            else:
                                print("Invalid choice. Choose 1, 2, or 3.")
                    elif choice == "2":
                        product.profile_in(user, password)
                    elif choice == "3":
                        print("Order History")
                        product.history(customer_id)
                    elif choice == "4":
                        print("Exiting...")
                        return
                    else:
                        print("Invalid choice. Choose 1, 2, 3, or 4.")

                # A successful login should not return to the login-attempt loop.
                break
            else:
                print("Too many failed login attempts.")

        elif choose == "2":
            customer_id = input("Enter a 6-digit customer ID: ").strip()
            if len(customer_id) != 6 or not customer_id.isdigit():
                print("Customer ID must contain exactly 6 digits.")
                return

            name = input("Enter name: ").strip()
            username = input("Enter username: ").strip()
            email = input("Enter email: ").strip()
            if not valid_signup_email(email):
                print("Email must end with @gmail.com or @email.com.")
                return

            mobile = input("Enter mobile number: ").strip()
            if not (len(mobile) == 10 and mobile.isdigit() and mobile.startswith(("6", "7", "8", "9"))):
                print("Enter a valid 10-digit mobile number starting with 6, 7, 8, or 9.")
                return

            address = input("Enter address: ").strip()
            password = input("Enter password: ")
            if not valid_password(password):
                print("Password must be at least 8 characters and include an uppercase letter, a digit, and one of @#$%!,?.")
                return

            if not all((name, username, address)):
                print("Name, username, and address cannot be empty.")
                return
            product.add_user(customer_id, name, username, email, mobile, address, password)
        else:
            print("Invalid option. Choose 1 or 2.")
    finally:
        product.close()


if __name__ == "__main__":
    main()
