# -*- coding: utf-8 -*-
"""
/***************************************************************************
 connexionDialog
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

import os

from PyQt5 import uic
from PyQt5.QtWidgets import (QDialog)

from qgis.utils import iface
from qgis.core import (
    QgsRectangle
)
from config import Config
from .data import OpenLotData
from project.utils.util import Util
from project.utils.maptools import Maptools
from project.transfert.map.mapreader import MapReader
from qgis.PyQt.QtWidgets import QMessageBox

oConfig = Config()
pluginPath = os.path.split(os.path.dirname(__file__))[0]
uifile = 'dg_open_lot_bl.ui' if oConfig.isBureau() else 'dg_open_lot_at.ui'
FORM_CLASS, _ = uic.loadUiType(os.path.join(pluginPath, '..', 'ui', 'lot', uifile))

class openLotDialog(QDialog, FORM_CLASS):
    def __init__(self):
        """Constructor."""
        super(openLotDialog, self).__init__(None)
        # Set up the user interface from Designer.
        # After setupUI you can access any designer object by doing
        # self.<objectname>, and you can use autoconnect slots - see
        # http://qt-project.org/doc/qt-4.8/designer-using-a-ui-file.html
        # #widgets-and-dialogs-with-auto-connect
        self.setupUi(self)
        self.config = Config()
        self.data = OpenLotData(self.config)
        self.util = Util()

        if self.config.isBureau():
            self.setSignalBureau()
        else:
            self.setSignalAT()

    def getIdLot(self):
        return self.idlot

    def setIdLot(self, idlot):
        self.idlot = idlot

    def setSignalBureau(self):
        self.btn_lot_at.clicked.connect(self.onClickOpen)
        self.btn_lot_cancel_at.clicked.connect(self.onClickCancel)

    def setSignalAT(self):
        self.btn_lot_at.clicked.connect(self.onClickOpen)
        self.btn_lot_cancel_at.clicked.connect(self.onClickCancel)
        self.cmb_bureau.currentIndexChanged.connect(self.onChangeBureau)

    def onChangeBureau(self):
        codebureau = self.getValueCombo(self.cmb_bureau)
        self.loadLots(codebureau)

    def getValueCombo(self, cmb):
        return cmb.itemData(cmb.currentIndex())

    def loadLots(self, codebureau):
        data = self.data.getDataLotFromBureau(codebureau)
        if data == False :
            self.cmb_lot.clear()
            return False

        cmb = self.cmb_lot
        cmb.blockSignals(True)
        cmb.clear()

        cmb.addItem('', '')
        for i, dt in enumerate(data):
            cmb.addItem(str(dt['val']), str(dt['id']))

        cmb.setCurrentIndex(0)
        cmb.blockSignals(False)

    def showDialog(self):
        if self.config.isAtelier():
            self.loadComboBureau()
        else:
            codebureau = self.data.getCode()
            self.loadLots(codebureau)

        self.exec_()

    def loadComboBureau(self):
        data = self.data.getDataBureau()

        if data == False :
            self.cmb_bureau.clear()
            return False

        cmb = self.cmb_bureau
        cmb.clear()

        cmb.addItem('', '')
        for i, dt in enumerate(data):
            cmb.addItem(str(dt['val']), str(dt['id']))

        cmb.setCurrentIndex(0)

    def onClickOpen(self):
        idlot = self.getValueCombo(self.cmb_lot)

        if not idlot or idlot == "":
            QMessageBox.warning(
                None, "Erreur",
                u"Vous devez choisir un lot",
                QMessageBox.Ok
            )
            return True

        oTools = Maptools()
        oTools.openLot(idlot)

        self.close()

    def filterLayers(self):
        idlot = self.getIdLot()
        aParcelleIds = self.data.getParcellesInLot(idlot)

        oMapReader = MapReader()
        layerLot = oMapReader.getLayerFromTable("lot")
        if layerLot:
            value = "'%s'" % self.getIdLot()
            expression = '"id" = %s' % value
            layerLot.setSubsetString(expression)

        aTable = self.util.getTableSysteme(self.data.db)

        for table in aTable:
            layer = oMapReader.getLayerFromTable(table)
            if not layer:
                print('layer not found %s' % table)
                continue

            self.addFilter(table, layer, aParcelleIds)


    def addFilter(self, table, layer, aParcelleIds):

        if not aParcelleIds:
            aIds = False
        else:
            aIds = self.data.getListIds(table, aParcelleIds, self.getIdLot())

        if not aIds:
            value = "'no-data'"
            expression = '"id"  IN (%s)' % value
            layer.setSubsetString(expression)
            return False

        values = "'"+"','".join(aIds)+"'"
        expression = '"id"  IN (%s)' % values
        layer.setSubsetString(expression)

    def onClickCancel(self):
        self.close()

    def closeEvent(self, event):
        self.close()