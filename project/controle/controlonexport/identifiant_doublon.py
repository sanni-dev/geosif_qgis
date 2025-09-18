# -*- coding: utf-8 -*-
"""
/***************************************************************************
 controle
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


from project.controle.identifiant.formulaire.datadoublon import DataDoublon as FormulaireDoublon
from project.controle.identifiant.parcelle.datadoublon import DataDoublon as ParcelleDoublon

class ControleIdentifiantDoublon:

    def __init__(self, db):
        self.db = db

    def setIdLot(self, idlot):
        self.idlot = idlot

    def getIdLot(self):
        return self.idlot

    def get (self):
        oParcDoublon = ParcelleDoublon(self.db)
        oParcDoublon.setIdLot(self.getIdLot())
        oParcDoublon.getData()
        dataParcelle = oParcDoublon.getDataError()

        oFormulaireDoublon = FormulaireDoublon(self.db)
        oFormulaireDoublon.setIdLot(self.getIdLot())
        oFormulaireDoublon.getData()
        dataFormulaire = oFormulaireDoublon.getDataError()

        return dataParcelle + dataFormulaire

    def isExist (self):
        oFormulaireDoublon = FormulaireDoublon(self.db)
        oFormulaireDoublon.setIdLot(self.getIdLot())
        if oFormulaireDoublon.isExist():
            return True

        oParcDoublon = ParcelleDoublon(self.db)
        oParcDoublon.setIdLot(self.getIdLot())
        if oParcDoublon.isExist():
            return True

        return False

