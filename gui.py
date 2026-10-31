import sys
import plant_classification
import toxicity_check

from PySide6.QtWidgets import QApplication, QPushButton, QVBoxLayout, QWidget, QFileDialog, QLabel

class Window(QWidget):
    def open_file(self):
        file_filter = "Image Files (*.png *.jpg *.bmp)"

        response = QFileDialog.getOpenFileName(
            parent = self,
            caption = 'Select an image',
            filter = file_filter
        )

        # Change label to output text from JSON
        json_input = plant_classification.get_plantnet_response(response[0])
        self.label.setText(toxicity_check.get_toxicity_response(json_input))

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('INFT-5103 Semester Project')

        # Warning label
        self.warning_label = QLabel(f"*The output from this application is not 100% reliable. Please seek professional advice when dealing with potentially toxic plants.")
        self.warning_label.setStyleSheet("color: red;")

        # Output label
        self.label = QLabel("Awaiting image...")
        self.label.setFixedWidth(700)
        self.label.setWordWrap(True)

        # Import Image button
        self.import_button = QPushButton(text="Import", parent=self)
        self.import_button.setFixedSize(100, 60)
        self.import_button.clicked.connect(self.open_file)

        # Exit button
        self.exit_button = QPushButton(text="Exit", parent=self)
        self.exit_button.setFixedSize(100, 60)
        self.exit_button.clicked.connect(self.close)

        # Set up layout of window
        layout = QVBoxLayout()
        layout.addWidget(self.warning_label)
        layout.addWidget(self.label)
        layout.addWidget(self.import_button)
        layout.addWidget(self.exit_button)
        self.setLayout(layout)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Window()
    window.show()
    sys.exit(app.exec())