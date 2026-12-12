import sys
import plant_classification
import toxicity_check

from PySide6.QtWidgets import (QApplication, QPushButton, 
                               QVBoxLayout, QHBoxLayout, QWidget, QFileDialog, 
                               QLabel, QMessageBox, QRadioButton,
                               QScrollArea, QLayout, QSizePolicy, QFrame)
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt


class Window(QWidget):
    # Helper method that checks which radio button is checked to get corresponding organ value
    def check_radio_buttons(self):
        if self.leaf_button.isChecked():
            return 'leaf'
        elif self.flower_button.isChecked():
            return 'flower'
        elif self.fruit_button.isChecked():
            return 'fruit'
        elif self.bark_button.isChecked():
            return 'bark'
        elif self.habit_button.isChecked():
            return 'habit'
        else:
            # Pl@ntNet model will try to determine organ by itself
            return 'auto'

    # Helper method that makes a widget keep its space in the layout even when hidden,
    # so that showing/hiding it never shifts other widgets or changes the window size
    def retain_size_when_hidden(self, widget):
        policy = widget.sizePolicy()
        policy.setRetainSizeWhenHidden(True)
        widget.setSizePolicy(policy)

    # Helper method that wraps a label in a fixed-size scroll area.
    # The vertical scrollbar only appears if the label's text grows taller than the area.
    def make_scroll_area(self, label, height):
        scroll_area = QScrollArea(self)
        scroll_area.setObjectName("labelScrollArea")
        scroll_area.setWidget(label)
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll_area.setFixedSize(self.CONTENT_WIDTH, height)
        return scroll_area

    # Helper methods that set up widgets before displaying info to user
    # Returns False if the image could not be loaded (corrupt file, wrong format, etc.)
    def set_up_widgets(self, image_path):
        # Set certain widgets to invisible
        self.ask_gemini_button.setVisible(False)
        self.low_confidence_scroll.setVisible(False)

        # Clear the previous result so old information is never shown next to a new image
        self.plantnet_response = None

        # Set up pixmap for imported image (scaled to fit the image label without distortion or overflow)
        pixmap = QPixmap(image_path)
        if pixmap.isNull():
            return False
        self.image_label.setPixmap(
            pixmap.scaled(self.image_label.size(),
                          Qt.KeepAspectRatio,
                          Qt.SmoothTransformation))
        return True

    # Helper method that handles logic upon importing image
    def main_user_interaction(self):
        # Try to open image
        file_filter = "Image Files (*.png *.jpg *.jpeg *.bmp)"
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

        # Change widget states after successful import
        if not self.set_up_widgets(image_path):
            self.label.setText("Awaiting image...")
            QMessageBox.warning(self, "Invalid image", "The selected file could not be opened as an image.")
            return

        # Get organ from which radio button is selected
        organ = self.check_radio_buttons()

        try:
            # Set up variables
            self.plantnet_response = plant_classification.get_plantnet_response(image_path, organ)  # Json response from Pl@ntNet API call
            is_toxic = toxicity_check.parse_toxicity_source(self.plantnet_response)                 # Whether species or genus was found in toxicity source
            confidence = self.plantnet_response["results"][0]["score"]                              # Confidence score
            confidence_percentage = f"{int(confidence * 100)}%"

            # Check if genus or species was found in toxicity source
            if is_toxic:
                self.label.setText("It is highly likely this plant is toxic. Please use caution.")
            else:
                self.label.setText("No toxicity information found: unknown. Do not eat or handle this plant based on this app.")

            # Show low confidence score if it's < 0.6
            if confidence < 0.6:
                self.low_confidence_label.setText(f"*This identification returned a low confidence score ({confidence_percentage}).")
                self.low_confidence_scroll.setVisible(True)

            # Add Gemini analysis button after json response is parsed
            self.ask_gemini_button.setVisible(True)

        except Exception as e:

            # Reset state so no stale result is shown, and keep the safety message in the output area
            self.plantnet_response = None
            self.ask_gemini_button.setVisible(False)
            self.low_confidence_scroll.setVisible(False)
            self.label.setText("This plant could not be identified: unknown. Do not eat or handle this plant based on this app.")
            QMessageBox.warning(self, "Something went wrong!", f"An error occurred: {e}")
            return

    # Helper method to call method that calls Gemini API
    def ask_gemini(self):
        # Nothing to double check if there is no valid Pl@ntNet result
        if self.plantnet_response is None:
            QMessageBox.warning(self, "No result", "Please import an image first.")
            return

        gemini_response = ''
        # Attempt to get Gemini response; if error is returned, show error message
        try:
            gemini_response = toxicity_check.get_gemini_response(self.plantnet_response)
        except Exception as e:
            gemini_response = str(e)
        self.label.setText(gemini_response)

    # Main method
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('INFT-5103 Semester Project')

        # Width shared by the warning label and the scrollable labels
        self.CONTENT_WIDTH = 700

        # Initialize variable to store json response from Pl@ntNet API
        self.plantnet_response = None

        # Add style sheet to application
        self.setStyleSheet("""
            QWidget {
                background-color: white;
                color: #222222;
                font-family: 'Segoe UI', 'Helvetica Neue', Arial, sans-serif;
                font-size: 11pt;
            }

            /* Buttons */
            QPushButton {
                background-color: #4d88ff;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 6px 12px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #3a74eb;
            }
            QPushButton:pressed {
                background-color: #2a5fc9;
            }
            QPushButton:disabled {
                background-color: #b8c4d9;
                color: #f2f2f2;
            }
            QPushButton:focus {
                outline: none;
                border: 2px solid #1f4fb0;
            }

            /* Labels */
            QLabel {
                padding: 2px;
            }
            QLabel#imageLabel {
                background-color: #f5f7fb;
                color: #888888;
                border: 2px dashed #b8c4d9;
                border-radius: 10px;
            }

            /* Radio buttons */
            QRadioButton {
                spacing: 6px;
                padding: 4px;
            }
            QRadioButton::indicator {
                width: 14px;
                height: 14px;
                border-radius: 8px;
                border: 2px solid #b8c4d9;
                background-color: white;
            }
            QRadioButton::indicator:hover {
                border-color: #4d88ff;
            }
            QRadioButton::indicator:checked {
                border: 2px solid #4d88ff;
                background-color: #4d88ff;
            }

            /* Scroll areas that hold the text labels */
            QScrollArea#labelScrollArea {
                background-color: #f5f7fb;
                border: 1px solid #d0d7e2;
                border-radius: 8px;
            }
            QScrollArea#labelScrollArea > QWidget > QWidget {
                background-color: #f5f7fb;
            }

            /* Scrollbars */
            QScrollBar:vertical {
                background: #f5f7fb;
                width: 12px;
                margin: 2px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background: #b8c4d9;
                min-height: 24px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical:hover {
                background: #4d88ff;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
                background: none;
            }
        """)

        # Warning label
        self.warning_label = QLabel(f"*The output from this application is AI-generated and not 100% reliable. Please seek professional advice when dealing with potentially toxic plants.")
        self.warning_label.setStyleSheet("""color: red; 
                                            font-weight: bold;""")
        self.warning_label.setWordWrap(True)
        self.warning_label.setFixedWidth(self.CONTENT_WIDTH)

        # Image label
        self.image_label = QLabel("No image selected")
        self.image_label.setObjectName("imageLabel")
        self.image_label.setFixedSize(300, 300)
        self.image_label.setAlignment(Qt.AlignCenter)

        # Low confidence label (inside a scroll area so long text never pushes other widgets around)
        self.low_confidence_label = QLabel()
        self.low_confidence_label.setStyleSheet("""color: red; 
                                                   font-weight: bold;""")
        self.low_confidence_label.setWordWrap(True)
        self.low_confidence_label.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.low_confidence_scroll = self.make_scroll_area(self.low_confidence_label, 50)
        self.low_confidence_scroll.setVisible(False)
        self.retain_size_when_hidden(self.low_confidence_scroll)

        # Output label (inside a scroll area; a scrollbar appears if the text is too long)
        self.label = QLabel("Awaiting image...")
        self.label.setWordWrap(True)
        self.label.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.label_scroll = self.make_scroll_area(self.label, 110)

        # Radio buttons to choose the organ
        self.leaf_button = QRadioButton('Leaf', self)
        self.flower_button = QRadioButton('Flower', self)
        self.fruit_button = QRadioButton('Fruit', self)
        self.bark_button = QRadioButton('Bark', self)
        self.habit_button = QRadioButton('Habit (Whole Plant)', self)

        # Import Image button
        self.import_button = QPushButton(text="Import", parent=self)
        self.import_button.setFixedHeight(45)
        self.import_button.clicked.connect(self.main_user_interaction)

        # Gemini check button
        self.ask_gemini_button = QPushButton(text="Ask Gemini to double check?", parent=self)
        self.ask_gemini_button.setFixedHeight(45)
        self.ask_gemini_button.clicked.connect(self.ask_gemini)
        self.ask_gemini_button.setVisible(False)
        self.retain_size_when_hidden(self.ask_gemini_button)

        # Exit button
        self.exit_button = QPushButton(text="Exit", parent=self)
        self.exit_button.setFixedHeight(45)
        self.exit_button.clicked.connect(self.close)

        # Row layout for the radio buttons so they take up less vertical space
        radio_layout = QHBoxLayout()
        radio_layout.setSpacing(12)
        radio_layout.addStretch()
        radio_layout.addWidget(self.leaf_button)
        radio_layout.addWidget(self.flower_button)
        radio_layout.addWidget(self.fruit_button)
        radio_layout.addWidget(self.bark_button)
        radio_layout.addWidget(self.habit_button)
        radio_layout.addStretch()

        # Set up layout of window
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(10)
        layout.addWidget(self.warning_label, alignment=Qt.AlignCenter)
        layout.addWidget(self.image_label, alignment=Qt.AlignCenter) 
        layout.addWidget(self.low_confidence_scroll, alignment=Qt.AlignCenter)
        layout.addWidget(self.label_scroll, alignment=Qt.AlignCenter)
        layout.addLayout(radio_layout)
        layout.addWidget(self.import_button)
        layout.addWidget(self.ask_gemini_button)
        layout.addWidget(self.exit_button)

        # Lock the window to the exact size the layout needs: it can't be resized (so widgets
        # can't be squeezed on top of each other) and it never changes size when widgets are shown/hidden
        layout.setSizeConstraint(QLayout.SetFixedSize)
        self.setLayout(layout)
        self.setWindowFlag(Qt.WindowMaximizeButtonHint, False)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Window()
    window.show()
    sys.exit(app.exec())