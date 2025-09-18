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
from PyQt5.QtGui import QIcon
from qgis.PyQt.QtCore import (
    Qt
)
from .erreur_liasse.data import ErreurLiasseData
from .erreur_liasse.table import ErreurLiasseTable
from project.utils.csv import UtilCsv
from config import Config
from project.utils.db import Db
from project.utils.util import Util
from project.utils.maptools import Maptools

oConf = Config()
FORM_CLASS, _ = uic.loadUiType(os.path.join(oConf.getUIDir(), 'controle/dlg_erreur_liasse.ui'))

class DlgErreurLiasse(QtWidgets.QDockWidget, FORM_CLASS):
    id_lot_selected = None
    
    def __init__(self):
        """Constructor."""
        super(DlgErreurLiasse, self).__init__(None)
        self.setupUi(self)
        self.typeErrorToRemote = "parc_liasse_incomplete"
        self.conf = Config()
        self.manageView()
        self.db = Db()
        self.setSignal()
        self.data = ErreurLiasseData(self.db)
        self.table = ErreurLiasseTable(self)

    def setSignal(self):
        if not self.isBureau():
            self.cmb_bureau.currentIndexChanged.connect(self.onChangeBureau)

        self.btn_export.clicked.connect(self.onExportCsv)
        self.btn_launch.clicked.connect(self.onLaunch)

    def manageView(self):
        self.cmb_lot.view().setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.btn_launch.setIcon(self.createIcon("search.png"))

    def createIcon(self, pathPng):
        iconViewCf = QIcon(os.path.join(
                self.conf.getPluginDir(),
                'icons',
                pathPng
            )
        )
        return iconViewCf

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

    def closeEvent(self, event):
        pass    
        
    def loadBureau(self):
        data = self.data.getDataBureau()
        
        cmb = self.cmb_bureau
        cmb.clear()

        cmb.addItem('', '')
        for i, dt in enumerate(data):
            cmb.addItem(str(dt['val']), str(dt['id']))

    def getValueCombo(self, cmb):
        return cmb.itemData(cmb.currentIndex())
        
    def onChangeBureau(self):
        idbureau = self.getValueCombo(self.cmb_bureau)

        self.table.resetTable()
        self.data.clear()

        self.cmb_lot.deselectAllOptions()
        self.cmb_lot.clear()

        self.loadLots(idbureau)

    def onChangeLot(self):
        pass

    def onLaunch(self):
        oUtils = Util()
        oUtils.setLoadingCursor()
        self.table.resetTable()
        self.data.clear()
        aIdLot = self.cmb_lot.checkedItemsData()
        if len(aIdLot) == 0:
            oUtils.setNormalCursor()
            return False

        Maptools().openLot(aIdLot)
        self.id_lot_selected = aIdLot
        self.loadTable(self.id_lot_selected)
        oUtils.setNormalCursor()


    def loadLots(self, idbureau):
        data = self.data.getDataLot(idbureau)

        if not data:
            return False

        cmb = self.cmb_lot
        cmb.blockSignals(True)
        cmb.clear()

        for i, dt in enumerate(data):
            cmb.addItem(str(dt['val']), str(dt['id']))

        cmb.blockSignals(False)

    def getData(self, idlot):
        return self.data.getData(idlot)

    def loadTable(self, idlot):
        data = self.getData(idlot)
        
        if not data:
            self.btn_export.setEnabled(False) 
        else:
            self.btn_export.setEnabled(True) 
            
        self.table.load(data)
        
    def onExportCsv(self):
        self.data.setExportCsv(True)
        data = self.data.getData(self.id_lot_selected)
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
                                              
        
    
