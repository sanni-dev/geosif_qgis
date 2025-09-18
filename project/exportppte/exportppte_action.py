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
import subprocess

from PyQt5.QtWidgets import (
    QTableWidgetItem
)
from PyQt5.QtCore import (
    Qt,
    QItemSelectionModel
)

from qgis.core import (
    Qgis,
    QgsPointXY
)
from qgis.PyQt import QtWidgets
from qgis.utils import iface
from .exportppte_data import ExportPpteATData


class ExportPpteATAction:
    def __init__(self, parent):
        self.dlgExport = parent
        self.iface = iface
        self.data = ExportPpteATData()

    def getPluginDir(self):
        return self.dlgExport.getPluginDir()
    
    def onChangeAtelier(self):
        self.dlgExport.loadComboBureau()

    def onChangeBureau(self):
        self.dlgExport.loadComboLot()

    def onChangeLot(self):
        self.dlgExport.resetTable()

        lot = self.dlgExport.getValueLot()
        if lot  == '' or lot is None:
            return False

        self.loadTableParcelle(lot)

    def getCommand(self, pathPdf):
        path = os.path.join(self.getPluginDir(), 'command', 'generate_publicite.txt')
        if not os.path.exists(path):
            return False
        
        try:
            with open(path, 'r') as file:
                content = file.read()
        except Exception as e:
            print(e)
            return False
        
        return content.replace('[path_pdf]', pathPdf)

    def setTableParcelle(self, table):
        self.tableParcelle = table

    def onItemTableClicked(self, item):
        row = item.row()
        table = self.dlgExport.getTableParcelle()
        if item.column() == 0:
            if item.checkState() == Qt.Checked:
                table.selectRow(row)
            else:
                indexes = table.selectionModel().selectedIndexes()
                for index in indexes:
                    if index.row() == row:
                        table.selectionModel().select(index, QItemSelectionModel.Deselect)
        else:
            if self.isSelectedRow(table, row):
                statut = Qt.Checked
            else:
                statut = Qt.Unchecked
            table.item(row, 0).setCheckState(statut)

    def loadTableParcelle(self, lot):
        data = self.data.getDataTableParcelle(lot)
        if data is False :
            return False

        table = self.dlgExport.getTableParcelle()
        for i, dt in enumerate(data):
            table.setRowCount(i + 1)

            item0 = QTableWidgetItem()
            item0.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled | Qt.ItemIsSelectable)
            item0.setCheckState(Qt.Unchecked)
            item0.setTextAlignment(Qt.AlignCenter)
            table.setItem(i, 0, item0)
            item0.data = dt

            item1 = self.createItem(i, dt["parcelle"])
            table.setItem(i, 1, item1)

    def createItem(self, index, data):
        if not data: data = ""
        item = QTableWidgetItem(str(data))
        item.setTextAlignment(Qt.AlignCenter)
        item.setData(Qt.UserRole, index)
        item.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)

        return item


    def isSelectedRow(self, table, row):
        bSel = False
        indexes = table.selectionModel().selectedIndexes()
        for index in indexes:
            if index.row() == row:
                bSel = True
                break
        return bSel

    def getSelectedParcelle(self):
        aParcelle = []
        table = self.dlgExport.getTableParcelle()
        for row in range(table.rowCount()):
            if table.item(row, 0).checkState() == Qt.Checked :
                aParcelle.append(table.item(row, 0).data["parcelle"])

        return aParcelle

    def onClickExport(self):

        aParcelle = self.getSelectedParcelle()
        if len(aParcelle) == 0 :
            self.showMessage(u"Veuillez selectionner une ou des parcelles", Qgis.Warning)
            return False

        pathPdf = QtWidgets.QFileDialog.getSaveFileName(self.dlgExport, "Export propriétaire", "", "Fichier PDF (*.pdf)")[0]

        if not pathPdf:
            return False

        if os.path.exists(pathPdf):
            os.remove(pathPdf)

        initCommand = self.getCommand(pathPdf)
        if not initCommand:
            self.showMessage(u"Exportation erronée. (Initial commande)", Qgis.Critical)
            return False
        
        command = initCommand.replace('[id_parcelle]', ";".join(aParcelle))
        res = self.execCmd(command)

        if not res:
            self.showMessage(u"Exportation erronée. (Initial commande)", Qgis.Critical)
            return False

        self.showMessage(u"Export de la liste des propriétaire terminé", Qgis.Success)
        self.dlgExport.close()


    def getIface(self):
        return self.iface

    def showMessage(self, msg, level):
        self.getIface().messageBar().pushMessage(msg,  level=level, duration=5)

    def execCmd(self, command):
        proc = subprocess.run(command, shell=True, capture_output=True)
        return proc.stdout.decode("utf-8").strip()
