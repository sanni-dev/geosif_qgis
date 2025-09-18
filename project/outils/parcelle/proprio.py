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
from qgis.core import (QgsMarkerSymbol,QgsVectorLayerSimpleLabeling, QgsProject, QgsDataSourceUri,
                       QgsVectorLayer, QgsField, QgsFeature, QgsPalLayerSettings, QgsTextFormat, 
                       QgsTextBufferSettings)
                       
from GeoSIF.project.utils.dialog_progress_bar import DialogProgressBar
from GeoSIF.utils.db import Db


class ProprioLayer:
    parc_layer = "Parcelle du lot"
    epsg = 32735
    layer_tmp = "Propriétaires"
    layer_table = "geometry_proprio"
    
    def __init__(self, geosif):
        self.geosif = geosif
        self.db = Db(self.geosif.role, isKobo=self.isBureau())
        
    def isBureau(self):
        return self.geosif.isBureau()
        
    def create(self):
        if self.isBureau():
            self.createLayerBureau()
        else:
            self.createLayerAtelier()
            
    def createLayerAtelier(self):
        paramsConnexion = self.db.getConnector() 
        
        uri = QgsDataSourceUri()
        
        uri.setConnection(
            paramsConnexion["host"], 
            str(paramsConnexion["port"]), 
            paramsConnexion["dbname"], 
            paramsConnexion["user"], 
            paramsConnexion["password"]
        )
            
        uri.setDataSource("public", self.layer_table, "geom", "1=1")
        uri.setKeyColumn('id')
        
        vlayer = QgsVectorLayer(uri.uri(), self.layer_tmp, "postgres")
        if vlayer.isValid():
            vlayer = self.setLayerStyle(vlayer)
            QgsProject.instance().addMapLayers([vlayer], True)
            
    def createLayerBureau(self):
        progress_bar = DialogProgressBar("Progression")
        
        player = self.getLayerParcelle()
        self.geosif.iface.setActiveLayer(player)

        tmp_layer = self.createLayer()
        provider = tmp_layer.dataProvider()

        provider.addAttributes([QgsField("label", QVariant.String)])
        tmp_layer.updateFields()
        
        total_parc = player.featureCount() + 20
        f_index = 0
                        
        for pfeat in player.getFeatures():
            feat = QgsFeature()
            feat.setGeometry(pfeat.geometry().centroid())
            
            proprio = self.getParcProprio(pfeat.attribute('id'))

            if self.isBureau():
                label = proprio
            else:
                label = '%s \n %s' % (pfeat.attribute('id'), proprio)
                
            feat.setAttributes([label])
            provider.addFeatures([feat])
            
            f_index += 1
            progress_bar.updateProgress(f_index, total_parc, "")
           
        f_index += 2
        progress_bar.updateProgress(f_index, total_parc, "")
        tmp_layer = self.setLayerStyle(tmp_layer)

        QgsProject.instance().addMapLayers([tmp_layer], True)
        progress_bar.close()
        
    def getParcProprio(self, id_parcelle):
        if self.isBureau():
            table = "logger_instance"
        else:
            table = "kobo_form_data"
            
        sql = """
            select
                case 
                    when lower(json->>'Collecteur/Identification_du_Demandeur')='personne_physique'
                        then concat(initcap(json->>'Personne_physique_demandeur/Nom'), ' ',initcap(json->>'Personne_physique_demandeur/Prenom'))
                    when lower(json->>'Collecteur/Identification_du_Demandeur')='personne_morale'
                        then initcap(json->>'Personne_morale/Denomination')
                    when lower(json->>'Collecteur/Identification_du_Demandeur')='personne_succ'
                        then concat('abasigwa ba ', initcap(json->>'Successibles/Nom_succession'))
                    when lower(json->>'Collecteur/Identification_du_Demandeur')='personne_copro'
                        then concat(initcap(json->>'Representation_demandeur/Nom_representant'), ' ',initcap(json->>'Representation_demandeur/Prenom_representant'))
                    else 'N/A'	
                end as proprio,
                to_char(TO_DATE(json->>'Collecteur/date_collecte','YYYY-MM-DD'), 'DD/MM/YYYY') as date_reconnaissance,
                CASE 
					WHEN json->>'Collecteur/Parcelle_id' IS NOT NULL THEN 
					    CASE WHEN length(json->>'Collecteur/Parcelle_id') < 10 THEN LPAD(json->>'Collecteur/Parcelle_id', 10, '0')  ELSE json->>'Collecteur/Parcelle_id' END
					WHEN json->>'Collecteur/Parcelle_id_txt' IS NOT NULL THEN 		
					    CASE WHEN length(json->>'Collecteur/Parcelle_id_txt') < 10 THEN LPAD(json->>'Collecteur/Parcelle_id_txt', 10, '0')  ELSE json->>'Collecteur/Parcelle_id_txt' END
					ELSE null 
                END as code_bar 
                from %s
                where json->>'Collecteur/Parcelle_id'='%s' or json->>'Collecteur/Parcelle_id_txt'='%s'
        """ % (table, id_parcelle, id_parcelle)
        
        res = self.db.fetchRow(sql)
        if not res:
            return 'N/A'
        
        if not self.isBureau():
            return res[0]

        proprio = '%s \n %s \n %s' % (res[1], res[0], res[2])
        return proprio
        
    def getLayerParcelle(self):
        return self.geosif.getLayer(self.parc_layer)
        
    def createLayer(self):
        if self.geosif.getLayer(self.layer_tmp):
            self.removeLayerTmp()
            
        mem_layer = QgsVectorLayer("Point?crs=EPSG:%s" % self.epsg, self.layer_tmp, "memory")
        
        return mem_layer
        
    def setLayerStyle(self, layer):        
        path_qml = self.getQml()
        layer.loadNamedStyle(path_qml)
        
        layer.triggerRepaint()
        
        return layer
        
    def getQml(self):
        return os.path.join(self.geosif.plugin_dir, 'project', 'qml', 'label_proprio.qml')
        
    def removeLayerTmp(self):
        layer = self.geosif.getLayer(self.layer_tmp)
        if layer:
            QgsProject.instance().removeMapLayers([layer.id()])
            self.geosif.iface.mapCanvas().refresh()
        
