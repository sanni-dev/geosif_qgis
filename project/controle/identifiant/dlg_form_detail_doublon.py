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

from qgis.PyQt import uic

from qgis.PyQt.QtWidgets import (
    QDialog
)

from config import Config
from project.utils.db import Db
oConf = Config()
FORM_CLASS, _ = uic.loadUiType(os.path.join(oConf.getUIDir(), 'controle/dlg_form_detail_doublon.ui'))

from .formulaire.datadoublon import DataDoublon
from .formulaire.tableDetailDoublon import DetailDoublonTable


class DlgFormulaireDetailDoublon(QDialog, FORM_CLASS):

    def __init__(self):
        """Constructor."""
        super(DlgFormulaireDetailDoublon, self).__init__(None)
        self.setupUi(self)

        self.id = None
        self.idparcelle = None
        self.db = Db()
        self.oDetailDoublonTable = DetailDoublonTable(self)

        self.setSignal()
    
    def setSignal(self):
        self.btn_close.clicked.connect(self.close)

    def showDialog(self):
        self.loadTable() 
        self.show()
    
    def setId(self, id):
        self.id = id 
    
    def getId(self):
        return self.id

    def setIdParcelle(self, idparcelle):
        self.idparcelle = idparcelle

    def getIdParcelle(self):
        return self.idparcelle

    def loadTable(self):
        self.oDetailDoublonTable.load(self.getData())
    
    def getData(self):
        oDataDoublon = DataDoublon(self.db)
        return oDataDoublon.getListDetailById(self.getId(), self.getIdParcelle())