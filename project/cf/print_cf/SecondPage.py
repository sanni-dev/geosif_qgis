import os

from reportlab.platypus import Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER

from .Pdf import Pdf

class SecondPage(Pdf):
    
    type_pers_phys_demandeur = "DM"
    type_pers_phys_conjoint = "CJ"
    type_pers_phys_codemandeur = "CD"
    nombre_ligne = 13
    
    def __init__(self, oCanvas):
        Pdf.__init__(self, oCanvas)
        
    def drawpdf(self):
        aDemandeur = self.getDemandeur()
        nbre_demandeur_ligne = self.nombre_ligne - 1
        if len(aDemandeur) <=  nbre_demandeur_ligne:
            y = self.drawTitle()
            y = self.drawTable(y, aDemandeur)
            self.getCanvas().showPage()
        else :
            y = self.drawTitle()
            y = self.drawTable(y, aDemandeur[:nbre_demandeur_ligne])
            self.getCanvas().showPage()
            y = self.drawTitle()
            y = self.drawTable(y, aDemandeur[nbre_demandeur_ligne:])
            self.getCanvas().showPage()
    
    def drawTitle(self):
        x = self.getMarginLeft()
        y = self.getY() - self.getMarginTop() - self.getDimCm(1.25)
        
        widthRect = self.getX() - self.getMarginLeft() * 2
        heightRect = self.getDimCm(1.15)
        yRect = (self.getDimPoint(self.getY()) - (heightRect + self.getDimCm(0.05))) - self.getDimCm(1.25)
        self.drawRect(x, yRect, widthRect, heightRect)
        
        title_pdf = self.getTitlePdf()
        
        font_text = self.font_arial_bold
        size_text = 12
        self.setFontText(font_text, size_text)
        y = self.getY() - self.getMarginTop() - self.getDimCm(1)
        x = self.getMarginLeft() + ((widthRect - self.getWidthText(title_pdf, font_text, size_text)) / 2) 
        self.drawString(x, y, title_pdf) 

        return y
    
    def drawTable(self, y, aDemandeur):
        y -= self.getEspacement() 
        oTable = self.createTable(aDemandeur)
        oCanvas = self.getCanvas()
        oTable.wrapOn(oCanvas, self.getX() - self.getMarginLeft() * 2, 30 + 25 * self.nombre_ligne) 
        oTable.drawOn(oCanvas, self.getMarginLeft(), self.getMarginTop())
        return y

    def getEnTete(self):
        styleSheet = getSampleStyleSheet()
        style_center = ParagraphStyle(
            name='center', 
            parent=styleSheet['Normal'], 
            alignment=TA_CENTER,
            fontName=self.font_arial_bold
        )
        
        return [
            [
                Paragraph("<b>Anarana</b> <br/>(Nom)", style_center),
                Paragraph("<b>Fanampiny</b> <br/>(Prénom)", style_center),
                Paragraph("<b>Karapanondro n° </b><br/>(CIN n°)", style_center),
                Paragraph("<b>Kopia nahaterahana</b> <br/>(Acte de naissance)", style_center),
                Paragraph("<b>Tamin'ny</b> <br/>(du)", style_center),
                Paragraph("<b>Tao</b> <br/>(à)", style_center),
                Paragraph("<b>Adiresy</b> <br/>(Adresse)", style_center)
            ]
        ]
        
    def getDemandeur(self):
        aDataDemandeur = []
        aDemandeur = self.getDataDemandeur()[1]
        if not aDemandeur:
            return[]
        
        fontSize = self.getFontSize(aDemandeur) 

        for demandeur in aDemandeur:
            if demandeur["type_pers_phys"] == self.type_pers_phys_demandeur:
                continue
            
            demandeur["date_pi"] = demandeur["acn_date"]
            demandeur["lieu_pi"] = demandeur["acn_lieu"] 
            demandeur["num_pi"] = demandeur["acn_num"]
            
            if demandeur["type_pi"] == "cni":
                demandeur["date_pi"] = demandeur["cni_date"]
                demandeur["lieu_pi"] = demandeur["cni_lieu"] 
                demandeur["num_pi"] = demandeur["cni_num"]
            
            pers_phys = self.getPersPhys(demandeur, fontSize)
            
            aDataDemandeur.append(pers_phys)
        
        return aDataDemandeur
    
    def getPersPhys(self, aDemandeur, fontSize):
        styleSheet = getSampleStyleSheet()
        style_center = ParagraphStyle(
            name='center', 
            parent=styleSheet['Normal'], 
            alignment=TA_CENTER,
            fontName=self.font_arial
        )

        styleAdresse = ParagraphStyle(
            name='center', 
            parent=styleSheet['Normal'], 
            alignment=TA_CENTER,
            fontName=self.font_arial,
            fontSize=fontSize
        )

        return [
            Paragraph(self.toUpper(str(self.getDatakey(aDemandeur,"nom"))),style_center),
            Paragraph(str(self.getDatakey(aDemandeur,"prenom")),style_center), 
            Paragraph(str(self.getDatakey(aDemandeur,"cni_num")),style_center),
            Paragraph(str(self.getDatakey(aDemandeur,"acn_num")),style_center), 
            Paragraph(str(self.getDatakey(aDemandeur,"date_pi")),style_center),
            Paragraph(str(self.getDatakey(aDemandeur,"lieu_pi")),style_center),
            Paragraph(str(self.getDatakey(aDemandeur,"adresse")), styleAdresse) 
        ]
        
    def getDataTable(self, aDemandeur):
        aData = self.getEnTete() + aDemandeur
        if len(aData) < self.nombre_ligne:
            for i in range(len(aData), self.nombre_ligne):
                if i > self.nombre_ligne:
                    break
                aData.append([])
        
        return aData
    
    def createTable(self, aDemandeur):
        finTable = self.nombre_ligne - 1
        aData = self.getDataTable(aDemandeur)
        oTable = Table(aData, colWidths = self.getWidthColumn(), rowHeights=self.getWidthRow())
        oTable.setStyle(TableStyle([
            ('INNERGRID', (0,0), (6, finTable), 0.5, colors.black),
            ('BOX', (0,0), (6, finTable), 0.5, colors.black),
            ('VALIGN', (0,0), (6, finTable), "MIDDLE"),
            ('ALIGN', (0,0), (6, finTable), "CENTER")
        ]))
        return oTable
    
    def getWidthColumn(self):
        return [165, 130, 95, 105, 75, 75, 140]
    
    def getWidthRow(self):
        aWidthRow = [50]
        for i in range(1, self.nombre_ligne):
            aWidthRow.append(37)
        return aWidthRow
    
    def getTitlePdf(self):        
        return "TOMPON’NY KARATANY LAHARANA N° " + self.getDataDemandeKey("id_certificat") 
    
    def isMorale(self):
        type_demandeur = self.getDataDemandeKey("type_demandeur")
        return True if type_demandeur == "morale" else False
    
    def getFontSize(self, aDemandeur):
        lstData = []
        lstWidth = []
        
        for demandeur in aDemandeur:
            if demandeur["type_pers_phys"] == self.type_pers_phys_demandeur:
                continue
            
            lstData.append(self.getDatakey(demandeur,"adresse"))
            lstWidth.append(125)

        return self.calculFontSize(lstData, lstWidth)