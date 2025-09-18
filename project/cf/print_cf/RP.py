# -*- coding: utf-8 -*-

from .rp.RPOcm import RPOcm
from .rp.RPOgcf import RPOgcf


class RP:
    
    # def __init__(self, oCanvas, aData):
    #     self.initPrintRp(oCanvas, aData)

    def __init__(self, oCanvas, aData):
        self.oPrintRp = RPOgcf(oCanvas, aData)
    
    def initPrintRp(self, oCanvas, aData):
        consistance =  self.getDataBykey(aData['demande'], 'consistance')
        if consistance:
            self.oPrintRp = RPOcm(oCanvas, aData)
        else:
            self.oPrintRp = RPOgcf(oCanvas, aData)
    
    def getoPrintRp(self):
        return self.oPrintRp
    
    def getDataBykey(self, aData, key):
        if type({}) != type(aData) or key not in aData.keys() or not aData[key]:
            return False

        return str(aData[key]).strip()
    
    # def drawpdf(self, bolInit, bolEnd):
    #     self.getoPrintRp().drawpdf(bolInit=bolInit, bolEnd=bolEnd) drawpdfDebutFin

    def drawpdf(self, bolInit, bolEnd, bUnity):
        self.oPrintRp.drawpdf(bolInit=bolInit, bolEnd=bolEnd, bUnity=bUnity)

    def drawpdfDebutFin(self, bolInit, bolEnd):
        self.oPrintRp.drawpdfDebutFin(bolInit=bolInit, bolEnd=bolEnd)