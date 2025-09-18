# -*- coding: utf-8 -*-
"""
/***************************************************************************
 controle_dialog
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
import os
from qgis.PyQt.QtGui import QFont, QColor
from qgis.PyQt.QtCore import QVariant
from qgis.core import (QgsMarkerSymbol,QgsVectorLayerSimpleLabeling, QgsProject, 
                       QgsVectorLayer, QgsField, QgsFeature, QgsPalLayerSettings, QgsTextFormat, 
                       QgsTextBufferSettings, QgsLayerTreeLayer)
                       
from GeoSIF.project.utils.dialog_progress_bar import DialogProgressBar
from GeoSIF.utils.db import Db


class ParcNoForm:
    parc_layer = "Parcelle du lot"
    epsg = 32735
    layer_tmp = "Parcelle sans formulaire"
    
    def __init__(self, geosif):
        self.geosif = geosif
        self.db = Db(self.geosif.role, isKobo=self.isBureau())
        
    def isBureau(self):
        return self.geosif.isBureau()
        
    def create(self):
        progress_bar = DialogProgressBar("Progression")
        
        player = self.getLayerParcelle()
        self.geosif.iface.setActiveLayer(player)

        tmp_layer = self.createLayer()
        provider = tmp_layer.dataProvider()

        provider.addAttributes([QgsField("id", QVariant.String)])
        tmp_layer.updateFields()
        
        total_parc = player.featureCount() + 20
        f_index = 0
                        
        for pfeat in player.getFeatures():
            id_parcelle = pfeat.attribute('id')
            if not self.hasForm(id_parcelle):
                feat = QgsFeature()
                feat.setGeometry(pfeat.geometry())
                
                feat.setAttributes([id_parcelle])
                provider.addFeatures([feat])
            
            f_index += 1
            progress_bar.updateProgress(f_index, total_parc, "")
           
        f_index += 2
        progress_bar.updateProgress(f_index, total_parc, "")
        tmp_layer = self.setLayerStyle(tmp_layer)

        QgsProject.instance().addMapLayers([tmp_layer], False)
        
        root = QgsProject.instance().layerTreeRoot()
        tmp_layer_node = QgsLayerTreeLayer(tmp_layer)
        root.insertChildNode(3, tmp_layer_node)
        tmp_layer_node.setCustomProperty("showFeatureCount", True)
        
        progress_bar.close()
        
    def hasForm(self, id_parcelle):
        if self.isBureau():
            table = "logger_instance"
        else:
            table = "kobo_form_data"
            
        sql = """
            select
                count(id) as nb
            from %s
            where json->>'Collecteur/Parcelle_id'='%s' or json->>'Collecteur/Parcelle_id_txt'='%s'
        """ % (table, id_parcelle, id_parcelle)
        
        res = self.db.fetchRow(sql)
        
        return True if res[0] > 0 else False
        
    def getLayerParcelle(self):
        return self.geosif.getLayer(self.parc_layer)
        
    def createLayer(self):
        if self.geosif.getLayer(self.layer_tmp):
            self.removeLayerTmp()
            
        mem_layer = QgsVectorLayer("Multipolygon?crs=EPSG:%s" % self.epsg, self.layer_tmp, "memory")
        
        return mem_layer
        
    def setLayerStyle(self, layer):        
        path_qml = self.getQml()
        layer.loadNamedStyle(path_qml)
        
        layer.triggerRepaint()
        
        return layer
        
    def getQml(self):
        return os.path.join(self.geosif.plugin_dir, 'project', 'qml', 'parc_no_fom.qml')
        
    def removeLayerTmp(self):
        layer = self.geosif.getLayer(self.layer_tmp)
        if layer:
            QgsProject.instance().removeMapLayers([layer.id()])
            self.geosif.iface.mapCanvas().refresh()
        
