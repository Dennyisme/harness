from src.shopping_cart import total_price


def test_total_price():
    items = [
        {"name": "apple", "price": 10},
        {"name": "banana", "price": 15},
    ]
    assert total_price(items) == 25
