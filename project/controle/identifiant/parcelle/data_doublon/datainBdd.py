# -*- coding: utf-8 -*-

from GeoSIF.utils.db import Db


class DataInBdd :

    def __init__(self, geosif, bReturnExist=False, oDialogProgressBar=None):
        self.geosif = geosif
        self.bReturnExist = bReturnExist
        self.oDialogProgressBar = oDialogProgressBar
        self.db = Db(self.geosif.role)

    def getDoublon(self, lstCodeParcelle, lstCodeDoublonAll):
        lstCodeDoublon = []

        if not lstCodeParcelle:
            return lstCodeDoublon

        sql = self.buildSql(lstCodeParcelle, lstCodeDoublonAll) 
        if not sql:
            return lstCodeDoublon
            
        lstData = self.db.selectAsArray(sql)
        if not lstData:
            self.updateProgressBar(100)
            return lstCodeDoublon
        
        if self.bReturnExist:
            return [lstData[0]['id']]

        valueProgressAction = 100 / 3
        valueProgress = valueProgressAction * 2
        iSteps = valueProgressAction / len(lstData)

        for data in lstData:
            valueProgress += iSteps
            lstCodeDoublon.append(data['id'])

            self.updateProgressBar(valueProgress)
        
        return lstCodeDoublon

    def buildWhere(self, lstCodeParcelle, lstCodeDoublonAll):
        lstCodeParcelle = [str(code) for code in lstCodeParcelle if code not in lstCodeDoublonAll]
        return "', '".join(lstCodeParcelle)
    
    def buildSql(self, lstCodeParcelle, lstCodeDoublonAll):
        where  = self.buildWhere(lstCodeParcelle, lstCodeDoublonAll)
        if not where:
            return False

        sql = """ 
            SELECT id 
            FROM main_geom 
            WHERE id IN ('%s')
        """ % where

        if self.bReturnExist:
            sql += " LIMIT 1"

        return sql
    
    def updateProgressBar(self, value):
        if self.bReturnExist:
            return
        
        self.oDialogProgressBar.updateProgress(value)