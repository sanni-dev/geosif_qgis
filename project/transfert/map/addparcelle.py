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
import os.path

from qgis.core import (
    QgsProject,
    QgsMapLayer,
    QgsLayerTreeLayer
)
from ..utils import Util
class AddParcelle:
    rootLibelle = u"Edition"
    def __init__(self):
        self.map = QgsProject.instance()

    def isValidLayer(self, layer):
        layerType = layer.type()
        if layerType != QgsMapLayer.VectorLayer:
            return False
        return True


    def isExisteRoot(self):
        root = self.map.layerTreeRoot()
        rootbulle = root.findGroup(self.rootLibelle)
        if rootbulle :
            return True
        else :
            return False

    def createRoot(self):
        root = self.map.layerTreeRoot()
        rootEtiquette = root.insertGroup(0, self.rootLibelle)
        return rootEtiquette

    def getRoot(self):
        root = self.map.layerTreeRoot()
        rootEtiquette = root.findGroup(self.rootLibelle)
        return rootEtiquette

    def addParcelle(self, layerVectorParcelle):
        if not self.isValidLayer(layerVectorParcelle):
            return False

        if self.isExisteRoot() == False :
            self.node = self.createRoot()
        else :
            self.node = self.getRoot()

        qmlPath = Util().getQmlByTableName("parcelle")
        if os.path.exists(qmlPath):
            layerVectorParcelle.loadNamedStyle(qmlPath)

        self.map.addMapLayer(layerVectorParcelle, False)
        nodeLayer = QgsLayerTreeLayer(layerVectorParcelle)
        self.node.insertChildNode(0, nodeLayer)
        nodeLayer.setExpanded(True)