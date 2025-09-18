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

from .mapreader import MapReader
class AddOthers:
    def __init__(self):
        self.oMap = MapReader()

    def getTable(self, layer):
        return layer.name()

    def replaceLayer(self, aLayers):
        for layer in aLayers:
            layerPg = self.oMap.getLayerFromTable(self.getTable(layer))

            if not layerPg:
                continue

            layerShp = self.oMap.replaceLayerPgToShape(layerPg, layer)
            layerShp.setCustomProperty("QFieldSync/action", "offline")
            if layerShp.name().lower() == "parcelle":
                layerShp.setReadOnly(True)
                layerShp.setName("Parcelle reference")

    def setReadOnlyLot(self):
        layerVct = self.oMap.getLayerFromTable("lot")
        if not layerVct:
            return False
        layerVct.setReadOnly(True)