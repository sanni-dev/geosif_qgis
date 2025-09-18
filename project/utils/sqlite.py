# -*- coding: utf-8 -*-
import os
import sqlite3
import datetime

class SqliteDb:
    isConnected = False
    def __init__(self, file):
        if not os.path.exists(file):
            return False

        self.file = file
        self.connect()

    def setIsConnected(self, bConected):
        self.isConnected = bConected

    def asInt(self, strValue):
        if strValue == None or strValue == "":
            return "null"
        return str(int(strValue))

    def asFloat(self, strValue):
        if strValue == None or strValue == "":
            return "null"
        return str(float(strValue))

    def asBool(self, strValue):
        if strValue:
            return "true"
        else:
            return "false"

    def asString(self, strValue):
        if strValue == None or strValue == "":
            return "null"

        try:
            strValue = str(strValue)
        except:
            strValue = str(strValue.encode("utf-8"))

        strValue = strValue.replace("'", "''")
        return "'" + strValue + "'"

    def asText(self, strValue):
        strValue = self.asString(strValue)
        strValue.replace("\n", " ")
        return strValue

    def isValidDate(self, date_text):
        try:
            if date_text != datetime.datetime.strptime(date_text, "%d/%m/%Y").strftime("%d/%m/%Y"):
                raise ValueError
            return True
        except ValueError:
            return False

    def getDateVersion(self):
        return "fr"

    def asDate(self, strValue):
        if strValue == None or strValue == "":
            return "null"

        if not self.isValidDate(str(strValue).strip()):
            return "null"

        if (self.getDateVersion() == "fr"):
            return "'" + strValue + "'"

        strValue = strValue.replace("-", "/")
        strValue = strValue.replace(".", "/")

        aDate = strValue.split('/')

        d = aDate[0]
        m = aDate[1]
        y = aDate[2]

        newValue = m + "/" + d + "/" + y

        return "'" + newValue + "'"

    def connect(self):
        conn = None
        try:
            conn = sqlite3.connect(self.file)
        except:
            return False

        self.setIsConnected(True)
        self.conn = conn
        self.curRessource = self.conn.cursor()


    def getField(self):
        columnName = []
        for elt in self.curRessource.description:
            columnName.append(elt[0])
        return columnName

    def selectAsArray(self, strSql):
        if not self.isConnected:
            return []

        cursor = self.curRessource.execute(strSql)
        if (cursor == False):
            return []
        else:
            rows = self.curRessource.fetchall()
            if (rows is None):
                return []

            resultList = []
            aField = self.getField()

            for data_out in rows:
                tmp = {}
                for index in range(len(aField)):
                    tmp[aField[index]] = data_out[index]

                resultList.append(tmp)


        return resultList

    def query(self, sql):
        cur = self.conn.cursor()
        try:
            cur.execute(sql)
        except:
            return False
        self.conn.commit()
        return True

    def close(self):
        self.conn.close()


