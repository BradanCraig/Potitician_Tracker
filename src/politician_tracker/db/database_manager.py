import os
from datetime import date
from typing import Literal

import pandas as pd
import psycopg
from dotenv import load_dotenv


class DatabaseManager:
    def __init__(self):
        load_dotenv()

        self.connection_string = os.getenv("DATABASE_URL")

        self.connection = psycopg.connect(self.connection_string)

    def disconnect(self) -> None:
        if self.connection:
            self.connection.close()
            self.connection = None

    def initialize(self):
        with self.connection.cursor() as cursor:
            cursor.execute("""
                    CREATE TABLE IF NOT EXISTS politicians (
                        id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                        name TEXT NOT NULL UNIQUE
                    );
                """)

            cursor.execute("""
                    CREATE TABLE trades (
                        id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                        politician_id INTEGER NOT NULL,
                        date DATE NOT NULL,
                        ticker TEXT NOT NULL,
                        amount TEXT,
                        type TEXT NOT NULL,

                        FOREIGN KEY (politician_id)
                            REFERENCES politicians(id)
                    );
                """)

        self.connection.commit()

    def get_or_create_politician(self, name: str) -> int:
        with self.connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO politicians (name)
                VALUES (%s)
                ON CONFLICT (name)
                DO UPDATE SET name = EXCLUDED.name
                RETURNING id;
            """,
                (name,),
            )

            politician_id = cursor.fetchone()[0]

        self.connection.commit()

        return politician_id

    def add_trade_to_db(
        self,
        politician_name: str,
        amount: str,
        type: Literal["Purchase", "Sale (Partial)", "Sale (Full)"],
        ticker: str,
        date: date,
    ) -> None:
        politician_id = self.get_or_create_politician(name=politician_name)

        with self.connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO trades (
                    politician_id,
                    date,
                    ticker,
                    amount,
                    type
                )
                VALUES (%s, %s, %s, %s, %s);
            """,
                (
                    politician_id,
                    date,
                    ticker,
                    amount,
                    type,
                ),
            )
        self.connection.commit()
        # print("Trade successfully addeds to Database")

    def add_dataframe_into_db(self, df: pd.DataFrame) -> None:
        for _, row in df.iterrows():
            self.add_trade_to_db(
                politician_name=row["name"],
                amount=row["amount"],
                type=row["type"],
                ticker=row["ticker"],
                date=row["date"],
            )
