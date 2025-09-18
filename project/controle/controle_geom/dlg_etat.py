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


import os
from PyQt5 import uic
from PyQt5.QtWidgets import QDialog, QFileDialog, QMessageBox, QApplication
from qgis.core import QgsDataSourceUri, QgsVectorLayer, QgsProject, QgsMapLayer, QgsLayerTreeLayer, QgsLayerTreeGroup
from qgis.utils import iface
from config import Config

pluginPath = os.path.split(os.path.dirname(__file__))[0]
FORM_CLASS, _ = uic.loadUiType(os.path.join(pluginPath, '..', '..', 'ui', 'controle', 'controle_geom', 'dlg_etat.ui'))


class EtatDialog(QDialog, FORM_CLASS):
    id_erreur = 2
    group_ctrl_name = "Couche de contrôle"
    layer_ctrl_name = "Parcelle contrôle"
    layer_ctrl_point = "Point de contrôle"
    qmlPathFile = "qml/parcelle_controle.qml"

    def __init__(self, parent=None):
        super(EtatDialog, self).__init__(None)
        self.setupUi(self)    

        self.parent = parent

        self.db = parent.data
        self.config = Config()
        self.map = QgsProject.instance()
        
        self.setSignal()
        
    def setSignal(self):
        self.btn_cancel.clicked.connect(self.close)
        self.btn_save.clicked.connect(self.saveEtat)

    def showDialog (self, data):
        self.setData(data)
        self.loadTypeEtat()
        self.exec_()

    def setData(self, data):
        self.data = data

    def getData(self):
        return self.data

    def loadTypeEtat(self):
        data = self.db.getDataTypeEtat()

        cmb = self.cmb_etat
        cmb.clear()

        cmb.addItem('', '')
        for i, dt in enumerate(data):
            cmb.addItem(str(dt['val']), str(dt['id']))

        cmb.setCurrentIndex(0)

    def getValueCombo(self, cmb):
        return cmb.itemData(cmb.currentIndex())

    def saveEtat(self):
        data = self.getData()
        all_data = self.parent.table.getData()
        etat = self.getValueCombo(self.cmb_etat)
        observation = self.observation.text()

        if not etat:
            QMessageBox.warning(self, "Erreur",
                                "Veuillez sélectionner un état !",
                                QMessageBox.Ok)
            return

        if self.db.updateEtat(data, etat, observation):
            if str(etat) == str(self.id_erreur):
                self.db.setPointControl(data, observation)

            reply = QMessageBox.information(self, "Information",
                                "Enregistrement effectué avec succès !",
                                QMessageBox.Ok)

            if reply == QMessageBox.Ok:
                self.reloadControleLayer()
                self.refreshPointControle()
                self.refreshGridParent(data, all_data, self.cmb_etat.currentText())
                self.db.removeSelection()
                self.close()
        else:
            QMessageBox.warning(self, "Erreur",
                                "Une erreur est survenue, veuillez contacter un responsable !",
                                QMessageBox.Ok)

    def refreshGridParent(self, data, all_data, etat):
        new_data = self.updateEtatParent(data, all_data, etat)

        self.parent.table.load(new_data)

    def updateEtatParent(self, data, all_data, etat):
        data = [d["identifiant"] for d in data]
        for dt in all_data:
            if dt["identifiant"] in data:
                dt["etat"] = etat

        return all_data

    def refreshPointControle(self):
        vlayer = self.getLayerByName(self.layer_ctrl_point)
        if vlayer:
            vlayer.triggerRepaint()

    def reloadControleLayer(self):
        pc_layer = self.getLayerByName(self.layer_ctrl_name)

        if pc_layer:
            pc_layer.triggerRepaint()
            return

        paramsConnexion = self.db.getConnector()

        uri = QgsDataSourceUri()
        uri.setConnection(
            paramsConnexion["host"],
            str(paramsConnexion["port"]),
            paramsConnexion["dbname"],
            paramsConnexion["user"],
            paramsConnexion["password"]
        )

        sql = """(
            select
                p.id, pc.id_type_etat, te.libelle as type_controle, observation, geom
            from parcelle_controle pc
            inner join parcelle p on p.id=pc.id_parcelle
            inner join type_etat te on te.id=pc.id_type_etat
        )"""

        uri.setDataSource("", sql, "geom", "", "id")

        pc_layer = QgsVectorLayer(uri.uri(), self.layer_ctrl_name, "postgres")

        if pc_layer.isValid():
            pc_layer = self.setQmlStyle(pc_layer)

            group = self.getGroupByName(self.map.layerTreeRoot(), self.group_ctrl_name)
            # create group if not exist
            if not group:
                group = self.map.layerTreeRoot().addGroup(self.group_ctrl_name)

            # add layer to group
            group.addLayer(pc_layer)

            self.map.addMapLayers([pc_layer], False)

    def getGroupByName(self, root_group, group_name):
        for child in root_group.children():
            if isinstance(child, QgsProject):
                return self.getGroupByName(child, group_name)
            elif isinstance(child, QgsLayerTreeGroup) and child.name() == group_name:
                return child

    def setQmlStyle(self, vlayer):
        pluginPath = os.path.split(os.path.dirname(__file__))[0]
        qmlPath = os.path.join(pluginPath, "..", self.qmlPathFile)

        vlayer.loadNamedStyle(qmlPath)
        vlayer.triggerRepaint()

        return vlayer

    def getLayerByName(self, name):
        layer = self.map.mapLayersByName(name)

        if len(layer) > 0:
            return layer[0]
        else:
            return None