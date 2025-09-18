
import os
import pathlib
import json

from init_config_files import config_data


class Config:

    def __init__(self):
        self.dirnameconfig = u"GeoSIF-V2"
        self.mode = self.getMode()
        self.createDirConfig()
        self.AT_LAST_SEQ_ID_LOT = 5000
    
    def getATLastSeqIdLot(self):
        return self.AT_LAST_SEQ_ID_LOT
    
    def getDirConfig(self):
        return os.path.join(os.environ['ALLUSERSPROFILE'], self.dirnameconfig)

    def createDirConfig(self):
        dir = self.getDirConfig()
        pathlib.Path(dir).mkdir(parents=True, exist_ok=True)

        for filename, data in config_data.items():
            filepath = os.path.join(dir, filename)
            if not os.path.exists(filepath):
                with open(filepath, "w") as f:
                    f.write(json.dumps(data, indent=4))

    def getUrlWebservice(self):
        json = self.read("application.json")
        key = "url_django_bureau" if self.isBureau() else "url_django_atelier"
        
        if json and key in json:
            url = json[key]
            if not url.endswith('/'):
                url += '/'
            return url
        else:
            return False

    def getUrlWebApp(self):
        json = self.read("application.json")
        key = "url_web_app_bureau" if self.isBureau() else "url_web_app_atelier"
        
        if json and key in json:
            url = json[key]
            if not url.endswith('/'):
                url += '/'
            return url
        else:
            return False

    def getProjectPath(self):
        json = self.read("application.json")
        key = "dir_bureau" if self.isBureau() else "dir_atelier"
        return json[key] if json and key in json else False
    
    def getMode(self):
        json = self.read("application.json")
        if not json:
            return False
        return json['mode']
    
    def write(self, filename, data):
        with open(filename, 'w') as file:
            json.dump(data, file)

    def read(self, fileName):
        filePath = os.path.join(self.getDirConfig(), fileName)
        if not os.path.exists(filePath):
            return False

        params = ""

        file = open(filePath, "r")
        if not file:
            return False

        for line in file:
            params += line

        file.close()

        try:
            dctData = json.loads(params)
        except Exception as e:
            return False

        return dctData

    def getTypeApplication(self):
        json = self.read("application.json")
        return json['type'] if json and 'type' in json else False

    def getBackendUrl(self):
        json = self.read("application.json")
        be_url = "url_django_bureau" if self.isBureau() else "url_django_atelier"
        return json[be_url] if json and be_url in json else False

    def getKoboToken(self):
        json = self.read("application.json")
        return json['token'] if json and 'token' in json else False
    
    def getQgisForCf(self):
        json = self.read("application.json")
        return json['qgis_dir_atelier'] if json and 'qgis_dir_atelier' in json else False
    
    def getNbPdfToMerge(self):
        return 100
    
    def getLimitSuperficie(self):
        json = self.read("application.json")
        superficie_m2 = self.getDefaultSuperficie()

        if json and 'limit_superficie' in json:
            if json['limit_superficie'] == "":
                superficie_m2 = self.getDefaultSuperficie()
            else:
                superficie_m2 = float(json['limit_superficie'])

        if round(superficie_m2, 2) >= self.getDefaultSuperficie():
            superficie_ha = superficie_m2 / 10000
            superficie_ha = round(superficie_ha, 2)
            superficie_and_unit = {
                "superficie": superficie_ha,
                "unite": "ha"
            }            
        else:
            superficie_m2 = round(superficie_m2, 2)
            superficie_and_unit = {
                "superficie": superficie_m2,
                "unite": "m2"
            }

        return superficie_and_unit
    
    def isBureau(self):
        return self.getTypeApplication() == 'bureau'
    
    def isAtelier(self):
        return self.getTypeApplication() == 'atelier'
    
    def isActive(self):
        dir = self.getDirConfig()
        filepath = os.path.join(dir, "data_user.json")
        if os.path.exists(filepath):
            json = self.read("data_user.json")
            if not json:
                return False
            return json['is_active']
        else:
            return False
    
    def getParamsFtpAtelier(self):
        return self.getParamsFtpByFilename("data_AT.json")
    
    def getParamsFtpBureau(self):
        return self.getParamsFtpByFilename("data_BL.json")

    def getParamsFtpKobo(self):
        return self.getParamsFtpByFilename("data_kobo_BL.json")
    
    def getParamsFtpByFilename(self, filename):
        json = self.read(filename)
        return json['ftp'] if json and 'ftp' in json else False
    
    def getTemporaryDir(self):
        json = self.read("application.json")
        if not json or 'dir' not in json:
            return False
        
        return os.path.join(json['dir'], 'tmp')

    def getControleBuffer(self):
        json = self.read("gestion_error.json")
        return json['buffer'] if json and 'buffer' in json else 0.0

    def getUIDir(self):
        return os.path.join(os.path.dirname(__file__), 'ui')

    def getPluginDir(self):
        return os.path.dirname(__file__)

    def getKoboFieldParID(self):
        return "collecteur/parcelle_id"

    def getKoboFieldParIDTxt(self):
        return "collecteur/parcelle_id_txt"

    def getKoboPVRCName(self):
        return "reconnaissance"
    
    def getKoboPresenceName(self):
        return "presence"

    def getKoboOppositionName(self):
        return "Formulaire d''opposition"
    
    def storageUserData(self,data_user):
        dir = self.getDirConfig()
        filepath = os.path.join(dir, "data_user.json")
        f = open(filepath, "w")
        f.write(json.dumps(data_user, indent=4))
        f.close()

    def clearStorageData(self):
        dir = self.getDirConfig()
        filepath = os.path.join(dir, "data_user.json")

        data = {
            "id": None,
            "name": None,
            "first_name": None,
            "username": None,
            "email": None,
            "is_active": False,
            "token": None,
            "id_groupe": None
        }

        with open(filepath, "w") as f:
            json.dump(data, f)

    def getUserToken(self):
        dir = self.getDirConfig()
        filepath = os.path.join(dir, "data_user.json")
        if os.path.exists(filepath):
            json = self.read("data_user.json")
            if not json:
                return False
            return json['token']
        else:
            return False
        
    def getUserGroupe(self):
        dir = self.getDirConfig()
        filepath = os.path.join(dir, "data_user.json")
        if os.path.exists(filepath):
            json = self.read("data_user.json")
            if not json or 'id_groupe' not in json:
                json['id_groupe'] = False
                self.write("data_user.json", json)
            return json['id_groupe']
        else:
            return False

    def getADBPath(self):
        path = os.path.realpath(os.path.join(os.path.dirname(__file__), 'libexterne/platform-tools/adb.exe'))
        return path

    def getUserId(self):
        dir = self.getDirConfig()
        filepath = os.path.join(dir, "data_user.json")
        if os.path.exists(filepath):
            json = self.read("data_user.json")
            if not json:
                return False
            return json['id']
        else:
            return False
        
    def getDefaultSuperficie(self):
        return 100000

    def getSrid(self):
        return "32738"

    def getCrs(self):
        return "EPSG:%s" % self.getSrid()

    def getGroupNameZE(self):
        return "Zone d'exclusion"
    
    def getUserName(self):
        dir = self.getDirConfig()
        filepath = os.path.join(dir, "data_user.json")
        if os.path.exists(filepath):
            json = self.read("data_user.json")
            if not json:
                return False
            return json['name'] + ' ' + json['first_name']
        else:
            return False
    
    def getListFieldsParcelleInJsonDataKobo(self):
        return [ "collecteur/parcelle_id", "collecteur/parcelle_id_txt" ]
    
    def getConfigFormNewDemandInJsonDatatKobo(self):
        return {
            "geom": "_geolocation",
            "parcelle": "collecteur/parcelle_id",
            "title": "demande"
        }

    def getCodeLiasseCF(self):
        return 'CF'
    
    def getCodeLiasseRP(self):
        return 'RP'
    
    def getListFiche(self):
        return ["FICHE DE PRESENCE JOURNALIERE"]
    
    def getListFiches(self):
        return self.readTxt('list_fiche.txt')
    
    def readTxt(self, txt_name):
        filePath = os.path.join(self.getDirConfig(), txt_name)
        if not os.path.exists(filePath):
            return False
        return True

    def getSridCf(self):
        return "102590"

    def getGeomCf(self):
        return "geom_cf"
    
    def getDirLot(self):
        json = self.read("application.json")
        key = "dir_lot_at" if self.isBureau() else "dir_lot_bl"
        return json[key] if json and key in json else False

    def getFieldRegion(self):
        return "description_du_terrain/region_parcelle"

    def getFieldDistrict(self):
        return "description_du_terrain/district_parcelle"

    def getFieldCommune(self):
        return "description_du_terrain/commune_parcelle"

    def getFieldFokontany(self):
        return "description_du_terrain/fokontany_parcelle"

    def getFieldHameau(self):
        return "description_du_terrain/hameau_parcelle"