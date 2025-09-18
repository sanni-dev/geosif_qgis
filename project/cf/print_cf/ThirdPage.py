# -*- coding: utf-8 -*-

from .third_page.ThirdPageOcm import ThirdPageOcm
from .third_page.ThirdPageOgcf import ThirdPageOgcf


class ThirdPage:
    
    def __init__(self, oCanvas, aData):
        self.initPrintThirdPage(oCanvas, aData)
    
    def initPrintThirdPage(self, oCanvas, aData):
        # consistance =  self.getDataBykey(aData['demande'], 'consistance')
        self.oPrintThirdPage = ThirdPageOcm(oCanvas, aData)
        # if consistance:
        #     self.oPrintThirdPage = ThirdPageOcm(oCanvas, aData)
        # else:
        #     self.oPrintThirdPage = ThirdPageOgcf(oCanvas, aData)
    
    def getoPrintThirdPage(self):
        return self.oPrintThirdPage
    
    def getDataBykey(self, aData, key):
        if type({}) != type(aData) or key not in aData.keys() or not aData[key]:
            return False

        return str(aData[key]).strip()
    
    def drawpdf(self):
        self.getoPrintThirdPage().drawpdf()