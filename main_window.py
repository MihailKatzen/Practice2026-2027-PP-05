import sqlite3

from PySide6.QtCore import QAbstractTableModel, Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHeaderView,
    QHBoxLayout,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableView,
    QVBoxLayout,
    QWidget,
)

from service_dialog import ServiceDialog


class ServiceTableModel(QAbstractTableModel):
    headers = ["ID", "Название", "Описание", "Стоимость"]

    def __init__(self):
        super().__init__()
        self.services = []

    def rowCount(self, parent=None):
        return len(self.services)

    def columnCount(self, parent=None):
        return len(self.headers)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or role != Qt.ItemDataRole.DisplayRole:
            return None

        value = self.services[index.row()][index.column()]

        if index.column() == 3:
            return f"{value:.2f}"

        return str(value)

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if role != Qt.ItemDataRole.DisplayRole:
            return None

        if orientation == Qt.Orientation.Horizontal:
            return self.headers[section]

        return str(section + 1)

    def set_services(self, services):
        self.beginResetModel()
        self.services = services
        self.endResetModel()


class MainWindow(QMainWindow):
    def __init__(self, database):
        super().__init__()

        self.database = database
        self.setWindowTitle("Каталог услуг мастерской")
        self.resize(900, 550)

        self.create_widgets()
        self.create_layout()
        self.connect_signals()
        self.show_services()

    def create_widgets(self):
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Поиск услуги по названию")

        self.table_model = ServiceTableModel()
        self.table = QTableView()
        self.table.setModel(self.table_model)
        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )
        self.table.setColumnHidden(0, True)
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.add_button = QPushButton("Добавить")
        self.edit_button = QPushButton("Редактировать")
        self.delete_button = QPushButton("Удалить")

        self.edit_button.setEnabled(False)
        self.delete_button.setEnabled(False)

    def create_layout(self):
        central_widget = QWidget()
        layout = QVBoxLayout(central_widget)

        layout.addWidget(self.search_input)
        layout.addWidget(self.table)

        buttons_layout = QHBoxLayout()
        buttons_layout.addWidget(self.add_button)
        buttons_layout.addWidget(self.edit_button)
        buttons_layout.addWidget(self.delete_button)

        layout.addLayout(buttons_layout)
        self.setCentralWidget(central_widget)

    def connect_signals(self):
        self.search_input.textChanged.connect(self.show_services)
        self.add_button.clicked.connect(self.add_service)
        self.edit_button.clicked.connect(self.edit_service)
        self.delete_button.clicked.connect(self.delete_service)

        self.table.selectionModel().selectionChanged.connect(
            self.update_buttons
        )

    def show_services(self, search_text=""):
        try:
            services = self.database.get_services(search_text)
        except sqlite3.Error as error:
            QMessageBox.critical(self, "Ошибка базы данных", str(error))
            return

        self.table_model.set_services(services)

    def get_selected_service(self):
        rows = self.table.selectionModel().selectedRows()

        if not rows:
            return None

        return self.table_model.services[rows[0].row()]

    def update_buttons(self, selected, deselected):
        has_selection = self.table.selectionModel().hasSelection()
        self.edit_button.setEnabled(has_selection)
        self.delete_button.setEnabled(has_selection)

    def add_service(self):
        dialog = ServiceDialog(self)

        if dialog.exec() != ServiceDialog.DialogCode.Accepted:
            return

        try:
            self.database.add_service(*dialog.get_data())
        except (sqlite3.Error, ValueError) as error:
            QMessageBox.critical(self, "Ошибка", str(error))
            return

        self.show_services(self.search_input.text())

    def edit_service(self):
        service = self.get_selected_service()

        if service is None:
            return

        dialog = ServiceDialog(self, service)

        if dialog.exec() != ServiceDialog.DialogCode.Accepted:
            return

        try:
            self.database.update_service(service[0], *dialog.get_data())
        except (sqlite3.Error, ValueError) as error:
            QMessageBox.critical(self, "Ошибка", str(error))
            return

        self.show_services(self.search_input.text())

    def delete_service(self):
        service = self.get_selected_service()

        if service is None:
            return

        answer = QMessageBox.question(
            self,
            "Подтверждение удаления",
            f"Удалить услугу «{service[1]}»?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            self.database.delete_service(service[0])
        except sqlite3.Error as error:
            QMessageBox.critical(self, "Ошибка базы данных", str(error))
            return

        self.show_services(self.search_input.text())
