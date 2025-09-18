# -*- coding: utf-8 -*-

import os
from os.path import expanduser

from PyQt5 import uic
from PyQt5.QtWidgets import (
    QDialog,
    QFileDialog,
    QListView,
    QAbstractItemView,
    QTreeView
) 
from qgis.PyQt.QtWidgets import QMessageBox
from qgis.utils import iface

from project.utils.util import Util
from .data import DataImportLotAT
from .import_lot_at import ImportLotAT
from config import Config
from project.utils.maptools import Maptools
from project.atelier.export_lot.progressbar_dialog import ProgressBarDialog
from .tables import Tables

# FORM_CLASS, _ = uic.loadUiType(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'ui', 'bureau', 'import_lot_at', 'import_lot_at_dialog.ui'))
FORM_CLASS, _ = uic.loadUiType(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'ui', 'bureau', 'import_lot_at', 'import_lot_multi_dialog.ui'))

class ImportLotATDialog(QDialog, FORM_CLASS):
    
    debug = False
    
    dirDebug = 'D:/Talatamaty_talatamaty-lot1_14042023_102427'

    def __init__(self, parent=None):
        super(ImportLotATDialog, self).__init__(parent)
        self.setupUi(self)

        self.util = Util()
        self.config = Config()
        self.oDataImportLotAT = DataImportLotAT()
        self.lstDir = []
        self.tables = Tables(self)
        self.btn_select_lot.hide()

        self.setSignal()

        # if self.isDebug():
        #     self.dir_lot.setText(self.dirDebug)

        # if self.config.isBureau():
        #     self.rd_get_entire_lot.setVisible(False)
        #     self.rd_get_new_lot.setVisible(False) 

        self.initUi()
    
    def isDebug(self):
        return self.debug
    
    def setSignal(self):
        # self.btn_choose_dir_lot.clicked.connect(self.onChooseDirLot)
        # self.btn_import.clicked.connect(self.onImportLot)
        # self.btn_cancel.clicked.connect(self.close)
        self.btn_sendlot.clicked.connect(self.onNewImportLot)
        self.btn_cancel.clicked.connect(self.close)
        self.tables.setSignal()
    
    # def onChooseDirLot(self):
    #     oQFileDialog = QFileDialog()
    #     oQFileDialog.setFileMode(QFileDialog.DirectoryOnly)
    #     oQFileDialog.setWindowTitle(u"Choisissez le dossier du lot")       
    #     oQFileDialog.setDirectory(expanduser("~"))
    #     isValidate = oQFileDialog.exec_()

    #     if not isValidate:
    #         return 
        
    #     dir = oQFileDialog.directory().absolutePath()
    #     print('DIRRRR: ',dir)
    #     self.dir_lot.setText(dir)

    def onChooseDirLot(self):
        oQFileDialog = QFileDialog()
        oQFileDialog.setWindowTitle(u"Choisissez un ou plusieur dossier du lot")
        oQFileDialog.setFileMode(QFileDialog.DirectoryOnly)
        oQFileDialog.setOption(QFileDialog.DontUseNativeDialog, True)
        file_view = oQFileDialog.findChild(QListView, 'listView')

        if file_view:
            file_view.setSelectionMode(QAbstractItemView.MultiSelection)

        f_tree_view = oQFileDialog.findChild(QTreeView)
        if f_tree_view:
            f_tree_view.setSelectionMode(QAbstractItemView.MultiSelection)
       
        oQFileDialog.setDirectory(expanduser("~"))
        isValidate = oQFileDialog.exec_()

        if not isValidate:
            return 
        
        dir = oQFileDialog.selectedFiles()
        # print('DIRRRR: ',dir)

        self.setLstDir(dir)
        self.dir_lot.setText(",".join(dir))
        
    
    def getDirLot(self):
        return self.dir_lot.text()
    
    def setLstDir(self, lstDir):
        self.lstDir = lstDir

    def getLstDir(self):
        return self.lstDir
    
    # def onImportLot(self):
    #     if not self.isValid():
    #         self.util.showMessage('Lot invalide.')
    #         return False
        
    #     idLot = self.getIdLot()

    #     oImportLotAT = ImportLotAT(
    #         self,
    #         self.getDirLot(),
    #         self.isImportAll()
    #     )
    #     oImportLotAT.launch()
        
    #     iface.mapCanvas().refreshAllLayers()

    #     if self.isOpenLot():
    #         self.openLot(idLot)

    def onNewImportLot(self):
        lstDirLot = self.tables.getFolderLot()
        # print("DIR LOT: ",lstDirLot)

        if len(lstDirLot) == 0:
            QMessageBox.warning(self, "Erreur",
                                "Veuillez ajouter au moins un dossier lot !",
                                QMessageBox.Ok)
            return
        
        path_lot = self.tables.getLotDirectory()

        if not path_lot:
            QMessageBox.warning(self, "Erreur",
                                "Dossier lot non trouvé !",
                                QMessageBox.Ok)
            return
        
        self.oProgressBarDialog = ProgressBarDialog()

        total = len(lstDirLot)
        compteur = 1

        lstIdLot = []

        
        for _dirLot in lstDirLot:
            dirLot = os.path.join(path_lot, _dirLot)

            if not self.isValid(dirLot):
                print('Lot invalide')
                # self.util.showMessage('Lot invalide.')
                self.oProgressBarDialog.updateProgress(compteur, total)
                compteur += 1
                continue

            # idLot = self.getIdLot(dirLot)

            # if not idLot:
            #     self.oProgressBarDialog.updateProgress(compteur, total)
            #     compteur += 1
            #     continue
            
            # lstIdLot.append(idLot)

            oImportLotAT = ImportLotAT(
                self,
                dirLot,
                self.isImportAll()
            )
            oImportLotAT.launch()

            self.oProgressBarDialog.updateProgress(compteur, total)
            compteur += 1

        self.oProgressBarDialog.close()

        iface.mapCanvas().refreshAllLayers()
        


    def onImportLot(self):
        self.oProgressBarDialog = ProgressBarDialog()
        lstDirLot = self.getLstDir()
        # print(lstDirLot)
        
        total = len(lstDirLot)
        compteur = 1

        lstIdLot = []

        for dirLot in lstDirLot:
            if not self.isValid(dirLot):
                print('Lot invalide')
                # self.util.showMessage('Lot invalide.')
                self.oProgressBarDialog.updateProgress(compteur, total)
                compteur += 1
                continue

            idLot = self.getIdLot(dirLot)

            if not idLot:
                self.oProgressBarDialog.updateProgress(compteur, total)
                compteur += 1
                continue
            
            lstIdLot.append(idLot)

            oImportLotAT = ImportLotAT(
                self,
                dirLot,
                self.isImportAll()
            )
            oImportLotAT.launch()

            self.oProgressBarDialog.updateProgress(compteur, total)
            compteur += 1

        self.oProgressBarDialog.close()

        iface.mapCanvas().refreshAllLayers()
        
        if self.isOpenLot() and lstIdLot:
            self.openLot(lstIdLot)

    # def getIdentificationLot(self):
    #     pathLotIdent = os.path.join(self.getDirLot(), 'lot_ident.txt')
    #     if not os.path.exists(pathLotIdent):
    #         return False
        
    #     with open(pathLotIdent) as file:
    #         content = file.read()

    #     return content.strip()

    def getIdentificationLot(self, dirLot):
        pathLotIdent = os.path.join(dirLot, 'lot_ident.txt')
        if not os.path.exists(pathLotIdent):
            return False
        
        with open(pathLotIdent) as file:
            content = file.read()

        return content.strip()
    
    # def getIdLot(self):
    #     strIdentLot = self.getIdentificationLot()
    #     if not strIdentLot:
    #         return False
        
    #     lstData = strIdentLot.split('::')
    #     return lstData[2] if isinstance(lstData, list) and len(lstData) == 3 else False

    def getIdLot(self, dirLot):
        strIdentLot = self.getIdentificationLot(dirLot)
        if not strIdentLot:
            return False
        
        lstData = strIdentLot.split('::')
        return lstData[2] if isinstance(lstData, list) and len(lstData) == 3 else False
        
    # def isValid(self):
    #     if self.isDebug():
    #         return True
        
    #     idLot = self.getIdLot()
    #     if not idLot:
    #         print('no-id-lot')
    #         return False

    #     codeAppli = self.getCodeApplication()
    #     if not codeAppli:
    #         print('no-code')
    #         return False
        
    #     code = idLot[0:5] if self.isBureau() else idLot[0:2]
    #     return  code == codeAppli

    def isValid(self, dirLot):
        if self.isDebug():
            return True
        
        idLot = self.getIdLot(dirLot)
        if not idLot:
            print('no-id-lot')
            return False

        codeAppli = self.getCodeApplication()
        if not codeAppli:
            print('no-code')
            return False
        
        code = idLot[0:5] if self.isBureau() else idLot[0:2]
        return  code == codeAppli
    
    def getCodeApplication(self):
        return self.oDataImportLotAT.getCodeApplication()

    def isAtelier(self):
        return self.config.isAtelier()
    
    def isBureau(self):
        return self.config.isBureau()

    def initUi(self):
        self.widget_bureau.hide()
        if self.isAtelier():
            winTitle = 'Réception du bureau local'
        else:
            winTitle = "1-Réception de l'atelier"
        
        self.setWindowTitle(winTitle)
    
    def isOpenLot(self):
        return self.chk_open.isChecked()
    
    def openLot(self, idLot):
        if not idLot:
            return False

        oMaptools = Maptools()
        oMaptools.openLot(idLot)
    
    def isImportAll(self):
        return True if self.isBureau() else self.rd_get_entire_lot.isChecked()
        # return True