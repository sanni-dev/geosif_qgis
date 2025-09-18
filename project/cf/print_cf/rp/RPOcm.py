# -*- coding: utf-8 -*-

import os

from reportlab.pdfgen.canvas import Canvas 
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Table, TableStyle, Paragraph
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.utils import simpleSplit 

from .RPMain import RPMain


class RPOcm(RPMain):
    
    def __init__(self, oCanvas, aData):
        RPMain.__init__(self, oCanvas, aData)
    
    def getDataTany(self):
        styleSheet = getSampleStyleSheet()
        bodyStyle =  styleSheet["BodyText"]
        
        style1 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=15,
            fontName='Times-Roman',
            alignment=TA_CENTER,
            fontSize=10
        )
        
        styleTerritoire = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=15,
            fontName='Times-Roman',
            alignment=TA_CENTER,
            fontSize=self.getFontSizeStyleTerritoire()
        )
        
        style2 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=15,
            fontName='Times-Roman',
            fontSize=10
        )
        
        p1 = Paragraph("<b>II - MOMBAMOMBA NY TANY</b>", bodyStyle)
        p2 = Paragraph("<b>Faritra</b> <br/>" + self.toUpper(self.getDataDemandeKey("region")), styleTerritoire)
        p3 = Paragraph("<b>Distrika</b> <br/>" + self.toUpper(self.getDataDemandeKey("district")), styleTerritoire)
        p4 = Paragraph("<b>Kaominina</b> <br/>" + self.toUpper(self.getDataDemandeKey("commune")), styleTerritoire)
        p5 = Paragraph("<b>Fokontany</b> <br/>" + self.toUpper(self.getDataDemandeKey("fokontany")) , styleTerritoire)
        p6 = Paragraph("<b>Vohitra</b> <br/>" + self.toTitle(self.getDataDemandeKey("hameau")), styleTerritoire)
        p7 = Paragraph("<b>Toerana</b> <br/>" + self.getDataDemandeKey("lieu_dit"), styleTerritoire)
        
        p8 = Paragraph("<b>Habeny</b>", style1)
        p9 = Paragraph("<b>ha</b>", style1)
        p10 = Paragraph("<b>a</b>", style1)
        p11 = Paragraph("<b>ca</b>", style1)
        
        ha, a, ca = self.getSuperficie()
        
        p12 = Paragraph(str(ha), style1)
        p13 = Paragraph(str(a), style1)
        p14 = Paragraph(str(ca), style1)
        
        p15 = Paragraph("<b>X : </b> " + self.formatXY(self.getDataDemandeKey("x")), style2)
        p16 = Paragraph("<b>Y : </b> " + self.formatXY(self.getDataDemandeKey("y")), style2)

        voisin_n = "Avaratra: " + self.getDataDemandeKey("v_nord")
        voisin_s = "Atsimo: " + self.getDataDemandeKey("v_sud")
        voisin_o = "Andrefana: " + self.getDataDemandeKey("v_ouest")
        voisin_e = "Atsinanana: " + self.getDataDemandeKey("v_est")

        lstWidth = [
            self.getDimCm(10),
            self.getDimCm(10.25),
            self.getDimCm(10.25),
            self.getDimCm(10)
        ]

        styleVoisin = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=15,
            fontName='Times-Roman',
            fontSize=self.calculFontSize([voisin_n, voisin_s, voisin_o, voisin_e], lstWidth)
        )

        p17 = Paragraph("<b>Mpifanila</b>", style1)
        p18 = Paragraph(voisin_n, styleVoisin)
        p19 = Paragraph(voisin_s, styleVoisin)
        p20 = Paragraph(voisin_o, styleVoisin)
        p21 = Paragraph(voisin_e, styleVoisin)
        
        p22 = Paragraph("Datin' ny Fitsirihana Ifotony: " + self.getDataDemandeKey("date_crl"), style2)
        p23 = Paragraph("Noraiketina tato anaty Rejisitra sy <br/> nankatoavina androany faha: ", style2)
        
        p24 = Paragraph("<b>Ny ben'ny Tanàna</b>", style1)
        p25 = Paragraph("<b>VESATRA SY ZO VOALOHANY</b>", style1)
        p26 = Paragraph(self.getDataDemandeKey("charges"), style2)
        
        p27=[]
        
        style3 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=10,
            fontName='Times-Roman',
            fontSize=10
        )
        
        p27.extend([p25, p26])
        p28 = Paragraph("<b>Karazan-tany</b>: " + self.getCategorieTerrain(), style3)
        p29 = Paragraph("<b>Zava-misy</b>: " + self.getDataDemandeKey("consistance"), style3)
        
        aData = [
            [p1, "", "", "", "", "", "", ""],
            [p2, "", p3, "", p4, p5, p6, p7],
            [p8, p9, p10, p11, p17, "", "", ""],
            ["", p12, p13, p14, p18, "", p19, ""],
            [p15, "", p16, "", p20, "", p21, ""],
            [p28, "", "", "", p22, "", p24, ""],
            [p29, "", "", "", "", "", "", ""],
            [p27, "", "", "", "", "", "", ""],
            ["", "", "", "", p23, "", "", ""]
        ]
         
        return aData
   
    def drawTableTany(self, height_table_tompony):
        oCanvas = self.getCanvas()
        x = self.getMarginLeft()
        y = self.getY() - height_table_tompony - self.getMarginTop() * 3 - self.getDimCm(1.25) - self.getDimCm(8)
        
        if y < 0 :
            self.getCanvas().showPage()
            y = self.getY() - self.getMarginTop() * 2 - self.getDimCm(8)
        
        width_column = (self.getX() - self.getMarginLeft() * 2) / 4 
        
        aData = self.getDataTany()
        
        aHeight = [
            self.getDimCm(1),
            self.getDimCm(1.5),
            self.getDimCm(0.56),
            self.getDimCm(0.56),
            self.getDimCm(0.56),
            self.getDimCm(0.56),
            self.getDimCm(0.56),
            self.getDimCm(1.5),
            self.getDimCm(1.5)
        ]
        
        aWidth = [
            self.getDimCm(2),
            self.getDimCm(2),
            self.getDimCm(2),
            self.getDimCm(2),
            self.getDimCm(5),
            self.getDimCm(5.25),
            self.getDimCm(5.25),
            self.getDimCm(5.25)
        ]
        
        oTable = Table(aData, colWidths=aWidth, rowHeights=aHeight)
        oTable.setStyle(TableStyle([
            ('INNERGRID', (0,0), (7, 8), 0.5, colors.black),
            ('SPAN', (0,0), (7, 0)),
            ('SPAN', (0,2), (0, 3)),
            ('SPAN', (0,1), (1, 1)),
            ('SPAN', (2,1), (3, 1)),
            ('SPAN', (4,2), (7, 2)),
            ('SPAN', (4,2), (7, 2)),
            ('SPAN', (4,3), (5, 3)),
            ('SPAN', (4,4), (5, 4)),
            ('SPAN', (6,3), (7, 3)),
            ('SPAN', (6,4), (7, 4)),
            ('SPAN', (6,3), (7, 3)),
            ('SPAN', (6,4), (7, 4)),
            ('SPAN', (0,4), (1, 4)),
            ('SPAN', (2,4), (3, 4)),
            ('SPAN', (2,4), (3, 4)),
            ('SPAN', (0,5), (3, 5)),
            ('SPAN', (0,6), (3, 6)),
            ('SPAN', (4, 5), (5, 7)),
            ('SPAN', (0, 7), (3, 8)),
            ('SPAN', (4, 8), (5, 8)),
            ('SPAN', (6, 5), (7, 8)),
            ('VALIGN', (0,0), (7, 4), "MIDDLE"),
            ('VALIGN', (4,5), (5, 8), "MIDDLE"),
            ('VALIGN', (6,5), (7, 6), "TOP"),
            ('VALIGN', (0,6), (3, 8), "TOP"),
            ('VALIGN', (0,5), (3, 5), "MIDDLE"),
            ('BOX', (0,0), (7, 8), 0.5, colors.black)
        ]))
        
        oTable.wrapOn(oCanvas, self.getX() - self.getMarginLeft() * 2, self.getDimCm(7.5)) 
        oTable.drawOn(oCanvas, x, y)

    def drawEnd(self):
        styleSheet = getSampleStyleSheet()
        bodyStyle =  styleSheet["BodyText"]
        
        style1 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=15,
            fontName='Times-Roman',
            fontSize=10
        )
        oCanvas = self.getCanvas()
        
        p1 = Paragraph("<i>Tsy maintsy hamarinin'ny solotenam-panjakana ny isan'ny pejy (Chef Distrika na Délégué)</i>", style1)
        p1.wrapOn(oCanvas, self.getX(), self.getDimCm(1)) 
        p1.drawOn(oCanvas, self.getMarginLeft(), self.getMarginTop() - 13)