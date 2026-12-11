import random 
import datetime
import sqlite3

channels = ["takeout", "delivery", "dine-in"]
payment_methods = ["card", "cash"]
locations = ["Harrisburg", "York", "Lancaster"]

random.seed(42)

def random_date(start_date, end_date):
    delta = end_date - start_date
    delta_in_second = (delta.days * 24 * 60 * 60) + delta.seconds
    random_second = random.randrange(delta_in_second)
    return str((start_date + datetime.timedelta(seconds=random_second)))

con = sqlite3.connect("data.db")
con.execute("PRAGMA foreign_keys = ON")

cur = con.cursor()

cur.execute("""
    CREATE TABLE IF NOT EXISTS locations(
        id INTEGER PRIMARY KEY,
        name TEXT,
        city TEXT,
        state TEXT
    )
""")

cur.execute("""
    CREATE TABLE IF NOT EXISTS orders(
        id INTEGER PRIMARY KEY,
        location_id INTEGER NOT NULL REFERENCES locations(id),
        created_at TEXT,
        subtotal_cents INTEGER,
        discount_cents INTEGER,
        sales_tax INTEGER,
        total_cents INTEGER,
        channel TEXT,
        payment_method TEXT,
        item_count INTEGER
    )
""")

cur.execute("DELETE FROM orders")
cur.execute("DELETE FROM locations")


for i in range(0, 3):
    location = {
        "id": i + 1,
        "state": "PA",
    }
    location['name'] = locations[location["id"] - 1] + " Downtown"
    location['city'] = locations[location["id"] - 1]

    cur.execute(
        "INSERT INTO locations (id, name, city, state) VALUES (:id, :name, :city, :state)",
        location
    )

for i in range(0, 5000):
    order = {
        "id": i + 1,
        "location_id": random.randint(1, 3),
        "created_at": random_date(datetime.datetime(2026, 9, 1), datetime.datetime(2026, 12, 11)),
        "subtotal_cents": random.randint(500, 9000),
        "channel": random.choice(channels),
        "payment_method": random.choice(payment_methods),
        "item_count": random.randint(1, 10),
    }

    order['discount_cents'] = round(order['subtotal_cents'] * 0.1)
    order['sales_tax'] = round((order['subtotal_cents'] - order['discount_cents']) * 0.06)
    order['total_cents'] = round((order['subtotal_cents'] - order['discount_cents']) + order['sales_tax'])

    cur.execute(
        """
        INSERT INTO orders 
        (id, location_id, created_at, subtotal_cents, discount_cents, sales_tax, total_cents, channel, payment_method, item_count) 
        VALUES 
        (:id, :location_id, :created_at, :subtotal_cents, :discount_cents, :sales_tax, :total_cents, :channel, :payment_method, :item_count)
        """,
        order
    )

con.commit()

cur.execute("SELECT COUNT(*) FROM locations")
location_count = cur.fetchone()
print(location_count)

cur.execute("SELECT COUNT(*) FROM orders")
order_count = cur.fetchone()
print(order_count)

cur.execute("SELECT * FROM orders LIMIT 5")
order_data = cur.fetchall()
print(order_data)

con.close()