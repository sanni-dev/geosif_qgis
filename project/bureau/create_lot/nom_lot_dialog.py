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
from PyQt5 import uic
from PyQt5.QtWidgets import (
    QDialog,
    QFileDialog,
    QMessageBox,
    QApplication
)
from qgis.utils import iface
from config import Config

pluginPath = os.path.split(os.path.dirname(__file__))[0]
FORM_CLASS, _ = uic.loadUiType(os.path.join(pluginPath, '..', '..', 'ui', 'bureau', 'create_lot', 'nom_lot_dialog.ui'))


class NomLotDialog(QDialog, FORM_CLASS):

    def __init__(self, parent=None):
        super(NomLotDialog, self).__init__(None)
        self.setupUi(self)    

        self.parent = parent

        self.db = parent.db
        self.config = Config()
        
        self.setSignal()

        # hide cmb bureau if bureau
        self.label_bureau.setVisible(not self.config.isBureau())
        self.cmb_bureau.setVisible(not self.config.isBureau())
        
    def setSignal(self):
        self.btn_cancel.clicked.connect(self.close)
        self.btn_save.clicked.connect(self.createLot)

    def showDialog (self, data):
        self.setData(data)
        self.loadBureau()
        self.exec_()

    def setData(self, data):
        self.data = data

    def getData(self):
        return self.data

    def loadBureau(self):
        data = self.db.getDataBureau()

        cmb = self.cmb_bureau
        cmb.clear()

        cmb.addItem('', '')
        for i, dt in enumerate(data):
            cmb.addItem(str(dt['val']), str(dt['id']))

        cmb.setCurrentIndex(0)

    def getValueCombo(self, cmb):
        return cmb.itemData(cmb.currentIndex())

    def createLot(self):
        data = self.getData()
        bureau = self.getValueCombo(self.cmb_bureau)
        nom_lot = self.nom_lot.text()

        if self.config.isAtelier() and not bureau:
            QMessageBox.warning(self, "Erreur",
                                "Veuillez sélectionner un bureau à rattacher au nouveau lot !",
                                QMessageBox.Ok)
            return

        if not nom_lot:
            QMessageBox.warning(self, "Erreur",
                                "Veuillez saisir le nom du lot à créer !",
                                QMessageBox.Ok)
            return

        if self.db.createLot(data, nom_lot, bureau):
            reply = QMessageBox.information(self, "Information",
                                "Enregistrement effectué avec succès !",
                                QMessageBox.Ok)

            if reply == QMessageBox.Ok:
                iface.mapCanvas().refreshAllLayers()
                self.close()
                self.parent.close()
        else:
            QMessageBox.warning(self, "Erreur",
                                "Une erreur est survenue, veuillez contacter un responsable !",
                                QMessageBox.Ok)
