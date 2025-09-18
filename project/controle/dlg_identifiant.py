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

from qgis.PyQt.QtCore import (
    Qt
)

from qgis.PyQt.QtWidgets import (
    QDialog,
    QApplication,
    QFileDialog,
    QMessageBox
)

from project.utils.csv import UtilCsv
from .identifiant.data import IdentifiantData
from .identifiant.table import IdentifiantTable
from config import Config
from project.utils.db import Db
from project.utils.util import Util

oConf = Config()
FORM_CLASS, _ = uic.loadUiType(os.path.join(oConf.getUIDir(), 'controle/dlg_identifiant.ui'))

class DlgIdentifiant(QtWidgets.QDockWidget, FORM_CLASS):
    def __init__(self):
        """Constructor."""
        super(DlgIdentifiant, self).__init__(None)
        self.setupUi(self)
        self.typeErrorToRemote = "incoherent"
        self.conf = Config()
        self.db = Db()
        self.cmb_option.setEnabled(False)
        self.id_lot_selected = None

        if self.isBureau():
            self.prepareBureauForm()
        else :
            self.prepareAtelierForm()

    def isBureau(self):
        return self.conf.isBureau()

    def prepareBureauForm(self):
        self.activeFilterBureau(False)
        self.setSignalBureau()
        self.data = IdentifiantData(self.db)
        self.table = IdentifiantTable(self, self.db)
        self.activeBtnExport(False)
        self.loadLots(None)

    def prepareAtelierForm(self):
        self.activeFilterBureau(True)
        self.setSignalAtelier()
        self.data = IdentifiantData(self.db)
        self.table = IdentifiantTable(self, self.db)
        self.activeBtnExport(False)
        self.loadBureau()

    def setSignalBureau(self):
        self.cmb_option.currentIndexChanged.connect(self.onChangeOption)
        self.rd_id_incoherent.clicked.connect(self.onClickIncoherent)
        self.rd_id_doublon.clicked.connect(self.onClickDoublon)
        self.rd_id_manquant.clicked.connect(self.onClickManquant)
        self.btn_export.clicked.connect(self.onClickBtnCSV)
        self.cmblot.model().dataChanged.connect(self.onChangeLot)

    def setSignalAtelier(self):
        self.cmb_option.currentIndexChanged.connect(self.onChangeOption)
        self.rd_id_incoherent.clicked.connect(self.onClickIncoherent)
        self.rd_id_doublon.clicked.connect(self.onClickDoublon)
        self.rd_id_manquant.clicked.connect(self.onClickManquant)
        self.btn_export.clicked.connect(self.onClickBtnCSV)
        self.cmbbureau.currentIndexChanged.connect(self.onChangeBureau)
        self.cmblot.model().dataChanged.connect(self.onChangeLot)

    def activeFilterBureau(self, bActive):
        if not bActive:
            self.labelbureau.hide()
            self.cmbbureau.hide()
        else:
            self.labelbureau.show()
            self.cmbbureau.show()

    def activeBtnExport(self, bActive):
        self.btn_export.setEnabled(bActive)

    def onClickIncoherent(self):
        self.setTypeError("incoherent")
        if self.isComboActivate():
            self.loadTable(self.getValueCombo(self.cmb_option))

    def onClickDoublon(self):
        self.setTypeError("doublon")
        if self.isComboActivate():
            self.loadTable(self.getValueCombo(self.cmb_option))
        else :
            print('no activation cmb')

    def onClickManquant(self):
        self.setTypeError("manquant")
        if self.isComboActivate():
            self.loadTable(self.getValueCombo(self.cmb_option))

    def isComboActivate(self):
        if self.getValueCombo(self.cmb_option) == "" :
            return False
        return True

    def getTypeError(self):
        return self.typeErrorToRemote

    def setTypeError(self, error):
        self.typeErrorToRemote = error

    def showDialog(self):
        self.loadCmbOption()

    def closeEvent(self, event):
        pass   
        
    def loadCmbOption(self):
        cmb = self.cmb_option
        
        data = [{
            "id": "parcelle",
            "val": "Pour les parcelles"
        },{
            "id": "formulaire",
            "val": "Pour les formulaires"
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
        idbureau = self.getValueCombo(self.cmbbureau)
        self.cmb_option.blockSignals(True)
        self.cmb_option.setCurrentIndex(0)
        self.cmb_option.blockSignals(False)
        self.cmb_option.setEnabled(False)
        self.table.resetTable()

        self.cmblot.deselectAllOptions()
        self.cmblot.clear()

        if not idbureau:
            return False
        self.loadLots(idbureau)

    def onChangeLot(self):
        self.cmb_option.setEnabled(True)
        self.cmb_option.blockSignals(True)
        self.cmb_option.setCurrentIndex(0)
        self.cmb_option.blockSignals(False)
        # id_lot_selected = self.getValueCombo(self.cmblot)
        # self.id_lot_selected = [id_lot_selected]
        # Maptools().openLot(self.id_lot_selected)


    def loadBureau(self):
        data = self.data.getDataBureau()
        if data == False :
            return False

        cmb = self.cmbbureau
        cmb.blockSignals(True)
        cmb.clear()

        cmb.addItem('', '')
        for i, dt in enumerate(data):
            cmb.addItem(str(dt['val']), str(dt['id']))

        cmb.setCurrentIndex(0)
        cmb.blockSignals(False)

    def loadLots(self, idbureau):
        data = self.data.getDataLot(idbureau)
        if data == False :
            return False

        cmb = self.cmblot
        cmb.blockSignals(True)
        cmb.clear()

        for i, dt in enumerate(data):
            cmb.addItem(str(dt['val']), str(dt['id']))
        cmb.blockSignals(False)

    def onChangeOption(self):
        oUtil = Util()
        oUtil.setLoadingCursor()

        self.id_lot_selected = self.cmblot.checkedItemsData()
        if len(self.id_lot_selected) == 0:
            oUtil.setNormalCursor()
            return False

        option = self.getValueCombo(self.cmb_option)
        if not option:
            self.table.resetTable()
            oUtil.setNormalCursor()
            return False

        self.loadTable(option)
        oUtil.setNormalCursor()

    def getRadioValue(self):
        pass

    def loadTable(self, option):
        self.data.setIdLot(self.id_lot_selected)
        data = self.data.get(option, self.getTypeError())
        self.table.load(data, option, self.getTypeError())
        if len(data) > 0:
            self.activeBtnExport(True)


    def setWaitCursor(self):
        QApplication.setOverrideCursor(Qt.WaitCursor)

    def setNormalCursor(self):
        QApplication.restoreOverrideCursor()

    def onClickBtnCSV(self):
        pathCsv = QtWidgets.QFileDialog.getSaveFileName(self, "Export CSV", "", "Fichier CSV (*.csv)")[0]

        if not pathCsv:
            return

        if os.path.exists(pathCsv):
            os.remove(pathCsv)

        oCsv = UtilCsv(pathCsv)
        data = self.data.getListData()
        if oCsv.addData(data):
            QtWidgets.QMessageBox.information(None,
                                              "Information", "Export csv effectué avec succès",
                                              QtWidgets.QMessageBox.Ok)
        else:
            QtWidgets.QMessageBox.warning(None,
                                          "Erreur", "Erreur inattendue. Veuillez contacter l'administrateur.",
                                          QtWidgets.QMessageBox.Ok)

        return True

        
