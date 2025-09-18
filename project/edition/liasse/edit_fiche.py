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

from .edit_fiche_db import EditFicheDb
from .fiche_dialog import FicheDialog

from PyQt5.QtWidgets import QMessageBox

class EditFicheLiasse:
    def __init__(self, outilsDockwidget=None):
        self.outilsDockwidget = outilsDockwidget
        self.db = EditFicheDb()

    def setSignal(self):
        self.outilsDockwidget.btn_bundle.clicked.connect(self.openFicheEdit)        

    def openFicheEdit(self):
        res = self.db.getLiasseMultiParcelle()
        if res == False :
            QMessageBox.information(None, "Information", "Aucune donnée liasse multiparcelles!", QMessageBox.Ok)
        else :
            self.win_fiche = FicheDialog()
            self.win_fiche.setWindowTitle("Edition de la liasse")
            
            liasse_config = self.db.getLiasseConfig()
            statut_liasse = self.db.getLiasseStatut()

            self.win_fiche.setLiasseConfig(liasse_config)
            self.win_fiche.setLiasseStatut(statut_liasse)
            self.win_fiche.showDialog()
