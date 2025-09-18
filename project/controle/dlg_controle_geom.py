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
from qgis.PyQt import uic, QtWidgets, QtCore
from qgis.PyQt.QtWidgets import QApplication
from qgis.PyQt.QtCore import Qt, QSize

from .controle_geom.data import ControleGeomData
from .controle_geom.table import ControleGeomTable
from .controle_geom.dlg_etat import EtatDialog
from project.utils.csv import UtilCsv
from config import Config
from project.utils.db import Db
from project.utils.util import Util
from project.utils.maptools import Maptools

oConf = Config()
FORM_CLASS, _ = uic.loadUiType(os.path.join(oConf.getUIDir(), 'controle/dlg_controle_geom.ui'))

class DlgControleGeom(QtWidgets.QDockWidget, FORM_CLASS):
    id_lot_selected = None
    default_selection = None
    
    def __init__(self):
        """Constructor."""
        super(DlgControleGeom, self).__init__(None)
        self.setupUi(self)
        self.conf = Config()
        self.db = Db()
        self.data = ControleGeomData(self.db)
        self.table = ControleGeomTable(self)
        self.map = Maptools()
        self.iface = iface

        self.cmb_lot.view().setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)

        self.setSignal()

    def setSignal(self):
        self.table.setSignal()

        if not self.isBureau():
            Util().setIconButton(self.btn_selection, 'mActionSelectRectangle.png')
            self.btn_selection.clicked.connect(self.onSelectParcelle)

            self.cmb_zone.currentIndexChanged.connect(self.onChangeZone)
            self.cmb_bureau.currentIndexChanged.connect(self.onChangeBureau)

            self.cmb_region.currentIndexChanged.connect(lambda: self.loadEntity("district"))
            self.cmb_district.currentIndexChanged.connect(lambda: self.loadEntity("commune"))
            self.cmb_commune.currentIndexChanged.connect(lambda: self.loadEntity("fokontany"))
            self.cmb_fokontany.currentIndexChanged.connect(lambda: self.loadEntity("hameau"))
            self.cmb_hameau.currentIndexChanged.connect(lambda: self.loadEntity("zoom_only"))

            self.btn_state.clicked.connect(self.openEtat)

        self.cmb_lot.model().dataChanged.connect(self.onChangeLot)

        self.btn_load.clicked.connect(self.loadTable)
        self.btn_reset.clicked.connect(self.resetForm)
        self.btn_export.clicked.connect(self.onExportCsv)
        
        self.checkall_error.clicked.connect(self.checkallError)

    def isBureau(self):
        return self.conf.isBureau()

    def showDialog(self):
        if not self.isBureau():
            self.zone_lot.hide()
            self.zone_admin.hide()

            self.loadZone()
            self.loadBureau()
            self.loadRegion()
        else:
            self.gp_select.setVisible(False)
            self.zone_ctrl.setVisible(False)
            self.cmb_bureau.setVisible(False)
            self.lb_cmb_bureau.setVisible(False)
            self.zone_admin.setVisible(False)
            self.btn_state.setVisible(False)

            codebureau = Util().getCodeBureau(self.db)
            if codebureau:
                self.loadLots(codebureau)

    def closeEvent(self, event):
        self.onSelectParcelle(False)

    def loadZone(self):
        cmb = self.cmb_zone
        cmb.clear()

        data = [{
            "id": "lot",
            "val": "Lot"
        }, {
            "id": "admin",
            "val": "Zone administrative"
        }, {
            "id": "carto",
            "val": "Cartographie affichée"
        }]

        cmb.addItem('', '')
        for i, dt in enumerate(data):
            cmb.addItem(str(dt['val']), str(dt['id']))

        cmb.setCurrentIndex(0)
        
    def loadBureau(self):
        data = self.data.getDataBureau()
        
        cmb = self.cmb_bureau
        cmb.clear()

        cmb.addItem('', '')
        for i, dt in enumerate(data):
            cmb.addItem(str(dt['val']), str(dt['id']))

        cmb.setCurrentIndex(0)

    def loadRegion(self):
        data = self.data.getDataRegion()

        cmb = self.cmb_region
        cmb.clear()

        cmb.addItem('', '')
        for i, dt in enumerate(data):
            cmb.addItem(str(dt['val']), dt)

        cmb.setCurrentIndex(0)
    
    def getValueCombo(self, cmb):
        return cmb.itemData(cmb.currentIndex())

    def onChangeZone(self):
        zone = self.getValueCombo(self.cmb_zone)

        # remove filter if selected lot exist
        if len(self.getLotSelected()) > 0:
            self.map.removeFilters()

        if zone == "lot":
            self.zone_lot.show()
            self.zone_admin.hide()
            self.cmb_bureau.setCurrentIndex(0)
        elif zone == "admin":
            self.zone_lot.hide()
            self.zone_admin.show()
            self.cmb_region.setCurrentIndex(0)
        else:
            self.zone_lot.hide()
            self.zone_admin.hide()
        
    def onChangeBureau(self):
        idbureau = self.getValueCombo(self.cmb_bureau)
        self.loadLots(idbureau)

    def onChangeLot(self):        
        self.id_lot_selected = self.getLotSelected()
        if len(self.id_lot_selected) > 0:
            self.map.openLot(self.id_lot_selected)

    def loadLots(self, id_bureau=None):
        data = self.data.getDataLot(id_bureau)

        cmb = self.getCmbLot()
        cmb.blockSignals(True)
        cmb.clear()

        for i, dt in enumerate(data):
            cmb.addItem(str(dt['val']), str(dt['id']))

        cmb.blockSignals(False)

    def loadEntity(self, entity):
        if entity == "district":
            data_entity = self.getValueCombo(self.cmb_region)
            cmb = self.cmb_district
        elif entity == "commune":
            data_entity = self.getValueCombo(self.cmb_district)
            cmb = self.cmb_commune
        elif entity == "fokontany":
            data_entity = self.getValueCombo(self.cmb_commune)
            cmb = self.cmb_fokontany
        elif entity == "hameau":
            data_entity = self.getValueCombo(self.cmb_fokontany)
            cmb = self.cmb_hameau
        else:
            data_entity = self.getValueCombo(self.cmb_hameau)
            cmb = None

        if cmb is not None:
            data = self.data.getDataEntity(data_entity)

            cmb.clear()
            cmb.addItem('', '')
            for i, dt in enumerate(data):
                cmb.addItem(str(dt['val']), dt)

            cmb.setCurrentIndex(0)

        self.zoomToGeom(data_entity)

    def zoomToGeom(self, data):
        if data and data["geom"]:
            self.data.zoomGeomPg(data["geom"])

    def getCmbLot(self):
        return self.cmb_lot

    def getLotSelected(self):
        return self.getCmbLot().checkedItemsData()

    def onSelectParcelle(self, state):
        lpacelle = self.data.getLayerParcelle()
        if not lpacelle:
            return

        self.iface.setActiveLayer(lpacelle)
        if state:
            self.iface.actionSelectRectangle().trigger()
        else:
            lpacelle.removeSelection()
            self.iface.actionPan().trigger()

            # try to disconnect signal if exist
            try:
                lpacelle.selectionChanged.disconnect(self.selectParcelle)
            except:
                pass
            return

        lpacelle.selectionChanged.connect(self.selectParcelle)

    def setDefaultSelection(self, selection):
        self.default_selection = selection

    def getDefaultSelection(self):
        return self.default_selection

    def selectParcelle(self, sel):
        if len(sel) > 0:
            data = []
            lpacelle = self.data.getLayerParcelle()
            for feat in lpacelle.selectedFeatures():
                id_parcelle = feat.attribute('id')
                data.append({
                    "is_checked": False,
                    "identifiant": id_parcelle,
                    "type_erreur": "N/A",
                    "etat": self.data.getEtatParcelle(id_parcelle),
                    "table": "parcelle",
                    "geom": feat.geometry()
                })

            if self.getDefaultSelection() == "selection":
                data = self.data.mergeUniqList(self.table.getData(), data)
            self.table.load(data)

            self.setDefaultSelection("selection")

    def getTypeError(self):
        return {
            "is_error": (self.parcelle_geom.isChecked() or self.parcelle_croise.isChecked() or
                         self.parcelle_superpose_parcelle.isChecked() or self.parcelle_superpose_autre.isChecked() or
                         self.parcelle_superficie.isChecked() or self.parcelle_lot.isChecked() or
                         self.parcelle_za.isChecked() or self.point_geom.isChecked() or self.voisin_geom.isChecked()),
            "parcelle_geom": self.parcelle_geom.isChecked(),
            "parcelle_croise": self.parcelle_croise.isChecked(),
            "parcelle_superpose_parcelle": self.parcelle_superpose_parcelle.isChecked(),
            "parcelle_superpose_autre": self.parcelle_superpose_autre.isChecked(),
            "parcelle_superficie": self.parcelle_superficie.isChecked(),
            "parcelle_lot": self.parcelle_lot.isChecked(),
            "parcelle_za": self.parcelle_za.isChecked(),
            "point_geom": self.point_geom.isChecked(),
            "voisin_geom": self.voisin_geom.isChecked()
        }

    def loadTable(self):
        if self.isBureau():
            params = {
                "zone": "lot",
                "error": self.getTypeError()
            }

            id_lots = self.getLotSelected()
            if len(id_lots) == 0:
                QtWidgets.QMessageBox.warning(None,
                                              "Erreur", "Veuillez choisir un ou plusieurs lots.",
                                              QtWidgets.QMessageBox.Ok)
                return

            params["level"] = "lot"
            params["id_lots"] = id_lots

            if not params["error"]["is_error"]:
                QtWidgets.QMessageBox.warning(None,
                                              "Erreur", "Veuillez choisir au moins un type d'erreurs.",
                                              QtWidgets.QMessageBox.Ok)
                return

            QApplication.setOverrideCursor(Qt.WaitCursor)
        else:
            zone = self.getValueCombo(self.cmb_zone)
            params = {"zone": zone}
            if not zone:
                QtWidgets.QMessageBox.warning(None,
                                              "Erreur", "Veuillez choisir une zone de localisation.",
                                              QtWidgets.QMessageBox.Ok)
                return
            elif zone == "lot":
                id_lots = self.getLotSelected()
                if len(id_lots) == 0:
                    QtWidgets.QMessageBox.warning(None,
                                                  "Erreur", "Veuillez choisir un ou plusieurs lots.",
                                                  QtWidgets.QMessageBox.Ok)
                    return

                QApplication.setOverrideCursor(Qt.WaitCursor)

                params["level"] = "lot"
                params["id_lots"] = id_lots
            elif zone == "admin":
                region = self.getValueCombo(self.cmb_region)
                district = self.getValueCombo(self.cmb_district)
                commune = self.getValueCombo(self.cmb_commune)
                fokontany = self.getValueCombo(self.cmb_fokontany)
                hameau = self.getValueCombo(self.cmb_hameau)

                if not district:
                    QtWidgets.QMessageBox.warning(None,
                                                  "Erreur", "Veuillez choisir au moins le district.",
                                                  QtWidgets.QMessageBox.Ok)
                    return

                QApplication.setOverrideCursor(Qt.WaitCursor)

                # level = self.conf.getFieldRegion()
                # value = region["id"]
                # if district:
                level = self.conf.getFieldDistrict()
                entity = "district"
                value = district["id"]

                if commune:
                    level = self.conf.getFieldCommune()
                    entity = "commune"
                    value = commune["id"]

                if fokontany:
                    level = self.conf.getFieldFokontany()
                    entity = "fokontany"
                    value = fokontany["id"]

                if hameau:
                    level = self.conf.getFieldHameau()
                    entity = "hameau"
                    value = hameau["id"]

                params["level"] = level
                params["type_entity"] = entity
                params["id_entity"] = value
            else:
                QApplication.setOverrideCursor(Qt.WaitCursor)
                params["level"] = "carto"

            params["error"] = self.getTypeError()

        data = self.data.getDataTable(params)
        self.table.load(data)

        self.setDefaultSelection("localisation")

        QApplication.restoreOverrideCursor()
        
    def onExportCsv(self):
        data = self.table.getDataCsv()
        
        if not data:
            return
            
        pathCsv = QtWidgets.QFileDialog.getSaveFileName(self, "Export CSV", "", "Fichier CSV (*.csv)")[0]
        
        if not pathCsv:
            return
            
        if os.path.exists(pathCsv):
            os.remove(pathCsv)
            
        oCsv = UtilCsv(pathCsv)
        
        if oCsv.addData(data):
            QtWidgets.QMessageBox.information(None,
                                              "Information", "Export csv effectué avec succès", 
                                              QtWidgets.QMessageBox.Ok)
        else:
            QtWidgets.QMessageBox.warning(None,
                                          "Erreur", "Erreur inattendue. Veuillez contacter l'administrateur.", 
                                          QtWidgets.QMessageBox.Ok)

    def resetForm(self):
        if not self.isBureau():
            self.btn_selection.setChecked(False)
            self.onSelectParcelle(False)

            self.cmb_zone.setCurrentIndex(0)
        else:
            self.map.removeFilters()

        self.loadLots()
        self.parcelle_geom.setChecked(False)
        self.parcelle_croise.setChecked(False)
        self.parcelle_superpose_parcelle.setChecked(False)
        self.parcelle_superpose_autre.setChecked(False)
        self.parcelle_superficie.setChecked(False)
        self.parcelle_lot.setChecked(False)
        self.parcelle_za.setChecked(False)
        self.point_geom.setChecked(False)
        self.voisin_geom.setChecked(False)

        self.table.resetTable()

    def openEtat(self):
        data = self.table.getData(only_selection=True)
        if len(data) == 0:
            QtWidgets.QMessageBox.warning(self, "Erreur",
                                "Veuillez sélectionner au moins une parcelle dans la liste!",
                                QtWidgets.QMessageBox.Ok)
            return

        EtatDialog(self).showDialog(data)
        
    def checkallError(self, checked):
        self.parcelle_geom.setChecked(checked)
        self.parcelle_croise.setChecked(checked)
        self.parcelle_superpose_parcelle.setChecked(checked)
        self.parcelle_superpose_autre.setChecked(checked)
        self.parcelle_superficie.setChecked(checked)
        self.parcelle_lot.setChecked(checked)
        self.parcelle_za.setChecked(checked)
        self.point_geom.setChecked(checked)
        self.voisin_geom.setChecked(checked)
        