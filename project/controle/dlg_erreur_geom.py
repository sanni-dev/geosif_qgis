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
from qgis.PyQt import uic, QtWidgets
from qgis.PyQt.QtCore import Qt

from .erreur_geom.data import ErreurGeomData
from .erreur_geom.table import ErreurGeomTable
from project.utils.csv import UtilCsv
from config import Config
from project.utils.db import Db
from project.utils.util import Util
from project.utils.maptools import Maptools

oConf = Config()
FORM_CLASS, _ = uic.loadUiType(os.path.join(oConf.getUIDir(), 'controle/dlg_erreur_geom.ui'))

class DlgErreurGeom(QtWidgets.QDockWidget, FORM_CLASS):
    id_lot_selected = None
    
    def __init__(self):
        """Constructor."""
        super(DlgErreurGeom, self).__init__(None)
        self.setupUi(self)
        self.conf = Config()
        self.db = Db()
        self.setSignal()
        self.data = ErreurGeomData(self.db)
        self.table = ErreurGeomTable(self)
        self.map = Maptools()

        self.cmb_lot.view().setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)

        self.cmb_option.setEnabled(False)
        
    def setSignal(self):
        if not self.isBureau():
            self.cmb_bureau.currentIndexChanged.connect(self.onChangeBureau)

        self.cmb_lot.model().dataChanged.connect(self.onChangeLot)
        self.cmb_option.currentIndexChanged.connect(self.onChangeOption)
        self.btn_export.clicked.connect(self.onExportCsv)

    def isBureau(self):
        return self.conf.isBureau()

    def showDialog(self):
        if not self.isBureau():
            self.loadBureau()
        else:
            self.cmb_bureau.setVisible(False)
            self.lb_cmb_bureau.setVisible(False)
            codebureau = Util().getCodeBureau(self.db)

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
            "val": "Parcelles sans géométrie"
        },{
            "id": "B",
            "val": "Parcelles croisées"
        },{
            "id": "C",
            "val": "Points sans géométrie"            
        },{
            "id": "D",
            "val": "Voisin sans géométrie"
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
        idbureau = self.getValueCombo(self.cmb_bureau)

        self.cmb_option.setCurrentIndex(0)
        self.cmb_option.setEnabled(False)
        self.table.resetTable()

        self.loadLots(idbureau)

    def onChangeLot(self):        
        self.id_lot_selected = self.getLotSelected()
        self.cmb_option.setCurrentIndex(0)
        self.table.resetTable()
        if len(self.id_lot_selected) > 0:
            self.cmb_option.setEnabled(True)
            self.map.openLot(self.id_lot_selected)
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
                                              
        
    
