# -*- coding: utf-8 -*-
""""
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
from qgis.PyQt.QtCore import Qt

from .dlg_parc_form import DlgParcForm
from .dlg_form_parc import DlgFormParc
from .dlg_identifiant import DlgIdentifiant
from .dlg_erreur_geom import DlgErreurGeom
from .dlg_erreur_liasse import DlgErreurLiasse
from .dlg_superficie_elevee import DlgSuperficieElevee
from .dlg_parc_recouv import DlgParcRecouv
from .dlg_parc_lot import DlgParcLot
from .dlg_controle_geom import DlgControleGeom
from project.utils.util import Util
from qgis.utils import iface

class ControleDialog:
    dlg_parc_form = None
    dlg_form_parc = None
    dlg_identifiant = None
    dlg_parc_lot = None
    dlg_parc_recouv = None
    dlg_erreur_geom = None
    current_dlg = None

    dlg_width = 440
    dlg_height = 500

    def __init__(self):
        self.iface = iface

    def showDialog(self, source):
        self.closeDialog()
        if source == "parc_form":
            self.dlg_parc_form = DlgParcForm()
            self.current_dlg = self.dlg_parc_form
        elif source == "form_parc":
            self.dlg_form_parc = DlgFormParc()
            self.current_dlg = self.dlg_form_parc
        elif source == "identifiant":
            self.dlg_identifiant = DlgIdentifiant()
            self.current_dlg = self.dlg_identifiant
        elif source == "parc_lot":
            self.dlg_parc_lot = DlgParcLot()
            self.current_dlg = self.dlg_parc_lot
        elif source == "parc_recouv":
            self.dlg_parc_recouv = DlgParcRecouv()
            self.current_dlg = self.dlg_parc_recouv
        elif source == "erreur_geom":
            self.dlg_erreur_geom = DlgErreurGeom()
            self.current_dlg = self.dlg_erreur_geom
        elif source == "erreur_liasse":
            self.dlg_erreur_liasse = DlgErreurLiasse()
            self.current_dlg = self.dlg_erreur_liasse
        elif source == "superficie_elevee":
            self.dlg_superficie_elevee = DlgSuperficieElevee()
            self.current_dlg = self.dlg_superficie_elevee
        elif source == "controle_geom":
            self.dlg_ctrl_geom = DlgControleGeom()
            self.current_dlg = self.dlg_ctrl_geom

        if self.current_dlg is None:
            return False
        else:
            print("no dlg")

        self.current_dlg.setObjectName('geosifDockTopControle')
        self.iface.addDockWidget(Qt.TopDockWidgetArea, self.current_dlg)
        self.current_dlg.setFloating(True)
        geometry = self.current_dlg.geometry()

        x = geometry.x() + round(self.iface.mainWindow().width() / 2) - self.dlg_width
        if source == "controle_geom":
            y = 150
        else:
            y = round(self.iface.mainWindow().height() / 2) - round(self.dlg_height / 2)
        self.current_dlg.setGeometry(x, y, self.dlg_width, self.dlg_height)

        self.current_dlg.showDialog()

        self.current_dlg.closeEvent = self.closeDockWdg

    def closeDockWdg(self, event):
        Util().deleteHighlight()

    def closeDialog(self):
        if self.dlg_parc_form:
            self.dlg_parc_form.close()
            self.dlg_parc_form = None
        if self.dlg_form_parc:
            pass
        if self.dlg_identifiant:
            self.dlg_identifiant.close()
            self.dlg_identifiant = None
        if self.dlg_parc_lot:
            pass
        if self.dlg_parc_recouv:
            pass
        if self.dlg_erreur_geom:
            self.dlg_erreur_geom.close()
            self.dlg_erreur_geom = None