import os

from project.utils.sheet import Sheet

from PyQt5 import (
    uic
)
from PyQt5.QtWidgets import (
    QWidget, QDialog, QTableWidgetItem, QPushButton, QHBoxLayout
)

from PyQt5.QtGui import QIcon
from PyQt5.QtCore import Qt

pluginPath = os.path.split(os.path.dirname(__file__))[0]
FORM_CLASS, _ = uic.loadUiType(os.path.join(pluginPath, '..', '..', 'ui', 'outils', 'dlg_open_form.ui'))

class OpenFormDialog(QDialog, FORM_CLASS):
    def __init__(self, parent=None):
        """Constructor."""
        super(OpenFormDialog, self).__init__(None)
        self.setupUi(self)

        self.parent = parent
        self.sheet = Sheet()

    def loadForms(self, data):
        self.table_open_form.setColumnWidth(0, 200)
        self.table_open_form.setColumnWidth(1, 125)
        self.table_open_form.setColumnWidth(2, 50)

        if not data:
            return False
        
        for row_number, row_data in enumerate(data):
            self.table_open_form.insertRow(row_number)

            self.table_open_form.setItem(row_number, 0, QTableWidgetItem(str(row_data['title'])))
            self.table_open_form.setItem(row_number, 1, QTableWidgetItem(str(row_data['id_form'])))

            icons_path = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'icons')

            button_widget = QWidget()

            button_layout = QHBoxLayout(button_widget)
            button_layout.setAlignment(Qt.AlignLeft)
            button_layout.setContentsMargins(13, 0, 0, 0)

            btn_open_sheet = QPushButton()
            btn_open_sheet.setFlat(True)
            edit_icon_path = os.path.join(icons_path, 'sheet.png')
            btn_open_sheet.setIcon(QIcon(edit_icon_path))
            btn_open_sheet.clicked.connect(lambda checked, data=row_data['id_form']: self.openSheetAndCloseDialog(data))
            btn_open_sheet.setFixedSize(25, 25)
            button_layout.addWidget(btn_open_sheet)

            self.table_open_form.setCellWidget(row_number, 2, button_widget)  

    def openSheetAndCloseDialog(self, data):
        self.sheet.openSheet(data)        
        self.close()

    def showDialog(self):
        self.show()