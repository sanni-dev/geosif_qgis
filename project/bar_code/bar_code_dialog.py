# -*- coding: utf-8 -*-

import os

from os.path import expanduser

from PyQt5 import uic
from PyQt5.QtWidgets import (
    QDialog,
    QFileDialog
)

from project.utils.util import Util

from .data import BarCodeData
from .bar_code import BarCode


pluginPath = os.path.split(os.path.dirname(__file__))[0]
FORM_CLASS, _ = uic.loadUiType(os.path.join(pluginPath, '..', 'ui', 'bar_code', 'bar_code_dialog.ui'))


class BarCodeDialog(QDialog, FORM_CLASS):

    def __init__(self):
        super(BarCodeDialog, self).__init__()
        self.setupUi(self)
        
        self.oBarCodeData = BarCodeData()
        self.util = Util()

        self.setSignal()
        self.addFieldsFilter()

    def setSignal(self):
        self.btn_generate.clicked.connect(self.onGenerate) 
        self.btn_choose_dest_dir.clicked.connect(self.onChooseDestinationDir) 
        self.btn_cancel.clicked.connect(self.close) 

        self.getComboBureau().currentIndexChanged.connect(self.onChangeComboBureau)
    
    def getComboBureau(self):
        return self.cmb_bureau

    def getComboLot(self):
        return self.cmb_lot

    def getFieldNombreParcelle(self):
        return self.field_nbre_parc

    def getFieldDestinationDir(self):
        return self.field_dest_dir
    
    def getValueCombo(self, cmb):
        return cmb.itemData(cmb.currentIndex())

    def getValueTextField(self, textField):
        return textField.text()
    
    def setValueTextField(self, textField, value):
        textField.setText(value)

    def setValueCombo(self, cmb, index):
        cmb.setCurrentIndex(index)

    def show(self):
        super().show()
        self.loadComboBureau()
    
    def onGenerate(self):
        if not self.isValidForm():
            return False

        self.setLoadingCursor()
        self.generateBarCode()
        self.saveTotal()
        self.setNormalCursor()

        self.showMessage('Codes barres générés avec succès.')
        self.close()
    
    def resetForm(self):
        self.setValueTextField(self.getFieldDestinationDir(), '') 
        self.setValueTextField(self.getFieldNombreParcelle(), '') 

        self.setValueCombo(self.getComboBureau(), 0)
        
    def generateBarCode(self):
        oBarCode = BarCode(
            self.getValueCombo(self.getComboLot()),
            self.getValueTextField(self.getFieldDestinationDir())
        )

        numStart = self.getNumStart()
        numEnd = numStart + int(self.getNombreParcelle())

        return oBarCode.generate(numStart, numEnd)

    def onChooseDestinationDir(self):
        dir = QFileDialog.getExistingDirectory(
            self, 
            u"Choisissez le dossier d'enregistrement de l'Excel", 
            expanduser("~"), 
            QFileDialog.ShowDirsOnly
        )
        
        if not dir:
            return       

        self.setValueTextField(self.getFieldDestinationDir(), dir) 

    def onChangeComboBureau(self):
        self.clearComboLot()

        idBureau  = self.getValueCombo(self.getComboBureau())
        if not idBureau:
            return False

        self.loadComboLot(idBureau)
    
    def clearComboLot(self):
        cmbLot = self.getComboLot()
        cmbLot.clear()

    def getDataComboBureau(self):
        return self.oBarCodeData.getListBureau()
    
    def loadComboBureau(self):
        self.loadCombo(
            self.getComboBureau(),
            self.getDataComboBureau()
        )
    
    def getDataComboLot(self, idBureau):
        return self.oBarCodeData.getListLot(idBureau)
    
    def loadComboLot(self, idBureau):
        self.loadCombo(
            self.getComboLot(),
            self.getDataComboLot(idBureau)
        )
        
    def loadCombo(self, cmb, lstData):
        cmb.clear()
        cmb.addItem('', '')

        for i in range(len(lstData)):
            cmb.addItem(lstData[i]['label'], lstData[i]['id'])
            
        cmb.setCurrentIndex(0)
    
    def isValidForm(self):
        lstFields = [
            (self.getComboBureau(), 'Veuillez sélectionner un bureau.'),
            (self.getComboLot(), 'Veuillez sélectionner un lot.'),
            (self.getFieldNombreParcelle(), 'Veuillez renseigner le nombre de parcelle.'),
            (self.getFieldDestinationDir(), "Veuillez choisir le dossier d'enregistrement.")
        ] 

        return self.util.requiredField(lstFields)

    def addFieldsFilter(self):
        self.util.filterInt(self.getFieldNombreParcelle())

    def showMessage(self, msg):
        self.util.showMessage(msg)

    def setNormalCursor(self):
        self.util.setNormalCursor()
    
    def setLoadingCursor(self):
        self.util.setLoadingCursor()
    
    def getTotal(self):
        idLot = self.getIdLot()
        return self.oBarCodeData.getTotal(idLot)

    def getIdLot(self):
        return self.getValueCombo(self.getComboLot())
    
    def getNombreParcelle(self):
        return self.getValueTextField(self.getFieldNombreParcelle())
    
    def getNumStart(self):
        total = self.getTotal()
        return total + 1 if total else 1
    
    def saveTotal(self):
        self.oBarCodeData.saveTotal(
            self.getIdLot(),
            self.getNombreParcelle()
        ) 