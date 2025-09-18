# -*- coding: utf-8 -*-
import os
import json

from config import Config
from project.utils.ftp import FTP
from datetime import datetime


class DataBureau:

    debugTable = 'logger_attachment'
    debug = False

    dctTableColumnsType = {
        'integer': ['integer', 'smallint'],
        'numeric': ['double precision'],
        'date': ['date'],
        'boolean': ['boolean']
    }

    tableLoggerInstance = 'logger_instance'

    fromProj = '4326'

    ptDistancce = 0.5

    debugTable = ''

    def __init__(self, db, dctTablesConfig=None, dctTablesMatchOldNewId=None, tmpDir=None, rootAttachment=None, dctBureau=None):
        self.db = db
        self.dctTablesConfig = dctTablesConfig
        self.dctTablesMatchOldNewId = dctTablesMatchOldNewId
        self.tmpDir = tmpDir
        self.rootAttachment = rootAttachment
        self.dctBureau = dctBureau

        self.config = Config()

        self.matchOldNewId = {}
        self.lstIdsToDelete = {}

        self.toProj = self.config.getSrid()

    def getSettingsFormNewDemand(self):
        return self.config.getConfigFormNewDemandInJsonDatatKobo()

    def isModeDebug(self):
        return self.debug

    def getTemporaryDir(self):
        return self.tmpDir

    def getFieldGeomParcelleInJsonNewDemande(self):
        dctData = self.getSettingsFormNewDemand()
        return dctData['geom']

    def getFieldIdParcelleInJsonNewDemande(self):
        dctData = self.getSettingsFormNewDemand()
        return dctData['parcelle']

    def isTableInDebug(self, table):
        return self.debugTable == table

    def getTableColumnsType(self):
        return self.dctTableColumnsType

    def getTablesMatchOldNewId(self):
        return self.dctTablesMatchOldNewId

    def getMatchedIdByOldId(self, table, oldId):
        if oldId is None:
            return None

        dctTablesMatchOldNewId = self.getTablesMatchOldNewId()
        if table not in dctTablesMatchOldNewId:
            return None

        dctData = dctTablesMatchOldNewId[table]
        oldId = str(oldId)
        return dctData[oldId] if oldId in dctData else None

    def addMatchOldNewId(self, oldId, newId):
        self.matchOldNewId[str(oldId)] = newId

    def getMatchOldNewId(self):
        return self.matchOldNewId

    def getTablesConfig(self):
        return self.dctTablesConfig

    def getInfoDirAttachement(self, dctData):
        formdataDir = '{}/{}'.format(
            dctData['logger_xform_uuid'],
            dctData['uuid']
        )

        destDir = '{}/{}'.format(
            self.getTemporaryDir(),
            formdataDir
        )
        if not self.createDir(destDir):
            print('create dir %s failed' % destDir)
            return False

        rootAttachment = self.getRootAttachementKobo()
        if rootAttachment:
            remote = '{}/attachments/{}'.format(
                rootAttachment,
                formdataDir
            )

        else:
            remote = False

        return {
            'remote': remote,
            'dest': destDir,
            'formdata': formdataDir,
            'id_parcelle': dctData['id_parcelle']
        }

    def save(self, table, lstData):
        self.matchOldNewId = {}
        self.lstIdsToDelete = {}

        dctDataTbl = self.getConfigByTable(table)
        dctBurTable = dctDataTbl['bureau_table']

        dctColumns = self.getColumnsByTable(dctBurTable['table'])
        if not dctColumns:
            return False

        sql = ''
        lstDir = []
        lstIds = []

        bTableLoggerInstance = self.isTableLoggerInstance(table)

        for dctData in lstData:

            lstIds.append(dctData[dctDataTbl['id_field']])

            id = self.isExist(table, dctData)
            if id:
                sql += self.buildSqlUpdate(table, dctColumns, dctData, id)
            elif not bTableLoggerInstance:
                sql_new, new_id = self.buildSqlInsert(
                    table, dctColumns, dctData)
                sql += sql_new
                continue

            if not bTableLoggerInstance:
                continue

            dctDir = self.getInfoDirAttachement(dctData)
            if not dctDir:
                print('info-attachment')
                return False

            lstDir.append(dctDir)

            if self.isNewDemandeForm(dctData['kobo_form_empty_title']):
                if not self.createParcelle(dctData['json']):
                    print('create-parcelle-failed')
                    return False

            if id:
                continue

            user_name = self.config.getUserName()
            if not user_name:
                user_name = "mode dev"

            json = dctData['json']

            dctDataFormdata = self.getDataKoboFormdata(
                dctData['id_parcelle'], dctData['kobo_form_empty_title'])
            if dctDataFormdata:
                new_id = dctDataFormdata['id']
                sqlUpdated, newJson = self.buildSqlUpdateKoboFormdata(
                    dctDataFormdata, json)
                sql += sqlUpdated

                self.addMatchOldNewId(dctData[dctDataTbl['id_field']], new_id)

                json = newJson
            else:
                sql_new, new_id = self.buildSqlInsert(
                    table, dctColumns, dctData)
                sql += sql_new

            sql += self.buildSqlInsertHistory(new_id, user_name, json)

        if dctDataTbl['delete'] and lstIds:
            self.lstIdsToDelete[dctDataTbl['id_field']] = lstIds

        if self.isModeDebug() and self.isTableInDebug(table):
            print(sql)
            return True

        bRes = True if self.isModeDebug() else self.db.query(sql)
        if bRes and bTableLoggerInstance:
            return self.copyAttachments(lstDir)

        return bRes

    def buildSqlUpdateKoboFormdata(self, dctDataFormdata, json):
        id = dctDataFormdata['id']

        dctUpdatedJson = self.buildUpdatedJson(json, dctDataFormdata)
        strUpdatedJson = self.castDictToString(dctUpdatedJson)

        sql = """ 
            UPDATE kobo_form_data 
            SET json = {}
            WHERE id = '{}';
        """.format(
            self.db.asJson(strUpdatedJson),
            id
        )

        return sql, strUpdatedJson

    def castDictToString(self, dctData):
        try:
            strData = json.dumps(dctData)
        except:
            strData = None

        return strData

    def getDataKoboFormdata(self, idParcelle, koboformEmptyTitle):
        if self.isFormPVRC(koboformEmptyTitle):
            whereTitle = "LOWER(UNACCENT(kfe.title)) LIKE LOWER(UNACCENT('%{}%'))".format(self.getKoboPVRCName().replace(" ", "%")
                                                                                          )
        else:
            whereTitle = "LOWER(UNACCENT(kfe.title)) = '{}'".format(
                koboformEmptyTitle)

        sql = """
            SELECT kfd.id, kfd.json, kfd.validation_status
            FROM kobo_form_data kfd
            INNER JOIN kobo_form_empty kfe ON kfe.id = kfd.kobo_form_empty_id
            WHERE kfd.id_parcelle = '{}'
            AND {}
            LIMIT 1
        """.format(idParcelle, whereTitle)

        res = self.db.selectAsArray(sql)
        return res[0] if res else False

    def getUniqFieldByTable(self, dctTable):
        dctData = dctTable['uniq_field_bureau_to_kobo']
        if not dctData:
            return False

        tplData = list(dctData.items())[0]
        return (tplData[1]['field'], tplData[1]['type'])

    def castItem(self, item):
        return "'{}'".format(item)

    def isExist(self, table, dctData):
        if self.isTableLoggerInstance(table):
            return False

        dctDataTbl = self.getConfigByTable(table)

        dctBurTable = dctDataTbl['bureau_table']
        tplUniqField = self.getUniqFieldByTable(dctBurTable)
        if not tplUniqField:
            return False

        uniqField, uniqType = tplUniqField

        sql = "SELECT {} as id FROM {} WHERE {}={} LIMIT 1".format(
            dctBurTable['id_field'],
            dctBurTable['table'],
            uniqField,
            self.formatValue(dctData[uniqField], uniqType),
        )

        res = self.db.fetchRow(sql)
        return res[0] if res else False

    def buildSqlInsertHistory(self, id, user, json):
        version = self.getVersion(id)
        nxtVersion = self.castItem(version+1)
        id = self.castItem(id)
        user = self.castItem(user)
        json = self.db.asJson(json)
        at_time = self.castItem(datetime.now())
        sql = "INSERT INTO historique.hist_kobo_form_data (id_object, user_name, created_at, action, json_value, version) VALUES (%s, %s, %s, %s, %s, %s );" % (
            id, user, at_time, "'update'", json, nxtVersion)
        return sql

    def getVersion(self, id_fiche):
        sql = """
            SELECT COUNT(id_object) FROM historique.hist_kobo_form_data
            WHERE id_object = '%s' and action = 'update'
        """ % id_fiche

        resultList = self.db.selectAsArray(sql)

        if not resultList or len(resultList) == 0:
            return 0

        return resultList[0]["count"]

    def buildSqlInsert(self, table, dctColumns, dctData):
        dctDataTbl = self.getConfigByTable(table)
        dctBurTbl = dctDataTbl['bureau_table']

        lstFields = []
        lstValues = []

        id_val = None

        # if id:
        #     lstFields.append('id')
        #     lstValues.append(id)

        for field, type in dctColumns.items():
            value = self.getValue('add', dctDataTbl, dctData, field)
            if value is None:
                continue

            if field == 'id':
                id_val = value

            lstValues.append(self.formatValue(value, type))
            lstFields.append(field)

        sql = "INSERT INTO {} ({}) VALUES ({}) ;".format(
            dctBurTbl['table'], ", ".join(lstFields), ", ".join(lstValues))
        return sql, id_val

    def buildSqlUpdate(self, table, dctColumns, dctData, idValue):
        dctDataTbl = self.getConfigByTable(table)
        dctBurTbl = dctDataTbl['bureau_table']

        if "save_temporary_id" in dctDataTbl and dctDataTbl["save_temporary_id"]:
            self.addMatchOldNewId(dctData[dctDataTbl['id_field']], idValue)

        lstData = []

        for field, type in dctColumns.items():
            value = self.getValue('update', dctDataTbl, dctData, field)
            if value is None:
                continue

            lstData.append("{}={}".format(
                field,
                self.formatValue(value, type)
            ))

        sql = "UPDATE {} SET {} WHERE {}='{}' ;".format(
            dctBurTbl['table'],
            ", ".join(lstData),
            dctBurTbl['id_field'],
            idValue
        )

        return sql

    def getValue(self, mode, dctDataTbl, dctData, field):
        dctBurTbl = dctDataTbl['bureau_table']
        dctMatchFields = dctBurTbl['match_fields_bureau_to_kobo']

        value = None

        if dctBurTbl['id_field'] == field:
            if mode == 'update':
                return None

            if "save_temporary_id" in dctDataTbl and dctDataTbl["save_temporary_id"]:
                value = self.db.getNewId(dctBurTbl['table'])
                if value:
                    self.addMatchOldNewId(
                        dctData[dctDataTbl['id_field']], value)

        elif field in dctMatchFields:
            dctFk = dctMatchFields[field]
            value = self.getMatchedIdByOldId(
                dctFk['table'], self.getDataByKey(dctData, dctFk['field']))

        elif field in ['geom']:
            geom = self.getDataByKey(dctData, field)
            if geom is None:
                return None

            value = "ST_Transform(ST_GeometryN(ST_CollectionExtract('{}'), 1), {})".format(
                geom,
                self.toProj
            )
        else:
            value = self.getDataByKey(dctData, field)

        return value

    def getConfigByTable(self, table):
        dctData = self.getTablesConfig()
        return dctData[table] if table in dctData else False

    def formatValue(self, value, type):
        dctTableColumnsType = self.getTableColumnsType()

        if type in dctTableColumnsType['boolean']:
            value = self.db.asBoolTristate(value)

        elif type in dctTableColumnsType['date']:
            value = self.db.asDate(value)

        elif type in dctTableColumnsType['integer']:
            value = self.db.asInt(value)

        elif type in dctTableColumnsType['numeric']:
            value = self.db.asFloat(value)

        elif type == 'USER-DEFINED':
            pass
        else:
            value = self.db.asString(value)

        return value

    def createParcelle(self, strData):
        dctData = self.castToJson(strData)
        if not dctData:
            return False

        fieldIdParcelle = self.getFieldIdParcelleInJsonNewDemande()
        if self.isExistParcelle(dctData[fieldIdParcelle]):
            return True

        dctXY = self.getXYPoint(
            dctData[self.getFieldGeomParcelleInJsonNewDemande()])
        if not dctXY:
            return False

        idParcelle = dctData[fieldIdParcelle]

        sql = """ 
            INSERT INTO parcelle (
                id, geom
            ) VALUES (
                '{}', {}
            ) ;
        """.format(
            idParcelle,
            self.buildSqlCreateGeomParcelle(dctXY)
        )

        sql += self.buildSqlLinkParcelleToLot(idParcelle)

        return self.db.query(sql)

    def getCode(self):
        return self.code

    def buildSqlLinkParcelleToLot(self, idParcelle):
        sql = """ 
            INSERT INTO lot_parcelle (
                id_lot, id_parcelle
            ) VALUES (
                '{}', '{}'
            ) ;
        """.format(
            idParcelle[0:9],
            idParcelle
        )

        return sql

    def getXYPoint(self, ptGeom):
        sql = """ 
            SELECT ST_X(geom) as x , ST_Y(geom) as y
            FROM (
                SElECT ST_Transform(ST_GeomFromText('POINT({} {})', {}), {}) as geom
            ) as tbl
        """.format(
            ptGeom[1],
            ptGeom[0],
            self.fromProj,
            self.toProj
        )

        res = self.db.selectAsArray(sql)

        return res[0] if res else False

    def buildSqlCreateGeomParcelle(self, dctXY):
        sql = " ST_MULTI(ST_MakeEnvelope({0} - {2}, {1} - {2}, {0} + {2}, {1} + {2}, {3})) " .format(
            dctXY['x'],
            dctXY['y'],
            self.ptDistancce,
            self.toProj
        )
        return sql

    def isExistParcelle(self, idParcelle):
        sql = "SELECT count(*) as total FROM parcelle WHERE id='{}'".format(idParcelle)
        res = self.db.fetchRow(sql)
        return res and res[0] > 0

    def castToJson(self, strData):
        try:
            dctData = json.loads(strData)
        except:
            dctData = False

        return dctData

    def isTableLoggerInstance(self, table):
        return self.tableLoggerInstance == table

    def isNewDemandeForm(self, strForm):
        dctData = self.getSettingsFormNewDemand()
        return strForm.find(dctData['title']) != -1

    def getColumnsByTable(self, table):
        sql = """ 
            SELECT column_name as column, data_type as type 
            FROM information_schema.columns 
            WHERE table_name = '{0}' AND column_name <> '{1}' 
        """.format(table, self.config.getGeomCf())

        res = self.db.selectAsArray(sql)
        if not res:
            return False

        dctData = {}

        for data in res:
            dctData[data['column']] = data['type']

        return dctData

    def getDataByKey(self, dctData, key):
        return dctData[key] if isinstance(dctData, dict) and key in dctData else None

    def copyAttachments(self, lstDir):
        if not self.downloadFile(lstDir):
            return False

        return self.uploadFile(lstDir)

    def downloadFile(self, lstDir):
        if not lstDir:
            return True

        try:
            oFTP = FTP(self.getParamsFtpKobo())
            return oFTP.download(lstDir)
        except Exception as e:
            print(e)
            return False

    def getListIdToDelete(self):
        return self.lstIdsToDelete

    def getCode(self):
        sql = "SELECT code FROM sys_code LIMIT 1"
        res = self.db.fetchRow(sql)
        return res[0] if res else False

    def getListLotByIds(self, lstIds):
        sql = """ 
            SELECT id, nom as label 
            FROM lot 
            WHERE id IN ('{}')
            ORDER BY label ASC
        """.format("', '".join(lstIds))

        return self.db.selectAsArray(sql)

    def getRootAttachementKobo(self):
        return self.rootAttachment

    def getParamsFtpKobo(self):
        return self.config.getParamsFtpKobo()

    def getParamsFtpBureau(self):
        return self.config.getParamsFtpBureau()

    def getInfoLot(self, idLot):
        sql = """ 
            SELECT
                (SELECT nom FROM lot WHERE id = '{}') as lot,
                (SELECT nom FROM bureau WHERE id = (SELECT code FROM sys_code LIMIT 1)) as bur
        """.format(
            idLot
        )

        res = self.db.selectAsArray(sql)
        return res[0] if res else False

    def uploadFile(self, lstDir):
        lstFiles = self.getListFileToUpload(lstDir)
        if not lstFiles:
            return True

        oFTP = FTP(
            self.getParamsFtpBureau()
        )
        return oFTP.upload(lstFiles)

    def getBureau(self):
        return self.dctBureau['nom']

    def getListFileToUpload(self, lstDir):
        rootAttachment = self.getRootAttachementKobo()
        if not rootAttachment:
            return False

        lstFiles = []

        for dctDir in lstDir:
            srcDir = dctDir['dest']
            idParcelle = dctDir['id_parcelle']
            if not idParcelle:
                continue

            targetDir = '{}/{}/{}/attachments/'.format(
                self.getBureau(),
                idParcelle,
                rootAttachment
            )

            for file in os.listdir(srcDir):
                srcFile = os.path.join(srcDir, file)
                if os.path.isdir(srcFile):
                    continue

                lstFiles.append({
                    'source': srcFile,
                    'target': '{}{}/{}'.format(
                        targetDir,
                        dctDir['formdata'],
                        file
                    )
                })

        return lstFiles

    def createDir(self, dir):
        os.makedirs(dir, exist_ok=True)
        return os.path.isdir(dir)

    def getCode(self):
        sql = "SELECT code FROM sys_code"
        res = self.db.selectAsArray(sql)
        return res[0]['code'] if res else False

    def getInfo(self):
        sql = """
            SELECT b.id, b.nom, b.code 
            FROM bureau b
            INNER JOIN sys_code s ON s.code = b.id 
            LIMIT 1
        """
        res = self.db.selectAsArray(sql)
        return res[0] if res else False

    def getListParcelleByLot(self, idLot):
        sql = """ 
            SELECT id_parcelle 
            FROM lot_parcelle 
            WHERE id_lot = '{}'
        """.format(idLot)

        res = self.db.selectAsArray(sql)
        return [dt['id_parcelle'] for dt in res] if res else False

    def buildUpdatedJson(self, json, dctDataFormdata):
        dctValidationStatus = self.castStringToDict(
            dctDataFormdata['validation_status'])
        oldJson = self.castStringToDict(dctDataFormdata['json'])
        json = self.castStringToDict(json)

        if not (dctValidationStatus and isinstance(dctValidationStatus, dict)):
            return oldJson

        for key, dctValue in dctValidationStatus.items():
            if not dctValue['error']:
                continue

            if key in json.keys():
                oldJson[key] = json[key]

        return oldJson

    def castStringToDict(self, value):
        if isinstance(value, dict):
            return value

        if not (isinstance(value, str) and value):
            return {}

        try:
            dctData = json.loads(value)
        except:
            dctData = {}

        return dctData

    def isFormPVRC(self, title):
        lstWordsPVRC = self.getKoboPVRCName().split(' ')

        for word in lstWordsPVRC:
            if word.lower().strip() not in title:
                return False

        return True

    def getKoboPVRCName(self):
        return self.config.getKoboPVRCName()
