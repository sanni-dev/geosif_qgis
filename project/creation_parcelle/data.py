 # -*- coding: utf-8 -*-

from project.utils.db import Db


class DataCreationParcelle:

    def __init__(self):
        self.db = Db()

    def getListParcelle(self, idLot):
        if not idLot:
            return []
        
        sql = """ 
            SELECT p.id, p.id as label 
            FROM parcelle p
            INNER JOIN lot_parcelle lp ON lp.id_parcelle = p.id
            WHERE lp.id_lot = '{}'
            ORDER BY label
        """.format(idLot)

        return self.db.selectAsArray(sql)

    def linkParcelleToLot(self, dctData):
        sql = ""

        for idParcelle, idLot in dctData.items():
            sql += """ 
                INSERT INTO lot_parcelle (
                    id_lot, id_parcelle
                ) VALUES (
                    '{}', '{}'
                ) ;
            """.format(
                idLot,
                idParcelle
            )

        return self.db.query(sql)
    
    def updateParcelleSuperficieOnChange(self, id_parcelle):
        new_superficie_value = self.getSuperficieParcelle(id_parcelle)
        field_name = self.getFieldSuperficieName()

        sql = """
            UPDATE parcelle
            SET json_value = jsonb_set(json_value::jsonb, '{{{2}}}', '{1}'::jsonb, false)
            WHERE id = '{0}' AND (
                json_value->>'tsuperficie' IS NULL OR
                (json_value->>'{2}')::numeric <> {1}
            )
        """.format(id_parcelle, new_superficie_value, field_name)

        return self.db.query(sql)
    
    def getSuperficieParcelle(self, id_parcelle):
        sql = """
            SELECT ROUND(ST_Area(geom)::numeric, 2) AS superficie
            FROM parcelle
            WHERE id = '{}'
        """.format(id_parcelle)

        superficie_value = self.db.selectAsArray(sql)

        return superficie_value[0]['superficie']
    
    def getFieldSuperficieName(self):
        sql = """
            SELECT jsonb_value->>'field' as field_name
            FROM sys_configuration_table,
                jsonb_array_elements(json_config) AS jsonb_value
            WHERE sys_tablename = 'parcelle'
            AND jsonb_value->'default_value' IS NOT NULL AND jsonb_value->>'default_value' like '%%area%%'
        """

        field_name = self.db.selectAsArray(sql)

        return field_name[0]['field_name']