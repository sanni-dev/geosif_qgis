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
from PyQt5.QtWidgets import QMessageBox, QApplication
from PyQt5.QtCore import Qt

from project.transfert.map.mapreader import MapReader
from .edit_fiche_db import EditFicheDb
from .info_point_tool import infoPointTool
from .fiche_dialog import FicheDialog
from config import Config


class EditFiche:
    def __init__(self, outilsDockwidget=None):
        self.outilsDockwidget = outilsDockwidget

        self.map_reader = MapReader()
        self.iface = iface
        self.db = EditFicheDb()

        if self.outilsDockwidget:
            self.initCmbLayerEdit()

    def setSignal(self):
        self.outilsDockwidget.cmb_layer_sheet.currentIndexChanged.connect(self.layeEditChanged)
        self.outilsDockwidget.btn_sheet_edit.clicked.connect(self.getLayerEdit)

    def initCmbLayerEdit(self):
        cmb = self.outilsDockwidget.cmb_layer_sheet
        cmb.clear()
        cmb.addItem('', '')

        data = self.db.getDataTableSys()
        for dt in data:
            layer = self.map_reader.getLayerFromTable(dt['sys_tablename'])
            if layer:
                cmb.addItem(layer.name(), layer)

        cmb.setCurrentIndex(0)

    def getCmbLayerEdit(self):
        cmb = self.outilsDockwidget.cmb_layer_sheet

        return cmb.itemData(cmb.currentIndex())

    def getLayerEdit(self, checked):
        if checked:
            active_layer = self.getCmbLayerEdit()

            if not active_layer:
                QMessageBox.warning(None, "Erreur",
                                    'Veuillez choisir la couche à éditer dans la liste.',
                                    QMessageBox.Ok)

                self.outilsDockwidget.btn_sheet_edit.setChecked(False)
                return

            table = self.map_reader.getTableFromLayer(active_layer)

            tool = infoPointTool(self.iface.mapCanvas(), self.outilsDockwidget.btn_sheet_edit, self.openFicheEdit, [active_layer], table)
            self.iface.mapCanvas().setMapTool(tool)
            QApplication.setOverrideCursor(Qt.ArrowCursor)
            # fix when recall, btn must set to checked
            self.outilsDockwidget.btn_sheet_edit.setChecked(True)
        else:
            self.iface.actionPan().trigger()

    def layeEditChanged(self):
        layer = self.getCmbLayerEdit()

        if layer and self.outilsDockwidget.btn_sheet_edit.isChecked():
            self.getLayerEdit(True)
        elif not layer and self.outilsDockwidget.btn_sheet_edit.isChecked():
            self.iface.actionPan().trigger()

    def openFicheEdit(self, id_object, table):
        table = table.split(".")[-1]
        if not id_object:
            return

        self.win_fiche = FicheDialog(callback=self.saveFiche)
        self.win_fiche.setWindowTitle("Edition de la fiche %s #%s" % (table, id_object))

        data_form = self.db.getSheetForm(table)
        data_sheet = self.db.getSheetData(table, id_object)
        liasse_config = self.db.getLiasseConfig()
        data_liasse = self.db.getLiasseData(table, id_object)
        statut_liasse = self.db.getLiasseStatut()

        self.win_fiche.manageUi(table)

        self.win_fiche.setDataform(data_form)
        self.win_fiche.setDataSheet(data_sheet)
        self.win_fiche.setLiasseConfig(liasse_config)
        self.win_fiche.setLiasseData(data_liasse)
        self.win_fiche.setLiasseStatut(statut_liasse)

        if table == 'parcelle':
            self.win_fiche.setIdParcelle(id_object)

        self.win_fiche.showDialog()

    def saveFiche(self, data_form):
        data = {
            "table": data_form['table'],
            "id_obj": data_form['id_obj'],
            "json_value": {},
            "user_name": self.getUserName(),
            "action": "update",
        }
        for dt in data_form['data']:
            if dt['field_name'] == "id_parcelle":
                data['id_parcelle'] = dt['value']
            else:
                data['json_value'][dt['field_name']] = dt['value']

        data_liasse = {}
        if data_form['table'] == "parcelle" and "data_liasse" in data_form.keys() and len(data_form['data_liasse']) > 0:
            data_liasse["table"] = data_form['table']
            data_liasse["id_obj"] = data_form['id_obj']
            data_liasse["data"] = data_form['data_liasse']

        if self.db.saveFiche(data, data_liasse):
            self.win_fiche.close()
        else:
            QMessageBox.warning(None, "Erreur",
                                "Erreur inattendue. Veuillez contacter un responsable.",
                                QMessageBox.Ok)
            return

    def getUserName(self):
        user_name = Config().getUserName()
        if not user_name:
            user_name = "user mode dev"
        return user_name