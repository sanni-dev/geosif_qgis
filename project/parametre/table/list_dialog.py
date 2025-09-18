# -*- coding: utf-8 -*-
"""
/***************************************************************************
 GeoSif
                                 A QGIS plugin
 Collecte de données parcellaire
                              -------------------
        begin                : 2023-02-27
        git sha              : $Format:%H$
        copyright            : (C) 2023 by GEOFIT
        email                : geosif@geofit.fr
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
from functools import partial

from PyQt5 import uic
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QIcon
from PyQt5.QtWidgets import QDialog, QMessageBox, QHeaderView, QTableWidgetItem, QWidget, QHBoxLayout, QPushButton

pluginPath = os.path.split(os.path.dirname(__file__))[0]
FORM_CLASS, _ = uic.loadUiType(os.path.join(pluginPath, '..', '..', 'ui', 'parametre', 'table', 'list_dialog.ui'))

from config import Config

class ListDialog(QDialog, FORM_CLASS):

    def __init__(self, parent):
        """Constructor."""
        super(ListDialog, self).__init__(None)
        # Set up the user interface from Designer.
        # After setupUI you can access any designer object by doing
        # self.<objectname>, and you can use autoconnect slots - see
        # http://qt-project.org/doc/qt-4.8/designer-using-a-ui-file.html
        # #widgets-and-dialogs-with-auto-connect
        self.setupUi(self)
        self.setFixedSize(350, 300)

        self.parent = parent

        self.setSignal()

    def setSignal(self):        
        self.btn_cancel.clicked.connect(self.close)
        self.btn_save.clicked.connect(self.validateList)
        self.btn_value_add.clicked.connect(self.addToList)

    def setHeaderTable(self):
        table = self.getTable()

        header = table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)

        table.setColumnWidth(1, 10)
        table.setColumnWidth(2, 10)

    def show(self, data=[]):
        self.setHeaderTable()
        self.btn_value_add.setText("Ajouter")
        self.loadDataTable(data)

        self.exec_()

    def loadDataTable(self, data):
        table = self.getTable()
        table.setRowCount(0)
        for idx, dt in enumerate(data):
            table.setRowCount(idx+1)
            self.createTableItem(table, idx, dt)

    def reloadDataTable(self):
        data = self.getListValues()
        self.loadDataTable(data)

    def createTableItem(self, table, index, value):
        item0 = QTableWidgetItem(str(value))
        table.setItem(index, 0, item0)

        edit_btn = self.createTableBtn("icons/edit.png", "Editer la valeur", index, self.editRow)
        table.setCellWidget(index, 1, edit_btn)

        delete_btn = self.createTableBtn("icons/mActionDeleteSelectedFeatures.png", "Supprimer la valeur dans la liste", index, self.deleteRow)
        table.setCellWidget(index, 2, delete_btn)

    def getTable(self):
        return self.tableWidget

    def addToList(self):
        list_value = self.value_add.text().strip()
        if not list_value:
            QMessageBox.warning(None, "Erreur", "Veuillez saisir la valeur à ajouter dans la liste.", QMessageBox.Ok)
            return
        table = self.getTable()
        new_row = table.rowCount()

        if self.btn_value_add.text() == "Ajouter":
            table.insertRow(new_row)
            self.createTableItem(table, new_row, list_value)
        else:
            row_edit = self.getRowEdit()
            item = table.item(row_edit, 0)
            item.setText(list_value)

        self.value_add.clear()
        self.btn_value_add.setText("Ajouter")
        self.reloadDataTable()

    def deleteRow(self, row):
        table = self.getTable()
        table.removeRow(row)

        self.reloadDataTable()

    def editRow(self, row):
        self.setRowEdit(row)
        table = self.getTable()
        item = table.item(row, 0)
        self.value_add.setText(item.text())
        self.btn_value_add.setText("Modifier")

    def setRowEdit(self, row):
        self.row_edit = row

    def getRowEdit(self):
        return self.row_edit

    def validateList(self):
        data = self.getListValues()
        self.parent.setListValues(data)
        self.close()

    def getPluginDir(self):
        return Config().getPluginDir()

    def getListValues(self):
        vals = []
        table = self.getTable()
        for row in range(table.rowCount()):
            item = table.item(row, 0)
            if item:
                vals.append(item.text())

        return sorted(vals, key=str.lower)

    def createTableBtn(self, pathImage, tooltip, row_index, callback):
        src = os.path.join(self.getPluginDir(), pathImage)
        icone = QIcon(src)

        oWidget = QWidget()
        oLayout = QHBoxLayout(oWidget)

        okButton = QPushButton()
        okButton.setFlat(True)
        okButton.setIcon(icone)
        okButton.clicked.connect(partial(callback, row_index))
        okButton.setToolTip(tooltip)

        oLayout.addWidget(okButton)
        oLayout.setAlignment(Qt.AlignCenter)
        oLayout.setContentsMargins(0, 0, 0, 0)
        oWidget.setLayout(oLayout)
        return oWidget

