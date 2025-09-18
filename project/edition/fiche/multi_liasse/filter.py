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

class Filter:
    def __init__(self, parent=None):
        self.parent = parent
        self.db = parent.db

    def setSignal(self):
        self.parent.btn_filter_apply.clicked.connect(self.applyFilter)
        self.parent.btn_filter_reset.clicked.connect(self.resetFilter)

    def initParams(self, reset=False):
        self.initCmbReference()
        self.initCmbLot()

        self.parent.le_filter_pid.clear()

        if reset:
            self.applyFilter()

    def initCmbReference(self):
        cmb = self.parent.cmb_filter_reference
        cmb.clear()
        cmb.addItem('', '')

        data = self.db.getListReference()
        for dt in data:
            cmb.addItem(dt['libelle'], dt['id'])

        cmb.setCurrentIndex(0)

    def initCmbLot(self):
        cmb = self.parent.cmb_filter_lot
        cmb.clear()
        cmb.addItem('', '')

        data = self.db.getListLot()
        for dt in data:
            cmb.addItem(dt['libelle'], dt['id'])

        cmb.setCurrentIndex(0)

    def applyFilter(self):
        data = self.getFilter()

        self.parent.tables.reloadPDispo(data)

    def resetFilter(self):
        self.initParams(reset=True)

    def getFilter(self):
        data = {}

        reference = self.getCmbValue(self.parent.cmb_filter_reference)
        if reference:
            data["l.id_reference"] = {
                "operand": "=",
                "value": "'%s'" % reference
            }

        lot = self.getCmbValue(self.parent.cmb_filter_lot)
        if lot:
            data["l.id"] = {
                "operand": "=",
                "value": "'%s'" % lot
            }

        parcelle = self.parent.le_filter_pid.text()
        if parcelle:
            data["p.id"] = {
                "operand": "like",
                "value": self.db.asString("%"+str(parcelle)+"%")
            }

        return data

    def getCmbValue(self, cmb):
        return cmb.itemData(cmb.currentIndex())