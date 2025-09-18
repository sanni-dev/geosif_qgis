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
from project.controle.sortant_lot.data import SortantLotData

class ControleParcelleSortantLot:

    def __init__(self, db):
        self.db = db

    def setIdLot(self, idlot):
        self.idlot = idlot

    def getIdLot(self):
        return self.idlot

    def get(self):
        objData = SortantLotData(self.db)
        data = objData.get(self.getIdLot(), bReturnExist=True)
        return data

    def isExist(self):
        return True if len(self.get()) > 0 else False