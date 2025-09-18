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

from project.parametre.parametre_dialog import ParametreDialog

from .controlonexport.mapreader import MapReader
from .controlonexport.parcelle_sans_geom import ControleParcelleSansGeom
from .controlonexport.formulaire_sans_parcelle import ControleFormulaireSansParcelle
from .controlonexport.parcelle_sans_formulaire import ControleParcelleSansFormulaire
from .controlonexport.identifiant_doublon import ControleIdentifiantDoublon
from .controlonexport.identifiant_incoherent import ControleIdentifiantIncoherent
from .controlonexport.identifiant_manquant import ControleIdentifiantManquant
from .controlonexport.parcelle_croise import ControleParcelleCroise
from .controlonexport.point_sans_geom import ControlePointSansGeom
from .controlonexport.voisin_sans_geom import ControleVoisinSansGeom
from .controlonexport.recouvrement_parc_zone_exclu import ControleRecouvrementParcelleZoneExclu
from .controlonexport.recouvrement_parcelle import ControleRecouvrementParcelle
from .controlonexport.parcelle_sortant_lot import ControleParcelleSortantLot
from .controlonexport.parcelle_liasse_incomplete import ControleLiasseIncomplete


from project.utils.db import Db

class ControlOnExportAT:
    idlot = None
    def __init__(self):
        self.db = Db()
        self.initListError()

    def setIdLot(self, idlot):
        self.idlot = idlot

    def getIdLot(self):
        return self.idlot

    def initListError(self):
        oParametreDialog = ParametreDialog()
        self.lstError = oParametreDialog.getListError()

    def getListError(self):
        return self.lstError

    def isExistError(self):
        bExistErrorBloquant = False
        bExistErrorAvertissement = False

        qgsLayers = self.getQgsLayers()

        for error in self.getListError():
            bExist = self.switch_exist(error['code'], qgsLayers)

            self.showLog("result controle bExist")
            self.showLog(bExist)

            if not bExist:
                continue

            if error['bloquante']:
                bExistErrorBloquant = True
            else:
                bExistErrorAvertissement = True

        return (bExistErrorBloquant, bExistErrorAvertissement)

    def launch(self):
        lstErrorBloquant = []
        lstErrorAvertissement = []

        qgsLayers = self.getQgsLayers()
        for error in self.getListError():
            lstError = self.switch_error(error['code'], qgsLayers)
            if not lstError:
                continue

            dctError = {
                'error': error['libelle'],
                'list_error': lstError
            }

            if error['bloquante']:
                lstErrorBloquant.append(dctError)
            else:
                lstErrorAvertissement.append(dctError)

        return (lstErrorBloquant, lstErrorAvertissement)

    def switchObject(self, code, qgsLayers):
        switcher = {
            'parc_sans_form': ControleParcelleSansFormulaire(qgsLayers),
            'parc_sans_geom': ControleParcelleSansGeom(qgsLayers),
            'parc_croi': ControleParcelleCroise(qgsLayers),
            'pt_sans_geoms': ControlePointSansGeom(qgsLayers),
            'voisin_sans_geom': ControleVoisinSansGeom(qgsLayers),
            'form_sans_parc': ControleFormulaireSansParcelle(qgsLayers),
            'id_inc_parc_form': ControleIdentifiantIncoherent(self.db),
            'dbl_id_parc_form': ControleIdentifiantDoublon(self.db),
            'id_manq': ControleIdentifiantManquant(self.db),
            'rec_parc_avec_zn_exclu': ControleRecouvrementParcelleZoneExclu(qgsLayers),
            'rec_parc_avc_autre': ControleRecouvrementParcelle(qgsLayers),
            'parc_sortant_lot': ControleParcelleSortantLot(self.db),
            'parc_liasse_incomplete': ControleLiasseIncomplete(self.db)
        }
        return switcher.get(code, None)

    def switch_error(self, code, qgsLayers):
        oObject = self.switchObject(code, qgsLayers)
        if oObject is None:
            return False

        method = getattr(oObject, 'setIdLot', None)

        if callable(method):
            method(self.getIdLot())

        return oObject.get()

    def switch_exist(self, code, qgsLayers):

        self.showLog("testing %s " % code)

        oObject = self.switchObject(code, qgsLayers)
        if oObject is None:
            return False

        method = getattr(oObject, 'setIdLot', None)

        if callable(method):
            method(self.getIdLot())

        return oObject.isExist()

    def getQgsLayers(self):
        oMapReader = MapReader()
        return oMapReader.getVectorLayers()

    def showLog(self, msg):
        print(msg)



