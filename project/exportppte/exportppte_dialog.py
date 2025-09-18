# -*- coding: utf-8 -*-
"""
/***************************************************************************
 connexionDialog
                                 A QGIS plugin
 sig94
                             -------------------
        begin                : 2017-05-16
        git sha              : $Format:%H$
        copyright            : (C) 2017 by geofit
        email                : g.davoine@geofit.fr
 ***************************************************************************/

/***************************************************************************
 *                                                                         *
 *   This program is free software; you can redistribute it and/or modify  *
 *   it under the terms of the GNU General Public License as published by  *
 *   the Free Software Foundation; either version 2 of the License, or     *
 *   (at your option) any later version.                                   *
 *                                                                         *
 ***************************************************************************/
"""

import os

from PyQt5 import uic
from PyQt5.QtWidgets import (QDialogButtonBox, QDialog, QFileDialog)

from qgis.PyQt.QtWidgets import (
    QHeaderView,QTableView, QAbstractItemView, QTableWidgetItem, QMessageBox, QWidget,
    QHBoxLayout, QPushButton
)

from PyQt5.QtGui import (
    QIcon
)

from PyQt5.QtCore import (
    Qt ,
    QItemSelectionModel
)

from .exportppte_action import ExportPpteATAction
from project.cf.data import RegistreData
from config import Config

pluginPath = os.path.split(os.path.dirname(__file__))[0]
FORM_CLASS, _ = uic.loadUiType(os.path.join(pluginPath, '..', 'ui', 'exportppte', 'exportppte_dialog.ui'))

class ExportPpteATDialog(QDialog, FORM_CLASS):

    colline_layer = "Colline"
    lot_layer = "Lot"
    bolAll = False
    centroidLot = False

    def __init__(self, parent=None):
        """Constructor."""
        super(ExportPpteATDialog, self).__init__(None)
        # Set up the user interface from Designer.
        # After setupUI you can access any designer object by doing
        # self.<objectname>, and you can use autoconnect slots - see
        # http://qt-project.org/doc/qt-4.8/designer-using-a-ui-file.html
        # #widgets-and-dialogs-with-auto-connect
        self.setupUi(self)
        self.parent = parent
        self.action = ExportPpteATAction(self)
        self.data = RegistreData()
        self.config = Config()
        
        self.setSignal()
        self.initForm()

    
    def setSignal(self):
        self.getTableParcelle().itemClicked.connect(self.action.onItemTableClicked)
        self.getTableParcelle().horizontalHeader().sectionClicked.connect(self.onHeaderTableClicked)
        self.btn_cancel_export_ppte.clicked.connect(self.onCancel)

        self.getComboAtelier().currentIndexChanged.connect(self.action.onChangeAtelier)
        self.getComboBureau().currentIndexChanged.connect(self.action.onChangeBureau)
        self.getComboLot().currentIndexChanged.connect(self.action.onChangeLot)

        self.btn_go_export_ppte.clicked.connect(self.onClickExport)
    
    def isAtelier(self):
        return self.config.isAtelier()
    
    def getCurrentIndexCombo(self):
        return 0 if self.isAtelier() else 1
    
    def getParent(self):
        return self.parent 
    
    def getPluginDir(self):
        return self.getParent().plugin_dir

    def getComboLot(self):
        return self.cmb_lot

    def getComboBureau(self):
        return self.cmb_bureau

    def getComboAtelier(self):
        return self.cmb_atelier

    def getLayerColline(self):
        return self.geosif.getLayer(self.colline_layer)

    def getLayerLot(self):
        return self.geosif.getLayer(self.lot_layer)

    def getValueCombo(self, cmb):
        return cmb.itemData(cmb.currentIndex())

    def getTableParcelle(self):
        return self.tb_parcelle_export_ppte

    def resetTable(self):
        table = self.getTableParcelle()
        table.setRowCount(0)

    def initForm(self):
        self.loadComboAtelier()
        self.prepareTableView()
        self.hideCombo()
    
    def hideCombo(self):
        self.widget_atelier.setVisible(self.isAtelier())
        self.widget_bureau.setVisible(self.isAtelier())

    def loadCombo(self, cmb, lstData, curIndex=0):
        cmb.clear()
        cmb.addItem('', '')

        for dctData in lstData:
            cmb.addItem(str(dctData['val']), str(dctData['id']))
            
        cmb.setCurrentIndex(curIndex)

    def loadComboAtelier(self):
        self.loadCombo(self.getComboAtelier(), self.getDataAtelier(), self.getCurrentIndexCombo())
    
    def getDataAtelier(self):
        return self.data.getDataAtelier()

    def loadComboBureau(self):
        self.loadCombo(self.getComboBureau(), self.getDataBureau(self.getValueAtelier()), self.getCurrentIndexCombo())
    
    def getDataBureau(self, codeAtelier):
        return self.data.getDataBureau(codeAtelier)
    
    def getValueAtelier(self):
        return self.getValueCombo(self.getComboAtelier())

    def getValueBureau(self):
        return self.getValueCombo(self.getComboBureau())

    def getValueLot(self):
        return self.getValueCombo(self.getComboLot())

    def loadComboLot(self):
        self.loadCombo(self.getComboLot(), self.getDataLot(self.getValueBureau()))

    def getDataLot(self, idBureau):
        return self.data.getDataLot(idBureau)

    def setCentroidLot(self, centroidLot):
        self.centroidLot = centroidLot

    def getCentroidLot(self):
        return self.centroidLot

    def setLot(self, lot):
        self.lotTxt = lot

    def getLot(self):
        return self.lotTxt

    def prepareTableView(self):
        oTable = self.getTableParcelle()
        oHeader = oTable.horizontalHeader()
        self.setIconeCheckAll()
        oTable.setColumnWidth(0, 30)
        oHeader.setSectionResizeMode(1, QHeaderView.Stretch)
        oTable.setSelectionBehavior(QTableView.SelectRows)
        oTable.setSelectionMode(QAbstractItemView.MultiSelection)

    def getSelectedAll(self):
        return self.bolAll

    def setSelectedAll(self, bolAll):
        self.bolAll = bolAll

    def updateBolAll(self):
        self.bolAll = False if self.bolAll else True

    def onHeaderTableClicked(self, index):
        if self.getTableParcelle().rowCount() == 0 or index != 0:
            return False

        self.updateBolAll()

        self.setIconeCheckAll()
        if self.getSelectedAll():
            self.selectAllParcelle(True)
        else:
            self.selectAllParcelle(False)

    def isSelectedRow(self, table, row):
        bSel = False
        indexes = table.selectionModel().selectedIndexes()
        for index in indexes:
            if index.row() == row:
                bSel = True
                break
        return bSel

    def selectAllParcelle(self, bBool):
        table = self.getTableParcelle()
        if bBool:
            for i in range(table.rowCount()):
                if self.isSelectedRow(table, i) == False:
                    table.selectRow(i)
                    table.item(i, 0).setCheckState(Qt.Checked)
        else:
            indexes = table.selectionModel().selectedIndexes()
            for index in indexes:
                table.selectionModel().select(index, QItemSelectionModel.Deselect)
                table.item(index.row(), 0).setCheckState(Qt.Unchecked)


    def setIconeCheckAll(self):
        pluginDir = self.getPluginDir()
        bolAll = self.getSelectedAll()
        if bolAll:
            pathImag = pluginDir + '/icons/header/checked.png'
        else:
            pathImag = pluginDir + '/icons/header/unchecked.png'

        item = QTableWidgetItem()
        item.setFlags(Qt.ItemIsSelectable)
        icone = QIcon(pathImag)
        item.setIcon(icone)
        self.getTableParcelle().setHorizontalHeaderItem(0, item)

    def onCancel(self):
        self.close()

    def onClickExport(self):
        self.action.onClickExport()





        