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

from qgis.utils import iface
from PyQt5.QtWidgets import QApplication, QMessageBox
from PyQt5.QtCore import Qt

from project.transfert.map.mapreader import MapReader
from .ctrl_form_db import ControleFormDb
from .ctrl_form_info_dialog import ControleLayerInfoForm
from .info_point_tool import infoPointTool
from project.utils.maptools import Maptools


class EditFormControle:
    def __init__(self, outilsDockwidget=None):
        self.outilsDockwidget = outilsDockwidget
        self.iface = iface

        self.map_reader = MapReader()
        self.db = ControleFormDb()
        self.mapTools = Maptools()

    def setSignal(self):
        self.outilsDockwidget.btn_controle.clicked.connect(self.getLayerEdit)

    def openFicheEdit(self, features, map_point):
        self.form_controle = ControleLayerInfoForm(map_point)
        label_erreur = self.db.get_label_erreur()

        self.form_controle.ctrl_type_erreur.addItems(label_erreur)

        id_point_controle = None
        id_parcelle = None

        for feat in features:
            if feat.mLayer.isValid() and feat.mFeature.isValid():
                if self.mapTools.getTableFromLayer(feat.mLayer) == 'public.point_controle':
                    id_point_controle = feat.mFeature.attribute("id")
                elif self.mapTools.getTableFromLayer(feat.mLayer) == 'public.parcelle':
                    id_parcelle = feat.mFeature.attribute("id")

        if id_point_controle:
            info_point_controle = self.db.get_info_point_controle(
                id_point_controle)

            self.form_controle.ctrl_id_point_controle.setText(
                str(id_point_controle))

            if info_point_controle['id_parcelle'] == None:
                self.form_controle.ctrl_id_parcelle.setText(str(id_parcelle))
                self.form_controle.ctrl_type_erreur.setCurrentText(
                    str(info_point_controle['type_erreur']))
                self.form_controle.ctrl_observation.setText(
                    str(info_point_controle['observation']))
            else:
                self.form_controle.ctrl_id_parcelle.setText(
                    str(info_point_controle['id_parcelle']))
                self.form_controle.ctrl_type_erreur.setCurrentText(
                    str(info_point_controle['type_erreur']))
                self.form_controle.ctrl_observation.setText(
                    str(info_point_controle['observation']))

            self.form_controle.showDialog()
        else:
            if id_parcelle:
                reply = QMessageBox.question(None, "Créer Point", "Il n'y a aucun point de controle ici, voulez-vous le créer?",
                                             QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
                if reply == QMessageBox.Yes:
                    self.form_controle.ctrl_id_parcelle.setText(
                        str(id_parcelle))
                    self.form_controle.btn_delete_point.setVisible(False)

                    self.form_controle.showDialog()

    def getLayerEdit(self, checked):
        if checked:
            table_point_controle = 'public.point_controle'
            table_parcelle = 'public.parcelle'
            layer_point_controle = self.map_reader.getLayerFromTable(
                table_point_controle)
            layer_parcelle = self.map_reader.getLayerFromTable(table_parcelle)

            tool = infoPointTool(self.iface.mapCanvas(), self.outilsDockwidget.btn_controle, self.openFicheEdit, [
                                 layer_point_controle, layer_parcelle])
            self.iface.mapCanvas().setMapTool(tool)
            QApplication.setOverrideCursor(Qt.ArrowCursor)

            self.outilsDockwidget.btn_controle.setChecked(True)

            self.outilsDockwidget.btn_lot.setEnabled(False)
            self.outilsDockwidget.btn_parcelle.setEnabled(False)
            self.outilsDockwidget.btn_point.setEnabled(False)
        else:
            self.outilsDockwidget.btn_lot.setEnabled(True)
            self.outilsDockwidget.btn_parcelle.setEnabled(True)
            self.outilsDockwidget.btn_point.setEnabled(True)

            self.iface.actionPan().trigger()
