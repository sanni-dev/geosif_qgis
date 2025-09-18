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
from reportlab.lib.pagesizes import A3, landscape

from .RPMain import RPMain


class RPOgcf(RPMain):
    
    def __init__(self, oCanvas, aData):
        RPMain.__init__(self, oCanvas, aData)
        
    # def getDataTany(self):
    #     styleSheet = getSampleStyleSheet()
    #     bodyStyle =  styleSheet["BodyText"]
        
    #     style1 = ParagraphStyle(
    #         name='center', 
    #         parent=styleSheet['BodyText'], 
    #         leading=15,
    #         fontName='Times-Roman',
    #         alignment=TA_CENTER,
    #         fontSize=10
    #     )
        
    #     styleTerritoire = ParagraphStyle(
    #         name='center', 
    #         parent=styleSheet['BodyText'], 
    #         leading=15,
    #         fontName='Times-Roman',
    #         alignment=TA_CENTER,
    #         fontSize=self.getFontSizeStyleTerritoire()
    #     )
        
    #     style2 = ParagraphStyle(
    #         name='center', 
    #         parent=styleSheet['BodyText'], 
    #         leading=15,
    #         fontName='Times-Roman',
    #         fontSize=10
    #     )
        
    #     p1 = Paragraph("<b>II - MOMBAMOMBA NY TANY</b>", bodyStyle)
    #     p2 = Paragraph("<b>Faritra</b> <br/>" + self.toUpper(self.getDataDemandeKey("region")), styleTerritoire)
    #     p3 = Paragraph("<b>Distrika</b> <br/>" + self.toUpper(self.getDataDemandeKey("district")), styleTerritoire)
    #     p4 = Paragraph("<b>Kaominina</b> <br/>" + self.toUpper(self.getDataDemandeKey("commune")), styleTerritoire)
    #     p5 = Paragraph("<b>Fokontany</b> <br/>" + self.toUpper(self.getDataDemandeKey("fokontany")), styleTerritoire)
    #     p6 = Paragraph("<b>Vohitra</b> <br/>" + self.toTitle(self.getDataDemandeKey("hameau")), styleTerritoire)
    #     p7 = Paragraph("<b>Toerana</b> <br/>" + self.getDataDemandeKey("lieu_dit"), styleTerritoire)
        
    #     p8 = Paragraph("<b>Habeny</b>", style1)
    #     p9 = Paragraph("<b>ha</b>", style1)
    #     p10 = Paragraph("<b>a</b>", style1)
    #     p11 = Paragraph("<b>ca</b>", style1)
        
    #     ha, a, ca = self.getSuperficie()
        
    #     p12 = Paragraph(str(ha), style1)
    #     p13 = Paragraph(str(a), style1)
    #     p14 = Paragraph(str(ca), style1)
        
    #     p15 = Paragraph("<b>X : </b> " + self.formatXY(self.getDataDemandeKey("x")), style2)
    #     p16 = Paragraph("<b>Y : </b> " + self.formatXY(self.getDataDemandeKey("y")), style2)
        
    #     voisin_n = "Avaratra: " + self.getDataDemandeKey("v_nord")
    #     voisin_s = "Atsimo: " + self.getDataDemandeKey("v_sud")
    #     voisin_o = "Andrefana: " + self.getDataDemandeKey("v_ouest")
    #     voisin_e = "Atsinanana: " + self.getDataDemandeKey("v_est")

    #     lstWidth = [
    #         self.getDimCm(10),
    #         self.getDimCm(10.25),
    #         self.getDimCm(10.25),
    #         self.getDimCm(10)
    #     ]

    #     styleVoisin = ParagraphStyle(
    #         name='center', 
    #         parent=styleSheet['BodyText'], 
    #         leading=15,
    #         fontName='Times-Roman',
    #         fontSize=self.calculFontSize([voisin_n, voisin_s, voisin_o, voisin_e], lstWidth)
    #     )

    #     p17 = Paragraph("<b>Mpifanila</b>", style1)
    #     p18 = Paragraph(voisin_n, styleVoisin)
    #     p19 = Paragraph(voisin_s, styleVoisin)
    #     p20 = Paragraph(voisin_o, styleVoisin)
    #     p21 = Paragraph(voisin_e, styleVoisin)
        
    #     p22 = Paragraph("Datin' ny Fitsirihana Ifotony: " + self.getDataDemandeKey("date_crl"), style2)
    #     p23 = Paragraph("Noraiketina tato anaty Rejisitra sy <br/> nankatoavina androany faha: ", style2)
        
    #     p24 = Paragraph("<b>Ny ben'ny Tanàna</b>", style1)
    #     p25 = Paragraph("<b>VESATRA SY ZO VOALOHANY</b>", style1)
    #     p26 = Paragraph(self.getDataDemandeKey("charges"), style2)
        
    #     p27=[]
        
    #     style3 = ParagraphStyle(
    #         name='center', 
    #         parent=styleSheet['BodyText'], 
    #         leading=10,
    #         fontName='Times-Roman',
    #         fontSize=10
    #     )
        
    #     p27.extend([p25, p26])
    #     p28 = Paragraph("<b>Karazan-tany</b>: " + self.getCategorieTerrain(), style3)
        
    #     aData = [
    #         [p1, "", "", "", "", "", "", ""],
    #         [p2, "", p3, "", p4, p5, p6, p7],
    #         [p8, p9, p10, p11, p17, "", "", ""],
    #         ["", p12, p13, p14, p18, "", p19, ""],
    #         [p15, "", p16, "", p20, "", p21, ""],
    #         [p28, "", "", "", p22, "", p24, ""],
    #         [p27, "", "", "", "", "", "", ""],
    #         ["", "", "", "", p23, "", "", ""],
    #     ]
         
    #     return aData

    def getDataTany(self):
        styleSheet = getSampleStyleSheet()
        bodyStyle =  styleSheet["BodyText"]

        styleX = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            fontName=self.font_arial_bold,
            fontSize=10
        )
        
        style1 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=12,
            fontName=self.font_arial_bold,
            alignment=TA_CENTER,
            fontSize=10
        )

        style10 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=12,
            fontName=self.font_arial,
            alignment=TA_CENTER,
            fontSize=10
        )
        
       
        style2 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=12,
            fontName=self.font_arial,
            fontSize=10
        )
        
        p1 = Paragraph("<b>II- MOMBAMOMBA NY TANY</b>", styleX)
        p1_1 = Paragraph("<b>Toerana misy ny Tany</b>", style1)
        p1_2 = Paragraph("<b>Mamaritra ny Tany</b>", style1)
        p1_3 = Paragraph("<b>Habeny</b>", style1)
        p1_4 = Paragraph("<b>VESATRA SY ZO VOALOHANY</b>", style1)

        p2 = Paragraph("FARITRA" , style2)
        p2_val = Paragraph(self.toUpper(self.getDataDemandeKey("region")) , style2) # + "<br/> TEST TEST"
        p3 = Paragraph("DISTRIKA", style2)
        p3_val = Paragraph(self.toUpper(self.getDataDemandeKey("district")), style2)
        p4 = Paragraph("KAOMININA", style2)
        p4_val = Paragraph(self.toUpper(self.getDataDemandeKey("commune")), style2)
        p5 = Paragraph("FOKONTANY", style2)
        p5_val = Paragraph(self.toUpper(self.getDataDemandeKey("fokontany")), style2)
        p6 = Paragraph("TANANA", style2)
        p6_val = Paragraph(self.toUpper(self.getDataDemandeKey("hameau")), style2)

        p7 = Paragraph("ATSINANANA" , style2)
        p8 = Paragraph("ANDREFANA", style2)
        p9 = Paragraph("AVARATRA", style2)
        p10 = Paragraph("ATSIMO", style2)

        voisin_n = Paragraph(self.getDataDemandeKey("v_nord") , style2) 
        voisin_s = Paragraph( self.getDataDemandeKey("v_sud") , style2)
        voisin_o = Paragraph(self.getDataDemandeKey("v_ouest") , style2) 
        voisin_e = Paragraph(self.getDataDemandeKey("v_est") , style2) 

        ha, a, ca = self.getSuperficie()

        p11 = Paragraph("<b>Ha</b>", style1)
        p12 = Paragraph("<b>a</b>", style1)
        p13 = Paragraph("<b>ca</b>", style1)

        p11_val = Paragraph(str(ha), style10)
        p12_val = Paragraph(str(a), style10)
        p13_val = Paragraph(str(ca), style10)

        
        aData = [
            [p1, "","",""],
            [p1_1, "", p1_2, "", p1_3, "", "", p1_4],
            [p2, p2_val, p7, voisin_e, p11, p12, p13, ""],
            [p3, p3_val, p8, voisin_o, p11_val, p12_val, p13_val, ""],
            [p4, p4_val, p9, voisin_n, "", "", "", ""],
            [p5, p5_val, p10, voisin_s, "", "", "", ""],
            [p6, p6_val, "", "", "", "", "", ""],
        ]

        return aData

    
    def getDataSuiteTany(self):
        styleSheet = getSampleStyleSheet()
        bodyStyle =  styleSheet["BodyText"]
        
        style1 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=12,
            fontName=self.font_arial_bold,
            alignment=TA_CENTER,
            fontSize=10
        )

        style2 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=12,
            fontName=self.font_arial_italic,
            alignment=TA_CENTER,
            fontSize=10
        )

        style10 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=12,
            fontName=self.font_arial,
            fontSize=10
        )

        p14 = Paragraph("<b>Noraiketina tato anaty Rejisitry ny Tany sy nankatoavina androany faha:________________________</b>", style10)
        p15 = Paragraph("<b>Karatany voaray androany faha:_______________________</b>", style10)
        p16 = Paragraph("<b>Ny Ben'ny Tanàna  &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;(<i>ampiarahana ny anarana sy sonia ary fitomboka mena sy fitomboka maina an'ny Birao Ifoton'ny Fananan-tany eo an-toerana</i>)</b>", style1)
        p17 = Paragraph("<b>Ny nandray ny Karatany  &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;(<i>ampiarahana sonia sy anaran'ny mpanao sonia</i>)</b>", style1)
        # p16 = Paragraph("<b>Ny Ben'ny Tanàna</b>", style1)
        p16_ = Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;&nbsp&nbsp;&nbsp;&nbsp;&nbsp;&nbsp&nbsp;&nbsp;&nbsp;&nbsp;&nbsp&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp (ampiarahana ny anarana sy sonia ary fitomboka mena sy fitomboka maina an'ny Birao Ifoton'ny Fananan-tany eo an-toerana)", style2)
        # p17 = Paragraph("<b>Ny nandray ny Karatany </b>", style1)
        p17_ = Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;&nbsp&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp (ampiarahana sonia sy anaran'ny mpanao sonia)", style2)
        aData = [
            [p14, p15],
            [p16_, p17_]
        ]

        return aData

   
    # def drawTableTany(self, height_table_tompony):
    #     oCanvas = self.getCanvas()
    #     x = self.getMarginLeft()
    #     y = self.getY() - height_table_tompony - self.getMarginTop() * 3 - self.getDimCm(1.25) - self.getDimCm(7.5)
        
    #     if y < 0 :
    #         self.getCanvas().showPage()
    #         y = self.getY() - self.getMarginTop() * 2 - self.getDimCm(7.5)
        
    #     width_column = (self.getX() - self.getMarginLeft() * 2) / 4 
        
    #     aData = self.getDataTany()
        
    #     aHeight = [
    #         self.getDimCm(1),
    #         self.getDimCm(1.5),
    #         self.getDimCm(0.56),
    #         self.getDimCm(0.56),
    #         self.getDimCm(0.56),
    #         self.getDimCm(0.56),
    #         self.getDimCm(1.5),
    #         self.getDimCm(1.5)
    #     ]
        
    #     aWidth = [
    #         self.getDimCm(2),
    #         self.getDimCm(2),
    #         self.getDimCm(2),
    #         self.getDimCm(2),
    #         self.getDimCm(5),
    #         self.getDimCm(5.25),
    #         self.getDimCm(5.25),
    #         self.getDimCm(5.25)
    #     ]
        
    #     oTable = Table(aData, colWidths=aWidth, rowHeights=aHeight)
    #     oTable.setStyle(TableStyle([
    #         ('INNERGRID', (0,0), (7, 7), 0.5, colors.black),
    #         ('SPAN', (0,0), (7, 0)),
    #         ('SPAN', (0,2), (0, 3)),
    #         ('SPAN', (0,1), (1, 1)),
    #         ('SPAN', (2,1), (3, 1)),
    #         ('SPAN', (4,2), (7, 2)),
    #         ('SPAN', (4,2), (7, 2)),
    #         ('SPAN', (4,3), (5, 3)),
    #         ('SPAN', (4,4), (5, 4)),
    #         ('SPAN', (6,3), (7, 3)),
    #         ('SPAN', (6,4), (7, 4)),
    #         ('SPAN', (6,3), (7, 3)),
    #         ('SPAN', (6,4), (7, 4)),
    #         ('SPAN', (0,4), (1, 4)),
    #         ('SPAN', (2,4), (3, 4)),
    #         ('SPAN', (2,4), (3, 4)),
    #         ('SPAN', (0,5), (3, 5)),
    #         ('SPAN', (0,6), (3, 7)),
    #         ('SPAN', (4,5), (5, 6)),
    #         ('SPAN', (4,7), (5, 7)),
    #         ('SPAN', (6,5), (7, 7)),
    #         ('VALIGN', (0,0), (7, 4), "MIDDLE"),
    #         ('VALIGN', (4,5), (5, 7), "MIDDLE"),
    #         ('VALIGN', (6,5), (7, 6), "TOP"),
    #         ('VALIGN', (0,6), (3, 7), "TOP"),
    #         ('VALIGN', (0,5), (3, 5), "MIDDLE"),
    #         ('BOX', (0,0), (7, 7), 0.5, colors.black)
    #     ]))
        
    #     oTable.wrapOn(oCanvas, self.getX() - self.getMarginLeft() * 2, self.getDimCm(7.5)) 
    #     oTable.drawOn(oCanvas, x, y)


    def drawTableTany(self, height_table_tompony, height_table_fiandohanyKaratany):
        # print("TANNYYYYYYYY")
        oCanvas = self.getCanvas()
        X,Y = landscape(A3)
        # print(X,Y)
        new_page = False

        x = self.getMarginLeftRP()
        # print('X: ',x)
        # y = self.getY() - height_table_tompony - self.getMarginTop() * 3 - self.getDimCm(1.25) - self.getDimCm(7.5)
        # y = Y - height_table_tompony - self.getMarginTopRP() * 3 - self.getDimCm(2.5)
        # print('Y: ',y)
        
        # if y < 0 :
        #     self.getCanvas().showPage()
        #     # y = self.getY() - self.getMarginTop() * 2 - self.getDimCm(7.5)
        #     y = Y  - self.getMarginTopRP()
        
        
        aData = self.getDataTany()
        
        # aWidth = [
        #     self.getDimCm(7),
        #     self.getDimCm(9.5),
        #     self.getDimCm(4.5),
        #     self.getDimCm(15),
        # ]
        aWidth = [
            self.getDimCm(3),
            self.getDimCm(7.5),
            self.getDimCm(3.5),
            self.getDimCm(10), 
            self.getDimCm(1.5),
            self.getDimCm(1.5),
            self.getDimCm(1.5),
            self.getDimCm(7.5), 
        ]
        # print("awidth: ",aWidth)
        
        # oTable = Table(aData, colWidths=aWidth, rowHeights=aHeight) ('BOX', (4,0), (6, 3), 0.25, colors.black),('BOX', (7,0), (7, -1), 0.25, colors.black),
        oTable = Table(aData, colWidths=aWidth)
        oTable.setStyle(TableStyle([
            ('INNERGRID', (0,0), (-1, -1), 0.5, colors.black),
            ('BOX', (0,0), (1, -1), 0.5, colors.black),
            ('BOX', (2,0), (3, 5), 0.5, colors.black),
            ('BOX', (4,0), (6, 0), 0.5, colors.black),
            ('BOX', (7,0), (7, -1), 0.5, colors.black),
            ('SPAN', (0,0), (-1, 0)),
            ('SPAN', (0,1), (1, 1)),
            ('SPAN', (2,1), (3, 1)),
            ('SPAN', (4,1), (6, 1)),
            ('SPAN', (-1,2), (-1, -1)),
            ('SPAN', (2,6), (6, 6)),
            ('SPAN', (4,4), (6, 6)),
        ]))
        
        oTable.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5))
        # print("TYYYY: ",oTable._rowHeights)

        height_table_tany = sum(oTable._rowHeights)
        # print("SUM HEIGHT: ",height_table_tany)
        # print(Y - height_table_tany - self.getMarginTopRP() * 2.5)
        # print("-2: ", Y - height_table_tany - self.getMarginTopRP() * 2.5 - self.getDimCm(2) )

        y = Y - height_table_tompony - self.getMarginTopRP() - height_table_tany - height_table_fiandohanyKaratany - self.getDimCm(0.6) + self.getDimCm(2)
        # print('Y tany: ',y)

        if y < 100 :
            new_page = True
            self.getCanvas().showPage()
            # oCanvas = self.getCanvas()
            # X,Y = landscape(A3)
            # print(X,Y)
            # y = self.getY() - self.getMarginTop() * 2 - self.getDimCm(7.5)
            y = Y  - self.getMarginTopRP() * 1.6
            # print('Y in showpage: ',y)

        oTable.drawOn(oCanvas, x, y)

        height_table_tany, height_suite_table_tany, new_page = self.drawSuiteTableTany(height_table_fiandohanyKaratany, height_table_tompony, height_table_tany, new_page)
        
        return height_table_tany, height_suite_table_tany, new_page

    def drawSuiteTableTany(self,height_table_fiandohanyKaratany, height_table_tompony, height_table_tany, new_page):
        # print("SUITE TANNYYYYYYYY")
        oCanvas = self.getCanvas()
        X,Y = landscape(A3)
        # print(X,Y)

        x = self.getMarginLeftRP()
        # print('X: ',x)

        aData = self.getDataSuiteTany()

        aWidth = [
            self.getDimCm(16.5),
            self.getDimCm(19.5),
        ]

        aHeight = [
            self.getDimCm(0.6),
            self.getDimCm(2.5),
        ]

        height_suite_table_tany = sum(aHeight)
        
        oTable = Table(aData, colWidths=aWidth, rowHeights=aHeight)
        oTable.setStyle(TableStyle([
            ('BOX', (0,0), (-1, -1), 0.5, colors.black),
            ('INNERGRID', (0,0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0,1), (-1, -1), "TOP"),
        ]))

        # print(Y - height_table_tany - self.getMarginTopRP() * 2.5 - height_suite_table_tany)
        # print("-2: ", Y - height_table_tany - self.getMarginTopRP() * 2.5 -height_suite_table_tany - self.getDimCm(2) )

        if new_page:
            y = Y - self.getMarginTopRP() * 1.6 - height_suite_table_tany - self.getDimCm(0.25)
            # print('Y if: ',y)
        else:
            y = Y - height_table_tompony - self.getMarginTopRP() - height_table_tany - height_suite_table_tany - self.getDimCm(0.8) - height_table_fiandohanyKaratany + self.getDimCm(2)
            # print('Y else: ',y)


        oTable.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5))
        oTable.drawOn(oCanvas, x, y)

        xs = x + 10
        ys = y + 60
        # print("YS: ",ys)

        self.setFontText(self.font_arial_bold, 10)
        self.drawString(xs, ys, "Ny Ben'ny Tanàna")

        xk = 620
        yk = y + 60
        self.drawString(xk, yk, "Ny nandray ny Karatany")

        return height_table_tany, height_suite_table_tany, new_page

    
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
        p1.drawOn(oCanvas, self.getMarginLeft(), self.getMarginTop() - 5)
        