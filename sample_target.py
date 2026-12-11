import math

TAX_RATE = 0.18


def calculate_total(price, quantity):
    subtotal = price * quantity
    total = subtotal + (subtotal * TAX_RATE)
    return total


class OrderSummary:
    def __init__(self, customer_name):
        self.customer_name = customer_name
        self.items = []

    def add_item(self, name, price, qty):
        amount = calculate_total(price, qty)
        self.items.append((name, amount))
        return amount