# -*- coding: utf-8 -*-
"""
/***************************************************************************
 connexionDialog
                                 A QGIS plugin
 sig94
                             -------------------
        begin                : 2017-05-16
        git sha              : $Format:%H$
        copyright            : (C) 2017 by geofit
        email                : g.davoine@geofit.fr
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

class EnvoieTerrainData:
    def __init__(self, config):
        self.db = Db()
        self.config = config

    def setIdBureau(self, id):
        self.idBureau = id

    def getIdBureau(self):
        return self.idBureau

    def getDataPDispo(self, params, is_all=False):
        sql = """
            select 
                distinct l.id, l.nom as libelle
            from lot l
            where l.id like '{}%'
        """.format(self.getIdBureau())

        if "not_in" in params.keys() and len(params['not_in']) > 0:
            sql += " and l.id not in ('%s')" % "', '".join(params['not_in'])

        sql += " order by libelle asc"

        sql_total = "SELECT count(*) as ct FROM (%s) as tbl" % sql
        total = self.db.fetchRow(sql_total)

        if "limit" in params.keys() and not is_all:
            sql += " LIMIT %s " % params["limit"]

        if "start" in params.keys() and not is_all:
            sql += " OFFSET %s " % params["start"]

        res = {
            "data": self.db.selectAsArray(sql),
            "total": int(total[0])
        }

        return res


    def getDataLotFromBureau(self, codebureau):
        if codebureau is None or not codebureau:
            return False

        if len(codebureau) != 5:
            return False

        sql = """
            SELECT id, nom as val 
            FROM lot WHERE id like '{0}%'
        """.format(codebureau)

        result = self.db.selectAsArray(sql)
        if not result or len(result) == 0:
            return False

        return result

    def getCode(self):
        sql = """
            SELECT code FROM public.sys_code LIMIT 1  
        """

        result = self.db.selectAsArray(sql)
        if not result or len(result) == 0:
            return False

        return result[0]["code"]

    def getDataBureau(self):

        codeantenne = self.getCode()

        if not codeantenne:
            return False

        sql = """
            SELECT id, nom as val 
            FROM bureau WHERE id like '{0}%'
        """.format(codeantenne)

        result = self.db.selectAsArray(sql)
        if not result or len(result) == 0:
            return False

        return result

    def getExtentLot(self, idlot):
        sql = """
             SELECT 
                st_xmin(geom) as minx, 
                st_ymin(geom) as miny, 
                st_xmax(geom) as maxx, 
                st_ymax(geom) as maxy 
             FROM lot WHERE id = '%s'  
        """ % idlot
        res = self.db.selectAsArray(sql)

        if res == False or len(res) == 0:
            return False

        return res[0]

    def getParcellesInLot(self, idlot):
        sql = """
            SELECT p.id FROM parcelle p
            INNER JOIN lot_parcelle lp ON lp.id_parcelle = p.id 
            INNER JOIN lot l ON l.id = id_lot 
            WHERE l.id = '%s'
        """ % idlot

        res = self.db.selectAsArray(sql)
        if not res or len(res) == 0:
            return False
        data = []
        for parcelle in res:
            data.append(parcelle["id"])

        return data

    def getListIds(self, table, aParcelleIds, idlot):
        if table == "parcelle":
            return aParcelleIds

        strWhereIdParcelle = "','".join(aParcelleIds)
        sql = """
            SELECT d.id FROM {0} as d, lot as l 
            WHERE d.id_parcelle IN ('{1}') or (
                d.id_parcelle is null 
                and st_intersects(d.geom, l.geom) 
                and l.id = '{2}'
            )
        """.format(
            table,
            strWhereIdParcelle,
            idlot
        )

        result = self.db.selectAsArray(sql)
        if not result or len(result) == 0:
            return False

        aResult = []
        for data in result:
            aResult.append(data["id"])

        return aResult