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

from qgis.PyQt.QtCore import (
    Qt
)
from qgis.PyQt.QtWidgets import (
    QHeaderView, QTableWidgetItem, QWidget,
    QHBoxLayout, QPushButton
)
from qgis.PyQt.QtGui import (
    QIcon
)

from functools import partial
from project.utils.sheet import Sheet
from config import Config

class DetailDoublonTable:

    def __init__(self, parent):
        self.parent = parent
        self.table = parent.table_grid
        self.conf = Config()

        self.setHeader()

    def setHeader(self):
        oTable = self.getTable()

        oHeader = oTable.horizontalHeader()
        oHeader.setSectionResizeMode(0, QHeaderView.Stretch)
        oHeader.setSectionResizeMode(1, QHeaderView.Stretch)
        oHeader.setSectionResizeMode(2, QHeaderView.Stretch)
        oHeader.setSectionResizeMode(3, QHeaderView.ResizeToContents)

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

    def load(self, lstData):
        table = self.getTable()

        self.resetTable()

        for i, dt in enumerate(lstData):
            table.setRowCount(i + 1)

            item0 = self.createItem(i, dt["id"])
            item0.data = dt
            table.setItem(i, 0, item0)

            item1 = self.createItem(i, dt["idparcelle"])
            table.setItem(i, 1, item1)

            item3 = self.createItem(i, dt["title"])
            table.setItem(i, 2, item3)

            item4 = self.createBtnSheet("sheet.png", i, dt, "Ouvrir la fiche", self.openSheet)
            table.setCellWidget(i, 3, item4)

    def createBtnSheet(self, pathImage, rowIndex, data, tooltip, callback, isEnabled=True):
        src = os.path.join(self.conf.getPluginDir(), 'icons', pathImage)
        icone = QIcon(src)

        oWidget = QWidget()
        oLayout = QHBoxLayout(oWidget)

        okButton = QPushButton()
        okButton.setFlat(True)
        okButton.setIcon(icone)
        okButton.setEnabled(True)
        okButton.clicked.connect(partial(callback, data))

        if tooltip:
            okButton.setToolTip(tooltip)

        oLayout.addWidget(okButton)
        oLayout.setAlignment(Qt.AlignCenter)
        oLayout.setContentsMargins(0, 0, 0, 0)
        oWidget.setLayout(oLayout)
        return oWidget

    def openSheet(self, data):
        idkoboformdata = data["id"]
        oSheet = Sheet()
        oSheet.openSheet(idkoboformdata)
