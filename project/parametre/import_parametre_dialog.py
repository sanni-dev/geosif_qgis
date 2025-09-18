# -*- coding: utf-8 -*-

import os

from os.path import (
    expanduser
)

from PyQt5 import uic
from PyQt5.QtWidgets import (
    QDialog,
    QFileDialog
)

from qgis.core import Qgis as QGis
from qgis.utils import iface

from project.utils.util import Util

from .import_params.import_files import ImportFiles
from .import_params.import_tables import ImportTables

pluginPath = os.path.split(os.path.dirname(__file__))[0]
FORM_CLASS, _ = uic.loadUiType(os.path.join(pluginPath, '..', 'ui', 'parametre', 'import_parametre_dialog.ui'))


class ImportParametreDialog(QDialog, FORM_CLASS):

    def __init__(self):
        super(ImportParametreDialog, self).__init__(None)
        self.setupUi(self)    

        self.util = Util()
        self.iface = iface

        self.setSignal()
    
    def setSignal(self):
        self.btn_choose_dir.clicked.connect(self.onChooseDir)
        self.btn_import.clicked.connect(self.onImport)
        self.btn_cancel.clicked.connect(self.close) 
    
    def onChooseDir(self):
        oQFileDialog = QFileDialog()
        oQFileDialog.setFileMode(QFileDialog.DirectoryOnly)    
        oQFileDialog.setWindowTitle(u"Choisissez le dossier")
        oQFileDialog.setDirectory(expanduser("~"))
        isValidate = oQFileDialog.exec_()

        if not isValidate:
            return 
        
        dir = oQFileDialog.directory().absolutePath()
        self.dir.setText(dir)
    
    def setLoadingCursor(self):
        self.util.setLoadingCursor()
    
    def setNormalCursor(self):
        self.util.setNormalCursor()
    
    def showMessage(self, msg):
        self.iface.messageBar().pushMessage(msg, level=QGis.Success, duration=5)
    
    def onImport(self):
        dir = self.dir.text() 
        if not dir:
            return

        self.setLoadingCursor()

        self.importTables(dir)
        self.importFiles(dir)

        self.setNormalCursor()
        self.close()
        self.showMessage('Paramètres importés avec succès.')

    def importTables(self, srcDir):
        oImportTables = ImportTables(srcDir)
        return oImportTables.launch() 

    def importFiles(self, srcDir):
        oImportFiles = ImportFiles(srcDir)
        return oImportFiles.launch() 