from faker import Faker
import random   
from datetime import date
import polars as pl
from metricsleuth.config import Settings
import sqlite3


"""
We are creating the base synthetic data for the MetricSleuth project.
This file only creates the data without incidents. We are copying the database created with this in order to add incidents for testing purposes. 

"""

SYNTHETIC_DB_PATH = Settings().SYNTHETIC_DB_PATH

fake = Faker()
Faker.seed(42)
random.seed(42)

#constants for data generation 
start_date = date(2024, 1, 1)
end_date = date(2026, 12, 31)
product_categories = ["Electronics", "Clothing", "Home", "Books", "Toys"]
item_ids = {
    "Electronics": ["E001", "E002", "E003"],
    "Clothing": ["C001", "C002", "C003"],
    "Home": ["H001", "H002", "H003"],
    "Books": ["B001", "B002", "B003"],
    "Toys": ["T001", "T002", "T003"]
}

prices = {
    "E001": 999.99,
    "E002": 499.99,
    "E003": 299.99,
    "C001": 49.99,
    "C002": 39.99,
    "C003": 29.99,
    "H001": 199.99,
    "H002": 149.99,
    "H003": 99.99,
    "B001": 19.99,
    "B002": 14.99,
    "B003": 9.99,
    "T001": 24.99,
    "T002": 19.99,
    "T003": 9.99
}



def generate_transaction_for_learning(start_date=start_date, end_date=end_date, categories=product_categories):
    """This function generates real-world-like bank customer data."""
    return {
        "date_time": fake.date_between_dates(start_date, end_date),
        "item_id": random.choice(item_ids[random.choice(product_categories)]),
        "price": prices.get("item_id"),
        "id": fake.uuid4(),
        "product_category": random.choice(categories),
    }


def create_transaction_data(n = 1000) -> pl.DataFrame:
    transactions_df = pl.DataFrame([generate_transaction_for_learning() for _ in range(n)])
    return transactions_df


def save_transactions_to_db(transactions_df: pl.DataFrame) -> None:
    print(f"saving data to {SYNTHETIC_DB_PATH}")
    uri = f"sqlite:///{SYNTHETIC_DB_PATH}"
    transactions_df.write_database("transactions", uri, if_table_exists="replace")


if __name__ == "__main__":
    transaction_df = create_transaction_data()
    save_transactions_to_db(transaction_df)