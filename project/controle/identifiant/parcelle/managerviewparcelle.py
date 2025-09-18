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

class ManagerViewParcelle :
    def __init__(self, table):
        self.table = table

    def manageView(self, typeError):
        if typeError == "incoherent":
            self.table.showColumn(0)
            self.table.hideColumn(1)
            self.table.hideColumn(2)
            self.table.showColumn(3)
            self.table.setColumnWidth(3, 50)

        elif typeError == "doublon":
            self.table.showColumn(0)
            self.table.hideColumn(1)
            self.table.hideColumn(2)
            self.table.hideColumn(3)
            self.table.hideColumn(4)
            self.table.showColumn(5)
        elif typeError == "manquant":
            self.table.showColumn(0)
            self.table.setColumnWidth(0, 370)
            self.table.hideColumn(1)
            self.table.hideColumn(2)
            self.table.hideColumn(3)
        return True

