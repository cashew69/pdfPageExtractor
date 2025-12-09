#!/usr/bin/env python3
"""
Features:
- Browse input PDF
- Set start/end page + offset
- Navigate preview pages
- Choose custom output path
"""

import sys
import os
from pathlib import Path

from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QLineEdit, QFileDialog, QMessageBox, QSpinBox, QGroupBox,
    QSlider, QGridLayout
)
from PyQt5.QtGui import QPixmap, QImage
from PyQt5.QtCore import Qt

from pypdf import PdfReader, PdfWriter
import fitz  # PyMuPDF


class PDFExtractorGUI(QWidget):
    def __init__(self):
        super().__init__()
        self.input_pdf_path = ""
        self.pdf_document = None
        self.total_pages = 0
        self.current_preview_page = 1  # 1-indexed printed page
        self.output_pdf_path = ""
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("PDF Page Extractor")
        self.setGeometry(100, 100, 900, 700)

        layout = QVBoxLayout()

        # === Input PDF Selection ===
        input_group = QGroupBox("Input PDF")
        input_layout = QHBoxLayout()
        self.input_path_label = QLabel("No file selected")
        browse_btn = QPushButton("Browse...")
        browse_btn.clicked.connect(self.browse_input_pdf)
        input_layout.addWidget(self.input_path_label)
        input_layout.addWidget(browse_btn)
        input_group.setLayout(input_layout)
        layout.addWidget(input_group)

        # === Parameters ===
        param_group = QGroupBox("Extraction Parameters")
        param_layout = QGridLayout()

        row = 0
        param_layout.addWidget(QLabel("Start Page (printed):"), row, 0)
        self.start_page_spin = QSpinBox()
        self.start_page_spin.setRange(1, 1)
        self.start_page_spin.setValue(1)
        self.start_page_spin.valueChanged.connect(self.update_preview)
        param_layout.addWidget(self.start_page_spin, row, 1)

        row += 1
        param_layout.addWidget(QLabel("End Page (printed):"), row, 0)
        self.end_page_spin = QSpinBox()
        self.end_page_spin.setRange(1, 1)
        self.end_page_spin.setValue(1)
        self.end_page_spin.valueChanged.connect(self.update_preview)
        param_layout.addWidget(self.end_page_spin, row, 1)

        row += 1
        param_layout.addWidget(QLabel("Page Offset (0 if none):"), row, 0)
        self.offset_spin = QSpinBox()
        self.offset_spin.setRange(-1000, 1000)
        self.offset_spin.setValue(0)
        self.offset_spin.valueChanged.connect(self.update_preview)
        param_layout.addWidget(self.offset_spin, row, 1)

        param_group.setLayout(param_layout)
        layout.addWidget(param_group)

        # === Preview Navigation ===
        nav_group = QGroupBox("Preview Navigation")
        nav_layout = QHBoxLayout()
        prev_btn = QPushButton("← Previous")
        prev_btn.clicked.connect(self.prev_page)
        next_btn = QPushButton("Next →")
        next_btn.clicked.connect(self.next_page)
        self.page_label = QLabel("Page: 1")
        nav_layout.addWidget(prev_btn)
        nav_layout.addWidget(self.page_label)
        nav_layout.addWidget(next_btn)
        nav_group.setLayout(nav_layout)
        layout.addWidget(nav_group)

        # === Preview ===
        preview_group = QGroupBox("PDF Preview")
        preview_layout = QVBoxLayout()
        self.preview_label = QLabel("Select a PDF to preview")
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setMinimumHeight(400)
        preview_layout.addWidget(self.preview_label)
        preview_group.setLayout(preview_layout)
        layout.addWidget(preview_group)

        # === Output & Extract ===
        output_layout = QHBoxLayout()
        self.output_path_label = QLabel("Output: (choose below)")
        choose_output_btn = QPushButton("Choose Output File...")
        choose_output_btn.clicked.connect(self.choose_output_file)
        extract_btn = QPushButton("Extract Pages")
        extract_btn.clicked.connect(self.extract_pages)
        output_layout.addWidget(self.output_path_label)
        output_layout.addWidget(choose_output_btn)
        output_layout.addWidget(extract_btn)
        layout.addLayout(output_layout)

        self.setLayout(layout)

    def browse_input_pdf(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Input PDF", "", "PDF Files (*.pdf)"
        )
        if file_path:
            self.input_pdf_path = file_path
            self.input_path_label.setText(os.path.basename(file_path))
            self.load_pdf_info()

    def load_pdf_info(self):
        try:
            reader = PdfReader(self.input_pdf_path)
            self.total_pages = len(reader.pages)
            self.pdf_document = fitz.open(self.input_pdf_path)

            # Update spin box ranges
            self.start_page_spin.setRange(1, self.total_pages)
            self.end_page_spin.setRange(1, self.total_pages)
            self.end_page_spin.setValue(min(5, self.total_pages))

            # Reset preview page
            self.current_preview_page = 1
            self.update_preview()

            # Suggest default output
            input_dir = Path(self.input_pdf_path).parent
            output_dir = input_dir / "OUTPUT"
            output_dir.mkdir(exist_ok=True)
            default_name = f"extracted_{os.path.splitext(os.path.basename(self.input_pdf_path))[0]}.pdf"
            self.output_pdf_path = str(output_dir / default_name)
            self.output_path_label.setText(f"Output: {self.output_pdf_path}")

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load PDF:\n{str(e)}")

    def update_preview(self):
        if not self.pdf_document:
            return

        try:
            start = self.start_page_spin.value()
            end = self.end_page_spin.value()
            offset = self.offset_spin.value()

            # Validate current preview page is within range
            if self.current_preview_page < start or self.current_preview_page > end:
                self.current_preview_page = start

            # Compute actual PDF page number
            pdf_page_num = self.current_preview_page + offset

            if 1 <= pdf_page_num <= self.total_pages:
                page = self.pdf_document.load_page(pdf_page_num - 1)
                pix = page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5))  # higher res
                img = QImage(pix.samples, pix.width, pix.height, pix.stride, QImage.Format_RGB888)
                pixmap = QPixmap.fromImage(img)
                self.preview_label.setPixmap(pixmap.scaled(
                    self.preview_label.width() - 20,
                    self.preview_label.height() - 20,
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation
                ))
                self.page_label.setText(f"Page: {self.current_preview_page} (PDF {pdf_page_num})")
            else:
                self.preview_label.setText("Page out of range")
                self.page_label.setText(f"Invalid: {self.current_preview_page}")
        except Exception as e:
            self.preview_label.setText(f"Preview error: {str(e)}")

    def prev_page(self):
        if self.current_preview_page > 1:
            self.current_preview_page -= 1
            self.update_preview()

    def next_page(self):
        start = self.start_page_spin.value()
        end = self.end_page_spin.value()
        if self.current_preview_page < end:
            self.current_preview_page += 1
            self.update_preview()

    def choose_output_file(self):
        if not self.input_pdf_path:
            QMessageBox.warning(self, "Input Missing", "Please select an input PDF first.")
            return

        default_name = f"extracted_{os.path.splitext(os.path.basename(self.input_pdf_path))[0]}.pdf"
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Choose Output File", default_name, "PDF Files (*.pdf)"
        )
        if file_path:
            self.output_pdf_path = file_path
            self.output_path_label.setText(f"Output: {self.output_pdf_path}")

    def extract_pages(self):
        if not self.input_pdf_path:
            QMessageBox.warning(self, "Input Missing", "Please select an input PDF first.")
            return

        start = self.start_page_spin.value()
        end = self.end_page_spin.value()
        offset = self.offset_spin.value()

        if start > end:
            QMessageBox.warning(self, "Invalid Range", "Start page must be ≤ end page.")
            return

        # Compute actual PDF pages
        pdf_start = start + offset
        pdf_end = end + offset

        if pdf_start < 1 or pdf_end > self.total_pages:
            QMessageBox.critical(
                self, "Page Range Error",
                f"Computed PDF pages: {pdf_start} to {pdf_end}\n"
                f"PDF only has {self.total_pages} pages."
            )
            return

        try:
            reader = PdfReader(self.input_pdf_path)
            writer = PdfWriter()

            for i in range(pdf_start - 1, pdf_end):
                writer.add_page(reader.pages[i])

            with open(self.output_pdf_path, 'wb') as f:
                writer.write(f)

            QMessageBox.information(
                self, "Success",
                f"Extracted {end - start + 1} pages to:\n{self.output_pdf_path}"
            )
        except Exception as e:
            QMessageBox.critical(self, "Extraction Error", f"Failed to extract pages:\n{str(e)}")

    def resizeEvent(self, event):
        # Update preview on resize
        if self.input_pdf_path:
            self.update_preview()
        super().resizeEvent(event)  # ✅ Correct method name


def main():
    app = QApplication(sys.argv)
    window = PDFExtractorGUI()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
