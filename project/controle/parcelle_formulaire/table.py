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
from qgis.utils import iface
import os
from functools import partial
from project.utils.util import Util


class ParcelleFormulaireTable :

    def __init__(self, parent):
        self.parent = parent
        self.table = parent.table_grid
        
        self.setHeader()
        
    def setHeader(self):
        oTable = self.getTable()
        
        oHeader = oTable.horizontalHeader()       
        oHeader.setSectionResizeMode(0, QHeaderView.Stretch)
        oHeader.setSectionResizeMode(1, QHeaderView.Stretch)
        oTable.setColumnWidth(2, 50)
        
        oTable.setSelectionBehavior(QTableView.SelectRows)
        oTable.setSelectionMode(QAbstractItemView.SingleSelection)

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
            table.setRowCount(i+1)  
            
            item0 = self.createItem(i, dt["parcelle"])
            item0.data = dt
            table.setItem(i, 0, item0)
            
            item1 = self.createItem(i, dt["surface"])
            table.setItem(i, 1, item1)
            
            item4 = self.createBtn("mActionZoomToSelected.png", i, dt, "Zoomer sur la parcelle", self.zoomParcelle)
            table.setCellWidget(i, 2, item4)
            
            # if (dt["incoherence"] == "C" and dt["conflit"] == "Oui") or (dt["incoherence"] == "D" and dt["conflit"] == "Non"):
            #     self.highlightRow(table, i)
            
    def highlightRow(self, table, rowIndex):
        for j in range(table.columnCount()-1):
            table.item(rowIndex, j).setBackground(QColor(241,100,100))                
            
    def createBtn(self, pathImage, rowIndex, data, tooltip, callback, isEnabled=True):
        src = os.path.join(self.parent.config.getPluginDir(), 'icons', pathImage)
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
        self.getTable().selectRow(rowIndex)
        rect = data["geom"].boundingBox()
        rect.scale(1.5)
        
        canvas = iface.mapCanvas()
        canvas.setExtent(rect)
        canvas.refresh()

        Util().makeHighlightParcelle(data["parcelle"])
            
    
    
