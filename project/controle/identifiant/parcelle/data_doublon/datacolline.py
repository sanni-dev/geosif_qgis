# -*- coding: utf-8 -*-

import glob
import os
import datetime

from osgeo import ogr


class DataColline :

    lot_layer = "Lot"

    def __init__(self, geosif, bReturnExist=False, oDialogProgressBar=None):
        self.geosif = geosif
        self.bReturnExist = bReturnExist
        self.oDialogProgressBar = oDialogProgressBar
    
    def getBureau(self):
        return self.geosif.BL_name

    def getDirBureau(self):
        return self.geosif.BL_DIR + self.getBureau()

    def getLayerLot(self):
        return self.geosif.getLayer(self.lot_layer)

    def getLot(self):
        vlayer = self.getLayerLot()
        if not vlayer:
            return False

        for feat in vlayer.getFeatures():
            return feat.attribute('nom')
        
        return False
    
    def getColline(self, lot):
        lstLot = lot.split('-')
        return lstLot[0] if isinstance(lstLot, list) and len(lstLot) == 2 else False

    def getListDirLot(self, colline):
        dirBureau = self.getDirBureau()
        if not os.path.isdir(dirBureau):
            return []
        
        reg = '%s/%s-*' % (dirBureau, colline)
        return glob.glob(reg)

    def getFileDataLot(self, dirLot):
        dir = dirLot + '/qfield'

        lstDirData = [
            'importTAB',
            'importTABtmp'
        ]

        dirCurTabImport = self.getDirCurrentTabImport(dir)
        if dirCurTabImport:
            lstDirData.append(dirCurTabImport)

        
        for dirData in lstDirData:
            file = '%s/%s/data.gpkg' % (dir, dirData)
            if  os.path.exists(file):
                return file

        return False

    def makeDate(self, basename):
        lstBasename = basename.split('_')
        
        sdate = lstBasename[1]
        stime = lstBasename[2]
        try:
            return datetime.datetime(int(sdate[4:]), int(sdate[0:2]), int(sdate[2:4]), int(stime[0:2]), int(stime[2:4]), int(stime[4:]))
        except:
            return False

    def isValidBasenameImportTab(self, basename):
        lstBasename = basename.split('_')
        if not isinstance(lstBasename, list) or len(lstBasename) != 3:
            return False
        
        sdate = lstBasename[1]
        stime = lstBasename[2] 

        return (len(sdate) == 8 and len(stime) == 6)

    def getDirCurrentTabImport(self, dir):
        reg = '%s/importTAB_*' % dir

        lstDir = glob.glob(reg) 
        if not lstDir:
            return False
        
        lstDir = [dir for dir in lstDir if self.isValidBasenameImportTab(os.path.basename(dir))]
        if not lstDir:
            return False

        if len(lstDir) == 1:
            return os.path.basename(lstDir[0])

        lastBaseName = os.path.basename(lstDir[0])    
        lastDate = self.makeDate(lastBaseName)

        if not lastDate:
            return lastBaseName
        
        for dir in lstDir[1:]:
            basename = os.path.basename(dir)
            oDate = self.makeDate(basename)

            if not oDate:
                continue
                
            if oDate > lastDate:
                lastDate = oDate
                lastBaseName = basename

        return lastBaseName

    def getDoublon(self, lstCodeParcelle, lstCodeDoublonAll):
        lstCodeBoublon = []

        if not lstCodeParcelle:
            return (lstCodeBoublon, lstCodeDoublonAll)

        valueProgress = 100 / 3
        valueProgressEnd = valueProgress * 2

        lot = self.getLot()
        if not lot:
            self.updateProgressBar(valueProgressEnd)
            return (lstCodeBoublon, lstCodeDoublonAll)

        colline = self.getColline(lot)
        if not colline:
            self.updateProgressBar(valueProgressEnd)
            return (lstCodeBoublon, lstCodeDoublonAll)
        
        lstDir = self.getListDirLot(colline)
        if not lstDir:
            self.updateProgressBar(valueProgressEnd)
            return (lstCodeBoublon, lstCodeDoublonAll)

        total = len(lstCodeParcelle)
        totalDir = len(lstDir)

        iSteps = valueProgress / (total * totalDir)
        valueProgressEndDir = iSteps * total

        for dir in lstDir:
            if os.path.basename(dir) == lot:
                valueProgress += valueProgressEndDir
                self.updateProgressBar(valueProgress)
                continue

            file = self.getFileDataLot(dir)
            if not file:
                valueProgress += valueProgressEndDir
                self.updateProgressBar(valueProgress)
                continue
            
            oSourceOgr = self.createSourceData(file)

            lstParcelle = self.getListParcelle(oSourceOgr)
            if not lstParcelle:
                valueProgress += valueProgressEndDir
                self.updateProgressBar(valueProgress)
                continue

            for code in lstCodeParcelle:
                valueProgress += iSteps
                self.updateProgressBar(valueProgress)
                
                if code not in lstCodeDoublonAll and code in lstParcelle:
                    lstCodeDoublonAll.append(code)

                    lstCodeBoublon.append({
                        'code' : code,
                        'lot' : os.path.basename(dir)
                    })

                    if self.bReturnExist:
                        return (lstCodeBoublon, lstCodeDoublonAll)
        
        return (lstCodeBoublon, lstCodeDoublonAll)
    
    def createSourceData(self, file):
        return ogr.Open(file, update=False)
    
    def destroySourceData(self, oSourceOgr):
        oSourceOgr.Destroy()
    
    def getLayerParcelle(self, oSourceOgr):
        return oSourceOgr.GetLayer(self.geosif.id_layer_parcelle)
    
    def getListParcelle(self, oSourceOgr):
        vLayer = self.getLayerParcelle(oSourceOgr)
        if not vLayer:
            self.destroySourceData(oSourceOgr)
            return False

        lstData = []

        for feat in vLayer :
            lstData.append(feat.GetField('id'))
        
        self.destroySourceData(oSourceOgr)

        return lstData
    
    def updateProgressBar(self, value):
        if self.bReturnExist:
            return
        
        self.oDialogProgressBar.updateProgress(value)
