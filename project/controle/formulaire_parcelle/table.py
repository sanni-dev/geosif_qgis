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
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (
    QHeaderView, QTableView, QAbstractItemView, QTableWidgetItem, QMessageBox, QWidget,
    QHBoxLayout, QPushButton
)
from qgis.PyQt.QtGui import (
    QColor, QIcon
)
from project.utils.sheet import Sheet
import os
from functools import partial


class FormulaireParcelleTable:

    def __init__(self, parent):
        self.parent = parent
        self.table = parent.table_grid

        self.setHeader()

    def setHeader(self):
        oTable = self.getTable()

        oHeader = oTable.horizontalHeader()
        oHeader.setSectionResizeMode(0, QHeaderView.Stretch)
        oTable.setColumnWidth(1, 100)

        oTable.setSelectionBehavior(QTableView.SelectRows)
        oTable.setSelectionMode(QAbstractItemView.MultiSelection)

    def getTable(self):
        return self.table

    def resetTable(self):
        self.getTable().setRowCount(0)

    def createItem(self, index, data):
        if not data:
            data = ""
        item = QTableWidgetItem(str(data))
        item.setTextAlignment(Qt.AlignCenter)
        item.setData(Qt.UserRole, index)
        item.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)

        return item

    def load(self, lstData):
        table = self.getTable()
        self.resetTable()
        for i, dt in enumerate(lstData):
            table.setRowCount(i+1)

            item0 = self.createItem(i, dt["id"])
            item0.data = dt
            table.setItem(i, 0, item0)

            # item1 = self.createItem(i, dt["id"])
            # table.setItem(i, 1, item1)

            item2 = self.createBtn(
                "mActionZoomToSelected.png", i, dt, "Ouvrir la fiche kobo", self.openKoboSheet)
            table.setCellWidget(i, 1, item2)

    def createBtn(self, pathImage, rowIndex, data, tooltip, callback, isEnabled=True):
        src = os.path.join(
            self.parent.config.getPluginDir(), 'icons', pathImage)
        icone = QIcon(src)

        oWidget = QWidget()
        oLayout = QHBoxLayout(oWidget)

        okButton = QPushButton()
        okButton.setFlat(True)
        okButton.setIcon(icone)
        okButton.setEnabled(isEnabled)

        okButton.clicked.connect(partial(callback, rowIndex, data))

        if tooltip:
            okButton.setToolTip(tooltip)

        oLayout.addWidget(okButton)
        oLayout.setAlignment(Qt.AlignCenter)
        oLayout.setContentsMargins(0, 0, 0, 0)
        oWidget.setLayout(oLayout)
        return oWidget

    def openKoboSheet(self, rowIndex, data):
        table = self.getTable()

        table.clearSelection()
        table.selectRow(rowIndex)

        Sheet().openSheet(data["id"])
