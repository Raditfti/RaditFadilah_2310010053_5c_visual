import sys
import json
import os
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QMessageBox,
    QTableWidgetItem, QAbstractItemView
)
from PySide6.QtUiTools import QUiLoader
from PySide6.QtCore import QFile

class MoodTracker(QMainWindow):
    def __init__(self):
        super().__init__()
        loader = QUiLoader()
        ui_file = QFile("ui_mainwindow.ui")
        if not ui_file.open(QFile.ReadOnly):
            QMessageBox.critical(None, "Error", "Gagal membuka ui_mainwindow.ui")
            sys.exit(-1)
        self.ui = loader.load(ui_file, self)
        ui_file.close()

        self.setCentralWidget(self.ui)

        # Ambil referensi widget
        self.calendar = self.ui.findChild(type(self.ui.calendarWidget), "calendarWidget")
        self.combo = self.ui.findChild(type(self.ui.comboMood), "comboMood")
        self.note = self.ui.findChild(type(self.ui.textNote), "textNote")
        self.save_btn = self.ui.findChild(type(self.ui.btnSave), "btnSave")
        self.table = self.ui.findChild(type(self.ui.tableHistory), "tableHistory")

        # Setup tabel
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Tanggal", "Mood", "Catatan"])
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)

        # Event tombol simpan
        self.save_btn.clicked.connect(self.save_mood)

        # Load data
        self.data_file = "data.json"
        self.data = self.load_data()
        self.update_table()

    def load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def save_mood(self):
        tanggal = self.calendar.selectedDate().toString("yyyy-MM-dd")
        mood = self.combo.currentText()
        catatan = self.note.toPlainText().strip()

        if not mood:
            QMessageBox.warning(self, "Peringatan", "Pilih suasana hati terlebih dahulu!")
            return

        entry = {"tanggal": tanggal, "mood": mood, "catatan": catatan}
        self.data.append(entry)
        self.update_table()

        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
            QMessageBox.information(self, "Sukses", f"Data mood tanggal {tanggal} disimpan!")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal menyimpan data:\n{e}")

    def update_table(self):
        self.table.setRowCount(len(self.data))
        for row, item in enumerate(self.data):
            self.table.setItem(row, 0, QTableWidgetItem(item["tanggal"]))
            self.table.setItem(row, 1, QTableWidgetItem(item["mood"]))
            self.table.setItem(row, 2, QTableWidgetItem(item["catatan"]))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MoodTracker()
    window.ui.show()
    sys.exit(app.exec())
