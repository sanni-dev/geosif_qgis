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
from PyQt5.QtGui import QIcon

from qgis.PyQt.QtCore import (
    Qt
)

from qgis.PyQt.QtWidgets import (
    QDialog,
    QApplication,
    QFileDialog,
    QMessageBox
)

from os.path import (
    expanduser
)

from config import Config
from project.utils.db import Db
from project.utils.csv import UtilCsv
from .parc_admin_location.data import AdminLocationData
from .parc_admin_location.table import AdminLocationTable
from project.utils.maptools import Maptools
from project.utils.util import Util

oConf = Config()
FORM_CLASS, _ = uic.loadUiType(os.path.join(oConf.getUIDir(), 'controle/dlg_parc_admin_location.ui'))


class DlgParcAdminLocation(QtWidgets.QDockWidget, FORM_CLASS):
    dlg_width = 440
    dlg_height = 500
    def __init__(self):
        """Constructor."""
        super(DlgParcAdminLocation, self).__init__(None)
        self.setupUi(self)
        self.conf = Config()
        self.typeErrorToRemote = False
        self.db = Db()
        self.manageView()
        self.util = Util()
        if self.isBureau():
            self.prepareBureauForm()
        else:
            self.prepareAtelierForm()

    def manageView(self):
        self.cmblot.view().setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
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

    def prepareBureauForm(self):
        self.activeFilterBureau(False)
        self.setSignalBureau()
        self.activeBtnExport(False)

    def prepareAtelierForm(self):
        self.activeFilterBureau(True)
        self.setSignalAtelier()
        self.activeBtnExport(False)

    def loadCommune(self):
        data = self.data.getDataCommune()

        if data == False:
            return False

        cmb = self.cmbcom
        cmb.clear()

        cmb.addItem('', '')
        for i, dt in enumerate(data):
            cmb.addItem(str(dt['val']), str(dt['id']))

        cmb.setCurrentIndex(0)

    def activeFilterBureau(self, bActive):
        if not bActive:
            self.labelbureau.hide()
            self.cmbbureau.hide()
        else:
            self.labelbureau.show()
            self.cmbbureau.show()

    def setSignalBureau(self):
        self.cmblot.currentIndexChanged.connect(self.onChangeLot)
        self.btn_export.clicked.connect(self.onClickBtnCSV)
        self.btn_launch.clicked.connect(self.onLaunch)

    def setSignalAtelier(self):
        self.btn_export.clicked.connect(self.onClickBtnCSV)
        self.cmbbureau.currentIndexChanged.connect(self.onChangeBureau)
        self.cmblot.currentIndexChanged.connect(self.onChangeLot)
        self.btn_launch.clicked.connect(self.onLaunch)

    def getValueCombo(self, cmb):
        return cmb.itemData(cmb.currentIndex())

    def loadBureau(self):
        data = self.data.getDataBureau()
        cmb = self.cmbbureau
        cmb.clear()

        cmb.addItem('', '')
        for i, dt in enumerate(data):
            cmb.addItem(str(dt['val']), str(dt['id']))

        cmb.setCurrentIndex(0)

    def showDialog(self):
        self.data = AdminLocationData(self.db)
        self.table = AdminLocationTable(self)

        if self.isBureau():
            self.loadLots(None)
        else:
            self.loadBureau()

    def activeBtnExport(self, bActive):
        self.btn_export.setEnabled(bActive)

    def onChangeBureau(self):
        idbureau = self.getValueCombo(self.cmbbureau)
        self.table.resetTable()

        self.cmblot.deselectAllOptions()
        self.cmblot.clear()

        if not idbureau:
            return False

        self.loadLots(idbureau)

    def getTypeError(self):
        return self.typeErrorToRemote

    def setTypeError(self, error):
        self.typeErrorToRemote = error

    def onLaunch(self):

        aIdLot = self.cmblot.checkedItemsData()
        if len(aIdLot) == 0:
            return False

        self.util.setLoadingCursor()

        # self.data.setIsSearchingByMap(True)

        # self.data.setIsSearchingByLot(True) # if true use lot selected to search; if false search by admin
        # self.data.setTypeEntity("commune")
        # self.data.setIdEntityAdmin("aa-119-08")

        self.data.setIsSearchingByLot(True)
        Maptools().openLot(aIdLot)
        self.id_lot_selected = aIdLot

        data = self.data.get(self.id_lot_selected, self.getTypeError())
        if data == None:
            self.util.setNormalCursor()
            return False

        self.table.load(data)
        self.activeBtnExport(True)
        self.util.setNormalCursor()

    def onChangeLot(self):
        pass

    def loadLots(self, idbureau):
        data = self.data.getDataLot(idbureau)
        if data == False:
            return False

        cmb = self.cmblot
        cmb.blockSignals(True)
        cmb.clear()

        for i, dt in enumerate(data):
            cmb.addItem(str(dt['val']), str(dt['id']))

        cmb.blockSignals(False)

    def closeEvent(self, event):
        pass

    def loadTable(self):
        pass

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

        if len(data) == 0:
            return None

        if oCsv.addData(data):
            QtWidgets.QMessageBox.information(None,
                                              "Information", "Export csv effectué avec succès",
                                              QtWidgets.QMessageBox.Ok)
        else:
            QtWidgets.QMessageBox.warning(None,
                                          "Erreur", "Erreur inattendue. Veuillez contacter l'administrateur.",
                                          QtWidgets.QMessageBox.Ok)

        return True