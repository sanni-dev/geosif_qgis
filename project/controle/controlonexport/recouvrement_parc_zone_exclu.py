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
from project.controle.parcelle_recouvrement.data import ParcelleRecouvrementData


class ControleRecouvrementParcelleZoneExclu:

    def __init__(self, layers=None):
        self.layers = layers

    def setIdLot(self, idlot):
        self.idlot = idlot

    def getIdLot(self):
        return self.idlot

    def get(self):
        objData = ParcelleRecouvrementData()
        
        option = {"type": "B", "lot_id": self.getIdLot(), "is_all_parcs": False}
        data = objData.get(option, player=self.getLayerByTable("parcelle"), to_csv=True)
        # print(data)
        
        return data

    def isExist (self):
        return True if len(self.get()) > 0 else False

    def getLayerByTable(self, table):
        if not table in self.layers.keys():
            return None

        return self.layers[table]["vlayer"]
    