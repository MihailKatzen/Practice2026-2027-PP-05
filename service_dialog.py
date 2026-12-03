from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QMessageBox,
    QTextEdit,
    QLineEdit,
    QVBoxLayout,
)


class ServiceDialog(QDialog):
    def __init__(self, parent=None, service=None):
        super().__init__(parent)

        self.setWindowTitle(
            "Добавление услуги" if service is None else "Редактирование услуги"
        )
        self.setMinimumWidth(400)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Например, диагностика компьютера")

        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("Краткое описание услуги")
        self.description_input.setFixedHeight(100)

        self.price_input = QDoubleSpinBox()
        self.price_input.setRange(0, 1_000_000_000)
        self.price_input.setDecimals(2)

        form = QFormLayout()
        form.addRow("Название услуги:", self.name_input)
        form.addRow("Описание:", self.description_input)
        form.addRow("Стоимость:", self.price_input)

        self.buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )
        self.buttons.button(
            QDialogButtonBox.StandardButton.Save
        ).setText("Сохранить")
        self.buttons.button(
            QDialogButtonBox.StandardButton.Cancel
        ).setText("Отмена")

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(self.buttons)

        self.buttons.accepted.connect(self.save)
        self.buttons.rejected.connect(self.reject)

        if service is not None:
            self.name_input.setText(service[1])
            self.description_input.setPlainText(service[2] or "")
            self.price_input.setValue(service[3])

    def save(self):
        if not self.name_input.text().strip():
            QMessageBox.warning(self, "Проверьте данные", "Введите название услуги.")
            self.name_input.setFocus()
            return

        self.accept()

    def get_data(self):
        return (
            self.name_input.text().strip(),
            self.description_input.toPlainText().strip(),
            self.price_input.value(),
        )
