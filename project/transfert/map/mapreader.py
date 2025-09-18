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

from qgis.core import QgsProject, QgsMapLayer
from qgis.utils import iface
class MapReader:
    def __init__(self):
        self.map = QgsProject.instance()
        self.buildListLayers()

    def buildListLayers(self):
        layers = iface.mapCanvas().layers()
        aLayers = {}
        for layer in layers:
            layerType = layer.type()

            if layerType != QgsMapLayer.VectorLayer:
                continue

            table = self.getTableFromLayer(layer)
            id = layer.id()

            if table in aLayers.keys():
                continue

            aLayers[table] = {
                "id": id,
                "table": table
            }
        self.setLayersInfos(aLayers)

    def getTableFromLayer(self, layer):
        source = layer.source()
        searchWord = 'table='
        result = source.find(searchWord)
        pos = result + len(searchWord)
        start = source[pos: 500]
        limit = start.find(" ")
        table = source[pos: pos+limit].replace('"', '')
        return table

    def setLayersInfos(self, layersInfo):
        self.layersInfo = layersInfo

    def getLayerFromTable(self, table):
        aSource = table.split(".")
        if len(aSource) == 1:
            schema = "public"
            table = table
        elif len(aSource) == 2:
            schema = aSource[0]
            table = aSource[1]
        else:
            return False

        tableformat = "%s.%s" % (schema, table)
        if not tableformat in self.layersInfo.keys():
            return False

        id = self.layersInfo[tableformat]["id"]
        layer = self.map.mapLayer(id)
        if layer is None:
            return False

        return layer

    def replaceLayerPgToShape(self, layerPg, layerShp):
        layerPg.setDataSource(
            layerShp.dataProvider().dataSourceUri(),
            layerPg.name(),
            layerShp.providerType(),
            layerShp.dataProvider().ProviderOptions()
        )
        layerPg.triggerRepaint()
        return layerPg