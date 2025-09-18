# -*- coding: utf-8 -*-
import os 
import json

from project.utils.db import Db
from config import Config

from qgis.utils import iface
from qgis.core import QgsRectangle


class RegistrePrintData:
    
    filenameConfig = 'registre.json'

    def __init__(self):
        self.db = Db()
        self.config = Config()
    
    def getFileName (self):
        return self.filenameConfig 

    def getConfigFile (self):
        return os.path.join(self.getDir(), self.getFileName()) 
    
    def getDir(self):
        return os.path.join(os.environ['ALLUSERSPROFILE'], u"GeoSIF")
    
    def getConfig(self):
        path = self.getConfigFile()
        if not os.path.exists(path) :
            return {}

        params = ""
        
        file = open(path, "r")
        if not file:
            return {}
        
        for line in file:
            params += line
        
        file.close()

        try:
            dctData = json.loads(params)
        except Exception as e:
            return {}
        
        return dctData
    
    def getIdStatusCertifie(self):
        sql = """ 
            SELECT id 
            FROM kobo_form_data_status 
            WHERE json->>'value' = 'certifie'
        """

        res = self.db.selectAsArray(sql)
        return res[0]['id'] if res else False
    
    def getIdStatusCertifiable(self):
        sql = """ 
            SELECT id 
            FROM kobo_form_data_status 
            WHERE json->>'value' = 'certifiable'
        """

        res = self.db.selectAsArray(sql)
        return res[0]['id'] if res else False

    def manageBdd(self, dctData):
        sql = self.buildSqlMarkAsCertifie(dctData)
        sql += self.buildSqlSaveNumeroCertificat(dctData)
        return self.db.query(sql)
    
    def buildSqlMarkAsCertifie(self, dctData):
        sql = """ 
            UPDATE kobo_form_data 
            SET kobo_form_data_status_id = %s
            WHERE id = '%s' ;
        """ % (
            dctData['kobo_form_data_status_id_certifie'],
            dctData['kobo_form_data_id']
        ) 

        return sql
    
    def getCodeEntiteByParcelle(self, idParcelle):
        sql = """ 
            SELECT ea.code as code
            FROM entite_admin ea
            INNER JOIN kobo_form_data k on k.json->>'description_du_terrain/commune_parcelle' = ea.id
			where k.id_parcelle = '{}'
        """.format(idParcelle)

        res = self.db.selectAsArray(sql)
        return res[0]['code'] if res else False
    
    def buildSqlSaveNumeroCertificat(self, dctData):
        sql = """ 
            INSERT INTO certificat_foncier (
                id_parcelle, numero_cf
            ) VALUES (
                '%s', '%s'
            ) ;
        """ % (
            dctData['id_parcelle'],
            dctData['numero']
        ) 

        return sql
    
    def getCodeLiasseCF(self):
        return self.config.getCodeLiasseCF()
    
    def getCodeLiasseRP(self):
        return self.config.getCodeLiasseRP()

    def getIdLiasseCF(self):
        sql = "SELECT id FROM liasse WHERE LOWER(code) = LOWER('{}')".format(self.getCodeLiasseCF())
        res = self.db.selectAsArray(sql)
        return res[0]['id'] if res else False
    
    def getIdLiasseRP(self):
        sql = "SELECT id FROM liasse WHERE LOWER(code) = LOWER('{}')".format(self.getCodeLiasseRP())
        res = self.db.selectAsArray(sql)
        return res[0]['id'] if res else False

    def getStatutLiasseEdite(self):
        return self.getStatutLiasseByType('edite')
    
    def getStatutLiasseByType(self, type):
        sql = """
            SELECT DISTINCT type 
            FROM public.statut_liasse 
            WHERE TRIM(LOWER(UNACCENT(type))) = TRIM(LOWER(UNACCENT('{}')))
            LIMIT 1
        """.format(type)

        res = self.db.selectAsArray(sql)
        return res[0]['type'] if res else None 
    
    def zoomToSelection(self, id_parcelle):
        extent = self.getExtentParcelle(id_parcelle)
        if not extent:
            return False

        rect = QgsRectangle(extent["minx"], extent["miny"], extent["maxx"], extent["maxy"])
        rect.scale(1.2)
        canvas = iface.mapCanvas()
        canvas.setExtent(rect)
        canvas.refresh()

        return True
    
    def getExtentParcelle(self, id_parcelle):
        sql = """
             SELECT 
                min(st_xmin(geom_cf))  as minx, 
                min(st_ymin(geom_cf))  as miny, 
                max(st_xmax(geom_cf))  as maxx, 
                max(st_ymax(geom_cf))  as maxy
             FROM parcelle WHERE id = '%s'
        """ % (id_parcelle)
        res = self.db.selectAsArray(sql)

        if res == False or len(res) == 0:
            return False

        return res[0]