import os

from config import Config

from project.utils.db import Db

class Location:

    def __init__(self, value):
        self.config = Config()
        self.db = Db()
        self.atelier = 'false'
        self.bureau = 'false'
        self.terrain = 'false'

        self.initValue(value)

    def initValue(self, value):
        if value == "atelier":
            self.atelier = 'true'
        elif value == "bureau":
            self.bureau = 'true'
        elif value == "terrain":
            self.terrain = 'true'

    def checkIfParcelleExist(self, id_parcelle):
        sql = """
            SELECT id_parcelle
            FROM public.folder_location
            WHERE id_parcelle = '%s'
        """ % id_parcelle

        res = self.db.selectAsArray(sql)

        if not res or len(res) == 0:
            return False
        
        return True

    def updateLocation(self, id_parcelle, bAtelier, bBureau, bTerrain):
        bIsExist = self.checkIfParcelleExist(id_parcelle)

        if bIsExist:
            sql = """
                UPDATE
                    public.folder_location
                SET
                    atelier = '%s',
                    bureau = '%s',
                    terrain = '%s'
                WHERE 
                    id_parcelle = '%s'
            """ % (bAtelier, bBureau, bTerrain, id_parcelle)
        else:
            sql = """
                INSERT INTO
                    public.folder_location (id_parcelle, atelier, bureau, terrain)
                VALUES ('%s', '%s', '%s', '%s')
            """ % ( id_parcelle, bAtelier, bBureau, bTerrain)

        # print(sql)
        res = self.db.query(sql)

        if not res:
            return False
        
        return True

    def update(self, id_parcelle):
        return self.updateLocation(id_parcelle, self.atelier, self.bureau, self.terrain)