# -*- coding: utf-8 -*-
"""
/***************************************************************************
 parametre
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
import os 

from functools import partial

from PyQt5.QtWidgets import QMessageBox

from project.utils.db import Db

class BddParametre:

    def __init__(self, parent=None):
        self.parent = parent
        self.db = Db()

        self.bdd_default_port = 5432
        self.ssh_default_port = 22

        self.error = []

    def addError(self, error):
        self.error.append(error)
    
    def initError(self):
        self.error = []
    
    def getError(self):
        return self.error
    
    def getParent(self):
        return self.parent

    def setSignal (self):
        parent = self.getParent()

        lstMethod = self.getMethodList()
        for lst in lstMethod:
            parent.Bdd_tabWidget.currentChanged.connect(lst)

    def getMethodList(self):
        lstMethod = [
            self.onToggleTabWidget,
            self.getSysCode,
            self.getListIndex,
            self.getListFields,
            self.getParamsBdd,
        ]

        return lstMethod
    
    def onToggleTabWidget(self, index):
        parent = self.getParent()
        code = self.getSysCode(index)

        if code == False:
            code = ''

        if index == 0:
            parent.bdd_sys_code_at.setText(str(code))
        elif index == 1:
            parent.bdd_sys_code_bureau.setText(str(code))

    def getSysCode(self, index):
        if not index == 2:
            if self.checkSysCode(index):
                return self.checkSysCode(index)
            
            # db_connect = self.testConnection(index)

            # if db_connect == False:
            #     print(f'not connected.')
            #     return False

            # connector = db_connect['connector']

            # oDb = Db(connector=connector)
            # bConnected = oDb.isConnected()

            # if not bConnected:
            #     print(f'not connected. Ddname : {connector["dbname"]}')
            #     return False

            # sql = """
            #         SELECT code FROM sys_code
            #     """
            
            # res = oDb.selectAsArray(sql)
            # if len(res) == 0:
            #     return ''
            
            # return res[0]['code']
            return False

    def updateSysCode(self, index):
        parent = self.getParent()
        if not index == 2:
            db_connect = self.testConnection(index)

            if db_connect == False:
                if index == 0:
                    QMessageBox.warning(None, "Erreur", "Non connecté! Le code atelier ne sera pas pris en compte", QMessageBox.Ok)
                else:
                    QMessageBox.warning(None, "Erreur", "Non connecté! Le code bureau ne sera pas pris en compte", QMessageBox.Ok)
                return False

            connector = db_connect['connector']

            oDb = Db(connector=connector)
            bConnected = oDb.isConnected()

            if not bConnected:
                print(f'not connected. Ddname : {connector["dbname"]}')
                return False

            text_code = ''

            if index == 0:
                text_code = parent.bdd_sys_code_at.text()
            else:
                text_code = parent.bdd_sys_code_bureau.text()

            if text_code == '':
                return False

            sql = """
                    DELETE FROM sys_code;
                    INSERT INTO sys_code(code)
                    VALUES ('{}')
                """.format(text_code)
            
            res = oDb.query(sql)
            if not res:
                return False
            
            return True
    
    def getValueLineEdit(self, field):
        return self.getParent().getValueLineEdit(field)

    def getParamsBdd (self, index):
        parent = self.getParent()

        if index == 0:
            host = self.getValueLineEdit(parent.bdd_host_at)
            port = self.getValueLineEdit(parent.bdd_port_at)
            password = self.getValueLineEdit(parent.bdd_password_at)
            dbname = self.getValueLineEdit(parent.bdd_name_at)
            user = self.getValueLineEdit(parent.bdd_user_at)
        elif index == 1:
            host = self.getValueLineEdit(parent.bdd_host_bl_pple)
            port = self.getValueLineEdit(parent.bdd_port_bl_pple)
            password = self.getValueLineEdit(parent.bdd_password_bl_pple)
            dbname = self.getValueLineEdit(parent.bdd_name_bl_pple)
            user = self.getValueLineEdit(parent.bdd_user_bl_pple)
        else:
            host = self.getValueLineEdit(parent.bdd_host_bl_kobo)
            port = self.getValueLineEdit(parent.bdd_port_bl_kobo)
            password = self.getValueLineEdit(parent.bdd_password_bl_kobo)
            dbname = self.getValueLineEdit(parent.bdd_name_bl_kobo)
            user = self.getValueLineEdit(parent.bdd_user_bl_kobo)
        
        return (host, port, dbname, user, password)
    
    def getParamsFtp (self, index):
        parent = self.getParent()

        if index == 0:
            host = self.getValueLineEdit(parent.ftp_host_at)
            user = self.getValueLineEdit(parent.ftp_user_at)
            password = self.getValueLineEdit(parent.ftp_password_at)            
        elif index == 1:
            host = self.getValueLineEdit(parent.ftp_host_bl_pple)
            user = self.getValueLineEdit(parent.ftp_user_bl_pple)
            password = self.getValueLineEdit(parent.ftp_password_bl_pple)   
        else:
            host = self.getValueLineEdit(parent.ftp_host_kobo)
            user = self.getValueLineEdit(parent.ftp_user_kobo)
            password = self.getValueLineEdit(parent.ftp_password_kobo)   
        
        return (host, user, password)
    
    def isComplete(self, index):
        return not self.containsBlankValue(self.getParamsBdd(index))
    
    def isCompleteFtp(self, index):
        return not self.containsBlankValue(self.getParamsFtp(index))
    
    def containsBlankValue(self, lstData):
        for data in lstData:
            if str(data).strip() == '':
                return True
        
        return False
    
    def getFileName(self, index):
        fileName =  "data_BL.json"

        if index == 0:
            fileName =  "data_AT.json"
        elif index == 2:
            fileName =  "data_kobo_BL.json" 
        
        return fileName

    def testConnection(self, index):
        bdd_host, bdd_port, bdd_dbname, bdd_user, bdd_password = self.getParamsBdd(index)

        connector = {
            "host" : bdd_host,
            "dbname" : bdd_dbname,
            "user" : bdd_user,
            "port" : int(bdd_port),
            "password" : bdd_password,
            "date_format" : "FR",
            "isSshTunnel" : False,
        }

        oDb = Db(connector=connector)
        bConnected = oDb.isConnected()
        if not bConnected:
            print(f'not connected. Ddname : {connector["dbname"]}')
            return False

        params = {
            'date_format': self.getDateFormat(oDb),
            'connector': connector
        }
        
        return params

    def getDateFormat(self, oDb):
        dateFormat = ""

        sql = "SELECT '23/02/2020'::date"
        
        try:
            resp = oDb.selectAsArray(sql)
            dateFormat = "fr" if resp else "en"
        except:
            dateFormat = "en"

        oDb.closeConnection()

        return dateFormat

    def save(self):
        self.initError() 

        parent = self.getParent()
        current_index = parent.Bdd_tabWidget.currentIndex()

        lstIndex = self.getListIndex(current_index)

        lstMessageSucces = []

        for index in lstIndex:
            dctMessage = self.getMessage(index)

            if not self.isComplete(index):
                self.addError(dctMessage["incomplete"])
                continue

            if not self.isCompleteFtp(index):
                self.addError(dctMessage["incomplete"])
                continue

            db_connect = self.testConnection(index)
            if not db_connect:
                #♥QMessageBox.warning(None, "Erreur", "On ne trouve pas le hôte ", QMessageBox.Ok)
                self.addError("On ne trouve pas le hôte demandé")
            else:
                dateFormat = db_connect['date_format']
                if not dateFormat:
                    self.addError(dctMessage["not_connected"])
                    continue
            
                if not self.write(index, dateFormat):
                    self.addError(dctMessage["error"])
                    continue

            self.updateSysCode(index)
            
            lstMessageSucces.append(dctMessage['success'])
        
        return lstMessageSucces
    
    def formatData(self, index):
        ftp_host, ftp_user, ftp_password = self.getParamsFtp(index)
        bdd_host, bdd_port, bdd_dbname, bdd_user, bdd_password = self.getParamsBdd(index)
        
        dctData = {
            "host": bdd_host,
            "port": bdd_port,
            "password": bdd_password,
            "dbname": bdd_dbname,
            "user": bdd_user,
            "ftp" : {
                "host" : ftp_host,
                "user" : ftp_user,
                "password" : ftp_password
            }
        }

        return dctData

    def write(self, index, dateFormat):
        parent = self.getParent()
        dctData = self.formatData(index) 
        dctData['date_format'] = dateFormat

        if index == 0:
            text_code = parent.bdd_sys_code_at.text()
            dctData['code'] = text_code
        elif index == 1:
            text_code = parent.bdd_sys_code_bureau.text()
            dctData['code'] = text_code
        
        return parent.write(self.getFileName(index), dctData)

    def getMessage(self, index):
        if index == 0:
            dataBase = 'Atelier'
        elif index == 1:
            dataBase = 'Bureau principale'
        else:
            dataBase = 'Bureau Kobo'

        dctMessage = {
            "incomplete" : "Veuillez remplir les champs obligatoires pour la configuration de la base de données %s." % dataBase,
            "not_connected" : "Erreur lors de la connexion à la base de données %s" % dataBase,
            "error" : "Erreur lors de l'enregistrement de la configuration de la base de données %s" % dataBase,
            "success" : "Configuration de la base de données %s enregistrée avec succès" % dataBase
        }

        return dctMessage 
    
    def setValueLineEdit(self, field, value):
        self.getParent().setValueLineEdit(field, value)
    
    def getKeyValue(self, dctData, key):
        return self.getParent().getKeyValue(dctData, key)
    
    def read(self, fileName):
        return self.getParent().read(fileName)

    def loadParams (self):
        lstIndex = [0, 1, 2]

        for index in lstIndex:
            dctData = self.read(self.getFileName(index))
            if not dctData:
                continue
            
            lstData = self.castAsListData(dctData,index) 
            lstFields = self.getListFields(index)

            for i, data in enumerate(lstData):
                self.setValueLineEdit(lstFields[i], data)

    def initParams(self):
        parent = self.getParent()
        self.loadParams()
        # sys_code = self.getSysCode(0)
        # if sys_code == False:
        #     sys_code = ''
        # parent.bdd_sys_code_at.setText(str(sys_code))

    def checkSysCode(self, index):
        dctData = self.read(self.getFileName(index))
        sys_code = self.getKeyValue(dctData, 'code')

        if not sys_code:
            return False
        else:
            return sys_code
    
    def castAsListData(self, dctData, index):
        bdd_port = self.getKeyValue(dctData, 'port')
        dctDataFtp = self.getKeyValue(dctData, 'ftp')
        if not bdd_port:
            bdd_port = self.bdd_default_port

        if index == 2:
            lstData = [
                self.getKeyValue(dctData, 'host'),
                bdd_port,
                self.getKeyValue(dctData, 'password'),
                self.getKeyValue(dctData, 'dbname'),
                self.getKeyValue(dctData, 'user'),
                self.getKeyValue(dctDataFtp, 'host'),
                self.getKeyValue(dctDataFtp, 'user'),
                self.getKeyValue(dctDataFtp, 'password'),
            ]
        else:
            lstData = [
                self.getKeyValue(dctData, 'code'),
                self.getKeyValue(dctData, 'host'),
                bdd_port,
                self.getKeyValue(dctData, 'password'),
                self.getKeyValue(dctData, 'dbname'),
                self.getKeyValue(dctData, 'user'),
                self.getKeyValue(dctDataFtp, 'host'),
                self.getKeyValue(dctDataFtp, 'user'),
                self.getKeyValue(dctDataFtp, 'password'),
            ]

        return lstData
        
    def getListFields(self, index):
        parent = self.getParent()

        if index == 0:
            lstFields = [
                parent.bdd_sys_code_at,
                parent.bdd_host_at,
                parent.bdd_port_at,
                parent.bdd_password_at,
                parent.bdd_name_at,
                parent.bdd_user_at,
                parent.ftp_host_at,
                parent.ftp_user_at,
                parent.ftp_password_at
            ]

        elif index == 1:
            lstFields = [
                parent.bdd_sys_code_bureau,
                parent.bdd_host_bl_pple,
                parent.bdd_port_bl_pple,
                parent.bdd_password_bl_pple,
                parent.bdd_name_bl_pple,
                parent.bdd_user_bl_pple,
                parent.ftp_host_bl_pple,
                parent.ftp_user_bl_pple,
                parent.ftp_password_bl_pple
            ]

        else:
            lstFields = [
                parent.bdd_host_bl_kobo,
                parent.bdd_port_bl_kobo,
                parent.bdd_password_bl_kobo,
                parent.bdd_name_bl_kobo,
                parent.bdd_user_bl_kobo,
                parent.ftp_host_kobo,
                parent.ftp_user_kobo,
                parent.ftp_password_kobo
            ]
        
        return lstFields
    
    def getListIndex (self, index):
        lstIndex = [index]
        
        return lstIndex

    def isExistParams (self, lstIndex):
        for index in lstIndex:
            path = os.path.join(self.getDir(), self.getFileName(index))
            if not os.path.exists(path):
                return False
        
        return True

    def getDir(self):
        return self.getParent().getDir()