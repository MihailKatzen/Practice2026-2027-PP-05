import sys

from PySide6.QtWidgets import QApplication

from database import Database
from main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Каталог услуг мастерской")

    database = Database()
    window = MainWindow(database)
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
