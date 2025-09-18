# -*- coding: utf-8 -*-
import os
from os.path import (
    expanduser
)

from PyQt5.QtCore import (
    QDate
)
from PyQt5 import (
    uic
)
from PyQt5.QtWidgets import (
    QDialog,
    QFileDialog
)

from .data import RegistreData
from .print import RegistrePrint
from .table_parcelle import ParcelleTable
from .print_cf.data import Data

from project.utils.util import Util
from config import Config

pluginPath = os.path.split(os.path.dirname(__file__))[0]
FORM_CLASS, _ = uic.loadUiType(os.path.join(pluginPath, '..', 'ui', 'cf', 'dlg_registre.ui'))


class DialogRegistre(QDialog, FORM_CLASS):

    def __init__(self, parent=None):
        """Constructor."""
        super(DialogRegistre, self).__init__(None)
        # Set up the user interface from Designer.
        # After setupUI you can access any designer object by doing
        # self.<objectname>, and you can use autoconnect slots - see
        # http://qt-project.org/doc/qt-4.8/designer-using-a-ui-file.html
        # #widgets-and-dialogs-with-auto-connect
        self.setupUi(self)

        self.parent = parent
        self.util = Util()
        self.config = Config()
        self.data = RegistreData()
        self.table = ParcelleTable(self)
        self.dataCf = Data()

        self.setSignal()
        self.addValidator()
        if self.config.getMode() == 'DEV':
            self.getListParcelle()
    
    def isAtelier(self):
        return self.config.isAtelier()
    
    def getCurrentIndexCombo(self):
        return 0 if self.isAtelier() else 1
    
    def addValidator(self):
        self.util.filterInt(self.start_num)

    def setSignal(self):
        self.getComboAtelier().currentIndexChanged.connect(self.onChangeComboAtelier)
        self.getComboBureau().currentIndexChanged.connect(self.onChangeComboBureau)
        self.getComboLot().currentIndexChanged.connect(self.onChangeComboLot)
        self.getFieldNumParcelle().textChanged.connect(self.onChangeNumParcelle)

        self.btn_export.clicked.connect(self.onClickExport)
        self.btn_cancel.clicked.connect(self.onClickCancel)

        self.start_num.textChanged.connect(self.enableButtonExport)

        #self.start_num.setEnabled(False)

        self.table.setSignal()

    def onChangeComboAtelier(self):
        self.loadComboBureau(self.getValueCombo(self.getComboAtelier()))
    
    def onChangeComboBureau(self):
        self.loadComboLot(self.getValueCombo(self.getComboBureau()))
    
    def loadParcelle(self):
        self.table.reset()
        self.table.setNombreParcelleSelectionnee()
        self.table.load(self.getListParcelle())
    
    def getListParcelle(self):
        return self.data.getListParcelle(self.getFilterParcelle())
    
    def getFilterParcelle(self):
        return {
            "id_lot": self.getValueCombo(self.getComboLot()),
            "num_parcelle": self.getValueLineEdit(self.getFieldNumParcelle())
        }   
    
    def getSelectedParcelle(self):
        return self.table.getSelection() 

    def refreshEndNum(self):
        codecommune = self.getValueCombo(self.getComboLot())
        if codecommune is None:
            return False

        end_num = self.dataCf.getLastNumSequentiel(codecommune)
        self.end_num.setText(str(end_num))

    def onChangeComboLot (self):
        self.refreshEndNum()
        self.loadParcelle()
        self.enableButtonExport()


    def getValueCombo(self, cmb):
        return cmb.itemData(cmb.currentIndex())
    
    def enableButtonExport(self):
        self.btn_export.setEnabled(self.isValidForm()) 

    def loadCombo(self, cmb, lstData, curIndex=0):
        cmb.clear()
        cmb.addItem('', '')

        for dctData in lstData:
            cmb.addItem(str(dctData['val']), str(dctData['id']))
            
        cmb.setCurrentIndex(curIndex)

    def show(self):
        super().show()

        self.loadComboAtelier()
        self.initForm()
        self.hideCombo()
        self.hideGroupBox()
        #self.initStartNum()

    def initStartNum(self):        
        end_num = self.dataCf.getLastNumSequentiel()
        self.end_num.setText(str(end_num))
    
    def hideCombo(self):
        self.widget_atelier.setVisible(self.isAtelier())
        self.widget_bureau.setVisible(self.isAtelier())

    def hideGroupBox(self):
        self.groupBox_initial.setVisible(False)
        # self.groupBox_start.setVisible(False)
        # self.groupBox_end.setVisible(False)

    def getComboAtelier(self):
        return self.cmb_atelier
    
    def loadComboAtelier(self):
        self.loadCombo(self.getComboAtelier(), self.getDataAtelier(), self.getCurrentIndexCombo())
    
    def getDataAtelier(self):
        return self.data.getDataAtelier()
    
    def getDataBureau(self, codeAtelier):
        return self.data.getDataBureau(codeAtelier)
    
    def loadComboBureau(self, codeAtelier):
        self.loadCombo(self.getComboBureau(), self.getDataBureau(codeAtelier), self.getCurrentIndexCombo())
    
    def getComboBureau(self):
        return self.cmb_bureau
    
    def getDataLot(self, idBureau):
        return self.data.getDataLot(idBureau)
    
    def getComboLot(self):
        return self.cmb_lot
    
    def loadComboLot(self, idBureau):
        self.loadCombo(self.getComboLot(), self.getDataLot(idBureau))

    def onClickExport(self):
        input_check = True
        oQFileDialog = QFileDialog()
        oQFileDialog.setFileMode(QFileDialog.DirectoryOnly)    
        oQFileDialog.setLabelText(QFileDialog.Accept, "Exporter")
        oQFileDialog.setWindowTitle(u"Choisissez le répertoire de destination")
        oQFileDialog.setDirectory(expanduser("~"))
        isValidate = oQFileDialog.exec_()

        if not isValidate:
            return 
        
        dir = oQFileDialog.directory().absolutePath()

        oRegistrePrint = RegistrePrint(self)
        oRegistrePrint.setDirExport(dir)
        oRegistrePrint.setDefaultValue(self.getDefaultValue())
        oRegistrePrint.execPrint(input_check)

        self.refreshEndNum()

    def onClickCancel(self):
        self.close()
    
    def setValueLineEdit(self, field, value):
        field.setText(str(value).strip()) 

    def getValueLineEdit(self, field):
        return field.text().strip()

    def initForm(self):
        self.setValueLineEdit(self.num_demande, '')

        self.date_demande.setDate(QDate().currentDate())

        self.setValueLineEdit(self.start_num, '')
    
    def setDefaultValueForm(self, idcom):
        dctData = self.data.getDefaultValue(idcom)
        if not dctData:
            self.initForm()
            return 
        
        self.setValueLineEdit(self.province, dctData['province'])
        self.setValueLineEdit(self.num_demande, dctData['num_demande'])

        self.date_demande.setDate(dctData['date_demande'])
    
    def getDefaultValue(self):
        dctData = {
            "num_demande" : self.getValueLineEdit(self.num_demande),
            "date_demande" : self.date_demande.date().toString('dd/MM/yyyy')
        } 

        return dctData
    
    def isValidForm(self):
        startNum = self.getValueLineEdit(self.start_num)
        if not startNum:
            return False        
        
        if not self.isValidStartNum(startNum):
            return False
        
        lstParcelle = self.getSelectedParcelle()
        if not lstParcelle:
            return False

        return True
    
    def setLastNumRegistre(self, idcom):
        num = 0 
        if idcom:
            num = self.data.getLastNumRegistreByCommune(idcom) 

        self.setValueLineEdit(self.end_num, num) 
    
    def isValidStartNum(self, startNum):
        endNum = self.getValueLineEdit(self.end_num)
        endNum = int(endNum)
        return int(startNum) > endNum

    def getFieldNumParcelle(self):
        return self.num_parcelle
    
    def onChangeNumParcelle(self):
        self.loadParcelle() 
        self.enableButtonExport()