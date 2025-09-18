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
from ..datareader.datareader import DataReader
from qgis.core import QgsProject

class ErrorLayerBuilder:
    def __init__(self, db, table, afilter):
        self.db = db
        self.tablename = table
        self.rootLibelle = table[0].upper() + table[1:]
        self.afilter = afilter

    def getData(self):
        oData = DataReader(self.db)
        oData.setTableName(self.tablename)
        oData.setIsCorrection(True)
        oData.setFilter(self.afilter)
        data = oData.get()
        return data

    def isExistRoot(self):
        root = QgsProject.instance().layerTreeRoot()
        rootbulle = root.findGroup(self.rootLibelle)
        if rootbulle :
            return True
        else :
            return False

    def createRoot(self):
        root = QgsProject.instance().layerTreeRoot()
        rootEtiquette = root.insertGroup(0, self.rootLibelle)
        return rootEtiquette

    def getRoot(self):
        return False

    def buildShape(self, data):
        return False

    def addToMap(self, root, shapeFile):
        return False

    def build(self):
        aData = self.getData()
        if not aData:
            return False

        if not self.isExistRoot():
            root = self.createRoot()
        else:
            root = self.getRoot()
        for data in aData:
            shapeFile = self.buildShape(data)
            if not shapeFile:
                continue

            self.addToMap(root, shapeFile)


