# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Db
                                 A QGIS plugin
 Plugin gestion du SIF du Tchad
                              -------------------
        begin                : 2017-06-16
        git sha              : $Format:%H$
        copyright            : (C) 2017 by SIGMA Technologies
        email                : info@sigma-technologies.mg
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
import json
import pathlib
import psycopg2

from config import Config
from qgis.utils import iface


class SingleCon(object):
    connectedmain = False
    cursormain = False
    connectedkobo = False
    cursorkobo = False

    def isConnected(self, project=True):
        return self.connectedmain

    def setDbNameProject(self, dbname):
        self.dbname = dbname

    def getMainCursor(self):
        return self.cursormain

    def setMainCursor(self, cursormain):
        self.cursormain = cursormain

    def setKoboCursor(self, cursorkobo):
        self.cursorkobo = cursorkobo

    def getKoboCursor(self):
        return self.cursorkobo

    def getRessource(self):
        return self.cursor.connector

    def getConn(self, isKobo=False):
        if not isKobo:
            return self.getMainCursor()
        else:
            return self.getKoboCursor()

    def setConn(self, conn, isKobo=False):
        if not isKobo:
            self.setMainCursor(conn)
        else:
            self.setKoboCursor(conn)

    def close(self, isMain=False):
        if self.getMainCursor() and not self.getMainCursor().closed:
            self.getMainCursor().close()
        return self.setMainCursor(False)
    
class Db:
    host = None
    dbname = None
    user = None
    password = None
    connected = False
    dateVersion = None

    isSshTunnel = False
    server_ssh_host = None
    server_ssh_user = None
    server_ssh_password = None
    server_ssh_port = 22

    encodage = 'utf-8'

    def __init__(self, isKobo=False, connector=None):
        self.config = Config()
        self.isKobo = isKobo

        if connector is None:
            connector = self.getConnector()

        self.loadParams(connector)
        self.connect()

        self.strError = ''

    def readParams(self):
        filePath = self.getFilePath()
        if not os.path.exists(filePath):
            return False

        params = ""

        file = open(filePath, "r")
        if not file:
            return False

        for line in file:
            params += line

        file.close()

        return json.loads(params)

    def getFileName (self):
        if self.isBureau():
            if self.isKobo :
                return "data_kobo_BL.json"
            else :
                return "data_BL.json"
        else :
            return "data_AT.json"

    def getDir(self):
        return self.config.getDirConfig()

    def getFilePath(self):
        return os.path.join(self.getDir(), self.getFileName())

    def isSSHConfig(self, paramsBdd):
        if "ssh" not in paramsBdd:
            return False

        if type(paramsBdd["ssh"]) is dict :
            return True

        return False

    def getConnector(self):

        paramsBdd = self.readParams()

        connector = {
            "host" : paramsBdd["host"],
            "dbname" : paramsBdd["dbname"],
            "user" : paramsBdd["user"],
            "port" : int(paramsBdd["port"]),
            "password" : paramsBdd["password"],
            "date_format" : paramsBdd["date_format"],
            "isSshTunnel" : self.isSSHConfig(paramsBdd)
        }

        if self.isSSHConfig(paramsBdd):
            paramsSsh = self.getParamsSsh(paramsBdd)
            connector["server_ssh_host"] = paramsSsh["host"]
            connector["server_ssh_user"] = paramsSsh["user"]
            connector["server_ssh_password"] = paramsSsh["password"]
            connector["server_ssh_port"] = int(paramsSsh["port"])

        return connector

    def getParamsSsh(self, paramsBdd):
        return paramsBdd["ssh"]

    def isBureau(self):
        return self.config.isBureau()

    def asInt(self, strValue):
        if strValue == None or strValue == "":
            return "null"
        return str(int(strValue))
    
    def asFloat(self, strValue):
        if strValue == None or strValue == "":
            return "null"
        return str(float(strValue))
    
    def getNewId(self, table):
        sql = "SELECT getkey('" + table + "') as newid " 
        res = self.selectAsArray(sql) 
        return res[0]["newid"]
    
    def asString(self, strValue):
        if strValue == None or strValue == "":
            return "null"
        
        try:
            strValue = str(strValue)
        except:
            strValue = str(strValue.encode("utf-8"))
        
        strValue = strValue.replace("'", "''")  
        return "'"+strValue+"'"

    def asJson(self, strValue):
        if strValue == None or strValue == "":
            return "null"

        try:
            strValue = str(strValue)
        except:
            strValue = str(strValue.encode("utf-8"))

        strValue = strValue.replace("'", "''")
        strValue = strValue.replace('"', '\\"')
        return strValue
    
    def asText(self, strValue):
        strValue = self.asString(strValue)
        strValue.replace("\n", "<br>")
        return strValue
    
    def asDate(self, strValue):
        if strValue == None or strValue == "":
            return "null"
        
        if(self.dateVersion == "fr"): 
            return "'"+strValue+"'"
        
        strValue = strValue.replace("-", "/")
        strValue = strValue.replace(".", "/")
        
        aDate = strValue.split('/')
        
        d = aDate[0]
        m = aDate[1]
        y = aDate[2]
        
        newValue = m+"/"+d+"/"+y 
          
        return "'"+newValue+"'"
        
    def asBool(self, strValue):
        if strValue:
            return "true"
        else:
            return "false"
            
    def asBoolTristate(self, strValue):
        if strValue == True or str(strValue).lower()  in ['true', 't', 'oui', 'o']:
            return "true"
        elif strValue == False or str(strValue).lower()  in ['false', 'f', 'non', 'n']:
            return "false"
        else:
            return "null"

    def isAlreadyConnected(self):
        if self.dbname is None:
            return False

        if not self.isKobo:
            if iface.conn.getMainCursor():
                if not iface.conn.getMainCursor().closed:
                    return True
                return False
        else:
            if iface.conn.getKoboCursor():
                if not iface.conn.getKoboCursor().closed:
                    return True
                return False

    def connect(self):
        if(self.connected == False):
            try:
                strConnection =  "dbname='"+self.dbname+"'"
                strConnection +=  "user='"+self.user+"'"
                strConnection +=  "host='"+self.host+"'"
                strConnection +=  "password='"+self.password+"'"
                strConnection +=  "port='"+str(self.port)+"'"

                if not self.isAlreadyConnected():
                    self.conn = psycopg2.connect(strConnection)
                    self.conn.autocommit = True
                    self.connected = True
                    self.curRessource = self.conn.cursor()
                    iface.conn.setConn(self.conn, self.isKobo)
                else:
                    self.conn = iface.conn.getConn(self.isKobo)
                    self.curRessource = self.conn.cursor()
                    self.connected = True

                return True
                
            except:
                self.displayError("Connection failed")
                return False

    def isConnected(self):
        return self.connected
    
    def toString(self, value):
        if(value is None): 
            return " "
        elif(isinstance(value,(int,int))):
            return str(value)
        elif(isinstance(value,(float))):
            return str(value)
        return value 
    
    def displayError(self, errorMsg):
        print(errorMsg)
        return errorMsg
        
        
    def fetchRow(self, strSql):
        bRes = self.query(strSql)
        if(bRes == False):
            return False
        else:
            rows = self.curRessource.fetchone()
            if(rows is None) : 
                return False 
        return rows 
    
    
    def getPrimaryKey(self, table): 
        strSql = "SELECT c.column_name FROM " 
        strSql += "information_schema.table_constraints tc " 
        strSql += "JOIN information_schema.constraint_column_usage AS ccu USING (constraint_schema, constraint_name) " 
        strSql += "JOIN information_schema.columns AS c ON c.table_schema = tc.constraint_schema " 
        strSql += "AND tc.table_name = c.table_name AND ccu.column_name = c.column_name "
        strSql += "where constraint_type = 'PRIMARY KEY' and tc.table_name = '"+str(table)+"'" 
        
        res = self.fetchRow(strSql)
        
        if(res == False):
            return False
         
        return res[0]
        
                
    def getField(self):
        columnName = []
        for elt in self.curRessource.description:
            columnName.append(elt[0])
        return columnName
    
    def loadParams(self, connector):

        self.dbname = connector["dbname"]
        self.host = connector["host"]
        self.user = connector["user"]
        self.password = connector["password"]
        self.port = connector["port"]
        self.dateVersion = connector["date_format"]

        if connector["isSshTunnel"] :
            self.isSshTunnel = True
            self.server_ssh_host = connector["server_ssh_host"]
            self.server_ssh_user = connector["server_ssh_user"]
            self.server_ssh_password = connector["server_ssh_password"]
            self.server_ssh_port = connector["server_ssh_port"]
    
    def select(self, strSql):
        bRes = self.query(strSql)
        if(bRes == False):
            return []
        else:
            rows = self.curRessource.fetchall()
        return rows 
    
    def selectAsArray(self, strSql):
        bRes = self.query(strSql)
        if(bRes == False):
            return []
        else:
            rows = self.curRessource.fetchall()
            if(rows is None) : 
                return []
             
            resultList = []  
            aField = self.getField()
            
            for data_out in rows:  
                tmp = {} 
                for index in range(len(aField)):
                    tmp[aField[index]] = data_out[index]
                    
                resultList.append(tmp)       
        return resultList 
    
    def getIdentNationale(self):
        sql = "SELECT ident FROM authent.identnational" 
        res = self.selectAsArray(sql) 
        return res[0]["ident"] 
       
    def query(self, strSql, bImport=False):
        try:
            self.curRessource.execute(strSql)
            return True
        except psycopg2.DatabaseError as e:
            print(e)
            if not bImport:
                self.displayError("Requette failed : "+ strSql)
            else:
                self.setError(str(e)) ;

            return False
        except:
            self.displayError("Requette failed : "+ strSql)
            return False
        
    def getNextSeq(self, seq):
        sql = "SELECT nextval('"+seq+"') as newid " 
        res = self.selectAsArray(sql) 
        return res[0]["newid"]
        
    def getNextIdBySeq(self, prefix, seq):
        sql = "SELECT concat('"+prefix+"', '-', nextval('"+seq+"')) as newid " 
        res = self.fetchRow(sql) 
        return res[0]
    
    def setError(self, error):
        self.strError = error
    
    def getError(self):
        return self.strError
        
    def queryDech(self, strSql):
        self.err_q_dech = {}
        try:
            self.curRessource.execute(strSql)
            return True 
        except psycopg2.DatabaseError as e:
            self.err_q_dech["sql"] = strSql
            self.err_q_dech["error"] = str(e)

            return False
        except:
            self.displayError("Requette failed : "+ strSql)
            return False
    
    def closeConnection (self):
        """
        oSingleCon = SingleCon()
        con = oSingleCon.getCursor()
        con.close()

        SingleCon.connected = False
        """
        self.conn.close()
        self.connected = False
    
    def asJson(self, strValue):
        if strValue == None or strValue == "":
            return "null"
        
        try:
            strValue = str(strValue)
        except:
            strValue = str(strValue.encode("utf-8"))

        strValue = strValue.replace("'", "''")
        
        return "'"+strValue+"'"

    def getFieldsFromTable(self, tablename, schema="public"):
        sql = """
            SELECT column_name, udt_name FROM information_schema.columns 
            WHERE table_schema = '%s' AND table_name = '%s'
        """ % (schema, tablename)

        res = self.selectAsArray(sql)
        if not res or len(res) == 0:
            return False

        return res