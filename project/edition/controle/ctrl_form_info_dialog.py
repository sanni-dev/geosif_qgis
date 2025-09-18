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

from qgis.utils import iface
from PyQt5 import uic
from qgis.core import QgsGeometry
from PyQt5.QtWidgets import QDialog, QMessageBox

from .ctrl_form_db import ControleFormDb
from project.utils.maptools import Maptools

pluginPath = os.path.split(os.path.dirname(__file__))[0]
FORM_CLASS, _ = uic.loadUiType(os.path.join(
    pluginPath, '..', '..', 'ui', 'edition', 'liasse', 'controle', 'ctrl_form_info_dialog.ui'))


class ControleLayerInfoForm(QDialog, FORM_CLASS):

    def __init__(self, map_point):
        """Constructor."""
        super(ControleLayerInfoForm, self).__init__(None)
        # Set up the user interface from Designer.
        # After setupUI you can access any designer object by doing
        # self.<objectname>, and you can use autoconnect slots - see
        # http://qt-project.org/doc/qt-4.8/designer-using-a-ui-file.html
        # #widgets-and-dialogs-with-auto-connect
        self.setupUi(self)
        self.map_point = map_point

        self.db = ControleFormDb()
        self.mapTools = Maptools()
        self.setSignal()

    def setSignal(self):
        self.btn_ctrl_annuler.clicked.connect(self.close)
        self.btn_ctrl_valider.clicked.connect(self.onAddInfoControle)
        self.btn_delete_point.clicked.connect(self.onDeletePointControle)

    def showDialog(self):
        self.show()

    def onAddInfoControle(self):
        id_parcelle = self.ctrl_id_parcelle.text()
        type_erreur = self.ctrl_type_erreur.currentText()
        observation = self.ctrl_observation.text()
        id_point_controle = self.ctrl_id_point_controle.text()

        if self.ctrl_observation.text().strip() != '':
            if id_point_controle:
                insert = self.db.update_point_controle(
                    id_parcelle, type_erreur, observation, id_point_controle)
            else:
                geom = QgsGeometry.fromPointXY(self.map_point)
                insert = self.db.insert_to_point_controle(
                    id_parcelle, type_erreur, geom, observation)

                if insert == None:
                    return False

                layer = self.mapTools.getLayerFromTable('point_controle')
                layer.triggerRepaint()

            if insert:
                self.close()
            else:
                QMessageBox.warning(
                    self, "Error", "Une erreur est survenue lors de l\'enregistrement des données")
        else:
            QMessageBox.warning(
                self, "Error", "Veuillez remplir le champ obligatoire!")

    def onDeletePointControle(self):
        id_point_controle = self.ctrl_id_point_controle.text()

        reply = QMessageBox.question(None, 'Confirmation',
                                           "Voulez-vous vraiment supprimer ce point de contrôle ?",
                                           QMessageBox.Yes | QMessageBox.No, QMessageBox.No)

        if reply == QMessageBox.Yes:
            delete = self.db.delete_point_controle(id_point_controle)

            if delete:
                iface.mapCanvas().refreshAllLayers()
                self.close()
            else:
                QMessageBox.warning(
                    self, "Error", "Une erreur est survenue lors de la suppression des données")
