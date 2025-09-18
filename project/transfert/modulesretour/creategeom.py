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
from entity.parcelle import Parcelle
from entity.others import Others

class CreateGeom:
    def __init__(self, db):
        self.db = db

    def createShape(self):
        aTables = self.getTableSysteme()
        if not aTables or len(aTables) == 0:
            return False

        aShape = []
        for table in aTables:
            if table == "parcelle":
                oParcelle = Parcelle(self.db)
                aListeShape = oParcelle.createGeom()
                if not aListeShape:
                    for shp in aListeShape:
                        aShape.append(shp)
            else:
                oOthersEntity = Others(self.db)
                shp = oOthersEntity.createGeom()
                if not shp:
                    aShape.append(shp)
        return aShape



