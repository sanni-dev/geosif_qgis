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
from project.utils.db import Db
from project.utils.maptools import Maptools
from config import Config


class FormulaireParcelleData:
    parc_layer = "parcelle"

    def __init__(self):
        self.config = Config()
        self.db = Db()

    def openLot(self, id_lot):
        Maptools().openLot(id_lot)

    def get(self, player=None, to_csv=False):
        # ids_parcelle = self.getIdsParcelle(player)

        if to_csv:
            fields = 'd.id as "Identifiant formulaire"'
        else:
            fields = 'd.id, d.value as "formulaire", d.id_string'

        sql = """
            SELECT DISTINCT {}
            FROM (
                SELECT 
                    DISTINCT ON (li.id) li.id, d.value, lx.id_string
                FROM kobo_form_data li
                JOIN json_each_text(li.json) d ON true
                INNER join kobo_form_empty lx on lx.id=li.kobo_form_empty_id
                WHERE li.json->>'{}' is not null and d.key = '{}'
                AND (lower(lx.title) LIKE lower('%{}%') OR lower(lx.title) LIKE lower('%{}%'))
                AND d.value NOT IN (
                    select
						distinct id
					from parcelle p
					inner join lot_parcelle lp on lp.id_parcelle=p.id
                ) AND d.value <> ''
                ORDER BY li.id, d.key
            )d ORDER BY d.id
        """.format(
            fields, self.config.getKoboFieldParID(), self.config.getKoboFieldParID(),
            self.config.getKoboPVRCName(), self.config.getKoboOppositionName()
        )

        sql_txt = """
            SELECT DISTINCT {}
            FROM (
                SELECT 
                    DISTINCT ON (li.id) li.id, d.value, lx.id_string
                FROM kobo_form_data li
                JOIN json_each_text(li.json) d ON true
                INNER join kobo_form_empty lx on lx.id=li.kobo_form_empty_id
                WHERE li.json->>'{}' is null and d.key = '{}'
                AND (lower(lx.title) LIKE lower('%{}%') OR lower(lx.title) LIKE lower('%{}%'))
                AND d.value NOT IN (
                    select
						distinct id
					from parcelle p
					inner join lot_parcelle lp on lp.id_parcelle=p.id
                ) AND d.value <> ''
                ORDER BY li.id, d.key
            )d ORDER BY d.id
        """.format(
            fields, self.config.getKoboFieldParID(), self.config.getKoboFieldParIDTxt(),
            self.config.getKoboPVRCName(), self.config.getKoboOppositionName()
        )

        res = self.db.selectAsArray(sql)

        if len(res) == 0:
             return self.getFormNoIdent(self.db.selectAsArray(sql_txt), to_csv)
        else:
            return self.getFormNoIdent(self.db.selectAsArray(sql), to_csv)

    def getIdsParcelle(self, player):
        player = self.getLayerParcelle() if not player else player

        data = []
        for feat in player.getFeatures():
            data.append(feat.attribute('id'))

        return data

    def getFormNoIdent(self, res, to_csv):
        if to_csv:
            fields = 'li.id as "Identifiant formulaire"'
        else:
            fields = 'li.id, null::text as "formulaire", lx.id_string'

        sql = """
            select 
                {}
            from kobo_form_data li
            INNER join kobo_form_empty lx on lx.id=li.kobo_form_empty_id
            where (lower(lx.title) LIKE lower('%{}%') OR lower(lx.title) LIKE lower('%{}%'))
            and li.json->>'{}' is null and li.json->>'{}' is null
        """.format(fields, self.config.getKoboPVRCName(), self.config.getKoboOppositionName(),
                   self.config.getKoboFieldParID(), self.config.getKoboFieldParIDTxt()
                   )

        return res + self.db.selectAsArray(sql)

    def getLayerParcelle(self):
        return Maptools().getLayerFromTable(self.parc_layer)

    def deleteForm(self, lstIds):
        sql = """ 
            DELETE FROM kobo_doc_attachment WHERE kobo_form_data_id IN ('{0}') ;
            DELETE FROM kobo_form_data WHERE id IN ('{0}');
        """.format(
            "', '".join(lstIds)
        )

        return self.db.query(sql)
