# -*- coding: utf-8 -*-
"""
/***************************************************************************
 certificatFoncierTable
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

from functools import partial
from operator import itemgetter

from PyQt5.QtWidgets import (
    QHeaderView,
    QTableWidgetItem,
    QHBoxLayout,
    QWidget,
    QRadioButton,
    QButtonGroup
)
from PyQt5.QtCore import (
    Qt
)


class ErrorTable:

    def __init__(self, parent):
        self.parent = parent
        self.ui = parent.parent
        self.lstData = []

        self.setHeaderResizeMode()
        self.setFocusPolicy()
    
    def getParent(self):
        return self.parent
    
    def getUi(self):
        return self.ui

    def getTable(self):
        return self.getUi().error_table
    
    def getData(self):
        return self.sortData(self.lstData)
    
    def setData(self, lstData):
        self.lstData = lstData

    def setHeaderResizeMode(self):
        oTable = self.getTable()

        oHeader = oTable.horizontalHeader()
        oHeader.setSectionResizeMode(0, QHeaderView.Stretch)
        oHeader.setSectionResizeMode(1, QHeaderView.ResizeToContents)       
        oHeader.setSectionResizeMode(2, QHeaderView.ResizeToContents)      

    def setFocusPolicy(self):
        self.getTable().setFocusPolicy(Qt.NoFocus) 

    def load(self):
        lstData = self.getData()

        table = self.getTable()
        table.setRowCount(0)

        self.lstBtnGroup = []

        for i in range(len(lstData)):
            table.setRowCount(i+1)   

            item = QTableWidgetItem(lstData[i]['libelle'])
            item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            item.setData(Qt.UserRole, i)
            item.data = lstData[i]
            table.setItem(i, 0, item)

            oQButtonGroup = QButtonGroup()
            oQButtonGroup.setExclusive(True)
            
            self.lstBtnGroup.append(oQButtonGroup)
              
            table.setCellWidget(i, 1, self.createRadioButton(oQButtonGroup, i, not lstData[i]['bloquante'], 'avertissement'))
            table.setCellWidget(i, 2, self.createRadioButton(oQButtonGroup, i, lstData[i]['bloquante'], 'bloquante'))      

    def createRadioButton(self, oQButtonGroup, row, bChecked, key):
        oWidget = QWidget()

        oQRadioButton = QRadioButton()
        oQRadioButton.setChecked(bChecked)
        oQButtonGroup.addButton(oQRadioButton)

        oQRadioButton.clicked.connect(partial(self.onCheck, row, key))

        oQHBoxLayout = QHBoxLayout(oWidget)
        oQHBoxLayout.addWidget(oQRadioButton)
        oQHBoxLayout.setAlignment(Qt.AlignCenter)
        oQHBoxLayout.setContentsMargins(0,0,0,0)

        return oWidget

    def onCheck(self, row, key):
        bBloquante = True if key == 'bloquante' else False 
        self.lstData[row]['bloquante'] = bBloquante
    
    def sortData(self, lstData):
        return sorted(lstData, key=itemgetter('bloquante', 'libelle'))