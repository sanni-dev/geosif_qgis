import os
from project.utils.db import Db

from PyQt5 import uic
from PyQt5.QtWidgets import (
    QDialog,
    QWidget,
    QTableWidgetItem,
    QPushButton,
    QHBoxLayout,
    QMessageBox
)
from PyQt5.QtGui import QIcon
from PyQt5.QtCore import (
    Qt,
    pyqtSignal
) 

pluginPath = os.path.split(os.path.dirname(__file__))[0]
FORM_CLASS, _ = uic.loadUiType(os.path.join(pluginPath, '..', 'ui', 'bureau', 'gestion_bureau.ui'))


class BureauDialog(QDialog, FORM_CLASS):
    dataLoaded = pyqtSignal()

    def __init__(self, parent=None):
        """Constructor."""
        super(BureauDialog, self).__init__(None)
        # Set up the user interface from Designer.
        # After setupUI you can access any designer object by doing
        # self.<objectname>, and you can use autoconnect slots - see
        # http://qt-project.org/doc/qt-4.8/designer-using-a-ui-file.html
        # #widgets-and-dialogs-with-auto-connect
        self.setupUi(self)
        self.db = Db()

        self.border_styles = {
            'bureau_nom': self.bureau_nom.styleSheet(),
            'bureau_adresse': self.bureau_adresse.styleSheet(),
        }
        
        self.setSignal()
        
    def setSignal(self):
        self.loadData()
        self.bureau_id_storing.clear()
        self.btn_save_bureau.clicked.connect(self.save)
        self.btn_cancel_bureau.clicked.connect(self.cancel)

    def showDialog (self):        
        self.show()

    def loadData(self):
        self.dataLoaded.emit()
        sql = """
            SELECT * FROM public."bureau"
        """

        res = self.db.selectAsArray(sql)

        for row_number, row_data in enumerate(res):
            self.bureau_table.insertRow(row_number)
            self.bureau_table.setItem(row_number, 0, QTableWidgetItem(str(row_data['id'])))
            self.bureau_table.setItem(row_number, 1, QTableWidgetItem(str(row_data['nom'])))
            self.bureau_table.setItem(row_number, 2, QTableWidgetItem(str(row_data['address'])))
            self.bureau_table.setItem(row_number, 3, QTableWidgetItem(str(row_data['code'])))

            id_text = row_data['id']
            
            button_widget = QWidget()

            button_layout = QHBoxLayout(button_widget)
            button_layout.setAlignment(Qt.AlignLeft)
            button_layout.setContentsMargins(20, 0, 0, 0)

            icons_path = os.path.join(os.path.dirname(__file__), '..', '..', 'icons')

            btn_update = QPushButton()
            btn_update.setFlat(True)
            edit_icon_path = os.path.join(icons_path, 'edit.png')
            btn_update.setIcon(QIcon(edit_icon_path))
            btn_update.clicked.connect(lambda checked, id_text=id_text, row_number=row_number: self.updateRow(id_text, row_number))
            btn_update.setFixedSize(25, 25)
            button_layout.addWidget(btn_update)

            btn_remove = QPushButton()
            btn_remove.setFlat(True)
            remove_icon_path = os.path.join(icons_path, 'mActionDeleteSelectedFeatures.png')
            btn_remove.setIcon(QIcon(remove_icon_path))
            btn_remove.clicked.connect(lambda checked, id_text=id_text: self.removeRow(id_text))
            btn_remove.setFixedSize(25, 25)
            button_layout.addWidget(btn_remove)

            self.bureau_table.setCellWidget(row_number, 4, button_widget)

            self.bureau_table.item(row_number, 0).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            self.bureau_table.item(row_number, 1).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            self.bureau_table.item(row_number, 2).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)

        if not res:
            return False

        return True

    def save(self):        
        selected_row_id = self.bureau_id_storing.text()
        if selected_row_id:
            if self.bureau_nom.text() != "" and self.bureau_adresse.text() != "":
                sql = """
                    SELECT COUNT(*) FROM public."bureau"
                    WHERE "nom" = '{0}' AND "id" != '{1}'
                """.format(self.bureau_nom.text(), selected_row_id)

                res = self.db.selectAsArray(sql)

                if len(res) == 0:
                    return False
                
                count = res[0]['count']

                if count > 0:
                    self.showError("Le nom existe déjà dans la base de données!")
                    return False

                sql = """
                    UPDATE public."bureau"
                    SET "nom" = '{0}', "address" = '{1}'
                    WHERE "id" = '{2}'
                """.format(self.bureau_nom.text(), self.bureau_adresse.text(), selected_row_id)

                res = self.db.query(sql)
                if not res:
                    return False
                
                self.showMessage("Données modifiées avec succès!")

                self.bureau_nom.clear()
                self.bureau_adresse.clear()
                self.bureau_id_storing.clear()
                for field_name, border_style in self.border_styles.items():
                    getattr(self, field_name).setStyleSheet(border_style)

                self.bureau_table.setRowCount(0)
                self.loadData()

                return True
            else:
                if self.bureau_nom.text() == "":
                    self.bureau_nom.setStyleSheet("border: 1px solid red;")
                elif self.bureau_adresse.text() == "":
                    self.bureau_adresse.setStyleSheet("border: 1px solid red;")

                return False
        else:
            if self.bureau_nom.text() != "" and self.bureau_adresse.text() != "":
                sql = """
                    SELECT COUNT(*) FROM public."bureau"
                    WHERE "nom" = '{0}'
                """.format(self.bureau_nom.text())

                res = self.db.selectAsArray(sql)

                if not res:
                    return False
                
                count = res[0]['count']

                if count > 0:
                    self.showError("Le nom existe déjà dans la base de données!")
                    return False
                
                sql = """
                    SELECT "code" FROM public."sys_code"
                    ORDER BY "code" DESC
                    LIMIT 1
                """

                res = self.db.selectAsArray(sql)

                if len(res) == 0:
                    return False
                
                sys_code = res[0]['code']

                sql = """
                    SELECT "code" FROM public."bureau"
                    ORDER BY "code" DESC
                    LIMIT 1
                """

                res = self.db.selectAsArray(sql)

                if res:
                    last_code = res[0]['code']
                    new_code = str(int(last_code) + 1).zfill(len(last_code))
                else:
                    new_code = '001'

                combined_code = sys_code + new_code

                sql = """
                    INSERT INTO public."bureau"(
                    "id", "nom", "address", "code")
                    VALUES ('{0}', '{1}', '{2}', '{3}')
                """.format(combined_code, self.bureau_nom.text(), self.bureau_adresse.text(), new_code)

                res = self.db.query(sql)

                if not res:
                    return False
                
                self.showMessage("Données enregistrées avec succès!")                

                self.bureau_nom.clear()
                self.bureau_adresse.clear()
                self.bureau_id_storing.clear()
                for field_name, border_style in self.border_styles.items():
                    getattr(self, field_name).setStyleSheet(border_style)

                self.bureau_table.setRowCount(0)
                self.loadData()

                return True
            else:
                if self.bureau_nom.text() == "":
                    self.bureau_nom.setStyleSheet("border: 1px solid red;")
                elif self.bureau_adresse.text() == "":
                    self.bureau_adresse.setStyleSheet("border: 1px solid red;")

                return False        
            
    def updateRow(self, id_text, row_number):
        nom = self.bureau_table.item(row_number, 1).text()
        adresse = self.bureau_table.item(row_number, 2).text()

        self.bureau_id_storing.setText(id_text)
        self.bureau_nom.setText(nom)
        self.bureau_adresse.setText(adresse)

    def removeRow(self, id_text):
        reply = QMessageBox.question(None, 'Confirmation',
                                           "Voulez-vous vraiment supprimer ces données ?",
                                           QMessageBox.Yes | QMessageBox.No, QMessageBox.No)

        if reply == QMessageBox.Yes:
            sql = """
                DELETE FROM public."bureau"
                WHERE id = '{0}'
            """.format(id_text)

            res = self.db.query(sql)
            if not res:
                return False  
            
            self.bureau_nom.clear()
            self.bureau_adresse.clear()
            self.bureau_id_storing.clear()
            for field_name, border_style in self.border_styles.items():
                getattr(self, field_name).setStyleSheet(border_style)

            self.bureau_table.setRowCount(0)
            self.loadData()
            
            return True

    def cancel(self):
        self.bureau_id_storing.clear()
        self.bureau_nom.clear()
        self.bureau_adresse.clear()
        for field_name, border_style in self.border_styles.items():
            getattr(self, field_name).setStyleSheet(border_style)
    
    def showError (self, strMessage):
        QMessageBox.warning(self, 
                                "Erreur", strMessage, 
                                QMessageBox.Ok)  

    def showMessage (self, message):
        QMessageBox.information(self, 
                                "Information", message, 
                                QMessageBox.Ok)