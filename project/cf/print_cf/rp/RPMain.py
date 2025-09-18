# -*- coding: utf-8 -*-

from reportlab.lib.units import cm
from reportlab.platypus import Table, TableStyle, Paragraph
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.utils import simpleSplit 
from reportlab.lib.pagesizes import A3, landscape

from project.cf.print_cf.Pdf import Pdf


class RPMain(Pdf):
    
    type_pers_phys_demandeur = "DM"
    type_pers_phys_conjoint = "CJ"
    type_pers_phys_codemandeur = "CD"
    partenaire = "CASEF"
 
    def __init__(self, oCanvas, aData):
        Pdf.__init__(self, oCanvas)

        self.setData(aData)
    
    def getMarginTop(self):
        return cm * 0.5
    
    def getMarginTopRP(self):
        return cm * 5
    
    def getMarginLeft(self):
        return cm * 0.5
    
    def getMarginLeftRP(self):
        return cm * 3
    
    def getMarginRightRP(self):
        return cm * 3
    
    def getEspacement(self):
        return self.getDimCm(0.5)
        
    # def drawpdf(self, aDataNew=None, bolInit=False, bolEnd=False):
    #     if bolInit:
    #         self.getCanvas().showPage()

    #     self.drawTableKaraTany()
    #     height_table_tompony, bol_new_page, aData_new_page = self.drawTableTompony(aDataNew)
    #     self.drawTableTany(height_table_tompony)
    #     self.drawEnd()
    #     self.getCanvas().showPage()
    #     self.drawSubsequente()
    #     self.getCanvas().showPage()

    #     if bolEnd and not bol_new_page:
    #         self.getCanvas().showPage()

    #     if bol_new_page and aData_new_page:
    #         self.drawpdf(aData_new_page, bolEnd=bolEnd)
    #         return True
        
    #     return True
    
    def drawpdf(self, aDataNew=None, bolInit=False, bolEnd=False, bUnity=False):
        if bolInit:
            self.getCanvas().showPage()

        if bUnity:
            self.drawPageDeCouverture(False)
            self.drawPageDeGarde(False)

        self.drawTableKaraTany(bUnity)
        height_table_fiandohanyKaratany = self.drawTableFiandohanyKaratany()
        # print("adatanewwwwwww: ",aDataNew)
        height_table_tompony, bol_new_page = self.drawTableTompony(aDataNew, height_table_fiandohanyKaratany)

        # bol_new_page = True

        height_table_tany, height_suite_table_tany, new_page = self.drawTableTany(height_table_tompony, height_table_fiandohanyKaratany)

        if bol_new_page:
            self.drawSuiteTableTompony(height_table_tany, height_suite_table_tany, new_page)

        self.drawNextPage()

        # if bUnity:
        #     self.drawPageDeCouverture(False)
        #     self.drawPageDeGarde(False)

    def drawpdfDebutFin(self, aDataNew=None, bolInit=False, bolEnd=False):
        self.drawPageDeCouverture(True)
        self.drawPageDeGarde(True)
        self.drawPageBlanche()
        
    
    def drawRect(self, x, y, width, height):
        self.getCanvas().rect(x, y, width, height, stroke=1, fill=0) 
    
    def drawString(self, x, y, str_string):
        self.getCanvas().drawString(x, y, str_string)
    
    # def getDataKaratany(self):
    #     styleSheet = getSampleStyleSheet()
    #     bodyStyle =  styleSheet["BodyText"]
        
    #     style1 = ParagraphStyle(
    #         name='center', 
    #         parent=styleSheet['BodyText'], 
    #         leading=15,
    #         fontName='Times-Roman',
    #         fontSize=10
    #     )
        
    #     p1 = Paragraph("<b>FIANDOHAN'NY KARA-TANY</b>", bodyStyle)
    #     p2 = Paragraph("Fangatahana faha: " + self.getDataDemandeKey("id_registre") + " <br /> Natao ny: " + self.getDataDemandeKey("date_demande"), style1)
    #     p3 = Paragraph("Fangatahana fanavahana avy amin'ny<br /> Kara-tany faha &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; natao ny", style1)
    #     p4 = Paragraph("<b>KARA-TANY Lah</b>: " +  self.getDataDemandeKey("id_certificat"), bodyStyle)
                
    #     aData = [
    #         [p1, p2, p3, p4]
    #     ]
        
    #     return aData

    def getDataKaratany(self):
        styleSheet = getSampleStyleSheet()
        bodyStyle =  styleSheet["BodyText"]
        
        style1 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            fontName=self.font_arial_bold,
            alignment=TA_CENTER,
            fontSize=10
        )

        style12 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            fontName=self.font_arial,
            alignment=TA_LEFT,
            fontSize=10
        )
        
        # p1 = Paragraph("<b>TAKELAKA REJISITRY NY TANY <bq> KARATANY FAOBE <bq> MPIARA-MIOMBONANTOK..............</b>  ", bodyStyle)
        p1 = Paragraph("<b>TAKELAKA REJISITRY NY TANY <bq>  </b>  ", style1)
        p2 = Paragraph("<b>KARATANY FAOBE <bq> </b>", style1)
        # p3 = Paragraph("<b>MPIARA-MIOMBONANTOKA: </b>" + self.partenaire, style1)
        p3 = Paragraph("<b>MPIARA-MIOMBON'ANTOKA: </b>", style1)
        p3_ = Paragraph(self.partenaire, style12)
       
        # p4 = Paragraph("<b>KARATANY Lah: </b>" + self.getDataDemandeKey("id_certificat"), style1)
        p4 = Paragraph("<b>KARATANY Lah: </b>", style1)
        p4_ = Paragraph(self.getDataDemandeKey("id_certificat"), style12)

        p5 =  Paragraph("<b>Laharana taratasy</b>", style1)      
        aData = [
            [p1,p2,"",p3,""],
            ["",p4,"",p5,""]
        ]
        # dataa = self.getData()
        # print("DATA in KARATANY: ", dataa)

        # aDemandeurPhysique = self.getDataDemandeur()
        # print("ADEMANDER: ",aDemandeurPhysique)
        
        return aData
        
    # def drawTableKaraTany(self):
    #     oCanvas = self.getCanvas()
    #     x = self.getMarginLeft()
    #     y = self.getY() - self.getDimCm(1.25) - self.getMarginTop()
    #     width_column = (self.getX() - self.getMarginLeft() * 2) / 4 
    #     row_height = self.getDimCm(1.25)
        
    #     aData = self.getDataKaratany()
        
    #     oTable = Table(aData, colWidths = [width_column], rowHeights=[row_height])
    #     oTable.setStyle(TableStyle([
    #         ('INNERGRID', (0,0), (3, 0), 0.5, colors.black),
    #         ('BOX', (0,0), (3, 0), 0.5, colors.black),
    #         ('VALIGN', (0,0), (3, 0), "MIDDLE")
    #     ]))
        
    #     oTable.wrapOn(oCanvas, self.getX() - self.getMarginLeft() * 2, self.getDimCm(1.5)) 
    #     oTable.drawOn(oCanvas, x, y)

    def drawTableKaraTany(self, bUnity):
        # print("TAKELAKA REJISTY")
        if bUnity:
            self.getCanvas().showPage()
        oCanvas = self.getCanvas()
        X,Y = landscape(A3)
        # print(X,Y)
        
        x = self.getMarginLeftRP()
        # print("X ",x)
        y = Y  - self.getMarginTopRP() + self.getDimCm(2)
        # y = self.getMarginRightRP()
        # print("Y ",y)
        width_column = (self.getX() - self.getMarginLeft() * 2) / 4 
        row_height = self.getDimCm(1.25)

        # width, height = A3
        # print( width, height)
        aHeight = [
            self.getDimCm(0.6),
            self.getDimCm(0.6)
        ]

       
        aData = self.getDataKaratany()
        
        oTable = Table(aData, rowHeights=aHeight)
        oTable.setStyle(TableStyle([
            ('BOX', (0,0), (4, 1), 0.5, colors.black),
            ('LINEABOVE', (0,1), (4,1), 0.5, colors.black),
            ('VALIGN', (0,0), (3, 0), "MIDDLE"),
            ('INNERGRID', (2,1), (4,1), 0.5, colors.black),

            
        ]))
        # print("aW2 ",X - self.getMarginLeftRP() * 2)
        # print("aW ",X - self.getMarginLeftRP())
        # print("aW+ ",X - self.getMarginLeftRP() + self.getDimCm(4))
        # print("aH ",self.getDimCm(5.5))
        # print("aH ",self.getDimCm(0.5))
        # print("aH ",self.getDimCm(3))
        
        # oTable.wrapOn(oCanvas, X - self.getMarginRightRP() + self.getDimCm(4.2) , self.getDimCm(0.5)) 
        oTable.wrapOn(oCanvas, X - self.getMarginRightRP() * 2 , self.getDimCm(0.5)) 
        # oTable.wrapOn(oCanvas, 1 , 1)
        oTable.drawOn(oCanvas, x, y)

        xs = 876
        ys = y + 22
        # print("YS: ",ys)

        self.setFontText(self.font_arial, 10)
        self.drawString(xs, ys, self.partenaire)

        xk = 448
        yk = y + 5
        self.drawString(xk, yk, self.getDataDemandeKey("id_certificat"))
    
    # def getDataTompony(self, aDataNew):
    #     if aDataNew is not None:
    #         return aDataNew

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
        
    #     style2 = ParagraphStyle(
    #         name='center', 
    #         parent=styleSheet['BodyText'], 
    #         leading=15,
    #         fontName='Times-Roman',
    #         fontSize=10
    #     )
        
        
    #     p1 = Paragraph("<b>I - MOMBAMOMBA NY TOMPONY</b>", bodyStyle)
    #     p2 = Paragraph("N°", style1)
    #     p3 = Paragraph("Anarana sy fanampiny <br/> Karazany sy anarana", style2)
    #     p4 = Paragraph("Karapanondro na Kopia <br/> Fahazoandalana lah", style2)
    #     p5 = Paragraph("Daty sy toerana nahaterahana <br/> Daty fahazoandalana", style2)
    #     p6 = Paragraph("Adiresy", style2)
        
    #     aDemandeur = self.getDemandeur()
        
    #     aData = [
    #         [p1, "", "", "", ""],
    #         [p2, p3, p4, p5, p6]
    #     ]
        
    #     if not aDemandeur:
    #         return aData
        
    #     return self.formatData(aData, aDemandeur, style2, style1)

    def getDataTompony(self, aDataNew):
        if aDataNew is not None:
            return aDataNew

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
            leading=15,
            fontName=self.font_arial,
            alignment=TA_CENTER,
            fontSize=10
        )
        
        style2 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=12,
            fontName=self.font_arial_bold,
            alignment=TA_CENTER,
            fontSize=10
        )

        style3 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=10,
            fontName=self.font_arial_bold,
            alignment=TA_CENTER,
            fontSize=10
        )
        
        
        p1 = Paragraph("<b>I- MOMBAMOMBA NY TOMPON'NY TANY</b>", styleX)
        p2 = Paragraph("<b>Lah</b>", style3)
        p3 = Paragraph("<b>Anarana sy fanampiny</b>", style2)
        p4 = Paragraph("<b>Laharana Kara-panondro na Kopia nahaterahana sy toerana nakana azy</b>", style2)
        p5 = Paragraph("<b>Daty sy toerana <br/> nahaterahana </b>", style2)
        p6 = Paragraph("<b>Anaran'ny RAY</b>", style2)
        p7 = Paragraph("<b>Anaran'ny RENY</b>", style2)
        p8 = Paragraph("<b>Lahy/Vavy</b>", style2)
        p9 = Paragraph("<b>Anaran'ny vady vita soratra (raha manam-bady)</b>", style2)
        p10 = Paragraph("<b>Adiresy</b>", style2)
        
        aDemandeur = self.getDemandeur()
        # print("LEN dem: ",len(aDemandeur))
        
        aData = [
            [p1, "", "", "", "", "", "", "", ""],
            [p2, p3, p4, p5, p6, p7, p8, p9, p10]
        ]
        
        if not aDemandeur:
            return aData, False
        
        return self.formatData(aData, aDemandeur, style2, style1)
    

    def getDataSuiteTompony(self):
        styleSheet = getSampleStyleSheet()
        bodyStyle =  styleSheet["BodyText"]
        
        style1 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=12,
            fontName=self.font_arial_bold,
            fontSize=12
        )
        
        style2 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=15,
            fontName=self.font_arial_bold,
            alignment=TA_CENTER,
            fontSize=12
        )

        style20 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=15,
            fontName=self.font_arial,
            alignment=TA_CENTER,
            fontSize=12
        )

        

        p1 = Paragraph("<b>TARATASY FANORATANA NY MPIARA-TOMPON'NY KARATANY laharana faha</b>: " + self.getDataDemandeKey("id_certificat"), style1)
        p2 = Paragraph("<b>DATY Nanoratana KARATANY</b>", style2)
        p3 = Paragraph("<b>DISTRIKA</b>", style2)
        p4 = Paragraph("<b>KAOMININA</b>", style2)
        p5 = Paragraph("<b>FOKONTANY</b>", style2)
        p6 = Paragraph("<b>VOHITRA</b>" , style2)
        p7 = Paragraph("<b>TOERANA misy ny tany</b>" , style2)
        p8 = Paragraph("<b>LAHARANA TANY</b>" , style2)
        p9 = Paragraph("<b>LAHARANA FANGATAHANA</b>" , style2)
        p10 = Paragraph("<b>KAODY PLANCHE PLOF</b>" , style2)

       
        p3_val = Paragraph(self.toUpper(self.getDataDemandeKey("district")), style20) # + "<br/> TSIROANOMANDIDY"
        p4_val = Paragraph(self.toUpper(self.getDataDemandeKey("commune")), style20)
        p5_val = Paragraph(self.toUpper(self.getDataDemandeKey("fokontany")), style20)
        p6_val = Paragraph(self.toUpper(self.getDataDemandeKey("hameau")), style20)
        p7_val = Paragraph(self.toUpper(self.getDataDemandeKey("lieu_dit")), style20)
        p8_val = Paragraph(self.toUpper(self.getDataDemandeKey("id_parcelle")), style20)
        p9_val = Paragraph(self.toUpper(self.getDataDemandeKey("num_dmd")), style20)

        
        
        aData = [
            [p1, "", "", "", "", p2, "", ""],
            [p3, p4, p5, p6, p7, p8, p9, p10],
            [p3_val, p4_val, p5_val, p6_val, p7_val, p8_val, p9_val, ""],
        ]

        return aData
    
    def getDataSuiteDemandeur(self):
        styleSheet = getSampleStyleSheet()
        bodyStyle =  styleSheet["BodyText"]
        
        style2 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=12,
            fontName=self.font_arial_bold,
            alignment=TA_CENTER,
            fontSize=10
        )

        style1 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=12,
            fontName=self.font_arial,
            alignment=TA_CENTER,
            fontSize=10
        )

        p11 = Paragraph("<b>Lah</b>", style2)
        p12 = Paragraph("<b>Anarana sy fanampiny</b>", style2)
        p13 = Paragraph("<b>Laharana Kara-panondro na Kopia nahaterahana sy toerana nakana azy</b>", style2)
        p14 = Paragraph("<b>Daty sy toerana <br/> nahaterahana </b>", style2)
        p15 = Paragraph("<b>Anaran'ny RAY</b>", style2)
        p16 = Paragraph("<b>Anaran'ny RENY</b>", style2)
        p17 = Paragraph("<b>Lahy/Vavy</b>", style2)
        p18 = Paragraph("<b>Anaran'ny vady vita soratra (raha manam-bady)</b>", style2)
        p19 = Paragraph("<b>Adiresy</b>", style2)
        
        aDemandeur = self.getDemandeur()

        aData = [
            [p11, p12, p13, p14, p15, p16, p17, p18, p19]
        ]

        return self.formatDataSuite(aData, aDemandeur, style1)
    
    def getDataSuiteDemandeur2(self):
        styleSheet = getSampleStyleSheet()
        bodyStyle =  styleSheet["BodyText"]
        
        style2 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=12,
            fontName=self.font_arial_bold,
            alignment=TA_CENTER,
            fontSize=10
        )

        style1 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=12,
            fontName=self.font_arial,
            alignment=TA_CENTER,
            fontSize=10
        )

        p11 = Paragraph("<b>Lah</b>", style2)
        p12 = Paragraph("<b>Anarana sy fanampiny</b>", style2)
        p13 = Paragraph("<b>Laharana Kara-panondro na Kopia nahaterahana sy toerana nakana azy</b>", style2)
        p14 = Paragraph("<b>Daty sy toerana <br/> nahaterahana </b>", style2)
        p15 = Paragraph("<b>Anaran'ny RAY</b>", style2)
        p16 = Paragraph("<b>Anaran'ny RENY</b>", style2)
        p17 = Paragraph("<b>Lahy/Vavy</b>", style2)
        p18 = Paragraph("<b>Anaran'ny vady vita soratra (raha manam-bady)</b>", style2)
        p19 = Paragraph("<b>Adiresy</b>", style2)
        
        aDemandeur = self.getDemandeur()

        aData = [
            [p11, p12, p13, p14, p15, p16, p17, p18, p19]
        ]

        return self.formatDataSuite2(aData, aDemandeur, style1)
    
    def getDataSuiteDemandeur3(self):
        styleSheet = getSampleStyleSheet()
        bodyStyle =  styleSheet["BodyText"]
        
        style2 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=12,
            fontName=self.font_arial_bold,
            alignment=TA_CENTER,
            fontSize=10
        )

        style1 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=12,
            fontName=self.font_arial,
            alignment=TA_CENTER,
            fontSize=10
        )

        p11 = Paragraph("<b>Lah</b>", style2)
        p12 = Paragraph("<b>Anarana sy fanampiny</b>", style2)
        p13 = Paragraph("<b>Laharana Kara-panondro na Kopia nahaterahana sy toerana nakana azy</b>", style2)
        p14 = Paragraph("<b>Daty sy toerana <br/> nahaterahana </b>", style2)
        p15 = Paragraph("<b>Anaran'ny RAY</b>", style2)
        p16 = Paragraph("<b>Anaran'ny RENY</b>", style2)
        p17 = Paragraph("<b>Lahy/Vavy</b>", style2)
        p18 = Paragraph("<b>Anaran'ny vady vita soratra (raha manam-bady)</b>", style2)
        p19 = Paragraph("<b>Adiresy</b>", style2)
        
        aDemandeur = self.getDemandeur()

        aData = [
            [p11, p12, p13, p14, p15, p16, p17, p18, p19]
        ]

        return self.formatDataSuite3(aData, aDemandeur, style1)

    
    # def formatData(self, aData, aDemandeur, style2, style1):
    #     for i in range(len(aDemandeur)):
    #         aLines = [
    #             Paragraph(str(i + 1), style1),
    #             Paragraph(self.getDatakey(aDemandeur[i], "nom"), style2),
    #             Paragraph(self.getDatakey(aDemandeur[i], "pi"), style2),
    #             Paragraph(self.getDatakey(aDemandeur[i], "date"), style2),
    #             Paragraph(self.getDatakey(aDemandeur[i], "adresse"), style2)
    #         ]
    #         aData.append(aLines)
        
    #     return aData

    def formatData(self, aData, aDemandeur, style2, style1):
        if len(aDemandeur) <= 5:
            bAddPage = False
            for i in range(len(aDemandeur)):
                aLines = [
                    Paragraph(str(i+1), style1),
                    Paragraph(self.getDatakey(aDemandeur[i], "nom"), style1),
                    Paragraph(self.getDatakey(aDemandeur[i], "cni"), style1),
                    Paragraph(self.getDatakey(aDemandeur[i], "naissance"), style1),
                    Paragraph(self.getDatakey(aDemandeur[i], "pere"), style1),
                    Paragraph(self.getDatakey(aDemandeur[i], "mere"), style1),
                    Paragraph(self.getDatakey(aDemandeur[i], "sexe"), style1),
                    Paragraph(self.getDatakey(aDemandeur[i], "conjoint"), style1),
                    Paragraph(self.getDatakey(aDemandeur[i], "adresse"), style1)
                ]
                aData.append(aLines)

            nb_tab = 5 - len(aDemandeur)
            for j in range(nb_tab):
                # aLines = [
                #     "","","", Paragraph("16/03/1974 tao <br/> Miandrarivo-Tsiroanomandidy", style2),"","","","",""
                # ]
                aLines = [
                    "","","", "","","","","",""
                ]
                # Paragraph("16/03/1974 tao <br/> Miandrarivo-Tsiroanomandidy", style2)
                aData.append(aLines)

        else:
            bAddPage = True
            for i in range(0,5):
                aLines = [
                    Paragraph(str(i+1), style1),
                    Paragraph(self.getDatakey(aDemandeur[i], "nom"), style1),
                    Paragraph(self.getDatakey(aDemandeur[i], "cni"), style1),
                    Paragraph(self.getDatakey(aDemandeur[i], "naissance"), style1),
                    Paragraph(self.getDatakey(aDemandeur[i], "pere"), style1),
                    Paragraph(self.getDatakey(aDemandeur[i], "mere"), style1),
                    Paragraph(self.getDatakey(aDemandeur[i], "sexe"), style1),
                    Paragraph(self.getDatakey(aDemandeur[i], "conjoint"), style1),
                    Paragraph(self.getDatakey(aDemandeur[i], "adresse"), style1)
                ]
                aData.append(aLines)

        # aLines = [
        #     Paragraph(str(2), style1),
        #     Paragraph("RAKOTO Kely", style2),
        #     Paragraph("16/03/1974 tao", style2),
        #     Paragraph("16/03/1974 tao", style2),
        #     Paragraph("16/03/1974 tao", style2),
        #     Paragraph("16/03/1974 tao", style2),
        #     Paragraph("16/03/1974 tao", style2),
        #     Paragraph("Lahy", style2),
        #     Paragraph("16/03/1974 tao", style2)

        # ]
        # aData.append(aLines)
        
        return aData, bAddPage
    

    def formatDataSuite(self, aData, aDemandeur, style2):
        if len(aDemandeur) > 5:
            for i in range(5, len(aDemandeur)):
                aLines = [
                    Paragraph(str(i+1), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "nom"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "cni"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "naissance"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "pere"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "mere"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "sexe"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "conjoint"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "adresse"), style2)
                ]
                aData.append(aLines)

        else:
            for i in range(0,5):
                aLines = [
                    "","","", "","","","","",""
                ]
                # aLines = [
                #     "","","", Paragraph("16/03/1974 tao <br/> Miandrarivo-Tsiroanomandidy", style2),"","","","",""
                # ]
                aData.append(aLines)

        return aData
    
    def formatDataSuite2(self, aData, aDemandeur, style2):
        if len(aDemandeur) >= 11:
            for i in range(5, 11):
                aLines = [
                    Paragraph(str(i+1), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "nom"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "cni"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "naissance"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "pere"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "mere"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "sexe"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "conjoint"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "adresse"), style2)
                ]
                aData.append(aLines)
        elif len(aDemandeur) > 5 and len(aDemandeur) < 11:
            for i in range(5, len(aDemandeur)):
                aLines = [
                    Paragraph(str(i+1), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "nom"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "cni"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "naissance"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "pere"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "mere"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "sexe"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "conjoint"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "adresse"), style2)
                ]
                aData.append(aLines)

        else:
            for i in range(0,5):
                aLines = [
                    "","","", "","","","","",""
                ]
                # aLines = [
                #     "","","", Paragraph("16/03/1974 tao <br/> Miandrarivo-Tsiroanomandidy", style2),"","","","",""
                # ]
                aData.append(aLines)

        return aData
    
    def formatDataSuite3(self, aData, aDemandeur, style2):
        if len(aDemandeur) > 11:
            for i in range(11, len(aDemandeur)):
                aLines = [
                    Paragraph(str(i+1), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "nom"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "cni"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "naissance"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "pere"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "mere"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "sexe"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "conjoint"), style2),
                    Paragraph(self.getDatakey(aDemandeur[i], "adresse"), style2)
                ]
                aData.append(aLines)
        else:
            for i in range(0,5):
                aLines = [
                    "","","", "","","","","",""
                ]
                # aLines = [
                #     "","","", Paragraph("16/03/1974 tao <br/> Miandrarivo-Tsiroanomandidy", style2),"","","","",""
                # ]
                aData.append(aLines)

        return aData
        
    def getDemandeur(self):
        if self.isMorale():
            aDemandeur = self.getDemandeurMorale()
        else:
            aDemandeur = self.getDemandeurPhysique()
        
        return aDemandeur
    
    def getDemandeurMorale(self):
        aData = []
        aDemandeurMorale = self.getDataDemandeur()[0]
        
        aData.append({
            "nom": self.formatVal(aDemandeurMorale["type"]) + " " + self.formatVal(aDemandeurMorale["denomination"]),
            "pi": self.formatVal(aDemandeurMorale["numero_pm"]),
            "date": self.formatVal(aDemandeurMorale["date_acte"]),
            "adresse": self.formatVal(aDemandeurMorale["adresse"])
        })
        
        return aData 
    

        
    def getDemandeurPhysique(self):
        aDemandeurPhysique = self.getDataDemandeur()
        # print("ADEMANDER: ",aDemandeurPhysique)
        aData = []
        for demandeur in aDemandeurPhysique:
            # if demandeur == []:
            #     continue

            if isinstance(demandeur, dict):
                # demandeur["date_pi"] = demandeur["acn_date"]
                # demandeur["lieu_pi"] = demandeur["acn_lieu"] 
                # demandeur["num_pi"] = demandeur["acn_num"]
                
                # if demandeur["type_pi"] == "cni":
                #     demandeur["date_pi"] = demandeur["cni_date"]
                #     demandeur["lieu_pi"] = demandeur["cni_lieu"] 
                #     demandeur["num_pi"] = demandeur["cni_num"]
                
                aData.append({
                    "nom": self.toUpper(self.formatVal(demandeur["nom"])) + " " + self.formatVal(demandeur["prenom"]),
                    "cni": self.formatVal(demandeur["cni_num"]) +"<br/>"+ self.formatVal(demandeur["cni_lieu"]),
                    "naissance": self.formatVal(demandeur["date_naissance"]) + " tao <br/>" + self.formatVal(demandeur["lieu_naissance"]),
                    "pere": self.toUpper(self.formatVal(demandeur["nom_pere"])) + " " + self.formatVal(demandeur["prenom_pere"]),
                    "mere": self.toUpper(self.formatVal(demandeur["nom_mere"])) + " " + self.formatVal(demandeur["prenom_mere"]),
                    "sexe": self.formatVal(demandeur["sexe"]),
                    "conjoint": self.toUpper(self.formatVal(demandeur["nom_conjoint"])) + " " + self.formatVal(demandeur["prenom_conjoint"]),
                    "adresse": self.formatVal(demandeur["adresse"])
                })
                # "pi": self.formatVal(demandeur["num_pi"]) + " ny " + self.formatVal(demandeur["date_pi"]) + " tao " + self.formatVal(demandeur["lieu_pi"]),
                # "date": self.formatVal(demandeur["naissance_date_show"]) + " tao " + self.formatVal(demandeur["naissance_lieu"]),

            elif isinstance(demandeur, list):
                if demandeur:
                    for code_demandeur in demandeur:
                        aData.append({
                            "nom": self.toUpper(self.formatVal(code_demandeur["nom"])) + " " + self.formatVal(code_demandeur["prenom"]),
                            "cni": self.formatVal(code_demandeur["cni_num"]) +"<br/>"+ self.formatVal(code_demandeur["cni_lieu"]),
                            "naissance": self.formatVal(code_demandeur["date_naissance"]) + " tao <br/>" + self.formatVal(code_demandeur["lieu_naissance"]),
                            "pere": self.toUpper(self.formatVal(code_demandeur["nom_pere"])) + " " + self.formatVal(code_demandeur["prenom_pere"]),
                            "mere": self.toUpper(self.formatVal(code_demandeur["nom_mere"])) + " " + self.formatVal(code_demandeur["prenom_mere"]),
                            "sexe": self.formatVal(code_demandeur["sexe"]),
                            "conjoint": self.toUpper(self.formatVal(code_demandeur["nom_conjoint"])) + " " + self.formatVal(code_demandeur["prenom_conjoint"]),
                            "adresse": self.formatVal(code_demandeur["adresse"])
                        })

            
        return aData
        
    def isMorale(self):
        type_demandeur = self.getDataDemandeKey("type_demandeur")
        return True if type_demandeur == "morale" else False
    
    # def drawTableTompony(self, aDataNew):
    #     oCanvas = self.getCanvas()
    #     x = self.getMarginLeft()
        
    #     aWidth = [
    #         self.getDimCm(1),
    #         self.getDimCm(7),
    #         self.getDimCm(7),
    #         self.getDimCm(6.75),
    #         self.getDimCm(7)
    #     ]
        
    #     aHeight = [
    #         self.getDimCm(1),
    #         self.getDimCm(1.25)
    #     ]
        
    #     aData = self.getDataTompony(aDataNew)
        
    #     aHeight, aData, bol_new_page, aData_new_page = self.geConfigTableTompony(aData, aHeight)
        
    #     oTable = Table(aData, colWidths=aWidth, rowHeights=aHeight)
    #     oTable.setStyle(TableStyle([
    #         ('INNERGRID', (0,0), (4, 1), 0.5, colors.black),
    #         ('BOX', (0,0), (4, 1), 0.5, colors.black),
    #         ('BOX', (0,0), (4, len(aHeight) - 1 ), 0.5, colors.black),
    #         ('SPAN', (0,0), (4, 0)),
    #         ('VALIGN', (0,0), (4, 1), "MIDDLE"),
    #         ('VALIGN', (0,2), (4, len(aHeight) - 1), "TOP")
    #     ]))
            
    #     height_table_tompony = sum(aHeight)
    #     y = self.getY() -  height_table_tompony - self.getMarginTop() * 2 - self.getDimCm(1) 
    #     oTable.wrapOn(oCanvas, self.getX() - self.getMarginLeft() * 2, height_table_tompony) 
    #     oTable.drawOn(oCanvas, x, y)
        
    #     return height_table_tompony, bol_new_page, aData_new_page

    def drawTableTompony(self, aDataNew, height_table_fiandohanyKaratany):
        # print("TOMPONYYYY")
        oCanvas = self.getCanvas()
        X,Y = landscape(A3)
        # print(X,Y)
        
        x = self.getMarginLeftRP()
        # print("X ",x)
        
        aWidth = [
            self.getDimCm(1.1),
            self.getDimCm(6.5),
            self.getDimCm(6),
            self.getDimCm(3.5),
            self.getDimCm(4.5),
            self.getDimCm(4.5),
            self.getDimCm(1.4),
            self.getDimCm(5),
            self.getDimCm(3.5)
        ]
        # print("AWITDHDH: ", aWidth)
        
        # aHeight = [
        #     self.getDimCm(0.6),
        #     self.getDimCm(1.25),
        #     self.getDimCm(1.5),
        #     self.getDimCm(1),
        #     self.getDimCm(1),
        #     self.getDimCm(1),
        #     self.getDimCm(1),
        # ]
        
        aData, bol_new_page = self.getDataTompony(aDataNew)
        
        # aHeight, aData, bol_new_page, aData_new_page = self.geConfigTableTompony(aData, aHeight)
 
        # oTable = Table(aData, colWidths=aWidth, rowHeights=aHeight)
        oTable = Table(aData, colWidths=aWidth)
        oTable.setStyle(TableStyle([
            ('SPAN', (0,0), (-1, 0)),
            ('BOX', (0,0), (-1, -1), 0.5, colors.black),
            ('LINEABOVE', (0,1), (-1,1), 0.5, colors.black),
            ('INNERGRID', (0,1), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0,0), (-1, -1), "MIDDLE"),
        ]))

        # print(oTable._rowHeights)
        # print(oTable._minRowHeights)
        
        # print("aW ",X - self.getMarginLeftRP() * 2)
        # print("aH ",self.getDimCm(0.5))
        # print("aH ",self.getDimCm(1.5))

        oTable.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5))
        # print("TYYYY: ",oTable._rowHeights)

        height_table_tompony = sum(oTable._rowHeights)
        # print("SUM HEIGHT: ",height_table_tompony)
        # print(Y - height_table_tompony - self.getMarginTopRP() * 2)
        # print("-2: ", Y - height_table_tompony - self.getMarginTopRP() * 2 - self.getDimCm(2.5) )

        # y = Y - self.getMarginTopRP() * 2 - self.getDimCm(8.5) 
        y = Y - height_table_tompony - self.getMarginTopRP() - self.getDimCm(0.4) - height_table_fiandohanyKaratany + self.getDimCm(2)
        # print('Y: ',y)

        oTable.drawOn(oCanvas, x, y)

        # print("NEW PAGE: ",bol_new_page)

        return height_table_tompony, bol_new_page
        
        
        # return height_table_tompony, bol_new_page, aData_new_page

    def drawSuiteTableTompony(self, height_table_tany, height_suite_table_tany, new_page):
        oCanvas = self.getCanvas()
        X,Y = landscape(A3)
        # print(X,Y)
        
        x = self.getMarginLeftRP()
        # print("X ",x)

        aData = self.getDataSuiteTompony()

        aWidth = [

        ]

        aHeight = [
            self.getDimCm(1),
            self.getDimCm(1.5),
            self.getDimCm(0.6),
        ]

        oTable = Table(aData)
        oTable.setStyle(TableStyle([
            ('SPAN', (0,0), (4, 0)),
            ('SPAN', (5,0), (6, 0)),
            ('BOX', (0,0), (-1, -1), 0.5, colors.black),
            ('INNERGRID', (0,0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0,0), (-1, -1), "MIDDLE"),
        ]))

        oTable.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5))
        # print("TYYYY: ",oTable._rowHeights)

        height_table_previous = sum(oTable._rowHeights)


        if new_page:
            y = Y - self.getMarginTopRP() * 1.4 - height_suite_table_tany - height_table_tany  
            # print('Y new page: ',y)
        else:
            self.getCanvas().showPage()
            y = Y - self.getMarginTopRP() - height_table_previous + self.getDimCm(2)
            # print('Y not new page: ',y)

        # oTable.drawOn(oCanvas, x, y)

        # self.drawSuiteDemandeur(height_suite_table_tany, height_table_tany, height_table_previous, new_page)

        aData2 = self.getDataSuiteDemandeur()

        aWidth2 = [
            self.getDimCm(1.1),
            self.getDimCm(6.5),
            self.getDimCm(6),
            self.getDimCm(3.5),
            self.getDimCm(4.5),
            self.getDimCm(4.5),
            self.getDimCm(1.4),
            self.getDimCm(5),
            self.getDimCm(3.5)
        ]

        oTable2 = Table(aData2, colWidths=aWidth2)
        oTable2.setStyle(TableStyle([
            ('BOX', (0,0), (-1, -1), 0.5, colors.black),
            ('INNERGRID', (0,0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0,0), (-1, -1), "MIDDLE"),
        ]))

        oTable2.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5))
        # print("TYYYY: ",oTable._rowHeights)

        height_table_demandeur = sum(oTable2._rowHeights)

        if new_page:
            y2 = Y - self.getMarginRightRP() * 1.5 - height_table_previous - height_table_demandeur - height_suite_table_tany - height_table_tany + self.getDimCm(0.25)
            # print('Y2 new page in tab: ',y2)
        else:
            y2 = Y - self.getMarginRightRP() - height_table_previous - height_table_demandeur 
            # print('Y2 not new page in tab: ',y2)

        if y2 < 200:
            oTable.drawOn(oCanvas, x, y)
            self.suitePageForDemandeur(height_suite_table_tany, height_table_tany, height_table_previous, new_page)
        else:
            oTable.drawOn(oCanvas, x, y)

            oTable2.drawOn(oCanvas, x, y2)

            self.drawEndOfDemandeur()


    def suitePageForDemandeur(self,height_suite_table_tany, height_table_tany, height_table_previous, new_page):
        oCanvas = self.getCanvas()
        X,Y = landscape(A3)
        # print(X,Y)
        
        x = self.getMarginLeftRP()
        # print("X ",x)

        aData = self.getDataSuiteDemandeur2()

        aWidth = [
            self.getDimCm(1.1),
            self.getDimCm(6.5),
            self.getDimCm(6),
            self.getDimCm(3.5),
            self.getDimCm(4.5),
            self.getDimCm(4.5),
            self.getDimCm(1.4),
            self.getDimCm(5),
            self.getDimCm(3.5)
        ]

        oTable = Table(aData, colWidths=aWidth)
        oTable.setStyle(TableStyle([
            ('BOX', (0,0), (-1, -1), 0.5, colors.black),
            ('INNERGRID', (0,0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0,0), (-1, -1), "MIDDLE"),
        ]))

        oTable.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5))
        # print("TYYYY: ",oTable._rowHeights)

        height_table_demandeur = sum(oTable._rowHeights)

        if new_page:
            y = Y - self.getMarginRightRP() * 1.5 - height_table_previous - height_table_demandeur - height_suite_table_tany - height_table_tany + self.getDimCm(0.25)
            # print('Y new page in tab: ',y)
        else:
            # y = Y - self.getMarginRightRP() * 1.4 - height_table_previous - height_table_demandeur + self.getDimCm(1)
            y = Y - self.getMarginRightRP() - height_table_previous - height_table_demandeur 
            # print('Y not new page in tab: ',y)
        # y = y - height_table_previous - height_table_demandeur
        # print("Y TAB: ",y)

        oTable.drawOn(oCanvas, x, y)

        self.newPageForSuiteDemandeur()

    def newPageForSuiteDemandeur(self):
        self.getCanvas().showPage()
        oCanvas = self.getCanvas()
        X,Y = landscape(A3)
        # print(X,Y)
        
        x = self.getMarginLeftRP()
        # print("X ",x)

        aData = self.getDataSuiteTompony()

        aWidth = [

        ]

        aHeight = [
            self.getDimCm(1),
            self.getDimCm(1.5),
            self.getDimCm(0.6),
        ]

        oTable = Table(aData)
        oTable.setStyle(TableStyle([
            ('SPAN', (0,0), (4, 0)),
            ('SPAN', (5,0), (6, 0)),
            ('BOX', (0,0), (-1, -1), 0.5, colors.black),
            ('INNERGRID', (0,0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0,0), (-1, -1), "MIDDLE"),
        ]))

        oTable.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5))
        # print("TYYYY: ",oTable._rowHeights)

        height_table_previous = sum(oTable._rowHeights)

        y = Y - self.getMarginTopRP() - height_table_previous + self.getDimCm(2)
        # print('Y not new page: ',y)

        oTable.drawOn(oCanvas, x, y)

        self.drawSuiteDemandeur( height_table_previous)

    def drawSuiteDemandeur(self, height_table_previous):
        oCanvas = self.getCanvas()
        X,Y = landscape(A3)
        # print(X,Y)
        
        x = self.getMarginLeftRP()
        # print("X ",x)

        aData = self.getDataSuiteDemandeur3()

        aWidth = [
            self.getDimCm(1.1),
            self.getDimCm(6.5),
            self.getDimCm(6),
            self.getDimCm(3.5),
            self.getDimCm(4.5),
            self.getDimCm(4.5),
            self.getDimCm(1.4),
            self.getDimCm(5),
            self.getDimCm(3.5)
        ]

        oTable = Table(aData, colWidths=aWidth)
        oTable.setStyle(TableStyle([
            ('BOX', (0,0), (-1, -1), 0.5, colors.black),
            ('INNERGRID', (0,0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0,0), (-1, -1), "MIDDLE"),
        ]))

        oTable.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5))
        # print("TYYYY: ",oTable._rowHeights)

        height_table_demandeur = sum(oTable._rowHeights)

        # y = Y - self.getMarginRightRP() * 1.4 - height_table_previous - height_table_demandeur + self.getDimCm(0.45)
        y = Y - self.getMarginRightRP() - height_table_previous - height_table_demandeur
        # print('Y f not new page in tab: ',y)
        # y = y - height_table_previous - height_table_demandeur
        # print("Y TAB: ",y)

        oTable.drawOn(oCanvas, x, y)

        self.drawEndOfDemandeur()

    def drawEndOfDemandeur(self):
        # print("END OF DEM")
        oCanvas = self.getCanvas()
        X,Y = landscape(A3)
        # print(X,Y)
        
        x = self.getMarginLeftRP()
        # print("X ",x)

        styleSheet = getSampleStyleSheet()
        bodyStyle =  styleSheet["BodyText"]

        style0 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=15,
            fontName=self.font_arial,
            fontSize=14
        )
        
        style1 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=12,
            fontName=self.font_arial,
            alignment=TA_LEFT,
            fontSize=14
        )

        p = Paragraph("Mifarana amin'ny " + str(self.getDataDemandeKey("code_demandeur")) + " Ny isan'ireo tompon'ny Karatany", style0)

        aData = [
            [p]
        ]

        oTable = Table(aData)
        oTable.setStyle(TableStyle([
            ('BOX', (0,0), (-1, -1), 0.5, colors.black),
        ]))

        oTable.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5))
        oTable.drawOn(oCanvas, x, 200)

    
        p1 = Paragraph("Androany faha .........................", style1)
        p1.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
        p1.drawOn(oCanvas, 800, 170)

        p2 = Paragraph("Ny Ben'ny Tanàna", style1)
        p2.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
        p2.drawOn(oCanvas, 850, 140)

    
    # def geConfigTableTompony(self, aData, aHeight):
    #     if len(aData) == 2:
    #         aData.append('')
    #         aHeight.append(self.getDimCm(7.5))
    #         return aHeight, aData, False, []

    #     lstDemandeur = aData[2:]
    #     maxHeight = self.getDimCm(7.5)
    #     usedHeight = 0
    #     countDemandeur = len(lstDemandeur)
        
    #     if  countDemandeur == 1:
    #         aHeight.append(self.getDimCm(7.5))
    #         return aHeight, aData, False, []
        
    #     for i, demandeur in enumerate(lstDemandeur):
    #         height = self.getHeightParagraphe(demandeur)

    #         if maxHeight < (usedHeight + height + 15):
    #             aHeight.pop()
    #             aHeight.append(maxHeight - usedHeight + 15)
    #             last_indice = i + 2

    #             aDataNew = aData[0:2]
    #             aDataNew.extend(aData[last_indice:])

    #             return aHeight, aData[:last_indice], True, aDataNew
            
    #         if i == (countDemandeur - 1):
    #             height = maxHeight - usedHeight
            
    #         usedHeight += height
    #         aHeight.append(height)
            
    #     return aHeight, aData, False, []

    def geConfigTableTompony(self, aData, aHeight):
        # print("len data: ",len(aData))
        # lstDem = aData[2:]
        # for i,dem in enumerate(lstDem):
        #     if dem:
        #         print("DEM: ",dem)
        #     else:
        #         print("VIDE ",i)
        # print(aData)

        # if len(aData) == 2:
        #     aData.append('')
        #     aHeight.append(self.getDimCm(7.5))
        #     return aHeight, aData, False, []

        lstDemandeur = aData[2:]
        maxHeight = self.getDimCm(7.5)
        usedHeight = 0
        countDemandeur = len(lstDemandeur)
        
        # if  countDemandeur == 1:
        #     aHeight.append(self.getDimCm(7.5))
        #     return aHeight, aData, False, []
        
        for i, demandeur in enumerate(lstDemandeur):
            # print("dem: ",demandeur)
            height = self.getHeightParagraphe(demandeur)
            # print("HEIIIIIICHT: ",height)
            aHeight.append(height)
            # print("bhaignt/ ",aHeight)

            # if maxHeight < (usedHeight + height + 15):
            #     aHeight.pop()
            #     aHeight.append(maxHeight - usedHeight + 15)
            #     last_indice = i + 2

            #     aDataNew = aData[0:2]
            #     aDataNew.extend(aData[last_indice:])
            #     print("aheignt:::: ",aHeight)

                # return aHeight, aData[:last_indice], True, aDataNew
            
            if i == (countDemandeur - 1):
                height = maxHeight - usedHeight
            
            # usedHeight += height
            # aHeight.append(height)
        # print("bhaignt/ ",aHeight)
        # return aHeight, aData, False, []

    """ 
    def geConfigTableTompony(self, aData, aHeight):
        maxHeightTableTompony = self.getDimCm(8)
        maxHeightPage = maxHeightTableTompony + self.getDimCm(7)
        usedHeight = 0
        nbreLines = len(aData) - 2 
        
        if nbreLines == 1:
            aHeight.append(self.getDimCm(7.5))
            return aHeight, aData, False, []
        
        for i in range(nbreLines):
            height = self.getHeightParagraphe(aData[i+2])
            usedHeight += height
            
            if maxHeightTableTompony > usedHeight:
                if i < nbreLines - 1:
                    aHeight.append(height)
                else:
                    aHeight.append(maxHeightTableTompony - usedHeight)
                    return aHeight, aData, False, []
            elif maxHeightPage >  usedHeight:
                aHeight.append(height)
                
                if i == nbreLines - 1 :
                    last_height = aHeight.pop()
                    aHeight.append(last_height + 15)
                    last_indice = 2 + i
                    return aHeight, aData, False, []
            else :
                last_height = aHeight.pop()
                aHeight.append(last_height + 15)
                last_indice = 2 + i
                return  aHeight, aData[:last_indice], True, aData[last_indice:]
    """ 

    def getHeightTableTomponyNew(self, aData):
        nbreLines = len(aData) 
        aHeight = []
        
        for i in range(nbreLines):
            height = self.getHeightParagraphe(aData[i])
            aHeight.append(height)
        
        return aHeight
            
    # def getHeightParagraphe(self, aData):
    #     maxWidth =   self.getDimCm(6.6)
    #     maxHeight = 0
    #     for data in aData:
    #         lines = simpleSplit(data.text, self.font_cur, 10, maxWidth)
    #         print("LINESSSSS",lines)
    #         print(len(lines))
    #         if maxHeight < 15 * len(lines): 
    #             maxHeight = 15 * len(lines)
    #     return maxHeight

    def getHeightParagraphe(self, aData):
        maxWidth =   self.getDimCm(6.6)
        maxHeight = 0
        for data in aData:
            lines = simpleSplit(data.text, self.font_cur, 10, maxWidth)
            # print("LINESSSSS",lines)
            # print(len(lines))
            if maxHeight < 21 * len(lines): 
                maxHeight = 21 * len(lines)
        return maxHeight
    
    def getFontSizeStyleTerritoire(self):
        listFontSize = [10, 9, 8]
        fontSize = 10 
        
        listTerritoire = [
            self.getDataDemandeKey("region").upper(),
            self.getDataDemandeKey("district").upper(),
            self.getDataDemandeKey("commune").upper(),
            self.getDataDemandeKey("fokontany").upper(),
            self.getDataDemandeKey("hameau").upper(),
            self.getDataDemandeKey("lieu_dit").upper()
        ]
        
        listWidthTerritoire = [
            self.getDimCm(4),
            self.getDimCm(4),
            self.getDimCm(5.25),
            self.getDimCm(5.25),
            self.getDimCm(5.25),
            self.getDimCm(5.25)
        ]
        
        for i in range(len(listTerritoire)):
            for j in range(len(listFontSize)):
                if fontSize == 8 :
                    break
                    
                widthText = self.getWidthText(listTerritoire[i], self.font_cur, listFontSize[j])
                if (listWidthTerritoire[i] - 20) <  widthText :
                    fontSize = listFontSize[j + 1]
        
        return fontSize
    
    def formatXY(self, value):
        return "{:,}".format(round(float(value))).replace(",", " ") if value else ""
    
    def formatVal(self, val):
        if not val:
            return ""
        
        return str(val)
    
    def drawSubsequente(self):
        y = self.drawTitleSubsequente()
        self.drawTableSubsequente(y)
    
    def drawTitleSubsequente(self):
        x =  self.getDimCm(1)
        y = self.getY() - self.getDimCm(1) - self.getDimCm(1.25)
        
        widthRect = self.getX() - self.getDimCm(1) * 2
        heightRect = self.getDimCm(1.25)
        self.drawRect(x, y, widthRect, heightRect)
        
        self.getCanvas().setFont(self.font_bold, 11)
        y = self.getY() - self.getDimCm(1) - self.getDimCm(0.75)
        x = self.getDimCm(1) + ((widthRect - self.getWidthText('III RAHARAHA NATAO MIKASIKA NY KARA-TANY', self.font_bold, 11)) / 2) 
        self.drawString(x, y, 'III RAHARAHA NATAO MIKASIKA NY KARA-TANY') 

        return y


    def drawTableSubsequente(self, y):
        oCanvas = self.getCanvas()
        x = self.getDimCm(1)
        
        aWidth = [
            self.getDimCm(2),
            self.getDimCm(2.5),
            self.getDimCm(9),
            self.getDimCm(9),
            self.getDimCm(5.15)
        ]
        
        aHeight = [
            self.getDimCm(1),
            self.getDimCm(16)
        ]

        styleSheet = getSampleStyleSheet()

        style = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=15,
            fontName='Times-Roman',
            alignment=TA_CENTER,
            fontSize=10
        )
        
        aData = [
            [
                Paragraph("<b>Lah</b>", style),
                Paragraph("<b>Daty</b>", style),
                Paragraph("<b>Taratasy fanamarihana sy laharany</b>", style),
                Paragraph("<b>Raharaha natao mikasika ny tany</b>", style),
                Paragraph("<b>Sonian'ny Ben'ny Tanàna</b>", style),
            ],
            [
                "", "", "", "", ""
            ]
        ]
        
        oTable = Table(aData, colWidths=aWidth, rowHeights=aHeight)
        oTable.setStyle(TableStyle([
            ('INNERGRID', (0,0), (4, 1), 0.5, colors.black),
            ('BOX', (0,0), (4, 1), 0.5, colors.black),
            ('VALIGN', (0,0), (4, 0), "MIDDLE")
        ]))
            
        height_table_tompony = sum(aHeight)
        y = self.getY() -  height_table_tompony - self.getDimCm(1) * 2 - self.getDimCm(1) 
        oTable.wrapOn(oCanvas, self.getX() - self.getDimCm(1) * 2, height_table_tompony) 
        oTable.drawOn(oCanvas, x, y)


    def getDataFiandohanyKaratany(self):
        styleSheet = getSampleStyleSheet()
        bodyStyle =  styleSheet["BodyText"]
        
        style0 = ParagraphStyle(
            name='center',
            parent=styleSheet['BodyText'],
            fontName=self.font_arial_bold,
            fontSize=10,
            leftIndent=24
        )

        style01 = ParagraphStyle(
            name='center',
            parent=styleSheet['BodyText'],
            fontName=self.font_arial_bold,
            fontSize=10
        )

        
        style1 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            alignment=TA_CENTER,
            fontName=self.font_arial_bold,
            fontSize=10
        )

        style10 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            alignment=TA_CENTER,
            fontName=self.font_arial,
            fontSize=10
        )
        
        style2 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            fontName=self.font_arial,
            fontSize=10
        )
        
        p1 = Paragraph("<b>FIANDOHAN'NY KARATANY </b>", style0)
        p2 = Paragraph("<b>DINGANA </b>", style1)
        p3 = Paragraph("<b>LAHARANA</b>", style01)
        p4 = Paragraph("<b>DATY</b>", style1)
        p5 = Paragraph("<b>FANAMARIHANA SAMIHAFA</b>", style1)
        p6 = Paragraph("FANGATAHANA KARATANY", style2)
        p7 = Paragraph("FANAPAHANA FITSIRIHANA IFOTONY", style2)
        p8 = Paragraph("FAHAVITANA PETA-DRINDRINA", style2)
        p9 = Paragraph("FITANANA AN-TSORATRA FITSIRIHANA IFOTONY", style2)
        p10 = Paragraph("FANONTANA SY SONIA KARATANY", style2)
        p11 = Paragraph("FANDEFASANA FAMPANAMARINANA AMIN'NY DISTRIKA", style2)
        p12 = Paragraph("FANDEFASAN'NY DISTRIKA FANAMARINANA MAHAKASIKA NY KARATANY", style2)
        p13 = Paragraph("FANOMEZANA NY KARATANY AMIN'NY TOMPONY", style2)

        laharana1 = Paragraph(self.getDataDemandeKey("num_dmd"), style2)
        # laharana1 = Paragraph("119-03-F-01804 19/05/2023 01-FAN-MAIRE/CR-A", style2)
        daty1 = Paragraph(self.getDataDemandeKey("date_dmd"), style10)
        laharana2 = Paragraph(self.getDataDemandeKey("num_decision"), style2)
        # laharana2 = Paragraph("119-03-F-01804 19/05/2023 01-FAN-MAIRE/CR-A", style2)
        daty2 = Paragraph(self.getDataDemandeKey("date_decision"), style10)
        laharana3 = Paragraph(self.getDataDemandeKey("control_num"), style2)
        # laharana3 = Paragraph("119-03-F-01804 19/05/2023 01-FAN-MAIRE/CR-A", style2)
        daty3 = Paragraph(self.getDataDemandeKey("control_date"), style10)
        daty4 = Paragraph(self.getDataDemandeKey("date_crl"), style10)
        
        # aDemandeur = self.getDemandeur()
        # print("ADEMANDEUR: ",aDemandeur)
        
        aData = [
            [p1, "", "", ""],
            ["","","",""],
            [p2, p3, p4, p5],
            [p6, laharana1, daty1, ""],
            [p7, laharana2, daty2, ""],
            [p8, laharana3, daty3, ""],
            [p9, "", daty4, ""],
            [p10, "", "", ""],
            [p11, "", "", ""],
            [p12, "", "", ""],
            [p13, "", "", ""],
            
        ]

        return aData
        # if not aDemandeur:
        #     return aData
        
        # return self.formatData(aData, aDemandeur, style2, style1)
        
    
    def drawTableFiandohanyKaratany(self):
        # print("FIANDONANANANAN")
        oCanvas = self.getCanvas()
        X,Y = landscape(A3)
        # print(X,Y)
        
        x = self.getMarginLeftRP()
        # print("X ",x)
        # y = Y  - self.getMarginTopRP()
        # y = self.getMarginRightRP()
        # print("Y ",y)
        width_column = (self.getX() - self.getMarginLeft() * 2) / 4 
        row_height = self.getDimCm(1.25)

        # width, height = A3
        # print( width, height)
        # ('INNERGRID', (0,1), (3,-1), 0.5, colors.black), ('LINEABOVE', (0,1), (3,2), 0.5, colors.black), 
        # ('LINEBELOW', (0,2), (2,-2), 2, colors.green),

        aWidth = [
            self.getDimCm(14),
            self.getDimCm(5),
            self.getDimCm(4),
            self.getDimCm(13),
        ]
        # print("AWIDTHHHHH: ",aWidth)

        aHeight = [
            self.getDimCm(0.6),
            self.getDimCm(1.25),
            self.getDimCm(0.6),
            self.getDimCm(0.6),
            self.getDimCm(0.6),
            self.getDimCm(0.6),
            self.getDimCm(0.6),
            self.getDimCm(0.6),
            self.getDimCm(0.6),
            self.getDimCm(0.6),
        ]

        # ('LINEABOVE', (0,1), (3,2), 0.5, colors.black),
        # ('INNERGRID', (0,1), (3,-1), 0.5, colors.black),
        # ('SPAN',(-1,2),(-1,-1)),
        # ('LINEABOVE', (0,3), (3,3), 0.5, colors.black),

        aData = self.getDataFiandohanyKaratany()
        
        oTable = Table(aData, colWidths=aWidth)
        oTable.setStyle(TableStyle([
            ('BOX', (0,0), (-1, -1), 0.5, colors.black),
            ('LINEABOVE', (0,1), (3,1), 0.5, colors.black),
            ('VALIGN', (0,0), (3, 0), "MIDDLE"),
            ('INNERGRID', (0,3), (3,-1), 0.5, colors.black),
            ('SPAN',(-1,3),(-1,-1)),
            # ('INNERGRID', (0,1), (3,1), 0.5, colors.black),
            ('BOX', (1,1), (2, 2), 0.5, colors.black),
            ('BOX', (2,1), (3, 2), 0.5, colors.black),
            ('LINEABOVE', (0,3), (0,3), 0.5, colors.black),
            ('VALIGN', (0,3), (2, -1), "MIDDLE"),
        ]))
        # print("aW ",X - self.getMarginLeftRP() * 2)
        # print("aH ",self.getDimCm(0.5))
        # print("aH ",self.getDimCm(1.5))
        
        oTable.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
        height_table_fiandohanyKaratany = sum(oTable._rowHeights)

        y = Y - height_table_fiandohanyKaratany - self.getMarginTopRP() - self.getDimCm(0.2) + self.getDimCm(2)
        # print('yyy: ',y)
        # oTable.wrapOn(oCanvas, 1 , 1)
        oTable.drawOn(oCanvas, x, y)

        return height_table_fiandohanyKaratany

    def drawNextPage(self):
        # print("NEXT")
        self.getCanvas().showPage()
        oCanvas = self.getCanvas()
        X,Y = landscape(A3)
        # print(X,Y)
        x = self.getMarginLeftRP()
        # print("X ",x)

        aData = self.getDataFamindrana()

        aWidth = [
            self.getDimCm(1.1),
            self.getDimCm(2.2),
            self.getDimCm(2.1),
            self.getDimCm(1.5),
            self.getDimCm(4.2),
            self.getDimCm(2),
            self.getDimCm(9),
            self.getDimCm(7.4),
            self.getDimCm(2.5),
            self.getDimCm(2),
            self.getDimCm(2),
        ]

        aHeight = [
            self.getDimCm(0.6),
            self.getDimCm(1.2),
            self.getDimCm(0.6),
            self.getDimCm(1.5),
            self.getDimCm(1.5),
        ]

        # oTable = Table(aData, colWidths=aWidth, rowHeights=aHeight) ('INNERGRID', (0,0), (-1,-1), 0.5, colors.black),
        oTable = Table(aData, colWidths=aWidth, rowHeights=aHeight)
        oTable.setStyle(TableStyle([
            ('BOX', (0,0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0,0), (-1, -1), "MIDDLE"),
            ('LINEABOVE', (0,1), (-1,1), 0.5, colors.black),
            ('INNERGRID', (0,3), (-1,-1), 0.5, colors.black),
            ('SPAN',(0,0),(-1,0)),
            ('SPAN',(3,1),(4,1)),
            ('SPAN',(6,1),(7,1)),
           
            ('BOX', (1,1), (1, 2), 0.25, colors.black),
            ('BOX', (2,1), (2, 2), 0.25, colors.black),
            ('LINEABOVE', (3,2), (4,2), 0.5, colors.black),
            ('BOX', (5,1), (5, 2), 0.25, colors.black),
            ('LINEABOVE', (6,2), (7,2), 0.5, colors.black),
            ('BOX', (8,1), (8, 2), 0.25, colors.black),
            ('BOX', (9,1), (9, 2), 0.25, colors.black),
            ('BOX', (3,2), (3, 2), 0.25, colors.black),
            ('BOX', (6,2), (6, 2), 0.25, colors.black),
            ('LINEABOVE', (0,3), (0,3), 0.5, colors.black),
            ('LINEABOVE', (3,3), (4,3), 0.5, colors.black),
            ('LINEABOVE', (6,3), (7,3), 0.5, colors.black),
            ('LINEABOVE', (10,3), (10,3), 0.5, colors.black),
            ('VALIGN',(0,1),(2,1),'BOTTOM'), 
            ('TOPPADDING',(0,1),(1,1),10),
            ('VALIGN',(8,1),(10,1),'BOTTOM'),
            ('TOPPADDING',(5,1),(5,1),10),
            ('TOPPADDING',(8,1),(10,1),15),
        ]))
        # ('BOX',(0,1),(0,2),2,colors.red), ('SPAN',(1,0),(2,0)),

        
        
        oTable.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
        height_table_3 = sum(oTable._rowHeights)
        # print("H3: ",height_table_3)
        # print(oTable._rowHeights)

        y = Y - self.getMarginTopRP() - height_table_3 + self.getDimCm(2)
        # print('yyy: ',y)
        oTable.drawOn(oCanvas, x, y)

        #### TABLE IV
        aData4 = self.getDataFanesorana()

        aWidth4 = [
            self.getDimCm(1.1),
            self.getDimCm(2.2),
            self.getDimCm(2.1),
            self.getDimCm(1.5),
            self.getDimCm(4.2),

            self.getDimCm(2),
            self.getDimCm(4.5),
            self.getDimCm(4.5),

            self.getDimCm(0.9),
            self.getDimCm(0.9),
            self.getDimCm(0.9),
            self.getDimCm(1),
            self.getDimCm(1),
            self.getDimCm(0.9),
            self.getDimCm(0.9),
            self.getDimCm(0.9),

            self.getDimCm(1),
            self.getDimCm(1.5),

            self.getDimCm(2),
            self.getDimCm(2),
        ]
        aHeight4 = [
            self.getDimCm(0.6),
            self.getDimCm(1.2),
            self.getDimCm(0.8),
            self.getDimCm(1),
            self.getDimCm(1),
            self.getDimCm(1),
            self.getDimCm(1),
        ]

        oTable4 = Table(aData4, colWidths=aWidth4, rowHeights=aHeight4) #('INNERGRID', (0,3), (-1,-1), 0.5, colors.black),
        oTable4.setStyle(TableStyle([
            ('BOX', (0,0), (-1, -1), 0.5, colors.black),
            ('LINEABOVE', (0,1), (-1,1), 0.5, colors.black),
            ('SPAN',(0,0),(-1,0)),
            ('SPAN',(3,1),(4,1)),
            ('SPAN',(6,1),(7,1)),
            ('SPAN',(8,1),(10,1)),
            ('SPAN',(11,1),(13,1)),
            ('SPAN',(14,1),(16,1)),
            

            ('BOX', (1,1), (1, 2), 0.25, colors.black),
            ('BOX', (2,1), (2, 2), 0.25, colors.black),
            ('LINEABOVE', (3,2), (4,2), 0.5, colors.black),
            ('BOX', (5,1), (5, 2), 0.25, colors.black),
            ('LINEABOVE', (6,2), (7,2), 0.5, colors.black),
            ('BOX', (-2,1), (-2, 2), 0.25, colors.black),
            ('BOX', (-3,1), (-3, 2), 0.25, colors.black),
            ('BOX', (3,2), (3, 2), 0.25, colors.black),
            ('BOX', (6,2), (6, 2), 0.25, colors.black),
            ('LINEABOVE', (0,3), (0,3), 0.5, colors.black),
            ('LINEABOVE', (3,3), (4,3), 0.5, colors.black),
            ('LINEABOVE', (-1,3), (-1,3), 0.5, colors.black),
            ('INNERGRID', (7,1), (16,2), 0.5, colors.black),
            ('LINEABOVE', (6,3), (16,3), 0.5, colors.black),
            ('VALIGN',(6,3),(7,-1),'TOP'),
            ('BOX', (1,3), (1, -1), 0.2, colors.black),
            ('BOX', (2,3), (2, -1), 0.2, colors.black),
            ('BOX', (3,3), (3, -1), 0.2, colors.black),
            ('BOX', (4,3), (4,-1 ), 0.2, colors.black),
            ('BOX', (5,3), (5,-1 ), 0.2, colors.black),
            ('BOX', (6,3), (6, -1), 0.2, colors.black),
            ('BOX', (7,3), (7, -1), 0.2, colors.black),
            ('BOX', (8,3), (8, -1), 0.2, colors.black),
            ('BOX', (9,3), (9, -1), 0.2, colors.black),
            ('BOX', (10,3), (10, -1), 0.2, colors.black),
            ('BOX', (11,3), (11, -1), 0.2, colors.black),
            ('BOX', (12,3), (12, -1), 0.2, colors.black),
            ('BOX', (13,3), (13, -1), 0.2, colors.black),
            ('BOX', (14,3), (14, -1), 0.2, colors.black),
            ('BOX', (15,3), (15, -1), 0.2, colors.black),
            ('BOX', (16,3), (16, 1), 0.2, colors.black),
            ('BOX', (17,3), (17, -1), 0.2, colors.black),
            ('BOX', (18,3), (18, -1), 0.2, colors.black),
            ('BOX', (19,3), (19, -1), 0.2, colors.black),
            ('LINEABOVE', (0,5), (-1,5), 0.5, colors.black),
        ]))

        oTable4.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
        height_table_4 = sum(oTable4._rowHeights)
        # print("H4: ",height_table_4)
        # print(oTable4._rowHeights)
        # print(oTable4._colWidths)
        # print(sum(oTable4._colWidths))

        y = Y - self.getMarginTopRP() - height_table_3 + self.getDimCm(1.8) - height_table_4 
        # print('yyy4: ',y)
        oTable4.drawOn(oCanvas, x, y)

        #### TABLE V
        aData5 = self.getDataMamindraAntoka()

        aWidth5 = [
            self.getDimCm(1.1),
            self.getDimCm(2.2),
            self.getDimCm(3.6),
        
            self.getDimCm(2.5),
            self.getDimCm(2.9),

            self.getDimCm(2.2),
            self.getDimCm(3.5),
            self.getDimCm(3.5),

            self.getDimCm(1.7),
            self.getDimCm(2),
            self.getDimCm(2.2),
            self.getDimCm(2),

            self.getDimCm(2.6),

            self.getDimCm(2),
            self.getDimCm(2),
        ]

        aHeight5 = [
            self.getDimCm(0.6),
            self.getDimCm(1.3),
            self.getDimCm(1),
            self.getDimCm(1.5),
            self.getDimCm(1.5),
        ]

        oTable5 = Table(aData5, colWidths=aWidth5, rowHeights=aHeight5) #('INNERGRID', (0,3), (-1,-1), 0.5, colors.black),
        oTable5.setStyle(TableStyle([ 
            ('BOX', (0,0), (-1, -1), 0.5, colors.black),
            ('LINEABOVE', (0,1), (-1,1), 0.5, colors.black),
            ('SPAN',(0,0),(-1,0)),
            ('SPAN',(1,1),(2,1)),
            ('SPAN',(8,1),(11,1)),
            # ('SPAN', (0,3), (0, 4)),
            ('INNERGRID', (0,3), (-1,-1), 0.5, colors.black),
            ('BOX', (0,1), (0, 2), 0.15, colors.black),
            ('BOX', (3,1), (3, 2), 0.15, colors.black),
            ('BOX', (4,1), (4, 2), 0.15, colors.black),
            ('BOX', (6,1), (6, 2), 0.15, colors.black),
            ('BOX', (7,1), (7, 2), 0.15, colors.black),
            ('BOX', (13,1), (13, 2), 0.15, colors.black),
            ('BOX', (12,1), (12, 2), 0.15, colors.black),
            ('BOX', (1,2), (1, 2), 0.15, colors.black),
            ('BOX', (5,2), (5, 2), 0.15, colors.black),
            ('INNERGRID', (8,1), (11,2), 0.5, colors.black),
            ('LINEABOVE', (2,2), (2,2), 0.5, colors.black),
            ('LINEABOVE', (2,3), (2,3), 0.5, colors.black),
            ('LINEABOVE', (14,3), (14,3), 0.5, colors.black),
            ('LINEABOVE', (8,3), (11,3), 0.5, colors.black),
            ('LINEABOVE', (12,2), (12,2), 0.5, colors.black),
        ]))

        oTable5.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
        height_table_5 = sum(oTable5._rowHeights)
        # print(oTable5._rowHeights)

        y = Y - self.getMarginTopRP() - height_table_3 + self.getDimCm(1.6) - height_table_4 - height_table_5
        # print('yyy5: ',y)
        oTable5.drawOn(oCanvas, x, y)

        aData6 = self.getDataFahaverezana()

        aWidth6 = [
            self.getDimCm(1.1),

            self.getDimCm(4.6),
        
            self.getDimCm(5.4),

            self.getDimCm(10.4),

            self.getDimCm(2.8),
            self.getDimCm(3.2),

            self.getDimCm(2),

            self.getDimCm(2.5),

            self.getDimCm(4),
            
        ]

        aHeight6 = [
            self.getDimCm(0.6),
            self.getDimCm(0.8),
            self.getDimCm(0.6),
            self.getDimCm(0.6),
            self.getDimCm(0.6),
            self.getDimCm(0.6),
            self.getDimCm(1.2),
            self.getDimCm(0.6),
            self.getDimCm(1.2),
        ]

        oTable6 = Table(aData6, colWidths=aWidth6, rowHeights=aHeight6) #('INNERGRID', (0,3), (-1,-1), 0.5, colors.black),
        oTable6.setStyle(TableStyle([
            
            ('INNERGRID', (0,3), (-1,4), 0.5, colors.black),
            ('SPAN',(0,0),(-1,0)),
            ('SPAN',(0,5),(-1,5)),
            ('SPAN',(6,1),(7,1)),
            ('SPAN',(6,6),(7,6)),
            ('INNERGRID', (0,-1), (-1,-1), 0.5, colors.black),
            ('BOX', (0,0), (-1, -1), 0.5, colors.black),
            # ('LINEABOVE', (0,1), (-1,1), 0.5, colors.black),
            ('LINEABOVE', (0,5), (-1,5), 0.5, colors.black),
            # ('LINEABOVE', (0,6), (-1,6), 0.5, colors.black),
            ('BOX', (1,1), (1, 2), 0.5, colors.black),
             ('BOX', (3,1), (3, 2), 0.5, colors.black),
            ('BOX', (5,1), (5, 2), 0.5, colors.black),
            ('BOX', (7,1), (7, 2), 0.5, colors.black),
            ('LINEABOVE', (0,3), (0,3), 0.5, colors.black),
            ('LINEABOVE', (2,3), (2,3), 0.5, colors.black),
            ('LINEABOVE', (4,3), (4,3), 0.5, colors.black),
            ('LINEABOVE', (6,3), (6,3), 0.5, colors.black),
            ('LINEABOVE', (8,3), (8,3), 0.5, colors.black),
            ('LINEABOVE', (6,2), (7,2), 0.5, colors.black),
            ('BOX', (1,6), (1, 7), 0.5, colors.black),
            ('BOX', (3,6), (3, 7), 0.5, colors.black),
            ('BOX', (5,6), (5, 7), 0.5, colors.black),
            ('BOX', (7,6), (7, 7), 0.5, colors.black),
            ('LINEABOVE', (0,-1), (0,-1), 0.5, colors.black),
            ('LINEABOVE', (2,-1), (2,-1), 0.5, colors.black),
            ('LINEABOVE', (4,-1), (4,-1), 0.5, colors.black),
            ('LINEABOVE', (6,-1), (6,-1), 0.5, colors.black),
            ('LINEABOVE', (8,-1), (8,-1), 0.5, colors.black),
            ('LINEABOVE', (6,-2), (7,-2), 0.5, colors.black),

            ('LINEABOVE', (6,-3), (6,-3), 0.5, colors.black),
            ('LINEABOVE', (8,-3), (8,-3), 0.5, colors.black),
            ('LINEABOVE', (0,-3), (0,-3), 0.5, colors.black),
            ('LINEABOVE', (2,-3), (2,-3), 0.5, colors.black),
            ('LINEABOVE', (4,-3), (4,-3), 0.5, colors.black),

            ('LINEABOVE', (6,1), (6,1), 0.5, colors.black),
            ('LINEABOVE', (8,1), (8,1), 0.5, colors.black),
            ('LINEABOVE', (0,1), (0,1), 0.5, colors.black),
            ('LINEABOVE', (2,1), (2,1), 0.5, colors.black),
            ('LINEABOVE', (4,1), (4,1), 0.5, colors.black),
        ]))

        oTable6.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
        height_table_6 = sum(oTable6._rowHeights)
        # print(oTable6._rowHeights)

        y = Y - self.getMarginTopRP() - height_table_3 + self.getDimCm(1.5) - height_table_4 - height_table_5 - height_table_6
        # y = Y - self.getMarginTopRP() - height_table_3 - self.getDimCm(3.9) - height_table_4 - height_table_5
        # print('yyy6: ',y)
        oTable6.drawOn(oCanvas, x, y)



    def getDataFamindrana(self):
        styleSheet = getSampleStyleSheet()
        bodyStyle =  styleSheet["BodyText"]

        style0 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            alignment=TA_CENTER,
            leading=12,
            fontName=self.font_arial_bold,
            fontSize=10
        )


        style1 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            alignment=TA_CENTER,
            leading=10,
            fontName=self.font_arial_bold,
            fontSize=10
        )

        style2 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            alignment=TA_CENTER,
            leading=15,
            fontName='Times-Roman',
            fontSize=10,
            borderPadding=(25,2,1)
        )

        p1 = Paragraph("<b>III- RAHARAHA FAMINDRANA MIKASIKA NY KARA-TANY MANONTOLO</b>", style0)
        p2 = Paragraph("<b>Lah</b>", style1)
        p3 = Paragraph("<b>Daty nanoratana</b>", style1)
        p4 = Paragraph("<b>Raharaha natao</b>", style1)
        p5 = Paragraph("<b>TARATASY FIFANARAHANA</b>", style1)
        p6 = Paragraph("<b>Tombam-bidy</b>", style1)
        p7 = Paragraph("<b>VOAKASIKA SY NY MOMBAMOMBA AZY</b>", style1)
        p8 = Paragraph("<b>Sarany Lah quittance</b>", style1)
        p9 = Paragraph("<b>Lah Kara-tany vaovao</b>", style1)
        p10 = Paragraph("<b>Sonia Ben'ny Tanàna</b>", style1)

        p11 = Paragraph("<b>Daty</b>", style1)
        p12 = Paragraph("<b>Karazany sy laharany</b>", style1)
        p13 = Paragraph("<b>Tompony teo aloha</b>", style1)
        p14 = Paragraph("<b>Tompony ankehitriny</b>", style1)

        aData = [
            [p1, "", "", "", "", "", "", "", "", "", ""],
            [p2, p3, p4, p5, "", p6, p7, "", p8, p9, p10],
            ["", "", "", p11, p12, "", p13, p14, "", "", ""],
            ["", "", "", "", "", "", "", "", "", "", ""],
            ["", "", "", "", "", "", "", "", "", "", ""],
        ]

        return aData
    

    def getDataFanesorana(self):
        styleSheet = getSampleStyleSheet()
        bodyStyle =  styleSheet["BodyText"]

        style0 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            alignment=TA_CENTER,
            leading=12,
            fontName=self.font_arial_bold,
            fontSize=10
        )


        style1 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            alignment=TA_CENTER,
            leading=10,
            fontName=self.font_arial_bold,
            fontSize=10
        )

        style2 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            alignment=0,
            leading=10,
            fontName=self.font_arial_bold,
            fontSize=8,
        )

        p1 = Paragraph("<b>IV- RAHARAHA FAMINDRANA MIKASIKA NY FANAMBARANA NA FANESORANA NY AMPAHAN-TANY AMIN'NY KARA-TANY</b>", style0)
        
        p2 = Paragraph("<b>Lah</b>", style1)
        p3 = Paragraph("<b>Daty nanoratana</b>", style1)
        p4 = Paragraph("<b>Raharaha natao</b>", style1)
        p5 = Paragraph("<b>TARATASY FIFANARAHANA</b>", style1)
        p6 = Paragraph("<b>Tombam-bidy</b>", style1)
        p7 = Paragraph("<b>OLONA VOAKASIKA SY NY MOMBAMOMBA AZY</b>", style1)
        p8 = Paragraph("<b>FIHENANA</b>", style1)
        p9 = Paragraph("<b>FITOMBOANA</b>", style1)
        p10 = Paragraph("<b>VOKATRA</b>", style1)
        p11 = Paragraph("<b>Laharana rosia</b>", style1)
        p12 = Paragraph("<b>Lah Kara-tany vaovao</b>", style1)
        p13 = Paragraph("<b>Sonia Ben'ny Tanàna</b>", style1)

        p14 = Paragraph("<b>Daty</b>", style1)
        p15 = Paragraph("<b>Karazany sy laharany</b>", style1)
        p16 = Paragraph("<b>Tompony teo aloha</b>", style1)
        p17 = Paragraph("<b>Tompony ankehitriny</b>", style1)

        p18 = Paragraph("<b>Ha</b>", style1)
        p19 = Paragraph("<b>a</b>", style1)
        p20 = Paragraph("<b>Ca</b>", style1)

        p21 = Paragraph("<b>Ha</b>", style1)
        p22 = Paragraph("<b>a</b>", style1)
        p23 = Paragraph("<b>Ca</b>", style1)

        p24 = Paragraph("<b>Ha</b>", style1)
        p25 = Paragraph("<b>a</b>", style1)
        p26 = Paragraph("<b>Ca</b>", style1)

        p27 = Paragraph("<b>Anarana sy fanampiny: </b>", style2)
        p28 = Paragraph("<b>Laharana kara-panondro: </b>", style2)

        aData = [
            [p1, "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", ""],
            [p2, p3, p4, p5, "", p6, p7, "", p8, "", "", p9, "", "", p10, "", "", p11, p12, p13],
            ["", "", "", p14, p15, "", p16, p17, p18, p19, p20, p21, p22, p23, p24, p25, p26, "", "", ""],
            ["", "", "", "", "", "", p27, p27, "", "", "", "", "", "", "", "", "", "", "", ""],
            ["", "", "", "", "", "", p28, p28, "", "", "", "", "", "", "", "", "", "", "", ""],
            ["", "", "", "", "", "", p27, p27, "", "", "", "", "", "", "", "", "", "", "", ""],
            ["", "", "", "", "", "", p28, p28, "", "", "", "", "", "", "", "", "", "", "", ""],
        ]

        return aData
    
    def getDataMamindraAntoka(self):
        styleSheet = getSampleStyleSheet()
        bodyStyle =  styleSheet["BodyText"]

        style0 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            alignment=TA_CENTER,
            leading=12,
            fontName=self.font_arial_bold,
            fontSize=10
        )


        style1 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            alignment=TA_CENTER,
            leading=10,
            fontName=self.font_arial,
            fontSize=10
        )

        style10 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            alignment=TA_CENTER,
            leading=10,
            fontName=self.font_arial_bold,
            fontSize=10
        )

        style101 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            alignment=TA_CENTER,
            leading=10,
            fontName=self.font_arial_bold,
            fontSize=8
        )

        style2 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            alignment=TA_CENTER,
            leading=15,
            fontName='Times-Roman',
            fontSize=10,
            borderPadding=(25,2,1)
        )

        p1 = Paragraph("<b>V- TSY FAHAFAHANA MAMINDRA/ANTOKA SY TOMBOTSOA MANOKANA</b>", style0)

        p2 = Paragraph("<b>Lah</b>", style10)
        p3 = Paragraph("<b>TARATASY NIANDOHAN'NY VESATRA</b>", style10)
        p4 = Paragraph("Sandany", style1)
        p5 = Paragraph("Mpampindrana", style1)
        p6 = Paragraph("<b>FANAFOANANA NY VESATRA</b>", style101)
        p7 = Paragraph("Sarany/ Lah rosia", style1)
        p8 = Paragraph("Sonia Ben'ny Tanàna", style1)
        p9 = Paragraph("<b>FIOVANA</b> <br/> (Misolo,mihena,fanalavana fotoana,...)", style1)
        p10 = Paragraph("<b>FAHAFAHANA TANTERAKA</b>", style101)
        p11 = Paragraph("Sarany/ Lah quittance", style1)
        p12 = Paragraph("Sonia Ben'ny Tanàna", style1)

        p13 = Paragraph("Daty", style1)
        p14 = Paragraph("Karazany/Laharany", style1)
        p15 = Paragraph("Fiovana natao", style1)
        p16 = Paragraph("Tompony ankehitriny", style1)
        p17 = Paragraph("Sandany niala", style1)


        aData = [
            [p1, "", "", "", "", "", "", "", "", "", "", "", "", "", ""],
            [p2, p3, "", p4, p5, p6, p7, p8, p9, "", "", "", p10, p11, p12],
            ["", p13, p14, "", "", p13, "", "", p13, p15, p16, p17, p13, "", ""],
            ["", "", "", "", "", "", "", "", "", "", "", "", "", "", ""],
            ["", "", "", "", "", "", "", "", "", "", "", "", "", "", ""],
        ]

        return aData
    

    def getDataFahaverezana(self):
        styleSheet = getSampleStyleSheet()
        bodyStyle =  styleSheet["BodyText"]

        style0 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            alignment=TA_CENTER,
            leading=12,
            fontName=self.font_arial_bold,
            fontSize=10
        )


        style1 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            alignment=TA_CENTER,
            leading=10,
            fontName=self.font_arial,
            fontSize=10
        )

        style10 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            alignment=TA_CENTER,
            leading=10,
            fontName=self.font_arial,
            fontSize=10
        )

        style11 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            alignment=TA_CENTER,
            leading=10,
            fontName=self.font_arial,
            fontSize=8
        )

        style2 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            alignment=TA_CENTER,
            leading=15,
            fontName='Times-Roman',
            fontSize=10,
            borderPadding=(25,2,1)
        )

        p1 = Paragraph("<b>VI- FAHAVEREZANA, FAHAPOTEHANA</b>", style0)

        p2 = Paragraph("<b>Lah</b>", style10)
        p3 = Paragraph("Daty", style1)
        p4 = Paragraph("Antony", style1)
        p5 = Paragraph("Taratasy fanamarinana", style1)
        p6 = Paragraph("Saran'ny asa natao", style1)
        p7 = Paragraph("Laharana rosia", style1)
        p8 = Paragraph("Kara-tany Vaovao", style1)
        p9 = Paragraph("Sonia Ben'ny Tanàna", style1)

        p10 = Paragraph("Laharany", style11)
        p11 = Paragraph("Daty", style11)

        _p1 = Paragraph("<b>VII- FANAOVANA KARA-TANY HO TITRA</b>", style0)

        _p2 = Paragraph("<b>Lah</b>", style10)
        _p3 = Paragraph("Daty", style1)
        _p4 = Paragraph("Datin'ny Fanohanana", style1)
        _p5 = Paragraph("Mombamomba ny mpanohana", style1)
        _p6 = Paragraph("Saran'ny asa natao", style1)
        _p7 = Paragraph("Laharana rosia", style1)
        _p8 = Paragraph("Titra", style1)
        _p9 = Paragraph("Sonia Ben'ny Tanàna", style1)

        _p10 = Paragraph("Laharany", style11)
        _p11 = Paragraph("Daty nahavita", style11)
       

        aData = [
            [p1, "", "", "", "", "", "", "", ""],
            [p2, p3, p4, p5, p6, p7, p8, "", p9],
            ["", "", "", "", "", "", p10, p11,""],
            ["", "", "", "", "", "", "", "", ""],
            ["", "", "", "", "", "", "", "", ""],
            [_p1, "", "", "", "", "", "", "", ""],
            [_p2, _p3, _p4, _p5, _p6, _p7, _p8, "", _p9],
            ["", "", "", "", "", "", _p10, _p11,""],
            ["", "", "", "", "", "", "", "", ""],
        ]

        return aData
    

    def drawPageDeCouverture(self, fin=False):
        # print("PG COUVERTURE")
        # print(self.getData())
        # if fin:
        #     self.getCanvas().showPage()
        oCanvas = self.getCanvas()
        X,Y = landscape(A3)
        # print(X,Y)
        x = self.getMarginLeftRP()
        # print("X ",x)

        styleSheet = getSampleStyleSheet()
        bodyStyle =  styleSheet["BodyText"]

        style0 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=15,
            fontName='Times-Roman',
            fontSize=14
        )
        
        style1 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=12,
            fontName=self.font_arial,
            alignment=TA_LEFT,
            fontSize=14
        )

        style2 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=12,
            fontName=self.font_arial,
            alignment=TA_CENTER,
            fontSize=50
        )

        # p = Paragraph("Mifarana amin'ny " + str(len(self.getDataDemandeKey("code_demandeur"))+1) + " Ny isan'ireo tompon'ny Karatany", style0)

        # aData = [
        #     [p]
        # ]

        # oTable = Table(aData)
        # oTable.setStyle(TableStyle([
        #     ('BOX', (0,0), (-1, -1), 0.5, colors.black),
        # ]))

        # oTable.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5))
        # oTable.drawOn(oCanvas, x, 200)

    
        p1 = Paragraph("REJISTRY NY TANY", style2)
        p1.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
        p1.drawOn(oCanvas, 100, 580)

        p2 = Paragraph("LAHARANA REJISTRA", style1)
        p2.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
        p2.drawOn(oCanvas, x, 400)


        if fin:
            p3 = Paragraph("DISTRIKA: " + self.toUpper(self.getDataDemandeKeyDebut("district")), style1)
            p3.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
            p3.drawOn(oCanvas, x, 360)
        else:
            p3 = Paragraph("DISTRIKA: " + self.toUpper(self.getDataDemandeKey("district")), style1)
            p3.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
            p3.drawOn(oCanvas, x, 360)

        if fin:
            p4 = Paragraph("KAOMININA: " + self.toUpper(self.getDataDemandeKeyDebut("commune")), style1)
            p4.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
            p4.drawOn(oCanvas, x, 320)
        else:
            p4 = Paragraph("KAOMININA: " + self.toUpper(self.getDataDemandeKey("commune")), style1)
            p4.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
            p4.drawOn(oCanvas, x, 320)

        p5 = Paragraph("TAONA", style1)
        p5.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
        p5.drawOn(oCanvas, x, 280)

        if fin:
            if 'id_debut' in self.getData() and 'id_fin' in self.getData():
                p6 = Paragraph("KARA-TANY LAHARANA " + self.getData()["id_debut"] + " HATRAMIN'NY " + self.getData()["id_fin"], style1)
                p6.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
                p6.drawOn(oCanvas, x, 240)
            elif 'id_debut' in self.getData():
                p6 = Paragraph("KARA-TANY LAHARANA " + self.getData()["id_debut"] + " HATRAMIN'NY " + self.getData()["id_debut"], style1)
                p6.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
                p6.drawOn(oCanvas, x, 240)
        else:
            p6 = Paragraph("KARA-TANY LAHARANA " + self.getDataDemandeKey("id_certificat") + " HATRAMIN'NY " + self.getDataDemandeKey("id_certificat"), style1)
            p6.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
            p6.drawOn(oCanvas, x, 240)

        p7 = Paragraph("LAHARAN'NY PEJY", style1)
        p7.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
        p7.drawOn(oCanvas, x, 200)


    def drawPageDeGarde(self, fin=False):
        # print("PG GARDE")
        self.getCanvas().showPage()
        oCanvas = self.getCanvas()
        X,Y = landscape(A3)
        # print(X,Y)
        x = self.getMarginLeftRP()
        # print("X ",x)

        styleSheet = getSampleStyleSheet()
        bodyStyle =  styleSheet["BodyText"]

        style0 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=15,
            fontName=self.font_arial,
            alignment=TA_CENTER,
            fontSize=14
        )

        style01 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=15,
            fontName=self.font_arial,
            alignment=TA_CENTER,
            fontSize=34
        )

        style02 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=15,
            fontName=self.font_arial,
            alignment=TA_CENTER,
            fontSize=12
        )

        style03 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=15,
            fontName=self.font_arial,
            alignment=TA_CENTER,
            fontSize=24
        )
        
        style1 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=12,
            fontName=self.font_arial,
            alignment=TA_LEFT,
            fontSize=14
        )

        style2 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=12,
            fontName=self.font_arial,
            alignment=TA_CENTER,
            fontSize=50
        )

        styleTab = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=17,
            fontName=self.font_arial,
            alignment=TA_CENTER,
            fontSize=14
        )

        

        p = Paragraph("REPOBLIKAN'I MADAGASIKARA", style0)
        p.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
        p.drawOn(oCanvas, 90, 700)

        p0 = Paragraph("Fitiavana - Tanindrazana - Fandrosoana", style0)
        p0.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
        p0.drawOn(oCanvas, 90, 670)

        p01 = Paragraph("--------------------", style02)
        p01.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
        p01.drawOn(oCanvas, 90, 640)

        p02 = Paragraph("BIRAO IFOTONY FANANAN-TANY", style01)
        p02.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
        p02.drawOn(oCanvas, 100, 610)

        p03 = Paragraph("------------------", style01)
        p03.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
        p03.drawOn(oCanvas, 100, 560)



    
        p1 = Paragraph("REJISTRY NY TANY", style2)
        p1.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
        p1.drawOn(oCanvas, 100, 510)

        p12 = Paragraph("(Registre parcellaire)", style03)
        p12.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
        p12.drawOn(oCanvas, 100, 440)


        px = Paragraph("- Lalàna laharana 2022.013 tamin'ny 01 aogositra 2022 <br/> Loi n° 2022-013 du 01 août 2022 <br/> - Didim-panjakana laharana 2022-1250 tamin'ny 31 aogositra 2022 mikasika ny lalàna mifehy ny tany manan-tompo tsy vita Titra <br/> Décret n° 2022-1250 du 31 août 2022 portant refonte des règles fixant le régime juridique de la propriété foncière privée  non titrée", styleTab)

        aData = [
            [px]
        ]

        oTable = Table(aData)
        oTable.setStyle(TableStyle([
            ('BOX', (0,0), (-1, -1), 0.5, colors.black),
        ]))

        oTable.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5))
        oTable.drawOn(oCanvas, x, 340)




        p2 = Paragraph("LAHARANA REJISTRA", style1)
        p2.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
        p2.drawOn(oCanvas, x, 310)

        if fin:
            p3 = Paragraph("DISTRIKA: " + self.toUpper(self.getDataDemandeKeyDebut("district")), style1)
            p3.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
            p3.drawOn(oCanvas, x, 280)
        else:
            p3 = Paragraph("DISTRIKA: " + self.toUpper(self.getDataDemandeKey("district")), style1)
            p3.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
            p3.drawOn(oCanvas, x, 280)

        if fin:
            p4 = Paragraph("KAOMININA: " + self.toUpper(self.getDataDemandeKeyDebut("commune")), style1)
            p4.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
            p4.drawOn(oCanvas, x, 250)
        else:
            p4 = Paragraph("KAOMININA: " + self.toUpper(self.getDataDemandeKey("commune")), style1)
            p4.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
            p4.drawOn(oCanvas, x, 250)

        p5 = Paragraph("TAONA", style1)
        p5.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
        p5.drawOn(oCanvas, x, 220)

        if fin:
            if 'id_debut' in self.getData() and 'id_fin' in self.getData():
                p6 = Paragraph("KARA-TANY LAHARANA " + self.getData()["id_debut"] + " HATRAMIN'NY " + self.getData()["id_fin"], style1)
                p6.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
                p6.drawOn(oCanvas, x, 190)
            elif 'id_debut' in self.getData():
                p6 = Paragraph("KARA-TANY LAHARANA " + self.getData()["id_debut"] + " HATRAMIN'NY " + self.getData()["id_debut"], style1)
                p6.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
                p6.drawOn(oCanvas, x, 190)
        else:
            p6 = Paragraph("KARA-TANY LAHARANA " + self.getDataDemandeKey("id_certificat") + " HATRAMIN'NY " + self.getDataDemandeKey("id_certificat"), style1)
            p6.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
            p6.drawOn(oCanvas, x, 190)

        p7 = Paragraph("LAHARAN'NY PEJY", style1)
        p7.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
        p7.drawOn(oCanvas, x, 160)


    def drawPageBlanche(self):
        print("PG Blanche")
        self.getCanvas().showPage()
        oCanvas = self.getCanvas()
        X,Y = landscape(A3)
        # print(X,Y)
        x = self.getMarginLeftRP()

        styleSheet = getSampleStyleSheet()
        bodyStyle =  styleSheet["BodyText"]

        style0 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=15,
            fontName=self.font_arial,
            alignment=TA_CENTER,
            fontSize=14
        )

        p = Paragraph("", style0)
        p.wrapOn(oCanvas, X - self.getMarginRightRP() * 2, self.getDimCm(0.5)) 
        p.drawOn(oCanvas, 90, 700)


    