from contextlib import closing
from pathlib import Path
import math
import sqlite3


class Database:
    def __init__(self, db_path=None):
        if db_path is None:
            db_path = Path(__file__).resolve().parent / "workshop.db"

        self.db_path = str(db_path)
        self.initialize()

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def initialize(self):
        with closing(self._connect()) as connection:
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type = 'table' AND name = 'services'
                """
            )
            table_exists = cursor.fetchone() is not None

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS services (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    description TEXT,
                    price REAL NOT NULL
                )
                """
            )

            if not table_exists:
                demo_services = [
                    (
                        "Диагностика компьютера",
                        "Проверка компьютера и выявление неисправностей",
                        500.0,
                    ),
                    (
                        "Чистка от пыли",
                        "Очистка системного блока от пыли",
                        1200.0,
                    ),
                    (
                        "Установка операционной системы",
                        "Установка и базовая настройка ОС",
                        2000.0,
                    ),
                ]

                cursor.executemany(
                    """
                    INSERT INTO services (name, description, price)
                    VALUES (?, ?, ?)
                    """,
                    demo_services,
                )

            connection.commit()

    def get_services(self, search_text=""):
        search_text = search_text.strip()

        with closing(self._connect()) as connection:
            cursor = connection.cursor()

            if search_text:
                cursor.execute(
                    """
                    SELECT id, name, description, price
                    FROM services
                    WHERE name LIKE ?
                    ORDER BY name COLLATE NOCASE
                    """,
                    (f"%{search_text}%",),
                )
            else:
                cursor.execute(
                    """
                    SELECT id, name, description, price
                    FROM services
                    ORDER BY name COLLATE NOCASE
                    """
                )

            return cursor.fetchall()

    @staticmethod
    def _prepare_service(name, description, price):
        name = name.strip()
        description = (description or "").strip()

        if not name:
            raise ValueError("Введите название услуги.")

        try:
            price = float(price)
        except (TypeError, ValueError):
            raise ValueError("Стоимость должна быть числом.") from None

        if not math.isfinite(price) or price < 0:
            raise ValueError("Стоимость не может быть отрицательной.")

        return name, description, price

    def add_service(self, name, description, price):
        name, description, price = self._prepare_service(
            name, description, price
        )

        with closing(self._connect()) as connection:
            connection.execute(
                """
                INSERT INTO services (name, description, price)
                VALUES (?, ?, ?)
                """,
                (name, description, price),
            )
            connection.commit()

    def update_service(self, service_id, name, description, price):
        name, description, price = self._prepare_service(
            name, description, price
        )

        with closing(self._connect()) as connection:
            connection.execute(
                """
                UPDATE services
                SET name = ?, description = ?, price = ?
                WHERE id = ?
                """,
                (name, description, price, service_id),
            )
            connection.commit()

    def delete_service(self, service_id):
        with closing(self._connect()) as connection:
            connection.execute(
                "DELETE FROM services WHERE id = ?",
                (service_id,),
            )
            connection.commit()
