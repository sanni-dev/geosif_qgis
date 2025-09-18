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
from project.transfert.datareader.parcelleretour import ParcelleRetour
from project.transfert.shape.shape import Shape

class Others:
    def __init__(self, db):
        self.db = db

    def setLotId(self, lotid):
        self.lotid = lotid

    def getLotId(self):
        return self.lotid

    def setPathSaving(self, pathsaving):
        self.pathsaving = pathsaving

    def getPathSaving(self):
        return self.pathsaving

    def createShapes(self, aListParcelle):
        aTables = self.getTableSysteme()
        if not aTables or len(aTables) == 0:
            return False

        aLayer = []
        for table in aTables:
            data = self.getData(table, aListParcelle)
            layerVector = self.createShape(data)
            if not layerVector:
                continue
            else:
                aLayer.append(layerVector)

        parcelle_reference = self.createParcelleReference(aListParcelle)
        aLayer.append(parcelle_reference)

        return aLayer

    def createParcelleReference(self, aListParcelle):
        oParcelleReader = ParcelleRetour(self.db)
        oParcelleReader.setIdLot(self.getLotId())
        data = oParcelleReader.get(aListParcelle)

        layerVector = self.createShape(data)
        if not layerVector:
            return False

        return layerVector

    def getData(self, table, aListParcelle):
        oData = DataReader(self.db)
        oData.setIdLot(self.getLotId())
        oData.setTableName(table)
        data = oData.get(aListParcelle)
        return data

    def createShape(self, data):
        oShape = Shape()
        oShape.setRetour(True)
        oShape.setTmpRepository(self.getPathSaving())
        oShape.setDataLayer(data)
        layer = oShape.create()
        return layer

    def getTableSysteme(self):
        sql = """
            SELECT c.column_name as pk, sct.sys_tablename as table
            FROM information_schema.table_constraints tc 
            INNER JOIN information_schema.constraint_column_usage ccu USING (constraint_schema, constraint_name) 
            INNER JOIN information_schema.columns c ON c.table_schema = tc.constraint_schema AND tc.table_name = c.table_name AND ccu.column_name = c.column_name 
            INNER JOIN sys_configuration_table sct ON tc.table_name = sct.sys_tablename
            WHERE constraint_type = 'PRIMARY KEY' 
            AND sct.sys_tablename not IN ('lot', 'parcelle')
        """

        result = self.db.selectAsArray(sql)
        if not result or len(result) == 0:
            return False
        aTable = []
        for data in result:
            aTable.append(data["table"])
        return aTable