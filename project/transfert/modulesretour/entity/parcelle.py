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

from project.transfert.datareader.datareader import DataReader
from project.transfert.shape.shape import Shape

class Parcelle:
    def __init__(self, db):
        self.db = db

    def setIdParcelle(self, id_parcelle):
        self.id_parcelle = id_parcelle

    def getIdParcelle(self):
        return self.id_parcelle

    def setPathSaving(self, pathsaving):
        self.pathsaving = pathsaving

    def getPathSaving(self):
        return self.pathsaving

    def createShape(self):
        data = self.getData("parcelle", [self.getIdParcelle()])
        if len(data) == 0:  # data select no return any result
            print("no data on layer")
            return False

        layer = self.generate(data)
        return layer

    def getData(self, table, aListParcelle):
        oData = DataReader(self.db)
        oData.setTableName(table)
        oData.setIsCorrection(True)
        data = oData.get(aListParcelle)
        return data

    def generate(self, data):
        oShape = Shape()
        oShape.setTmpRepository(self.getPathSaving())
        oShape.setDataLayer(data)
        oShape.setLayerName(self.getIdParcelle())
        layer = oShape.create()
        return layer