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
import json
from project.utils.db import Db

class ExportPpteATData:
    parc_layer = "Parcelle du lot"
    def __init__(self):
        self.commune = ""
        self.province = ""
        self.db = Db()

    def getDataCommune(self):
        oDb = self.db
        sql = """
            SELECT c.code as id, c.nom as val, count(l.id) as total FROM commune c, lot l
            where st_contains(c.geom, st_centroid(l.geom))
            GROUP BY c.code, c.nom
            HAVING count(l.id) > 0
            ORDER BY val ASC  
        """
        res = oDb.selectAsArray(sql)

        if res == False or len(res) == 0:
            return False

        return res

    def getDataColline(self, code_commune):
        if code_commune is None or code_commune == '':
            return False
        oDb = self.db

        sql = """
            SELECT code as id, nom as val FROM colline 
            WHERE commune_code = '%s'
            ORDER BY val ASC  
        """ % code_commune


        res = oDb.selectAsArray(sql)

        if res == False or len(res) == 0:
            return False

        return res


    def getDataLotCmb(self, idcolline):

        if idcolline is None or idcolline == '':
            return False

        oDb = self.db
        fieldsNom = "lower(nom)||'%'"
        sql = """
            SELECT 
                DISTINCT l.id, l.nom as val, substring(l.nom, length(l.nom) -1, length(l.nom))::integer as num 
            FROM lot l
            INNER JOIN main_geom p ON p.lot_id = l.id
            WHERE lower(l.nom) like (
                SELECT %s FROM colline where code=  '%s'
            ) order by num
        """ % (fieldsNom, idcolline)

        res = oDb.selectAsArray(sql)

        if res == False or len(res) == 0:
            return False

        return res

    def getDataTableParcelle(self, lot):

        if lot is None or lot == '':
            return False

        oDb = self.db
        sql = """
                SELECT DISTINCT p.id as parcelle
                FROM parcelle p
                INNER JOIN lot_parcelle lp ON lp.id_parcelle = p.id
                INNER JOIN lot l ON lp.id_lot = l.id
                WHERE l.id = '%s'
        """ % (lot)

        res = oDb.selectAsArray(sql)

        if res == False or len(res) == 0:
            return False

        return res

    def getLayerParcelle(self):
        return self.geosif.getLayer(self.parc_layer)

    def getCentroidLotByID(self, idlot):
        sql = """
            SELECT ST_x(ST_centroid(geom)) as x, ST_y(ST_centroid(geom)) as y, nom FROM lot WHERE id = '%s' 
        """ % idlot
        res = self.db.selectAsArray(sql)

        if res is False or len(res) == 0:
            return False
        return res[0]

    def getProprietaire(self, aParcelle, centroid, lot):
        if aParcelle is False or len(aParcelle) == 0:
            return False

        if centroid is False:
            return False

        self.getDataLot(centroid)

        aParcelleOrdered = self.orderParcelle(aParcelle)

        if aParcelleOrdered is False:
            aParcelleOrdered = aParcelle

        aDataParcelle = []
        for parcelle in aParcelleOrdered:
            data = self.getDataParcelle(parcelle, lot)
            aDataParcelle.append(data)

        result = {
            "commune": self.commune,
            "province": self.province,
            "data": aDataParcelle
        }

        return result

    def getSrid(self):
        return self.geosif.SRID

    def getDataLot(self, centroid):
        sql = """
            SELECT c.nom as commune, p.nom as province FROM commune c 
            INNER JOIN province p ON p.code = c.province_code 
            WHERE st_contains(c.geom, st_geomfromtext('POINT(%s %s)', %s))
        """ % (centroid.x(), centroid.y(), str(self.getSrid()))

        res = self.db.selectAsArray(sql)

        if res is False or len(res) == 0:
            return False

        self.commune = res[0]["commune"]
        self.province = res[0]["province"]
        return True

    def buildWhereIN(self, aParcelle):
        strIn = ""
        for parcelle in aParcelle:
            if strIn != "":
                strIn += ","
            strIn += "'" + str(parcelle) + "'"

        return strIn

    def orderParcelle(self, aParcelle):
        whereIN = self.buildWhereIN(aParcelle)
        sql = """
        SELECT 
            CASE 
                WHEN li.json->>'Collecteur/Parcelle_id' IS NULL OR LENGTH(li.json->>'Collecteur/Parcelle_id') = 0 THEN li.json->>'Collecteur/Parcelle_id_txt' 
                ELSE li.json->>'Collecteur/Parcelle_id' 
            END as parcelle,
            TO_DATE(li.json->>'Collecteur/date_collecte','YYYY-MM-DD') as collecte_order,
                        CASE 
                            WHEN li.json->>'Collecteur/Parcelle_id' IS NOT NULL THEN 
                                CASE WHEN length(li.json->>'Collecteur/Parcelle_id') < 10 THEN LPAD(li.json->>'Collecteur/Parcelle_id', 10, '0')  ELSE li.json->>'Collecteur/Parcelle_id' END
                            WHEN li.json->>'Collecteur/Parcelle_id_txt' IS NOT NULL THEN 		
                                CASE WHEN length(li.json->>'Collecteur/Parcelle_id_txt') < 10 THEN LPAD(li.json->>'Collecteur/Parcelle_id_txt', 10, '0')  ELSE li.json->>'Collecteur/Parcelle_id_txt' END
                            ELSE null END as code_bar 
                    FROM public.kobo_form_data li 
                    INNER join kobo_form_empty lx on lx.uuid = li.json->>'formhub/uuid' 
                    WHERE 
                        lower(lx.title) LIKE lower('%s')
                        AND ( li.json->>'Collecteur/Parcelle_id' IN (%s) OR li.json->>'Collecteur/Parcelle_id_txt' IN (%s))
                    ORDER BY collecte_order, code_bar ASC  
        """ % ("%PV Reconnaissance%", whereIN, whereIN)

        res = self.db.selectAsArray(sql)

        if res is False or len(res) == 0:
            return False

        aParcelleOrdered = []

        for dt in res:
            aParcelleOrdered.append(dt["parcelle"])

        if len(aParcelleOrdered) != len(aParcelle):
            for dt in aParcelle:
                if str(dt) in aParcelleOrdered:
                    pass
                else:
                    aParcelleOrdered.append(dt)

        return aParcelleOrdered

    def getDataParcelle(self, parcelle, lot):
        sql = """
            SELECT 
                CASE 
                    WHEN li.json->>'Collecteur/Parcelle_id' IS NULL OR LENGTH(li.json->>'Collecteur/Parcelle_id') = 0 THEN li.json->>'Collecteur/Parcelle_id_txt' 
                    ELSE li.json->>'Collecteur/Parcelle_id' 
                END as parcelle,
                            CASE 
                                WHEN li.json->>'Collecteur/Parcelle_id' IS NOT NULL THEN 
                                    CASE WHEN length(li.json->>'Collecteur/Parcelle_id') < 10 THEN LPAD(li.json->>'Collecteur/Parcelle_id', 10, '0')  ELSE li.json->>'Collecteur/Parcelle_id' END
                                WHEN li.json->>'Collecteur/Parcelle_id_txt' IS NOT NULL THEN 		
                                    CASE WHEN length(li.json->>'Collecteur/Parcelle_id_txt') < 10 THEN LPAD(li.json->>'Collecteur/Parcelle_id_txt', 10, '0')  ELSE li.json->>'Collecteur/Parcelle_id_txt' END
                                ELSE null END as code_bar, 
                li.json->>'Description_du_terrain/Colline' as colline, 
                li.json->>'Description_du_terrain/Sous_colline' as sous_colline, 
                li.json->>'Collecteur/Identification_du_Demandeur' as identification, 

                CASE 
                WHEN lower(li.json->>'Collecteur/Identification_du_Demandeur') = 'personne_physique' THEN 
                    geosif_replace(concat(UPPER (li.json->>'Personne_physique_demandeur/Nom'), ' ', INITCAP(li.json->>'Personne_physique_demandeur/Prenom')))

                WHEN lower(li.json->>'Collecteur/Identification_du_Demandeur') = 'personne_morale' THEN 
                    geosif_replace(li.json->>'Personne_morale/Denomination')

                WHEN lower(li.json->>'Collecteur/Identification_du_Demandeur') = 'personne_succ' THEN 
                    geosif_replace(concat('abasigwa ba ', initcap(li.json->>'Successibles/Nom_succession')))

                WHEN lower(li.json->>'Collecteur/Identification_du_Demandeur') = 'personne_copro' THEN 
                    geosif_replace(concat(INITCAP (li.json->>'Representation_demandeur/Nom_representant'), ' ', INITCAP(li.json->>'Representation_demandeur/Prenom_representant')))
                ELSE null END as demandeur, 

                CASE 
                WHEN lower(li.json->>'Collecteur/Identification_du_Demandeur') = 'personne_physique' AND li.json->>'Personne_physique_demandeur/conjoint' IS NOT NULL THEN 
                    geosif_replace(concat(INITCAP (li.json->>'Personne_physique_demandeur/Nom__conjoint'), ' ', INITCAP(li.json->>'Personne_physique_demandeur/Prenom__conjoint')))
                ELSE null END as conjoint, 

                TO_DATE(li.json->>'Collecteur/date_collecte','YYYY-MM-DD') as collecte_order,
                to_char(TO_DATE(li.json->>'Collecteur/date_collecte','YYYY-MM-DD'),'DD/MM/YYYY') as collecte,
                li.json->>'Opposition_demande/Decision' as decision,
                CASE
                    WHEN lower(li.json->>'Collecteur/Identification_du_Demandeur') = 'personne_copro' THEN
                        li.json->>'Coproprietaire/Copro'
                    ELSE null END as proprio_list

            FROM public.kobo_form_data li 
            LEFT join kobo_form_empty lx on lx.uuid = li.json->>'formhub/uuid'
            WHERE 
                (lx.title is null OR lower(lx.title) LIKE lower('%s'))
                AND (li.json->>'Collecteur/Parcelle_id' = '%s' OR li.json->>'Collecteur/Parcelle_id_txt' = '%s')

            ORDER BY collecte_order, code_bar ASC  
        """ % ('%PV Reconnaissance%', parcelle, parcelle)

        res = self.db.selectAsArray(sql)

        data = {
            "parcelle": parcelle,
            "code_bar": parcelle,
            "colline": "",
            "sous_colline": "",
            "lot": self.getLot(lot),
            "demandeur": "",
            "conjoint": "",
            "date_collecte": "",
            "decision": ""
        }

        if res is False or len(res) == 0:
            return data

        data = {
            "parcelle": res[0]["parcelle"],
            "code_bar": res[0]["code_bar"],
            "colline": res[0]["colline"],
            "sous_colline": res[0]["sous_colline"],
            "lot": self.getLot(lot),
            "demandeur": self.getDemandeur(res[0]),
            "conjoint": res[0]["conjoint"],
            "date_collecte": res[0]["collecte"],
            "decision": self.getDecisionTranslation(res[0]["decision"])
        }
        return data

    def getDecisionTranslation(self, decision):
        if decision.lower() == "cf_accorde":
            return "Urupapuro ndangatongo rwotangwa"
        elif decision.lower() == "cf_sursoir":
            return "Hobangirwa gutanga Urupapuro ndangatongo"
        elif decision.lower() == "cf_refuse":
            return "Urupapuro ndangatongo ntirwotangwa"
        else :
            return decision 

    def getLot(self, lot):
        data = [int(s) for s in lot.split() if s.isdigit()]
        data = lot.lower().split("-")
        if len(data) == 2:
            num = data[1].replace('lot', '')
            return str(int(num))
        else:
            return ""

    def getDemandeur(self, data):
        if data["proprio_list"] is None:
            return data["demandeur"]

        try:
            jsonData = json.loads(data["proprio_list"])
        except:
            return data["demandeur"]

        if len(jsonData) > 1:
            strDemandeur = str(data["demandeur"])
            strDemandeurCnt = ""
            for copro in jsonData:
                if strDemandeurCnt != "":
                    strDemandeurCnt += " -- "
                strDemandeurCnt += " n'abo barisangiye " + str(copro['Coproprietaire/Copro/Nom_copro']).strip() + ' ' + str(
                    copro['Coproprietaire/Copro/Prenom_copro']).strip()

            return strDemandeur
        else:
            return data["demandeur"]