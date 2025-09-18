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
from qgis.core import QgsGeometry
from qgis.utils import iface
from operator import itemgetter
from config import Config
from project.utils.maptools import Maptools
from ..erreur_geom.data import ErreurGeomData
from ..parcelle_recouvrement.data import ParcelleRecouvrementData
from ..sortant_lot.data import SortantLotData
from ..superficie_elevee.data import SuperficieEleveeData
from ..parc_admin_location.data import AdminLocationData

class ControleGeomData :
    default_error = "Erreur"
    acl_type_etat = {
        '1': [1, 2, 3], # superviseur
        '2': [], # controleur
        '3': [1, 2], # operateur
        '4': []  # visualisateur
    }

    def __init__(self, db):
        self.db = db
        self.conf = Config()
        self.map = Maptools()

        self.erreur_geom = ErreurGeomData(self.db)
        self.parc_recouv = ParcelleRecouvrementData()
        self.superficie = SuperficieEleveeData(self.db)
        self.sortant_lot = SortantLotData(self.db)
        self.sortant_zone = AdminLocationData(self.db)

    def isBureau(self):
        return self.conf.isBureau()

    def getLayerParcelle(self):
        layer = self.map.getLayerFromTable("parcelle")
        return layer

    def getDataBureau(self):
        sql = """
            select 
                id, nom as val
            from bureau
            where 1=1
            order by val asc
        """

        return self.db.selectAsArray(sql)

    def getDataLot(self, id_bureau):
        where = "1=1"
        if id_bureau:
            where += " and substring(id, 0, 6)='%s'" % id_bureau

        sql = """
            select
                id, nom as val
            from lot
            where %s
            order by val asc
        """ % where

        return self.db.selectAsArray(sql)

    def getDataRegion(self):
        sql = """
            select
                id, nom as val, st_astext(geom) as geom
            from entite_admin 
            where type='region'
            order by nom
        """

        return self.db.selectAsArray(sql)
        
    def getDataEntity(self, data_entity):
        if not data_entity:
            id_entity = ""
        else:
            id_entity = data_entity['id']

        sql = """
            select
                id, nom as val, st_astext(geom) as geom
            from entite_admin 
            where decoupage='%s' and type <> 'region'
            order by nom
        """ % id_entity

        return self.db.selectAsArray(sql)

    def getEtatParcelle(self, id_parcelle):
        sql = """
            select
                te.libelle
            from parcelle_controle pc
            inner join type_etat te on te.id=pc.id_type_etat
            where pc.id_parcelle='%s'
        """ % id_parcelle

        res = self.db.fetchRow(sql)

        return res[0] if res else None

    def mergeUniqList(self, data, new_data):
        for nd in new_data:
            exist = False
            for dt in data:
                if nd['identifiant'] == dt['identifiant']:
                    dt['type_erreur'] = nd['type_erreur']
                    dt['etat'] = nd['etat']
                    exist = True

            if not exist:
                data.append(nd)

        data.sort(key=itemgetter('identifiant'))

        return data

    def getDataTypeEtat(self):
        sql = """
            select
                id, libelle as val
            from type_etat
        """

        return self.db.selectAsArray(sql)

    def updateEtat(self, data, etat, observation):
        sql = ""
        for dt in data:
            sql += """
                insert into parcelle_controle (id_parcelle, id_type_etat, controle, observation) values ('{0}', {1}, true, {2})
                on conflict(id_parcelle)
                do update set id_type_etat = {1},  controle = true, observation={2};
            """.format(dt['identifiant'], etat, self.db.asString(observation))

        return self.db.query(sql)

    def zoomGeomPg(self, geom_pg):
        geom = self.makeGeomQgs(geom_pg)
        rect = geom.boundingBox()
        rect.scale(1.5)

        canvas = iface.mapCanvas()
        canvas.setExtent(rect)
        canvas.refresh()

    def getDataTable(self, params):
        # print(params)
        data = []
        if params["zone"] == "lot":
            if not params["error"]["is_error"]:
                sql = """
                    select
                        false as is_checked, lp.id_parcelle as identifiant, 'parcelle' as table,
                        'N/A' as type_erreur, te.libelle as etat, st_astext(geom) as geom
                    from lot_parcelle lp
                    inner join parcelle p on p.id=lp.id_parcelle 
                    left join parcelle_controle pc on pc.id_parcelle=p.id
                    left join type_etat te on te.id=pc.id_type_etat
                    where lp.id_lot in ('%s')
                    order by identifiant
                """ % "','".join(params["id_lots"])

                data = self.db.selectAsArray(sql)
            else:
                data = self.getDataTableByError(params) #todo
        elif params["zone"] == "admin":
            if not params["error"]["is_error"]:
                sql = """
                    select
                        false as is_checked, p.id as identifiant, 'parcelle' as table,
                        'N/A' as type_erreur, te.libelle as etat, st_astext(p.geom) as geom
                    from parcelle p
                    inner join entite_admin ea on st_intersects(ea.geom, p.geom) and ea.id='%s'
                    left join parcelle_controle pc on pc.id_parcelle=p.id
                    left join type_etat te on te.id=pc.id_type_etat
                    where 1=1
                    order by identifiant
                """ % params["id_entity"]

                data = self.db.selectAsArray(sql)
            else:
                data = self.getDataTableByError(params)
        elif params["zone"] == "carto":
            if not params["error"]["is_error"]:
                data = self.getParcelleOnMap()
            else:
                data = self.getDataTableByError(params)


        return  data

    def getDataTableByError(self, params):
        data = []
        if params["zone"] == "lot":
            if params["error"]["parcelle_geom"]:
                option = {"type": "A", "lot_id": params["id_lots"]}
                data.extend(self.erreur_geom.get(option))

            if params["error"]["parcelle_croise"]:
                option = {"type": "B", "lot_id": params["id_lots"]}
                data.extend(self.erreur_geom.get(option))

            if params["error"]["parcelle_superpose_parcelle"]:
                option = {"type": "A", "lot_id": params["id_lots"], "is_all_parcs": False}
                data.extend(self.parc_recouv.get(option))

            if params["error"]["parcelle_superpose_autre"]:
                option = {"type": "B", "lot_id": params["id_lots"], "is_all_parcs": False}
                data.extend(self.parc_recouv.get(option))

            if params["error"]["parcelle_lot"]:
                option = {"zone": params["zone"], "lot_id": params["id_lots"]}
                data.extend(self.sortant_lot.getBy(option))

            if params["error"]["parcelle_superficie"]:
                id_lot = params["id_lots"]
                self.superficie.setIsSearchingByLot(True)
                data.extend(self.superficie.get(id_lot))

            if params["error"]["parcelle_za"]:
                id_lot = params["id_lots"]
                self.sortant_zone.setIsSearchingByLot(True)
                data.extend(self.sortant_zone.get(id_lot, False))

            if params["error"]["point_geom"]:
                option = {"type": "C", "lot_id": params["id_lots"]}
                data.extend(ErreurGeomData(self.db).get(option))

            if params["error"]["voisin_geom"]:
                option = {"type": "D", "lot_id": params["id_lots"]}
                data.extend(ErreurGeomData(self.db).get(option))
        elif params["zone"] == "admin":
            if params["error"]["parcelle_geom"]:
                option = {"type": "A", "zone": params["zone"], "zone_key": params["level"], "zone_value": params["id_entity"]}
                data.extend(self.erreur_geom.get(option))

            if params["error"]["parcelle_croise"]:
                option = {"type": "B", "zone": params["zone"], "zone_key": params["level"], "zone_value": params["id_entity"]}
                data.extend(self.erreur_geom.get(option))

            if params["error"]["parcelle_superpose_parcelle"]:
                option = {"type": "A", "zone": params["zone"], "zone_key": params["level"], "zone_value": params["id_entity"]}
                data.extend(self.parc_recouv.get(option))

            if params["error"]["parcelle_superpose_autre"]:
                option = {"type": "B", "zone": params["zone"], "zone_key": params["level"], "zone_value": params["id_entity"]}
                data.extend(self.parc_recouv.get(option))

            if params["error"]["parcelle_lot"]:
                option = {"zone": params["zone"], "zone_key": params["level"], "zone_value": params["id_entity"]}
                data.extend(self.sortant_lot.getBy(option))

            if params["error"]["parcelle_superficie"]:
                self.superficie.setIsSearchingByLocation(True)
                self.superficie.setTypeEntity(params["type_entity"])
                self.superficie.setIdEntityAdmin(params["id_entity"])
                data.extend(self.superficie.get(""))

            if params["error"]["parcelle_za"]:
                self.sortant_zone.setIsSearchingByLocation(True)
                self.sortant_zone.setTypeEntity(params["type_entity"])
                self.sortant_zone.setIdEntityAdmin(params["id_entity"])
                data.extend(self.sortant_zone.get(""))

            if params["error"]["point_geom"]:
                option = {"type": "C", "zone": params["zone"], "zone_key": params["level"], "zone_value": params["id_entity"]}
                data.extend(self.erreur_geom.get(option))

            if params["error"]["voisin_geom"]:
                option = {"type": "D", "zone": params["zone"], "zone_key": params["level"], "zone_value": params["id_entity"]}
                data.extend(self.erreur_geom.get(option))

        elif params["zone"] == "carto":
            if params["error"]["parcelle_geom"]:
                option = {"type": "A", "zone": params["zone"], "table": "parcelle"}
                data.extend(self.erreur_geom.get(option))

            if params["error"]["parcelle_croise"]:
                option = {"type": "B", "zone": params["zone"], "table": "parcelle"}
                data.extend(self.erreur_geom.get(option))

            if params["error"]["parcelle_superpose_parcelle"]:
                option = {"type": "A", "zone": params["zone"], "table": "parcelle"}
                data.extend(self.parc_recouv.get(option))

            if params["error"]["parcelle_superpose_autre"]:
                option = {"type": "B", "zone": params["zone"], "table": "parcelle"}
                data.extend(self.parc_recouv.get(option))

            if params["error"]["parcelle_lot"]:
                option = {"zone": params["zone"], "table": "parcelle"}
                data.extend(self.sortant_lot.getBy(option))

            if params["error"]["parcelle_superficie"]:
                self.superficie.setIsSearchingByMap(True)
                data.extend(self.superficie.get(""))

            if params["error"]["parcelle_za"]:
                self.sortant_zone.setIsSearchingByMap(True)
                data.extend(self.sortant_zone.get(""))

            if params["error"]["point_geom"]:
                option = {"type": "C", "zone": params["zone"], "table": "point_construction"}
                data.extend(self.erreur_geom.get(option))

            if params["error"]["voisin_geom"]:
                option = {"type": "D", "zone": params["zone"], "table": "voisin"}
                data.extend(self.erreur_geom.get(option))

        return  data

    def getBboxMap(self):
        canvas = iface.mapCanvas()
        return canvas.extent()

    def getParcelleOnMap(self):
        oLayer = self.map.getLayerFromTable("parcelle")

        if not oLayer:
            return []

        bbox = self.getBboxMap()
        oLayer.selectByRect(bbox, 1)
        oFeaturesSelected = oLayer.selectedFeatures()

        if len(oFeaturesSelected) > 0:
            oLayer.removeSelection()

        data = []
        for feat in oFeaturesSelected:
            id_parcelle = feat.attribute('id')
            data.append({
                "is_checked": False,
                "identifiant": id_parcelle,
                "type_erreur": "N/A",
                "etat": self.getEtatParcelle(id_parcelle),
                "table": "parcelle",
                "geom": feat.geometry()
            })

        return data

    def getGeom(self, id_parcelle, version=None):
        if not version:
            sql = """
                select st_astext(geom) as geom from parcelle where id='%s'
            """ % id_parcelle
        else:
            sql = """
                select st_astext(geom) as geom from historique.hist_parcelle_geom where id_parcelle='%s' and version=%s
            """ % (id_parcelle, version)

        res = self.db.fetchRow(sql)
        return self.makeGeomQgs(res[0]) if res else None

    def getParcellePrevVersion(self, id_parcelle, version=None):
        if not version:
            sql = """
                select max(version) as version from historique.hist_parcelle_geom 
                where id_parcelle='%s'
            """ % id_parcelle
        else:
            sql = """
                select max(version) as version from historique.hist_parcelle_geom 
                where id_parcelle='%s' and version < %s
            """ % (id_parcelle, version)

        res = self.db.fetchRow(sql)
        return res[0] if res else None

    def getParcelleNextVersion(self, id_parcelle, version=None):
        if not version:
            return None

        sql = """
            select min(version) from historique.hist_parcelle_geom 
            where id_parcelle='%s' and version > %s
        """ % (id_parcelle, version)

        res = self.db.fetchRow(sql)
        return res[0] if res else None

    def setPointControl(self, data, observation):
        sql = ""
        for dt in data:
            type_erreur = self.default_error if not dt['type_erreur'] or dt['type_erreur'] == "N/A" else dt['type_erreur']
            sql += """
                WITH upsert AS (
                     UPDATE point_controle SET type_erreur={0}, observation={1}
                     WHERE id_parcelle='{2}'
                     RETURNING *
                )
                INSERT INTO point_controle (id_parcelle, type_erreur, observation, geom) 
                (
                    SELECT '{2}', {0}, {1}, (select st_pointonsurface(geom) as geom from parcelle where id='{2}')
                    WHERE NOT EXISTS (SELECT * FROM upsert)
                );
            """.format(self.db.asString(type_erreur), self.db.asString(observation), dt['identifiant'])

        return self.db.query(sql)

    def removeSelection(self, vlayer=None):
        if not vlayer:
            vlayer = self.getLayerParcelle()

        vlayer.removeSelection()

    def makeGeomQgs(self, geom): # geom from pg (st_astext)
        return QgsGeometry.fromWkt(geom)

    def getConnector(self):
        return self.db.getConnector()