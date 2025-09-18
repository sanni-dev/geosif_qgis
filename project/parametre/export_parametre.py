# -*- coding: utf-8 -*-
import os

from os.path import expanduser
from datetime import datetime

from PyQt5.QtWidgets import (
    QFileDialog
) 

from qgis.core import Qgis as QGis
from qgis.utils import iface

from project.utils.util import Util
from .export_params.export_tables import ExportTables
from .export_params.export_files import ExportFiles


class ExportParametre:

    def __init__(self):
        self.util = Util() 
        self.iface = iface

    def launch(self):
        oQFileDialog = QFileDialog()
        oQFileDialog.setFileMode(QFileDialog.DirectoryOnly)    
        oQFileDialog.setWindowTitle(u"Choisissez le dossier de destination")
        oQFileDialog.setDirectory(expanduser("~"))
        isValidate = oQFileDialog.exec_()

        if not isValidate:
            return 

        selectedDir = oQFileDialog.directory().absolutePath()
        destDir = self.createDestinationDir(selectedDir)
        if not destDir:
            return
        
        self.setLoadingCursor()

        self.exportTables(destDir)
        self.exportFiles(destDir)

        self.setNormalCursor()
        self.showMessage('Paramètres exportés avec succès.')
    
    def exportTables(self, destDir):
        oExportTables = ExportTables(destDir)
        return oExportTables.launch() 

    def exportFiles(self, destDir):
        oExportFiles = ExportFiles(destDir)
        return oExportFiles.launch() 
    
    def setLoadingCursor(self):
        self.util.setLoadingCursor()
    
    def setNormalCursor(self):
        self.util.setNormalCursor()
    
    def showMessage(self, msg):
        self.iface.messageBar().pushMessage(msg, level=QGis.Success, duration=5)
    
    def createDestinationDir(self, selectedDir):
        destDir = os.path.join(selectedDir, self.createDirname())
        if not os.path.isdir(destDir):
            os.mkdir(destDir)
        return destDir if os.path.isdir(destDir) else False

    def createDirname(self):
        return 'parametres_{}'.format(
            datetime.now().strftime('%d%m%Y_%H%M%S')
        ) 