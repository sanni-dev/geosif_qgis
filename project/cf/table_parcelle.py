# -*- coding: utf-8 -*-
import os 

from functools import partial

from PyQt5.QtWidgets import (
    QHeaderView,
    QTableWidgetItem,
    QHBoxLayout,
    QWidget,
    QCheckBox,
    QApplication
)
from PyQt5.QtCore import (
    Qt,
    QItemSelectionModel
)
from PyQt5.QtGui import (
    QIcon  
)


class ParcelleTable:

    def __init__(self, parent):
        self.parent = parent
        
        self.bSelectAll = False

        self.setHeaderResizeMode()
        self.setIconSelectAll()
    
    def setSelectAll(self, bSelectAll):
        self.bSelectAll = bSelectAll

    def isSelectAll(self):
        return self.bSelectAll
    
    def getIconSelectAll(self):
        fileName = "check_all.png" if self.isSelectAll() else "uncheck_all.png"
        return os.path.join(self.getIconDir(), fileName)
    
    def setIconSelectAll(self):
        item = QTableWidgetItem()
        item.setFlags(Qt.ItemIsSelectable)
        item.setIcon(QIcon(self.getIconSelectAll()))
        self.getTable().setHorizontalHeaderItem(0, item)

    def getIconDir(self):
        return '%s/icons/' % self.parent.parent.plugin_dir

    def reset(self):
        table = self.getTable()

        self.blockSignalselect(True)
        table.setRowCount(0)
        self.blockSignalselect(False)

        self.setSelectAll(False)
        self.setIconSelectAll()

    def getParent(self):
        return self.parent

    def getTable(self):
        return self.getParent().table_parcelle
    
    def setHeaderResizeMode(self):
        oTable = self.getTable()

        oHeader = oTable.horizontalHeader()
        oHeader.setSectionResizeMode(0, QHeaderView.ResizeToContents)       
        oHeader.setSectionResizeMode(1, QHeaderView.Stretch)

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
        self.enableButtonExport()

        self.setNombreParcelleSelectionnee()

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

    def load(self, lstData):
        self.setSelectAll(False)
        self.setIconSelectAll()

        table = self.getTable()
        table.setRowCount(0)

        self.setLoadingCursor()

        for i in range(len(lstData)):
            table.setRowCount(i+1)   

            table.setCellWidget(i, 0, self.createCheckBox(i))    

            item = QTableWidgetItem(str(lstData[i]['id']))
            item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            item.setData(Qt.UserRole, i)
            item.data = lstData[i]
            table.setItem(i, 1, item)
        
        self.setNormalCursor()
        self.setNombreParcelleSelectionnee()

    def createCheckBox(self, row):
        oWidget = QWidget()

        oQCheckBox = QCheckBox()
        oQCheckBox.stateChanged.connect(partial(self.onCheck, row))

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
        self.enableButtonExport()

        self.blockSignalselect(False)
        self.setNombreParcelleSelectionnee()
    
    def blockSignalselect(self, bBlock):
        self.getTable().selectionModel().blockSignals(bBlock)
    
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
        self.enableButtonExport()

        self.setNombreParcelleSelectionnee()
    
    def getCheckBox(self, row):
        oWidget = self.getTable().cellWidget(row, 0)
        lstCheckBox = oWidget.findChildren(QCheckBox)
        return lstCheckBox[0]
    
    def checkCheckBoxByRow(self, row, bCheck):
        oCheckBox = self.getCheckBox(row)
        oCheckBox.blockSignals(True)
        oCheckBox.setChecked(bCheck)
        oCheckBox.blockSignals(False)
        
    def selectRow(self, row):
        self.getTable().selectRow(row)
    
    def deselectRow(self, row):
        table = self.getTable()
        
        indexes = table.selectionModel().selectedIndexes()
        for index in indexes:
            if index.row() != row:
                continue

            table.selectionModel().select(index,  QItemSelectionModel.Deselect)
    
    def focusTable(self):
        self.getTable().setFocus()
    
    def hasSelection(self):
        return self.getTable().selectionModel().hasSelection()
    
    def getSelection(self):
        table = self.getTable()
        indexes = table.selectionModel().selectedRows() 

        lstData = []
        
        for i, index in enumerate(indexes):
            data = table.item(index.row(), 1).data
            lstData.append({
                "id": str(data['id']),
                "kobo_form_data_id": str(data['kobo_form_data_id'])
            })
        
        return lstData
    
    def getTotalRow(self):
        return self.getTable().rowCount()
    
    def isSelectAllRow(self):
        table = self.getTable()
        indexes = table.selectionModel().selectedRows() 

        return (len(indexes) == self.getTotalRow())
    
    def enableButtonExport(self):
        self.getParent().enableButtonExport()
    
    def setNormalCursor(self):
        QApplication.restoreOverrideCursor()

    def setLoadingCursor(self):
        QApplication.setOverrideCursor(Qt.WaitCursor)
    
    def setNombreParcelleSelectionnee(self):
        table = self.getTable()

        indexes = table.selectionModel().selectedRows() 
        total =  self.getTotalRow()

        self.getLabelParcelleSelectionnee().setText("%s / %s" % (len(indexes), total))
        
    def getLabelParcelleSelectionnee(self):
        return self.getParent().parcelle_selectionne