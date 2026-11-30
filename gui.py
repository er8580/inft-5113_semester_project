import sys
import plant_classification
import toxicity_check

from PySide6.QtWidgets import QApplication, QPushButton, QVBoxLayout, QWidget, QFileDialog, QLabel, QMessageBox
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt


class Window(QWidget):
    # Helper method that handles logic upon importing image
    def open_file(self):
        # Try to open image
        file_filter = "Image Files (*.png *.jpg *.bmp)"
        response = QFileDialog.getOpenFileName(
            parent = self,
            caption = 'Select an image',
            filter = file_filter
        )

        # If no image was selected, display pop-up and return so no error is thrown
        image_path = response[0]
        if not image_path:
            QMessageBox.warning(self, "No image selected", "Please choose an image to import.")
            return

        # Set certain widgets to invisible
        self.ask_gemini_button.setVisible(False)
        self.low_confidence_label.setVisible(False)

        # Set up pixmap for imported image
        pixmap = QPixmap(image_path)
        self.image_label.setPixmap(
            pixmap.scaled(400, 400))

        # Set up variables
        self.plantnet_response = plant_classification.get_plantnet_response(image_path) # Json response from Pl@ntNet API call
        confidence = self.plantnet_response["results"][0]["score"]                      # Confidence score
        is_toxic = toxicity_check.get_toxicity_response(self.plantnet_response)         # Whether species or genus was found in toxicity source

        # Check if genus or species was found in toxicity source
        if is_toxic:
            self.label.setText("It is highly likely this plant is toxic. Please use caution.")
        else:
            self.label.setText("No toxicity information found: unknown. Do not eat or handle this plant based on this app.")

        # Show low confidence score if it's < 0.6
        if confidence < 0.6:
            self.low_confidence_label.setText(f"*This identification returned a low confidence score (< 60%).")
            self.low_confidence_label.setVisible(True)

        # Add Gemini analysis button after json response is parsed
        self.ask_gemini_button.setVisible(True)

    # Helper method to call method that calls Gemini API
    def ask_gemini(self):
        # Put response in label if successful; otherwise, output error
        try:
            self.label.setText(toxicity_check.get_gemini_response(self.plantnet_response))
        except Exception as e:
            self.label.setText(f"Could not get a response at this time: {e}")

    # Main method
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('INFT-5103 Semester Project')

        # Initialize variable to store json response from Pl@ntNet API
        self.plantnet_response = None

        # Add style sheet to application
        self.setStyleSheet("""
            QWidget {
                background-color: white;
                font-family: 'Segoe UI', 'Helvetica Neue', Arial, sans-serif;
                font-size: 11pt;
            }
            QPushButton {
                background-color: #4d88ff;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 6px 12px;
            }
        """)

        # Warning label
        self.warning_label = QLabel(f"*The output from this application is not 100% reliable. Please seek professional advice when dealing with potentially toxic plants.")
        self.warning_label.setStyleSheet("""color: red; 
                                            font-weight: bold;""")

        # Image label
        self.image_label = QLabel("No image selected")
        self.image_label.setFixedSize(400, 400)
        self.image_label.setAlignment(Qt.AlignCenter)

        # Low confidence label
        self.low_confidence_label = QLabel()
        self.low_confidence_label.setStyleSheet("""color: red; 
                                                   font-weight: bold;""")
        self.low_confidence_label.setWordWrap(True)
        self.low_confidence_label.setVisible(False)

        # Output label
        self.label = QLabel("Awaiting image...")
        self.label.setFixedWidth(700)
        self.label.setWordWrap(True)

        # Import Image button
        self.import_button = QPushButton(text="Import", parent=self)
        self.import_button.setFixedHeight(60)
        self.import_button.clicked.connect(self.open_file)

        # Gemini check button
        self.ask_gemini_button = QPushButton(text="Ask Gemini to double check?", parent=self)
        self.ask_gemini_button.setFixedHeight(60)
        self.ask_gemini_button.clicked.connect(self.ask_gemini)
        self.ask_gemini_button.setVisible(False)

        # Exit button
        self.exit_button = QPushButton(text="Exit", parent=self)
        self.exit_button.setFixedHeight(60)
        self.exit_button.clicked.connect(self.close)

        # Set up layout of window
        layout = QVBoxLayout()
        layout.addWidget(self.warning_label)
        layout.addWidget(self.image_label, alignment=Qt.AlignCenter) 
        layout.addWidget(self.low_confidence_label)
        layout.addWidget(self.label)
        layout.addWidget(self.import_button)
        layout.addWidget(self.ask_gemini_button)
        layout.addWidget(self.exit_button)
        self.setLayout(layout)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Window()
    window.show()
    sys.exit(app.exec())