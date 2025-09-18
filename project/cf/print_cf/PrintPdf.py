# -*- coding: utf-8 -*-

from secrets import token_hex
from reportlab.pdfgen.canvas import Canvas 
from reportlab.lib.pagesizes import letter, landscape, A3
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER

from .SecondPage import SecondPage
from .FirstPage import FirstPage
from .ThirdPage import ThirdPage
from .RP import RP
from .data import Data


class PrintPdf:
    
    x = 842
    y = 595.22
    
    def __init__(self, filePath):
        self.filePath = filePath
        self.bolInit = False
    
    def getFilePath(self):
        return self.filePath
    
    def createCanvas(self):
        self.oCanvas = Canvas(self.getFilePath(), pagesize=[self.x, self.y]) 

    def createCanvasA3(self):
        self.oCanvas = Canvas(self.getFilePath(), pagesize=landscape(A3)) 
        # self.oCanvas.setPage
        
    def getCanvas(self):
        return self.oCanvas
    
    def getFileName(self, type):
        return str(self.getUniqName()) + "-" + str(type) + ".pdf"
    
    def getData(self, id_parcelle):
        oData = Data()
        return oData.get(id_parcelle)
    
    def getDataDebutFin(self, idParcelleDebutFin):
        oData = Data()
        return oData.getDebutFin(idParcelleDebutFin)
    
    def drawPdfPageBlanche(self):
        oCanvas = self.getCanvas()

        styleSheet = getSampleStyleSheet()

        style0 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=15,
            alignment=TA_CENTER,
            fontSize=14
        )

        p = Paragraph("", style0)
        p.wrapOn(oCanvas, self.x, self.y) 
        p.drawOn(oCanvas, 90, 700)
    
    def drawPdfCf(self, id_parcelle):
        dctData = self.getData(id_parcelle)
        if not dctData:
            return False

        oCanvas = self.getCanvas()

        oFirstPage = FirstPage(oCanvas)
        oFirstPage.setIdParcelle(id_parcelle)
        oFirstPage.setData(dctData)
        if not oFirstPage.drawpdf():
            return False

        oThirdPage = ThirdPage(oCanvas, dctData)
        oThirdPage.drawpdf()

        oSecondePage = SecondPage(oCanvas)
        oSecondePage.setData(dctData)
        if oSecondePage.isMorale():
            return True
        
        if oSecondePage.isConsorts():    
            oSecondePage.drawpdf()
        
        return True
    
    def drawPdfRp(self, id_parcelle, bolEnd=False, bUnity=False):
        dctData = self.getData(id_parcelle)
        # print("DCTDATAAAAA: ",dctData)
        
        oCanvas = self.getCanvas()
        
        oRP = RP(oCanvas, dctData)
        oRP.drawpdf(bolInit=self.isInit(), bolEnd=bolEnd, bUnity=bUnity)

    def drawPdfDebutFinRp(self, idParcelleDebutFin, bolEnd=False):
        dctData = self.getDataDebutFin(idParcelleDebutFin)
        # print("DCTDATAAAAA: ",dctData)
        
        oCanvas = self.getCanvas()
        
        oRP = RP(oCanvas, dctData)
        oRP.drawpdfDebutFin(bolInit=self.isInit(), bolEnd=bolEnd)
        
    def getUniqName(self):
        return token_hex(6)
    
    def savePdf(self):
        try:
            self.getCanvas().save()
        except Exception as e:
            print(e)
            return False
        
        return self.getFilePath()
    
    def setInit(self, bolInit):
        self.bolInit = bolInit
    
    def isInit(self):
        return self.bolInit