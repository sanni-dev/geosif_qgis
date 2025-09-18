import os

from os.path import (
    expanduser
)

from PyQt5 import (
    uic
)
from PyQt5.QtWidgets import (
    QDialog,
    QFileDialog,
    QMessageBox
)

from .data import Data
from project.utils.csv import UtilCsv

pluginPath = os.path.split(os.path.dirname(__file__))[0]
FORM_CLASS, _ = uic.loadUiType(os.path.join(pluginPath, '..', 'ui', 'sql_to_csv', 'dlg_sql_to_csv.ui'))


class SqlToCsvDialog(QDialog, FORM_CLASS):

    def __init__(self, parent=None):
        """Constructor."""
        super(SqlToCsvDialog, self).__init__(None)
        self.setupUi(self)

        self.parent = parent
        self.data = Data()

        self.setSignal()

    def setSignal(self):
        self.btn_export.clicked.connect(self.onClickExport)
        self.btn_cancel.clicked.connect(self.onClickCancel)

    def onClickExport(self):
        oQFileDialog = QFileDialog()
        oQFileDialog.setFileMode(QFileDialog.DirectoryOnly)    
        oQFileDialog.setLabelText(QFileDialog.Accept, "Exporter")
        oQFileDialog.setWindowTitle(u"Choisissez le répertoire de destination")
        oQFileDialog.setDirectory(expanduser("~"))
        isValidate = oQFileDialog.exec_()

        if not isValidate:
            return
        
        dir = oQFileDialog.directory().absolutePath()
        
        query = self.txt_sql_query.toPlainText()

        res = self.data.executeSql(query)

        if res == False:
            self.showMessage('error', "La requète n'a retourné aucun résultat")
            return False
        
        default_name = 'data.csv'
        csv_filename = self.get_unique_csv_filename(dir, default_name)
        oCsv = UtilCsv(csv_filename)
        
        if oCsv.addData(res):
            self.showMessage('success', "Export csv effectué avec succès")
        else:
            self.showMessage('error', "Erreur inattendue. Veuillez contacter l'administrateur")
        
        self.close()
        return True
    
    def get_unique_csv_filename(self, directory, base_filename):
        filename = os.path.join(directory, base_filename)
        index = 1
        while os.path.exists(filename):
            filename = os.path.join(directory, f"{base_filename.split('.')[0]}({index}).csv")
            index += 1
        return filename

    def onClickCancel(self):
        self.close()

    def showMessage (self, type, message):
        if type == 'success':
            QMessageBox.information(self, 
                                    "Information", message, 
                                    QMessageBox.Ok)
        elif type == 'error':
            QMessageBox.warning(self, 
                                "Erreur", message, 
                                QMessageBox.Ok)

    def showDialog(self):
        self.show()