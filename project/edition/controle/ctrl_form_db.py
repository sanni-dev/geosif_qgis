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

class ControleFormDb:

    def __init__(self):
        self.db = Db()

    def get_info_point_controle(self, id_point_controle):
        sql = """
            SELECT * 
            FROM point_controle 
            WHERE id = '{}'
        """.format(id_point_controle)

        res = self.db.selectAsArray(sql)

        return res[0] if len(res) > 0 else None
    
    def get_label_erreur(self):
        sql = """
            SELECT label_erreur
            FROM type_erreur 
        """

        res = self.db.selectAsArray(sql)

        return [r['label_erreur'] for r in res] if len(res) > 0 else []
    
    def insert_to_point_controle(self, id_parcelle, type_erreur, geom, observation):
        sql = """
            INSERT INTO point_controle (id_parcelle, type_erreur, geom, observation)
            VALUES ('{}', '{}', ST_GeomFromText('{}'), '{}')
            RETURNING id
        """.format(id_parcelle, type_erreur, geom.asWkt(), observation)

        try:
            self.db.query(sql)
            return True
        except Exception as e:
            print(f'{e} ; Requete : {sql}')
            return False
    
    def update_point_controle(self, id_parcelle, type_erreur, observation, id):
        sql = """
            UPDATE point_controle
            SET id_parcelle = '%s', type_erreur = '%s', observation = '%s'
            WHERE id = '%s'
        """ % (id_parcelle, type_erreur, observation, id)

        try:
            self.db.query(sql)
            return True
        except Exception as e:
            print(f'{e} ; Requete : {sql}')
            return False
        
    def delete_point_controle(self, id_point_controle):
        sql = """
            DELETE FROM point_controle
            WHERE id = '%s'
        """ % (id_point_controle)

        try:
            self.db.query(sql)
            return True
        except Exception as e:
            print(f'{e} ; Requete : {sql}')
            return False