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

from project.controle.identifiant.formulaire.dataincoherent import DataIncoherent as FormulaireIncoherent
from project.controle.identifiant.parcelle.dataincoherent import DataIncoherent as ParcelleIncoherent

class ControleIdentifiantIncoherent:

    def __init__(self, db):
        self.db = db

    def setIdLot(self, idlot):
        self.idlot = idlot

    def getIdLot(self):
        return self.idlot

    def get(self):
        oParc = ParcelleIncoherent(self.db)
        oParc.setIdLot(self.getIdLot())
        oParc.getData()
        dataParcelle = oParc.getDataError()

        oForm = FormulaireIncoherent(self.db)
        oForm.setIdLot(self.getIdLot())
        oForm.getData()
        dataFormulaire = oForm.getDataError()

        return dataParcelle + dataFormulaire

    def isExist (self):
        oForm = FormulaireIncoherent(self.db)
        oForm.setIdLot(self.getIdLot())
        if oForm.isExist():
            return True

        oParc = ParcelleIncoherent(self.db)
        oParc.setIdLot(self.getIdLot())
        if oParc.isExist():
            return True

        return False