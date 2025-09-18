# -*- coding: utf-8 -*-
"""
/***************************************************************************
 controle_dialog
                                 A QGIS plugin
 GEOSIF
                             -------------------
        begin                : 2021-09-23
        git sha              : $Format:%H$
        copyright            : (C) 2019 by Z-It
        email                : info@z-it.com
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

from qgis.PyQt import uic

from qgis.PyQt.QtWidgets import (
    QDialog
)

from qgis.PyQt.QtCore import Qt

from qgis.PyQt.QtWidgets import (
    QHeaderView, QTableView, QAbstractItemView, QTableWidgetItem, QMessageBox, QWidget,
    QHBoxLayout, QPushButton
)
from config import Config
from project.utils.db import Db
from project.utils.util import Util
oConf = Config()
FORM_CLASS, _ = uic.loadUiType(os.path.join(oConf.getUIDir(), 'controle/dlg_form_detail_liasse.ui'))

from .data import ErreurLiasseData

class DlgFormulaireDetailLiasse(QDialog, FORM_CLASS):

    def __init__(self, idparcelle):
        """Constructor."""
        super(DlgFormulaireDetailLiasse, self).__init__(None)
        self.setupUi(self)
        self.idparcelle = idparcelle
        self.db = Db()
        self.setSignal()
        self.setHeader()
    
    def setSignal(self):
        self.btn_close.clicked.connect(self.beforeClose)

    def beforeClose(self):
        Util().deleteHighlight()
        self.close()

    def showDialog(self):
        self.loadTable() 
        self.show()

    def getTable(self):
        return self.table_grid

    def setIdParcelle(self, idparcelle):
        self.idparcelle = idparcelle

    def getIdParcelle(self):
        return self.idparcelle

    def loadTable(self):
        data = self.getData()
        self.load(data)
    
    def getData(self):
        oData = ErreurLiasseData(self.db)
        return oData.getListDetailById(self.getIdParcelle())

    def setHeader(self):
        oTable = self.getTable()

        oTable.setColumnWidth(0, 150)
        oTable.setColumnWidth(1, 450)
        oTable.setColumnWidth(2, 120)
        oTable.setColumnWidth(3, 120)

        oTable.setSelectionBehavior(QTableView.SelectRows)
        oTable.setSelectionMode(QAbstractItemView.SingleSelection)

    def resetTable(self):
        self.getTable().setRowCount(0)

    def createItem(self, index, data):
        if not data: data = ""
        item = QTableWidgetItem(str(data))
        item.setTextAlignment(Qt.AlignCenter)
        item.setData(Qt.UserRole, index)
        item.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)

        return item

    def load(self, lstData):
        table = self.getTable()
        self.resetTable()
        for i, dt in enumerate(lstData):
            table.setRowCount(i + 1)

            item0 = self.createItem(i, dt["id_parcelle"])
            item0.data = dt
            table.setItem(i, 0, item0)

            item1 = self.createItem(i, dt["description"])
            item1.data = dt
            table.setItem(i, 1, item1)

            item2 = self.createItem(i, dt["obligatoire"])
            item2.data = dt
            table.setItem(i, 2, item2)

            item3 = self.createItem(i, dt["manquant"])
            item3.data = dt
            table.setItem(i, 3, item3)
