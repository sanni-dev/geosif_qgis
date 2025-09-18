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

class LiasseFilter:
    def __init__(self, parent=None):
        self.parent = parent
        self.db = parent.db

    def setSignal(self):
        pass

    def initParams(self, reset=False):
        self.initComboLiasse()

    def initComboLiasse(self):
        cmb = self.parent.cmb_liasse
        cmb.clear()
        cmb.addItem('', '')
        data = self.db.getListLiasse()
        if data:
            for dt in data:
                cmb.addItem(dt['description'], dt['id'])

        cmb.setCurrentIndex(0)