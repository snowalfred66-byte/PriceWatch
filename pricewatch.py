from notifications.notification import send_telegram_message
from scraper.scraper import URL, get_all_products, clean_price
from database.database import (
    connect_db,
    create_tables,
    add_product,
    add_price,
    get_latest_prices,
)

def check_price_drop(connection, product_id):
    prices = get_latest_prices(connection, product_id)

    if len(prices) < 2:
        return False

    latest_price = prices[0][0]
    previous_price = prices[1][0]

    return round(latest_price, 2) < round(previous_price, 2)

def notify_price_drop(connection, product_id, product_name):
    prices = get_latest_prices(connection, product_id)

    if len(prices) < 2:
        return

    latest_price = prices[0][0]
    previous_price = prices[1][0]

    if check_price_drop(connection, product_id):
        message = (
            f"🔥 PRICE DROP ALERT!\n\n"
            f"Product: {product_name}\n"
            f"Previous price: £{previous_price:.2f}\n"
            f"New price: £{latest_price:.2f}\n"
        )

        send_telegram_message(message)

def main():
    db = connect_db()

    if db is None:
        print("Could not connect to database.")
        return

    try:
        create_tables(db)
        print("Database connected successfully!")

        products = get_all_products(URL)
        print(f"Found {len(products)} products!")

        for product in products:
            product_id = add_product(db, product)
            price = clean_price(product["price"])

            if price is None:
                continue

            add_price(db, product_id, price)

            # Check whether this product's price has dropped.
            notify_price_drop(db, product_id, product["name"])

        db.commit()

        cursor = db.execute("SELECT COUNT(*) FROM products")
        print("Products:", cursor.fetchone()[0])

        cursor = db.execute("SELECT COUNT(*) FROM price_history")
        print("Price records:", cursor.fetchone()[0])

        send_telegram_message(
            "PriceWatch has completed its run. Check the database for details."
        )

    except Exception as error:
        db.rollback()
        print(f"PriceWatch encountered an error: {error}")

    finally:
        db.close()

if __name__ == "__main__":
    main()