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

from ..intervallemanquant import IntervalleManquant
class DataManquant :
    idlot = None
    # typeError c'est le type d'erreur à detecter
    # (incoherence identifiant = incoherent, doublon = doublon, numero manquant = manquant)
    def __init__(self, db):
        self.db = db
        self.data = []
        self.dataCsv = []
        self.dataError = []

    def setUseSourceOrg(self, bUse=False):
        self.usesourceOgr = bUse

    def setSourceOgr(self, sourceOgr):
        self.sourceOgr = sourceOgr

    # idlot is a list data now
    def setIdLot(self, idlot):
        self.idlot = idlot

    def getIdLot(self):
        return self.idlot

    def setIdLotCurrent(self, idlotcurrent):
        self.idlotcurrent = idlotcurrent

    def getIdLotCurrent(self):
        return self.idlotcurrent

    # doit retourner un tableau, si erreur on retourne []
    def getData(self, bReturnExist=False):
        for idlot in self.idlot:
            self.setIdLotCurrent(idlot)
            aForm = self.getCodeFormulaire()
            if len(aForm) == 0:
                if bReturnExist:
                    return False
                else:
                    return self.data

            if bReturnExist:
                return True

            oIntervalle = IntervalleManquant(aForm)
            aIntervalle = oIntervalle.generate()

            for intervalle in aIntervalle :
                self.addFormulaireToError(intervalle)

        return self.data

    def getCodeFormulaire(self):
        sql = self.buildSql()
        res = self.db.selectAsArray(sql)

        if res == False or len(res) == 0:
            return []

        aForm = []
        for data in res:
            aForm.append(int(data["value"]))
        return aForm

    def buildSql(self):
        sql = """
            SELECT id_parcelle, substr(id_parcelle, 10, 5)::integer as value from kobo_form_data 
            where id_parcelle in (
                select id_parcelle from public.lot_parcelle where id_lot = '%s'
                and length(id_parcelle) = 14
            )
            ORDER BY value ASC
        """ % self.getIdLotCurrent()
        return sql

    def addFormulaireToError(self, code):
        self.data.append({
            "parcelle": "",
            "formulaire": code,
            "surface": "",
            "conflit": "",
            "id": "",
            "zoombox": None
        })

        self.dataCsv.append({
            "Numero manquant": code
        })

        self.dataError.append({
            "entite": "formulaire",
            "Numero manquant": code
        })

    def getDataError(self):
        return self.dataError


    def getDataCsv(self):
        return self.dataCsv

    def getNameCsv(self):
        return "formulaire_manquant.csv"

    def isExist(self):
        return self.getData(True)
