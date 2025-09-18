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
from qgis.PyQt.QtCore import Qt

from .parcelle_formulaire.data import ParcelleFormulaireData
from .parcelle_formulaire.table import ParcelleFormulaireTable
from project.utils.csv import UtilCsv
from project.utils.util import Util
from config import Config

pluginPath = os.path.split(os.path.dirname(__file__))[0]
FORM_CLASS, _ = uic.loadUiType(os.path.join(pluginPath, '..', 'ui', 'controle', 'dlg_parc_form.ui'))


class DlgParcForm(QtWidgets.QDockWidget, FORM_CLASS):
    id_lot_selected = None
    
    def __init__(self):
        """Constructor."""
        super(DlgParcForm, self).__init__(None)
        self.setupUi(self)
        self.setSignal()

        self.config = Config()
        self.data = ParcelleFormulaireData()
        self.table = ParcelleFormulaireTable(self)
        
        # hide cmb bureau if bureau
        self.label_bureau.setVisible(not self.config.isBureau())
        self.cmb_bureau.setVisible(not self.config.isBureau())
        self.cmb_lot.view().setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)

        self.cmb_option.setEnabled(False)
        self.btn_export.setEnabled(False)
        
    def setSignal(self):
        self.cmb_bureau.currentIndexChanged.connect(self.onChangeBureau)
        self.cmb_lot.model().dataChanged.connect(self.onChangeLot)
        self.cmb_option.currentIndexChanged.connect(self.onChangeOption)
        self.btn_export.clicked.connect(self.onExportCsv)

    def showDialog(self):
        if not self.config.isBureau():
            self.loadBureau()
        else:
            codebureau = Util().getCodeBureau(self.data.db)
            if codebureau:
                self.loadLots(codebureau)

        self.loadCmbOption()        
        
    def closeEvent(self, event):
        pass

    def loadBureau(self):
        data = self.data.getDataBureau()

        cmb = self.cmb_bureau
        cmb.clear()

        cmb.addItem('', '')
        for i, dt in enumerate(data):
            cmb.addItem(str(dt['val']), str(dt['id']))

        cmb.setCurrentIndex(0)
        
    def loadCmbOption(self):
        cmb = self.cmb_option
        
        data = [{
            "id": "A",
            "val": "Parcelles sans aucun formulaire"
        },{
            "id": "B",
            "val": "Parcelles sans formulaire PVRC"
        },{
            "id": "C",
            "val": "Parcelles sans formulaire d’opposition"            
        },{
            "id": "D",
            "val": "Parcelles avec formulaire d’opposition"            
        }]
            
        cmb.clear()
        
        cmb.addItem('', '')
        index = 0
        for i, dt in enumerate(data):
            cmb.addItem(str(dt['val']), str(dt['id']))
            
        cmb.setCurrentIndex(index) 
    
    def getValueCombo(self, cmb):
        return cmb.itemData(cmb.currentIndex())

    def onChangeBureau(self):
        id_bureau = self.getValueCombo(self.cmb_bureau)

        self.cmb_option.setCurrentIndex(0)
        self.cmb_option.setEnabled(False)
        self.table.resetTable()

        self.loadLots(id_bureau)

    def onChangeLot(self):
        self.id_lot_selected = self.getLotSelected()

        self.cmb_option.setCurrentIndex(0)
        self.table.resetTable()
        if len(self.id_lot_selected) > 0:
            self.cmb_option.setEnabled(True)
            self.data.openLot(self.id_lot_selected)
        else:
            self.cmb_option.setEnabled(False)

    def loadLots(self, id_bureau=None):
        data = self.data.getDataLot(id_bureau)
        
        cmb = self.getCmbLot()
        cmb.blockSignals(True)
        cmb.clear()

        for i, dt in enumerate(data):
            cmb.addItem(str(dt['val']), str(dt['id']))

        cmb.blockSignals(False)

    def getCmbLot(self):
        return self.cmb_lot

    def getLotSelected(self):
        return self.getCmbLot().checkedItemsData()

    def onChangeOption(self):
        opt_type =  self.getValueCombo(self.cmb_option)
        if not opt_type:
            self.btn_export.setEnabled(False) 
            self.table.resetTable()
            return
        
        option = {"type": opt_type, "lot_id": self.id_lot_selected}
        self.loadTable(option)
    
    def getData(self, option):
        return self.data.get(option)

    def loadTable(self, option):
        data = self.getData(option)
        
        if not data:
            self.btn_export.setEnabled(False) 
        else:
            self.btn_export.setEnabled(True) 
            
        self.table.load(data)
        
    def onExportCsv(self):
        opt_type = self.getValueCombo(self.cmb_option)        
        if not opt_type:
            return
            
        option = {"type": opt_type, "lot_id": self.id_lot_selected}        
        data = self.data.get(option, to_csv=True)
        
        if not data:
            return
            
        pathCsv = QtWidgets.QFileDialog.getSaveFileName(self, "Export CSV", "", "Fichier CSV (*.csv)")[0]
        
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
                                              
        
    
