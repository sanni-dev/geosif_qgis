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
from qgis.PyQt.QtCore import (
    Qt
)

from qgis.PyQt.QtWidgets import (
    QHeaderView, QTableView, QAbstractItemView, QTableWidgetItem, QMessageBox, QWidget,
    QHBoxLayout, QPushButton
)
from qgis.PyQt.QtGui import (
    QColor, QIcon
)
from qgis.utils import iface
import os
from functools import partial

from .parcelle.managerviewparcelle import ManagerViewParcelle
from .formulaire.managerviewformulaire import ManagerViewFormulaire
from .dlg_form_detail_doublon import DlgFormulaireDetailDoublon
from project.utils.sheet import Sheet
from config import Config
from qgis.core import Qgis
from project.utils.util import Util

class IdentifiantTable:

    def __init__(self, parent, db):
        self.parent = parent
        self.db = db
        self.table = parent.table_grid

        self.setHeader()
        self.conf = Config()

    def setHeader(self):
        oTable = self.getTable()

        oHeader = oTable.horizontalHeader()
        oHeader.setSectionResizeMode(0, QHeaderView.Stretch)
        oHeader.setSectionResizeMode(1, QHeaderView.Stretch)
        oHeader.setSectionResizeMode(2, QHeaderView.Stretch)

        oTable.setSelectionBehavior(QTableView.SelectRows)
        oTable.setSelectionMode(QAbstractItemView.SingleSelection)
        oTable.hideColumn(3)
        oTable.setColumnWidth(3, 270)
        oTable.hideColumn(4)
        oTable.setColumnWidth(5, 50)

    def getTable(self):
        return self.table

    def resetTable(self):
        self.getTable().setRowCount(0)

    def createItem(self, index, data):
        if not data: data = ""
        item = QTableWidgetItem(str(data))
        item.setTextAlignment(Qt.AlignCenter)
        item.setData(Qt.UserRole, index)
        item.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)

        return item

    def manageView(self, option,typeError):
        if option == "parcelle":
            oMgr = ManagerViewParcelle(self.getTable())
            oMgr.manageView(typeError)
        elif option == "formulaire":
            oMgr = ManagerViewFormulaire(self.getTable())
            oMgr.manageView(typeError)

    def load(self, lstData, option,typeError):

        if not lstData:
            self.manageView(option,typeError)
            self.resetTable()
            return False

        if lstData is None:
            self.manageView(option,typeError)
            self.resetTable()
            return False

        if len(lstData) == 0:
            self.manageView(option,typeError)
            self.resetTable()
            return False

        table = self.getTable()

        self.manageView(option,typeError)

        for i, dt in enumerate(lstData):
            table.setRowCount(i + 1)

            item0 = self.createItem(i, dt["parcelle"])
            item0.data = dt
            table.setItem(i, 0, item0)

            item1 = self.createItem(i, dt["formulaire"])
            table.setItem(i, 1, item1)

            item2 = self.createItem(i, dt["id"])
            table.setItem(i, 2, item2)

            if "uuid" in dt.keys():
                item5 = self.createBtnSheet("viewcf.png", i, dt, "Ouvrir la fiche", self.openSheet)
                table.setCellWidget(i, 3, item5)
            elif "doublon" in dt.keys():
                item5 = self.createBtnSheet("detail.png", i, dt, "Détail du doublon", self.openDoublonDlg)
                table.setCellWidget(i, 3, item5)
            else:
                item5 = self.createBtn("mActionZoomToSelected.png", i, dt, "Zoomer sur la parcelle", self.zoomParcelle)
                table.setCellWidget(i, 3, item5)

    def highlightRow(self, table, rowIndex):
        for j in range(table.columnCount() - 1):
            table.item(rowIndex, j).setBackground(QColor(241, 100, 100))

    def isBureau(self):
        return self.conf.isBureau()


    def createBtnSheet(self, pathImage, rowIndex, data, tooltip, callback, isEnabled=True):
        src = os.path.join(self.conf.getPluginDir(), 'icons', pathImage)
        icone = QIcon(src)

        oWidget = QWidget()
        oLayout = QHBoxLayout(oWidget)

        okButton = QPushButton()
        okButton.setFlat(True)
        okButton.setIcon(icone)
        okButton.setEnabled(True)
        okButton.clicked.connect(partial(callback, rowIndex, data))

        if tooltip:
            okButton.setToolTip(tooltip)

        oLayout.addWidget(okButton)
        oLayout.setAlignment(Qt.AlignCenter)
        oLayout.setContentsMargins(0, 0, 0, 0)
        oWidget.setLayout(oLayout)
        return oWidget


    def createBtn(self, pathImage, rowIndex, data, tooltip, callback, isEnabled=True):
        src = os.path.join(self.conf.getPluginDir(), 'icons', pathImage)
        icone = QIcon(src)

        oWidget = QWidget()
        oLayout = QHBoxLayout(oWidget)

        okButton = QPushButton()
        okButton.setFlat(True)
        okButton.setIcon(icone)

        if data["zoombox"] is None:
            isEnabled = False

        okButton.setEnabled(isEnabled)
        okButton.clicked.connect(partial(callback, rowIndex, data))

        if tooltip:
            okButton.setToolTip(tooltip)

        oLayout.addWidget(okButton)
        oLayout.setAlignment(Qt.AlignCenter)
        oLayout.setContentsMargins(0, 0, 0, 0)
        oWidget.setLayout(oLayout)
        return oWidget


    def resetTable(self):
        self.getTable().setRowCount(0)

    def openDoublonDlg(self, rowIndex, data):
        self.oDlgFormulaireDetailDoublon = DlgFormulaireDetailDoublon()
        self.oDlgFormulaireDetailDoublon.setId(data['id'])
        self.oDlgFormulaireDetailDoublon.setIdParcelle(data['parcelle'])

        self.oDlgFormulaireDetailDoublon.showDialog()

    def openSheet(self, rowIndex, data):
        idkoboformdata = data["id"]
        oSheet = Sheet()
        oSheet.openSheet(idkoboformdata)

    def zoomParcelle(self, rowIndex, data):
        self.getTable().selectRow(rowIndex)

        if not data["zoombox"]:
            iface.messageBar().pushMessage(u"Pas de geometry pour cette parcelle", level=Qgis.Critical, duration=5)
            return False

        Util().makeHighlightParcelle(data["parcelle"])
        rect = data["zoombox"]
        rect.scale(1.5)
        canvas = iface.mapCanvas()
        canvas.setExtent(rect)
        canvas.refresh()

    def findFormData(self, id_form):
        sql = """
            SELECT k.id as id_form, l.nom as lot, p.id as id_parcelle FROM kobo_form_data k
            INNER JOIN main_geom p ON p.id = k.main_geom_id
            INNER JOIN lot l ON l.id = p.lot_id
            WHERE k.id = %s 
        """ % id_form

        res = self.db.selectAsArray(sql)

        if res is False or len(res) == 0:
            return False

        return res[0]


