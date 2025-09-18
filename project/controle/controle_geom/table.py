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
from qgis.PyQt.QtCore import Qt, QItemSelectionModel
from qgis.PyQt.QtWidgets import (
    QHeaderView, QTableView, QAbstractItemView, QTableWidgetItem, QMessageBox, QWidget, 
    QHBoxLayout, QPushButton, QCheckBox
)
from qgis.PyQt.QtGui import (
    QColor, QIcon
)
from qgis.utils import iface
import os
from functools import partial
from config import Config
from project.utils.util import Util
from .dlg_visu_geom import VisuGeomDialog


class ControleGeomTable :
    bSelectAll = False

    def __init__(self, parent):
        self.parent = parent
        self.table = parent.table_grid
        self.conf = Config()
        self.setHeader()
        self.setIconSelectAll()

    def isBureau(self):
        return self.conf.isBureau()

    def setHeader(self):
        oTable = self.getTable()
        
        oHeader = oTable.horizontalHeader()
        oTable.setColumnWidth(0, 25)
        oHeader.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        oHeader.setSectionResizeMode(2, QHeaderView.Stretch)
        oHeader.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        oTable.setColumnWidth(4, 50)
        oTable.setColumnWidth(5, 50)

        if self.isBureau():
            oTable.setColumnHidden(0, True)
            oTable.setColumnHidden(3, True)
            oTable.setColumnHidden(5, True)

    def setSignal(self):
        table = self.getTable()
        table.selectionModel().selectionChanged.connect(self.onSelect)
        table.horizontalHeader().sectionClicked.connect(self.onHeaderClicked)

    def onHeaderClicked(self, index):
        if index != 0:
            return

        self.setSelectAll(not self.isSelectAll())
        self.setIconSelectAll()

        self.selectAllRow()

    def selectAllRow(self):
        self.blockSignalselect(True)

        table = self.getTable()

        bSelectAll = self.isSelectAll()
        if bSelectAll:
            table.selectAll()
        else:
            table.clearSelection()

        for i in range(self.getTotalRow()):
            self.checkCheckBoxByRow(i, bSelectAll)

        self.blockSignalselect(False)

        self.focusTable()

    def onSelect(self, selected, deselected):
        if selected:
            bCheck = True
            indexes = selected.indexes()
        else:
            indexes = deselected.indexes()
            bCheck = False

        row = indexes[0].row()

        self.checkCheckBoxByRow(row, bCheck)

        self.setSelectAll(self.isSelectAllRow())
        self.setIconSelectAll()

    def getTable(self):
        return self.table
        
    def resetTable(self):
        table = self.getTable()

        self.blockSignalselect(True)
        table.setRowCount(0)
        self.blockSignalselect(False)

        self.setSelectAll(False)
        self.setIconSelectAll()
        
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
            table.setRowCount(i+1)

            table.setCellWidget(i, 0, self.createCheckBox(i, dt["is_checked"]))

            item1 = self.createItem(i, dt["identifiant"])
            item1.data = dt
            table.setItem(i, 1, item1)

            item2 = self.createItem(i, dt["type_erreur"])
            table.setItem(i, 2, item2)

            item3 = self.createItem(i, dt["etat"])
            table.setItem(i, 3, item3)
            
            item4 = self.createBtn("mActionZoomToSelected.png", i, dt, "Zoomer sur la parcelle", self.zoomParcelle)
            table.setCellWidget(i, 4, item4)

            item5 = self.createBtn("mActionZoomLast.png", i, dt, "Historique de la parcelle", self.parcelleHistory)
            table.setCellWidget(i, 5, item5)

    def createCheckBox(self, row, default_state=False):
        oWidget = QWidget()

        oQCheckBox = QCheckBox()
        oQCheckBox.stateChanged.connect(partial(self.onCheck, row))

        oQCheckBox.setChecked(default_state)

        oQHBoxLayout = QHBoxLayout(oWidget)
        oQHBoxLayout.addWidget(oQCheckBox)
        oQHBoxLayout.setAlignment(Qt.AlignCenter)
        oQHBoxLayout.setContentsMargins(0,0,0,0)

        return oWidget

    def onCheck(self, row, state):
        self.blockSignalselect(True)

        if state == Qt.Checked:
            self.selectRow(row)
        else:
            self.deselectRow(row)

        self.setSelectAll(self.isSelectAllRow())
        self.setIconSelectAll()

        self.focusTable()

        self.blockSignalselect(False)

    def createBtn(self, pathImage, rowIndex, data, tooltip, callback):
        if not data['geom']:
            isEnabled = False
        else:
            isEnabled = True
            
        src = os.path.join(self.conf.getPluginDir(), 'icons', pathImage)
        icone = QIcon(src)
        
        oWidget = QWidget()
        oLayout = QHBoxLayout(oWidget)
        
        okButton = QPushButton()
        okButton.setFlat(True)
        okButton.setIcon(icone) 
        okButton.setEnabled(isEnabled)
        
        okButton.clicked.connect(partial(callback, rowIndex, data))
        
        if tooltip : 
            okButton.setToolTip(tooltip)
        
        oLayout.addWidget(okButton)
        oLayout.setAlignment(Qt.AlignCenter)
        oLayout.setContentsMargins(0,0,0,0)
        oWidget.setLayout(oLayout)
        return oWidget
        
    def zoomParcelle(self, rowIndex, data):
        if not data["geom"]:
            return
        elif isinstance(data["geom"], str):
            geom = self.parent.data.makeGeomQgs(data["geom"])
        else:
            geom = data["geom"]
        rect = geom.boundingBox()
        rect.scale(1.5)
        
        canvas = iface.mapCanvas()
        canvas.setExtent(rect)
        canvas.refresh()

        Util().makeHighlightParcelle(data["identifiant"])

    def parcelleHistory(self, rowIndex, data):
        if data["table"] == "parcelle":
            VisuGeomDialog(self.parent.data).showDialog(data["identifiant"])

    def getData(self, only_selection=False):
        table = self.getTable()
        data = []
        for row in range(table.rowCount()):
            checkbox_widget = table.cellWidget(row, 0)
            checkbox = checkbox_widget.findChild(QCheckBox)

            data_row = table.item(row, 1).data
            data_row['is_checked'] = checkbox.isChecked()
            if only_selection:
                if checkbox.isChecked() and data_row["table"] == "parcelle":
                    data.append({
                        "identifiant": data_row["identifiant"],
                        "type_erreur": data_row["type_erreur"]
                    })
            else:
                data.append(data_row)

        return data

    def getDataCsv(self):
        data = self.getData()
        if self.isBureau():
            csv_keys = ['identifiant', 'type_erreur']
        else:
            csv_keys = ['identifiant', 'type_erreur', 'etat']

        return [{k: v for k, v in d.items() if k in csv_keys} for d in data]

    def focusTable(self):
        self.getTable().setFocus()

    def setSelectAll(self, bSelectAll):
        self.bSelectAll = bSelectAll

    def isSelectAll(self):
        return self.bSelectAll

    def getIconSelectAll(self):
        fileName = "check_all.png" if self.isSelectAll() else "uncheck_all.png"
        return os.path.join(Util().getDirImage(), fileName)

    def setIconSelectAll(self):
        item = QTableWidgetItem()
        item.setFlags(Qt.ItemIsSelectable)
        item.setIcon(QIcon(self.getIconSelectAll()))
        self.getTable().setHorizontalHeaderItem(0, item)

    def getCheckBox(self, row):
        oWidget = self.getTable().cellWidget(row, 0)
        lstCheckBox = oWidget.findChildren(QCheckBox)
        return lstCheckBox[0]

    def checkCheckBoxByRow(self, row, bCheck):
        oCheckBox = self.getCheckBox(row)
        oCheckBox.blockSignals(True)
        oCheckBox.setChecked(bCheck)
        oCheckBox.blockSignals(False)

    def getTotalRow(self):
        return self.getTable().rowCount()

    def isSelectAllRow(self):
        table = self.getTable()
        indexes = table.selectionModel().selectedRows()

        return (len(indexes) == self.getTotalRow())

    def blockSignalselect(self, bBlock):
        self.getTable().selectionModel().blockSignals(bBlock)

    def selectRow(self, row):
        self.getTable().selectRow(row)

    def deselectRow(self, row):
        table = self.getTable()

        indexes = table.selectionModel().selectedIndexes()
        for index in indexes:
            if index.row() != row:
                continue

            table.selectionModel().select(index, QItemSelectionModel.Deselect)