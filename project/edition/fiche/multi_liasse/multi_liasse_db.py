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

from project.utils.db import Db

class MultiLiasseDb:
    def __init__(self):
        self.db = Db()

    def getLiasseConfig(self):
        sql = """
            select 
                id, code, description, require, type, multi_parcelles, duree
            from liasse 
            order by code asc
        """

        return self.db.selectAsArray(sql)
    
    def getLiasseStatut(self):
        sql = """
            select 
                id, type
            from statut_liasse
        """

        return self.db.selectAsArray(sql)
    
    def getLiasseMultiParcelle(self):
        sql = """
            SELECT 
                multi_parcelles
            FROM liasse
            WHERE multi_parcelles = True
        """

        res = self.db.selectAsArray(sql)

        if len(res) > 0 :
            return True
        
        return False
    
    def getDataPDispo(self, params, is_all=False, data_liasse=None, data_parcelle_liasse=None):
        # sql = """
        #     select 
        #         distinct p.id 
        #     from 
        #         parcelle p
        #     inner join lot_parcelle lp on lp.id_parcelle=p.id
        #     inner join lot l on l.id=lp.id_lot
        #     where p.id not in (
        #         select 
        #             distinct p.id 
        #         from 
        #             parcelle p
        #         inner join parcelle_liasse pl on pl.id_parcelle=p.id
        #         where pl.id_liasse = '%s' and pl.file_basename = '%s'
        #     )
        # """  % (data_liasse['field'], data_parcelle_liasse['file_basename'])

        sql = """
            select 
                distinct p.id 
            from 
            parcelle p
            inner join lot_parcelle lp on lp.id_parcelle=p.id
            inner join lot l on l.id=lp.id_lot
            where 1=1
        """

        if "not_in" in params.keys() and len(params['not_in']) > 0:
            sql += " and p.id not in ('%s')" % "', '".join(params['not_in'])

        if "filter" in params.keys() and len(params['filter']) > 0:
            sql += self.buildSqlFilter(params['filter'])

        sql += " order by p.id asc"

        sql_total = "SELECT count(*) as ct FROM (%s) as tbl" % sql
        total = self.db.fetchRow(sql_total)

        if "limit" in params.keys() and not is_all:
            sql += " LIMIT %s " % params["limit"]

        if "start" in params.keys() and not is_all:
            sql += " OFFSET %s " % params["start"]

        # print("sql: ",sql)

        res = {
            "data": self.db.selectAsArray(sql),
            "total": int(total[0])
        }

        return res
    
    def getDataLiasse(self, data_liasse=None, data_parcelle_liasse=None):
        sql = """
            select 
                distinct p.id 
            from 
            parcelle p
            inner join parcelle_liasse pl on pl.id_parcelle=p.id
            where pl.id_liasse = '%s' and pl.file_basename = '%s'
        """ % (data_liasse['field'], data_parcelle_liasse['file_basename'])

        # if "not_in" in params.keys() and len(params['not_in']) > 0:
        #     sql += " and p.id not in ('%s')" % "', '".join(params['not_in'])

        # if "filter" in params.keys() and len(params['filter']) > 0:
        #     sql += self.buildSqlFilter(params['filter'])

        # sql += " order by p.id asc"

        sql_total = "SELECT count(*) as ct FROM (%s) as tbl" % sql
        total = self.db.fetchRow(sql_total)

        # if "limit" in params.keys() and not is_all:
        #     sql += " LIMIT %s " % params["limit"]

        # if "start" in params.keys() and not is_all:
        #     sql += " OFFSET %s " % params["start"]

        res = {
            "data": self.db.selectAsArray(sql),
            "total": int(total[0])
        }

        return res


    def getListReference(self):
        sql = """
            select
                id_reference as id, libelle
            from
            sys_lst_reference
            where 1=1
            order by libelle
        """

        return self.db.selectAsArray(sql)

    def getListLot(self):
        sql = """
            select
                id, nom as libelle
            from
            lot
            where 1=1
            order by libelle
        """

        return self.db.selectAsArray(sql)
    
    def getListLiasse(self):
        sql = """
            SELECT 
                id, description, multi_parcelles
            FROM liasse
            WHERE multi_parcelles = True
        """

        return self.db.selectAsArray(sql)
    
    def getLiasseById(self, id):
        sql = """
            SELECT *
            FROM liasse
            WHERE id = '%s'
        """ % id

        return self.db.selectAsArray(sql)

    def buildSqlFilter(self, filter):
        sql = ""
        for f, v in filter.items():
            sql += " and %s %s %s" % (f, v['operand'], v['value'])

        return sql

    def asString(self, val):
        return self.db.asString(val)
