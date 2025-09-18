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
from .dataincoherent import DataIncoherent
from .datadoublon import DataDoublon
from .datamanquant import DataManquant

class DataFormulaire :
    idlot = None

    # typeError c'est le type d'erreur à detecter
    # (incoherence identifiant = incoherent, doublon = doublon, numero manquant = manquant)
    def __init__(self, db):
        self.db = db

    def setIdLot(self, idlot):
        self.idlot = idlot

    def getData(self, typeError):
        if typeError == "incoherent":
            oDt = DataIncoherent(self.db)
            oDt.setIdLot(self.idlot)
            data = oDt.getData()
        elif typeError == "doublon":
            oDt = DataDoublon(self.db)
            oDt.setIdLot(self.idlot)
            data = oDt.getData()
        elif typeError == "manquant":
            oDt = DataManquant(self.db)
            oDt.setIdLot(self.idlot)
            data = oDt.getData()


        self.dataCsv = oDt.getDataCsv()

        return data

    def getDataCsv(self):
        return self.dataCsv

    def getNameCsv(self, typeError):
        if typeError == "incoherent":
            oDt = DataIncoherent(self.db)
            data = oDt.getNameCsv()
        elif typeError == "doublon":
            oDt = DataDoublon(self.db)
            data = oDt.getNameCsv()
        elif typeError == "manquant":
            oDt = DataManquant(self.db)
            data = oDt.getNameCsv()
        return data