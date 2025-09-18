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
from qgis.PyQt import uic, QtWidgets

from .formulaire_parcelle.data import FormulaireParcelleData
from .formulaire_parcelle.table import FormulaireParcelleTable
from project.utils.csv import UtilCsv
from config import Config


pluginPath = os.path.split(os.path.dirname(__file__))[0]
FORM_CLASS, _ = uic.loadUiType(os.path.join(
    pluginPath, '..', 'ui', 'controle', 'dlg_form_parc.ui'))


class DlgFormParc(QtWidgets.QDockWidget, FORM_CLASS):
    def __init__(self):
        """Constructor."""
        super(DlgFormParc, self).__init__(None)
        self.setupUi(self)
        self.setSignal()

        self.config = Config()
        self.data = FormulaireParcelleData()
        self.table = FormulaireParcelleTable(self)

    def setSignal(self):
        self.btn_export.clicked.connect(self.onExportCsv)
        self.btn_delete.clicked.connect(self.onDelete)

    def showDialog(self):
        data = self.data.get()

        if not data:
            self.btn_export.setEnabled(False)
            self.btn_delete.setEnabled(False)
        else:
            self.btn_export.setEnabled(True)
            self.btn_delete.setEnabled(True)

        self.table.load(data)

    def closeEvent(self, event):
        pass

    def onExportCsv(self):
        data = self.data.get(to_csv=True)

        if not data:
            return

        pathCsv = QtWidgets.QFileDialog.getSaveFileName(
            self, "Export CSV", "", "Fichier CSV (*.csv)")[0]

        if not pathCsv:
            return

        if os.path.exists(pathCsv):
            os.remove(pathCsv)

        oCsv = UtilCsv(pathCsv)

        if oCsv.addData(data):
            QtWidgets.QMessageBox.information(None,
                                              "Information", "Export csv effectué avec succès",
                                              QtWidgets.QMessageBox.Ok)
        else:
            QtWidgets.QMessageBox.warning(None,
                                          "Erreur", "Erreur inattendue. Veuillez contacter l'administrateur.",
                                          QtWidgets.QMessageBox.Ok)

    def onDelete(self):
        lstIds = self.getSelectedIds()
        if not lstIds:
            QtWidgets.QMessageBox.information(None,
                                              "Information", "Veuillez sélectionner au moins une ligne.",
                                              QtWidgets.QMessageBox.Ok)
            return

        reply = QtWidgets.QMessageBox.question(None, 'Confirmation',
                                               "Voulez-vous vraiment supprimer ces données ?",
                                               QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No, QtWidgets.QMessageBox.No)

        if reply == QtWidgets.QMessageBox.Yes:
            if self.data.deleteForm(lstIds):
                self.showDialog()

    def getTable(self):
        return self.table_grid

    def getSelectedIds(self):
        table = self.getTable()
        items = table.selectedItems()
        return [it.data['id'] for it in items] if items else False
