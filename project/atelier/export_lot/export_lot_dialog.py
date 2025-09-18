# -*- coding: utf-8 -*-

import os
from os.path import expanduser

from PyQt5 import uic
from PyQt5.QtWidgets import (
    QDialog,
    QFileDialog
) 
from qgis.PyQt.QtWidgets import QMessageBox

from project.utils.util import Util
from project.utils.maptools import Maptools
from .data import DataExportLot
from .export_lot import ExportLot
from .dataTable import EnvoieTerrainData
from .tables import Tables
from .progressbar_dialog import ProgressBarDialog
from config import Config
from project.bureau.dialog_message import DialogMessage
from project.controle.controlonexportat import ControlOnExportAT


# FORM_CLASS, _ = uic.loadUiType(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'ui', 'atelier', 'export_lot', 'export_lot_dialog.ui'))
FORM_CLASS, _ = uic.loadUiType(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'ui', 'atelier', 'export_lot', 'export_lot_multi_dialog.ui'))


class ExportLotDialog(QDialog, FORM_CLASS):

    def __init__(self, parent=None):
        super(ExportLotDialog, self).__init__(parent)
        self.setupUi(self)

        self.util = Util()
        self.config = Config()
        self.maptool = Maptools()
        self.oDataExportLot = DataExportLot()
        self.data = EnvoieTerrainData(self.config)
        self.tables = Tables(self)
        self.nameBureau = ''
        self.nameLot = ''
        self.idLot = ''
        self.btn_select_lot.hide()

        self.setSignal()
        self.loadComboBureau()
        self.initUi()

    def setSignal(self):
        self.getComboBureau().currentIndexChanged.connect(self.onChangeComboBureau)
        self.btn_sendlot.clicked.connect(self.onClickSend)
        self.btn_cancel.clicked.connect(self.onClickCancel)
        self.tables.setSignal()

        # self.getComboBureau().currentIndexChanged.connect(self.onChangeComboBureau)
        # self.getComboLot().currentIndexChanged.connect(self.onChangeLot)

        # self.btn_export.clicked.connect(self.onExport)
        # # self.btn_export.clicked.connect(self.testFtp)
        # self.btn_cancel.clicked.connect(self.close)

    def getComboBureau(self):
        return self.cmb_bureau
    
    def getComboLot(self):
        return self.cmb_lot
    
    def getTablePDispo(self):
        return self.tableWidgetPDispo

    def getTablePLot(self):
        return self.tableWidgetPLot
    
    def getValueCombo(self, cmb):
        value = self.util.getValueCmb(cmb)
        if not value:
            return False
        
        lstValues = value.split(':-:')
        return (lstValues[0], lstValues[1]) if isinstance(lstValues, list) and len(lstValues) == 2 else False

    def onChangeLot(self):
        id_lot = self.getValueCombo(self.getComboLot())

        if id_lot:
            self.maptool.openLot(id_lot[0])
    
    def onChangeComboBureau(self):
        # cmbLot = self.getComboLot()
        # cmbLot.clear()
        tablePDispo = self.getTablePDispo()
        tablePDispo.setRowCount(0)

        tablePLot = self.getTablePLot()
        tablePLot.setRowCount(0)

        tplBureau = self.getValueComboBureau()
        if not tplBureau:
            return False

        # print("BUREAU: ",tplBureau)
        self.data.setIdBureau(tplBureau[0])
        # self.loadComboLot(tplBureau[0])
        self.loadDataTable()

    def getValueComboBureau(self):
        return self.getValueCombo(self.getComboBureau())
    
    def getValueComboLot(self):
        return self.getValueCombo(self.getComboLot())
    
    def loadCombo(self, cmb, lstData, curIndex=0):
        cmb.clear()
        cmb.addItem('', '')

        for dctData in lstData:
            cmb.addItem(dctData['label'], dctData['id'])
            
        cmb.setCurrentIndex(curIndex)
    
    def getDataComboBureau(self):
        return self.oDataExportLot.getListBureau()
    
    def loadComboBureau(self):
        curIndex = 0 if self.isAtelier() else 1

        self.loadCombo(
            self.getComboBureau(),
            self.getDataComboBureau(),
            curIndex
        )
    
    def getDataComboLot(self, idBureau):
        return self.oDataExportLot.getListLot(idBureau)
    
    def loadComboLot(self, idBureau):
        self.loadCombo(
            self.getComboLot(),
            self.getDataComboLot(idBureau)
        )
    
    def loadDataTable(self):
        self.tables.initParams()
        
    def onExport(self):
        tplLot = self.getValueComboLot()
        if not tplLot:
            return

        idlot = tplLot[0]
        oQFileDialog = QFileDialog()
        oQFileDialog.setFileMode(QFileDialog.DirectoryOnly)    
        oQFileDialog.setWindowTitle(u"Choisissez le dossier de destination")
        oQFileDialog.setDirectory(expanduser("~"))
        isValidate = oQFileDialog.exec_()

        if not isValidate:
            return 

        self.dirExport = oQFileDialog.directory().absolutePath()

        self.maptool.openLot(idlot)

        if self.isBureau():
            oControl = ControlOnExportAT()
            oControl.setIdLot(idlot)
            bExistBloquant, bErrorWaring = oControl.isExistError()
            if not (bExistBloquant or bErrorWaring):
                self.launchExport()
                return True

            self.oDialogMessage = DialogMessage(self)
            self.oDialogMessage.setIdLot(idlot)
            self.oDialogMessage.setBloquant(bExistBloquant)
            self.oDialogMessage.setCallBack(self.launchExport)
            self.oDialogMessage.showDialog()
        else:
            self.launchExport()

    def launchExport(self):
        oExportLot = ExportLot(
            self,
            self.dirExport
        )
        oExportLot.launch()

    def getCurrentTextCombo(self, cmb):
        return cmb.currentText()
    
    def getCurrentTextComboBureau(self):
        return self.getCurrentTextCombo(self.getComboBureau())

    def getCurrentTextComboLot(self):
        return self.getCurrentTextCombo(self.getComboLot())

    def isAtelier(self):
        return self.config.isAtelier()
    
    def isBureau(self):
        return self.config.isBureau()
    
    def initUi(self):
        windowTitle = 'Envoi au bureau local'
        if self.isBureau():
            self.widget_bureau.hide()
            windowTitle = "Envoi à l'atelier"

        self.setWindowTitle(windowTitle)

    def testFtp(self):
        import ftputil

        with ftputil.FTPHost('192.168.0.2', 'ftp_web_bl', '123456') as ftp:
            print('Go')

            for root, dirs, files in ftp.walk('Bureau 1' , topdown=True):
                print('root')
                print(root)
                print('dirs')
                print(dirs)
                print('files')
                print(files)

    def setBureauName(self, name):
        self.nameBureau = name

    def getBureauName(self):
        return self.nameBureau
    
    def setLotName(self, name):
        self.nameLot = name

    def getLotName(self):
        return self.nameLot
    
    def setLotId(self, id):
        self.idLot = id

    def getLotId(self):
        return self.idLot

    def onClickCancel(self):
        self.close()

    def setNormalCursor(self):
        self.util.setNormalCursor()

    def onClickSend(self):
        idsLot = self.tables.getParcelleLot()
        # print("IDS LOT",idsLot)

        if len(idsLot) == 0:
            QMessageBox.warning(self, "Erreur",
                                "Veuillez ajouter au moins un lot !",
                                QMessageBox.Ok)
            return
        
        oQFileDialog = QFileDialog()
        oQFileDialog.setFileMode(QFileDialog.DirectoryOnly)    
        oQFileDialog.setWindowTitle(u"Choisissez le dossier de destination")
        oQFileDialog.setDirectory(expanduser("~"))
        isValidate = oQFileDialog.exec_()

        if not isValidate:
            return 

        self.dirExport = oQFileDialog.directory().absolutePath()

        if self.isBureau():
            # print("SET BUREAU NAME BL: ",self.oDataExportLot.getBureauName())
            self.setBureauName(self.oDataExportLot.getBureauName())
        else:
            tplBureau = self.getValueComboBureau()
            if tplBureau:
                # print("SET BUREAU NAME AT: ",tplBureau[1])
                self.setBureauName(tplBureau[1])

        progress = ProgressBarDialog()
        total = len(idsLot)
        compteur = 0
        lotExportAt = []
        lotExportCsv = []
        lotNotExportAt = []
        lotExportBL = []

        for idlot in idsLot:
            progress.updateProgress(compteur, total)
            self.maptool.openLot(idlot)
            self.setLotId(idlot)
            # print("ID LOT: ", self.getLotId())
            self.setLotName(self.oDataExportLot.getLotName(idlot))
            
            if self.isBureau():
                oControl = ControlOnExportAT()
                oControl.setIdLot(idlot)
                bExistBloquant, bErrorWaring = oControl.isExistError()
                # print("bExistBloquant: ",bExistBloquant)
                # print("bErrorWaring: ",bErrorWaring)
                
                if not (bExistBloquant or bErrorWaring):
                    self.launchExport()
                    lotExportAt.append(self.getLotName())

                elif bExistBloquant:
                    lotNotExportAt.append(self.getLotName())

                    # mes = "Une erreur bloquante a été rencontrée avec le lot " + self.getLotName()
                    # messageBox = QMessageBox(self)
                    # messageBox.setWindowTitle("Erreur")
                    # messageBox.setIcon(QMessageBox.Question)
                    # messageBox.setText("Information")
                    # messageBox.setInformativeText(mes)
                    # messageBox.setStyleSheet(" QPushButton{ width:150px }")

                    # buttonOk = messageBox.addButton("Ok", QMessageBox.YesRole)    
                    # buttonExport = messageBox.addButton("Export CSV", QMessageBox.AcceptRole)  
                    # messageBox.setDefaultButton(buttonOk)

                    # messageBox.exec_()

                    # if messageBox.clickedButton() == buttonOk:
                    #     lotNotExportAt.append(self.getLotName())

                    # elif messageBox.clickedButton() == buttonExport:
                    #     self.oDialogMessage = DialogMessage(self)
                    #     self.oDialogMessage.setIdLot(idlot)
                    #     self.oDialogMessage.setBloquant(bExistBloquant)
                    #     self.oDialogMessage.onExport()
                    #     lotExportCsv.append(self.getLotName())
                   
                    
                elif bErrorWaring:
                    self.launchExport()
                    lotExportAt.append(self.getLotName())

                    # mes = "Une erreur provoquant un avertissement a été rencontrée avec le lot " + self.getLotName()
                    # messageBox = QMessageBox(self)
                    # messageBox.setWindowTitle("Avertissement")
                    # messageBox.setIcon(QMessageBox.Question)
                    # messageBox.setText("Information")
                    # messageBox.setInformativeText(mes)
                    # messageBox.setStyleSheet(" QPushButton{ width:150px }")

                    # buttonContinuer = messageBox.addButton("Continuer", QMessageBox.YesRole)    
                    # buttonExport = messageBox.addButton("Export CSV", QMessageBox.AcceptRole)  
                    # messageBox.setDefaultButton(buttonContinuer)

                    # messageBox.exec_()

                    # if messageBox.clickedButton() == buttonContinuer:
                    #     self.launchExport()
                    #     lotExportAt.append(self.getLotName())

                    # elif messageBox.clickedButton() == buttonExport:
                    #     self.oDialogMessage = DialogMessage(self)
                    #     self.oDialogMessage.setIdLot(idlot)
                    #     self.oDialogMessage.setBloquant(bExistBloquant)
                    #     self.oDialogMessage.onExport()
                    #     lotExportCsv.append(self.getLotName())
                
            else:
                self.launchExport()
                lotExportBL.append(self.getLotName())
            
            compteur += 1

        self.setNormalCursor()
        progress.close()
        self.close()

        message = "Le(s) lot(s) "
        messages = ""
        if lotExportAt:
            mess = message + ",".join(lotExportAt) + " exporté(s) à l'atelier\n"
            messages += mess
        if lotExportCsv:
            mess = message + ",".join(lotExportCsv) + " exporté(s) en CSV\n"
            messages += mess
        if lotNotExportAt:
            mess = message + ",".join(lotNotExportAt) + " non exporté(s) à l'atelier\n"
            messages += mess
        if lotExportBL:
            mess = message + ",".join(lotExportBL) + " exporté(s) au bureau\n"
            messages += mess

        QMessageBox.information(self, "Information",
                                messages,
                                QMessageBox.Ok)
            
