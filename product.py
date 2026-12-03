import random
import mysql.connector as sql
from mysql.connector import Error


class Inventory:
    def __init__(self):
        self.connection = sql.connect(
            host="localhost",
            user="root",
            password="Laasya@123",  # Prefer an environment variable for real projects.
            database="inventory"
        )
        self.cursor = self.connection.cursor()

    def view_category(self):
        self.cursor.execute("SELECT * FROM category")
        rows = self.cursor.fetchall()
        if not rows:
            print("No categories found.")
            return
        for s_no, category in rows:
            print(f"{s_no:<5}-{category}")

    def view_product(self):
        # This method intentionally keeps your original `products` table.
        self.cursor.execute("SELECT * FROM products")
        rows = self.cursor.fetchall()
        if not rows:
            print("No products found.")
            return
        print(f"{'ID':<10}{'Product':<20}{'Quantity':<10}{'Price':<12}{'Category':<20}")
        for product_id, product_name, quantity, price, category in rows:
            print(f"{product_id:<10}{product_name:<20}{quantity:<10}{price:<12}{category:<20}")

    def electronic(self):
        self._view_category_products("electronics")

    def non_electronics(self):
        self._view_category_products("non-electronics")

    def _view_category_products(self, category):
        self.cursor.execute("SELECT * FROM products WHERE category = %s", (category,))
        rows = self.cursor.fetchall()
        if not rows:
            print(f"No products found in category: {category}.")
            return
        for product_id, name, quantity, price, product_category in rows:
            print(f"{product_id:<5}{name:<20}{quantity:<8}Rs.{price:<10}{product_category}")

    def add_new(self, id, name, quantity, price, category):
        try:
            quantity = int(quantity)
            price = float(price)
            if quantity < 0 or price < 0:
                print("Quantity and price cannot be negative.")
                return
            query = "INSERT INTO show_product VALUES (%s, %s, %s, %s, %s)"
            self.cursor.execute(query, (id, name, quantity, price, category))
            self.connection.commit()
            print("Product added successfully.")
        except ValueError:
            print("Quantity must be a whole number and price must be numeric.")
        except Error as error:
            self.connection.rollback()
            print(f"Could not add product: {error}")

    def product_name(self, name, id):
        self._update_product("UPDATE show_product SET product_name = %s WHERE product_id = %s", (name, id))

    def product_quantity(self, quantity, id):
        try:
            quantity = int(quantity)
            if quantity < 0:
                print("Quantity cannot be negative.")
                return
            self._update_product("UPDATE show_product SET product_quantity = %s WHERE product_id = %s", (quantity, id))
        except ValueError:
            print("Quantity must be a whole number.")

    def product_price(self, price, id):
        try:
            price = float(price)
            if price < 0:
                print("Price cannot be negative.")
                return
            self._update_product("UPDATE show_product SET product_price = %s WHERE product_id = %s", (price, id))
        except ValueError:
            print("Price must be numeric.")

    def _update_product(self, query, values):
        try:
            self.cursor.execute(query, values)
            self.connection.commit()
            if self.cursor.rowcount == 0:
                print("No product found with that ID (or the value was unchanged).")
            else:
                print("Product updated successfully.")
        except Error as error:
            self.connection.rollback()
            print(f"Could not update product: {error}")

    def buy_product(self, order_id, product_id, customer_id, quantity):
        """Place an order and update stock as one database transaction."""
        try:
            quantity = int(quantity)
            if quantity <= 0:
                print("Quantity must be greater than zero.")
                return

            # Lock the stock row to reduce the chance of two buyers overselling it.
            self.cursor.execute(
                "SELECT product_quantity, product_price FROM show_product WHERE product_id = %s FOR UPDATE",
                (product_id,)
            )
            product_row = self.cursor.fetchone()
            if product_row is None:
                self.connection.rollback()
                print("Product ID not found.")
                return

            stock, price = product_row
            if stock < quantity:
                self.connection.rollback()
                print(f"Not enough stock. Available quantity: {stock}")
                return

            self.cursor.execute("SELECT deliver_id FROM deliver")
            delivery_rows = self.cursor.fetchall()
            if not delivery_rows:
                self.connection.rollback()
                print("No delivery partner is available. Please try again later.")
                return
            deliver_id = random.choice(delivery_rows)[0]

            self.cursor.execute(
                "INSERT INTO order_items VALUES (%s, %s, %s, %s, %s)",
                (order_id, product_id, customer_id, quantity, deliver_id)
            )
            self.cursor.execute(
                "UPDATE show_product SET product_quantity = product_quantity - %s "
                "WHERE product_id = %s AND product_quantity >= %s",
                (quantity, product_id, quantity)
            )
            if self.cursor.rowcount != 1:
                raise ValueError("Stock changed before the order could be completed.")

            self.connection.commit()
            print("Item order confirmed.")

            self.cursor.execute(
                "SELECT * FROM finally_bill WHERE customer_id = %s AND order_id = %s",
                (customer_id, order_id)
            )
            bill = self.cursor.fetchone()
            if bill is None:
                print("Order saved, but no bill row was returned. Check your finally_bill view/table.")
                return

            (bill_order_id, bill_customer_id, customer_name, product_name,
             bill_quantity, bill_price, total, bill_deliver_id, deliver_name) = bill
            print("=" * 35)
            print("=" * 14, "BILL", "=" * 14)
            print("Order ID       :", bill_order_id)
            print("Customer ID    :", bill_customer_id)
            print("Customer Name  :", customer_name)
            print("Product Name   :", product_name)
            print("Quantity       :", bill_quantity)
            print("Price          :", bill_price)
            print("Delivery ID    :", bill_deliver_id)
            print("Delivery Name  :", deliver_name)
            print("=" * 35)
            print("Total          :", total)
        except ValueError as error:
            self.connection.rollback()
            print(f"Purchase not completed: {error}")
        except Error as error:
            self.connection.rollback()
            print(f"Purchase failed: {error}")

    def history(self, customer_id):
        self.cursor.execute(
            "SELECT * FROM finally_bill WHERE customer_id = %s", (customer_id,)
        )
        rows = self.cursor.fetchall()
        if not rows:
            print("No order history found.")
            return
        print(f"{'Order ID':<10}{'Customer ID':<13}{'Customer':<22}{'Product':<22}{'Qty':<6}{'Total':<12}{'Delivery ID':<13}{'Delivery Name':<22}")
        for order_id, customer_id, customer_name, product_name, quantity, price, total, deliver_id, deliver_name in rows:
            print(f"{order_id:<10}{customer_id:<13}{customer_name:<22}{product_name:<22}{quantity:<6}{total:<12}{deliver_id:<13}{deliver_name:<22}")

    def profile(self, user, password):
        query = "SELECT customer_id FROM customer WHERE customer_username = %s AND customer_password = %s"
        self.cursor.execute(query, (user, password))
        row = self.cursor.fetchone()
        # Always return two values because user_main.py unpacks two values.
        return (True, row) if row else (False, None)

    def profile_in(self, user, password):
        query = (
            "SELECT customer_id, customer_name, customer_email, customer_mobile, address "
            "FROM customer WHERE customer_username = %s AND customer_password = %s"
        )
        self.cursor.execute(query, (user, password))
        row = self.cursor.fetchone()
        if row is None:
            print("Profile not found. Please log in again.")
            return
        customer_id, name, email, mobile, address = row
        print("ID      :", customer_id)
        print("Name    :", name)
        print("Email   :", email)
        print("Mobile  :", mobile)
        print("Address :", address)

    def add_user(self, new_id, name, username, email, mobile, address, password):
        query = "INSERT INTO customer VALUES (%s, %s, %s, %s, %s, %s, %s)"
        try:
            self.cursor.execute(query, (new_id, name, username, email, mobile, address, password))
            self.connection.commit()
            print("Account created successfully. Now log in.")
        except Error as error:
            self.connection.rollback()
            print(f"Could not create account: {error}")

    def sales(self):
        self.cursor.execute("SELECT * FROM highest")
        rows = self.cursor.fetchall()
        if not rows:
            print("No sales report data found.")
            return
        for row in rows:
            print(row)

    def highest(self):
        # Preserves your original meaning: product(s) with the lowest stock.
        self.cursor.execute(
            "SELECT * FROM products WHERE product_quantity = "
            "(SELECT MIN(product_quantity) FROM products)"
        )
        rows = self.cursor.fetchall()
        for row in rows:
            print(row)

    def least(self):
        # Preserves your original meaning: product(s) with the highest stock.
        self.cursor.execute(
            "SELECT * FROM products WHERE product_quantity = "
            "(SELECT MAX(product_quantity) FROM products)"
        )
        rows = self.cursor.fetchall()
        for row in rows:
            print(row)

    def close(self):
        if getattr(self, "cursor", None) and self.cursor:
            self.cursor.close()
        if getattr(self, "connection", None) and self.connection.is_connected():
            self.connection.close()
