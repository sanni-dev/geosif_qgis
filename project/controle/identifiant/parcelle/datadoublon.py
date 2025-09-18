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

class DataDoublon :
    idlot = None

    # typeError c'est le type d'erreur à detecter
    # (incoherence identifiant = incoherent, doublon = doublon, numero manquant = manquant)
    def __init__(self, db):
        self.db = db
        self.data = []
        self.dataCsv = []
        self.dataError = []

    def setIdLot(self, idlot):
        self.idlot = idlot

    def getData(self):
        return self.data # parcelle couldn't have doublon

    def getNameCsv(self):
        return "parcelle_doublon.csv"

    def addParcelleToError(self, code, lot=None):
        pass

    def getDataError(self):
        return self.dataError

    def getDataCsv(self):
        return self.dataCsv

    def isExist(self):
        return False

