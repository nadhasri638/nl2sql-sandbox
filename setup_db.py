import sqlite3

def create_sample_db():
    conn = sqlite3.connect("store.db")
    cursor = conn.cursor()

    cursor.executescript("""
    DROP TABLE IF EXISTS order_items;
    DROP TABLE IF EXISTS orders;
    DROP TABLE IF EXISTS products;
    DROP TABLE IF EXISTS customers;

    CREATE TABLE customers (
        customer_id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        city TEXT NOT NULL,
        signup_date DATE NOT NULL
    );

    CREATE TABLE products (
        product_id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        price REAL NOT NULL
    );

    CREATE TABLE orders (
        order_id INTEGER PRIMARY KEY,
        customer_id INTEGER,
        order_date DATE NOT NULL,
        status TEXT NOT NULL,
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
    );

    CREATE TABLE order_items (
        item_id INTEGER PRIMARY KEY,
        order_id INTEGER,
        product_id INTEGER,
        quantity INTEGER NOT NULL,
        FOREIGN KEY (order_id) REFERENCES orders(order_id),
        FOREIGN KEY (product_id) REFERENCES products(product_id)
    );

    INSERT INTO customers VALUES 
        (1, 'Aarav Sharma', 'Coimbatore', '2025-01-15'),
        (2, 'Priya Nair', 'Bengaluru', '2025-02-20'),
        (3, 'Rohan Verma', 'Chennai', '2025-03-10');

    INSERT INTO products VALUES 
        (101, 'Mechanical Keyboard', 'Electronics', 4500.00),
        (102, 'Ergonomic Mouse', 'Electronics', 2200.00),
        (103, 'Desk Mat', 'Accessories', 850.00);

    INSERT INTO orders VALUES 
        (1001, 1, '2025-04-01', 'Completed'),
        (1002, 1, '2025-04-15', 'Pending'),
        (1003, 2, '2025-04-18', 'Completed');

    INSERT INTO order_items VALUES 
        (1, 1001, 101, 1),
        (2, 1001, 103, 2),
        (3, 1002, 102, 1),
        (4, 1003, 101, 2);
    """)

    conn.commit()
    conn.close()
    print("Database 'store.db' created successfully.")

if __name__ == "__main__":
    create_sample_db()