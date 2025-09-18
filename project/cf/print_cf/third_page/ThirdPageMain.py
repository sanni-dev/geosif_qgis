# -*- coding: utf-8 -*-

import os

from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.styles import getSampleStyleSheet

from project.cf.print_cf.Pdf import Pdf
from project.cf.print_cf.QCode import DrawQrCode


class ThirdPageMain(Pdf):
    
    type_pers_phys_demandeur = "DM"
    type_pers_phys_conjoint = "CJ"
    type_pers_phys_codemandeur = "CD"

    def __init__(self, oCanvas, aData):
        Pdf.__init__(self, oCanvas)

        self.setData(aData)

        self.demandeurPersPhys = {}
    
    def drawpdf(self):
        self.drawProprietaire()
        self.drawIdentParc()
        self.drawLines()
        self.getCanvas().showPage()
    
    def drawRect(self, x, y, width, height):
        self.getCanvas().rect(x, y, width, height, stroke=1, fill=0) 
    
    def drawString(self, x, y, str_string):
        self.getCanvas().drawString(x, y, str_string)
    
    def drawIdentParc(self):
        y =self.drawTitleIdent()
        y = self.drawFormIdentParc(y)
    
    def formatSuperficie(self, value): 
        return "{:,}".format(round(float(value))).replace(",", " ") if value else ""
    
    def getTexteSuperficie(self):
        superficie = self.getDataDemandeKey("superficie")
        if not superficie:
            return ""
        
        ha, a, ca = self.getSuperficie()
        
        superficie = self.formatSuperficie(superficie) 
        
        str = superficie + " m² soit " + ha +  "ha " + a + "a " + ca + "ca" 
        return str 
    
    def drawDotedEnd(self, y):
        x_stop = self.getDemiX() - self.getDimCm(1.5)
        x = self.getDimCm(1.35)
        self.getCanvas().line(x, y - self.espace_doted, x_stop, y - self.espace_doted)
        return y
    
    def drawCharges(self, y):
        styleSheet = getSampleStyleSheet()
        bodyStyle =  styleSheet["BodyText"]
        
        style1 = ParagraphStyle(
            name='center', 
            parent=styleSheet['BodyText'], 
            leading=self.getEspacement(),
            fontName='Times-Roman',
            fontSize=12
        )
        
        oCanvas = self.getCanvas()
        
        p1 = Paragraph(self.getDataDemandeKey("charges"), style1)
        w, h = p1.wrapOn(oCanvas, self.getDemiX() - self.getMarginLeft() * 2, self.getEspacement() * 6) 
        p1.drawOn(oCanvas, self.getMarginLeft()+10, y+20 - h - self.getDimCm(0.3))
        
    def drawTitleIdent(self):
        oCanvas = self.getCanvas()
        y = self.getDimPoint(self.getY()) - self.getMarginTop() - self.getDimCm(1.5)

        widthRect = self.getDimCm(12.6)
        heightRect = self.getDimCm(1.15)

        xRect = self.getDimCm(1.25) + self.getDimCm(0.05)
        yRect = (self.getDimPoint(self.getY()) - (heightRect + self.getDimCm(0.05))) - self.getDimCm(1.25)

        oCanvas.setLineWidth(self.getDimPoint(1))
        self.drawRect(xRect, yRect, widthRect, heightRect)

        font_text = self.font_arial_bold
        size_text = 12
        self.setFontText(font_text, size_text)

        x_title = (xRect + (widthRect / 2)) - (self.getWidthText("MOMBAMOMBA NY TANY", font_text, size_text) / 2)
        y_title = (yRect  + (heightRect + self.getDimCm(0.05))) - (size_text + 1)

        self.drawString(x_title, y_title, "MOMBAMOMBA NY TANY")

        x_subTitle = (xRect + (widthRect / 2)) - (self.getWidthText("Identité de la parcelle", font_text, size_text) / 2)
        y_subTitle = y_title - self.getDimCm(0.6)

        self.drawString(x_subTitle, y_subTitle, "Identité de la parcelle")
        
        return y
    
    def drawProprietaire(self):
        y = self.drawTitlePoprietaire()
        y = self.drawFormProprietaire(y)
        y = self.drawValidation(y)
        y = self.drawEnd(y)
        self.drawQrCode()
    
    def drawTitlePoprietaire(self):
        oCanvas = self.getCanvas()
        y = self.getDimPoint(self.getY()) - self.getMarginTop() - self.getDimCm(1.5)

        widthRect = self.getDimCm(12.6)
        heightRect = self.getDimCm(1.15)

        xRect = self.getDemiX() + self.getDimCm(1.25) + self.getDimCm(0.05)
        yRect = (self.getDimPoint(self.getY()) - (heightRect + self.getDimCm(0.05))) - self.getDimCm(1.25)

        oCanvas.setLineWidth(self.getDimPoint(1))
        self.drawRect(xRect, yRect, widthRect, heightRect)

        font_text = self.font_arial_bold
        size_text = 12
        self.setFontText(font_text, size_text)

        x_title = (xRect + (widthRect / 2)) - (self.getWidthText("MOMBAMOMBA NY TOMPON-TANY", font_text, size_text) / 2)
        y_title = (yRect  + (heightRect + self.getDimCm(0.05))) - (size_text + 1)

        self.drawString(x_title, y_title, "MOMBAMOMBA NY TOMPON-TANY")

        labelIdentProprietaire = "Identité du propriétaire"
        x_subTitle = (xRect + (widthRect / 2)) - (self.getWidthText(labelIdentProprietaire, font_text, size_text) / 2)
        y_subTitle = y_title - self.getDimCm(0.6)

        self.drawString(x_subTitle, y_subTitle, labelIdentProprietaire)
        
        return y
    
    def drawFormProprietaire(self, y):
        if self.isMorale():
            y = self.drawFormProprietaireMorale(y)
        else : 
            y = self.drawFormProprietairePhysique(y) 

        return y

    def drawValidation(self, y_cur):
        oCanvas = self.getCanvas()
        y = self.getDimPoint(self.getY()) - self.getMarginTop() - self.getDimCm(1.5)

        widthRect = self.getDimCm(12.6)
        heightRect = self.getDimCm(1.15)

        xRect = self.getDemiX() + self.getDimCm(1.25) + self.getDimCm(0.05)
        yRect = (self.getDimPoint(self.getY()) - (heightRect + self.getDimCm(0.05))) - self.getDimCm(9.47)

        oCanvas.setLineWidth(self.getDimPoint(1))
        self.drawRect(xRect, yRect, widthRect, heightRect)

        font_text = self.font_arial_bold
        size_text = 12
        self.setFontText(font_text, size_text)

        x_title = (xRect + (widthRect / 2)) - (self.getWidthText("FANKATOAVANA", font_text, size_text) / 2)
        y_title = (yRect  + (heightRect + self.getDimCm(0.05))) - (size_text + 1)

        self.drawString(x_title, y_title, "FANKATOAVANA")

        x_subTitle = (xRect + (widthRect / 2)) - (self.getWidthText("Validation", font_text, size_text) / 2)
        y_subTitle = y_title - self.getDimCm(0.6)

        self.drawString(x_subTitle, y_subTitle, "Validation")
        
        return yRect
    
    def drawEnd(self, y_cur):
        x = self.getDemiX() + self.getDimCm(1.25) + self.getDimCm(0.05)

        # if self.isMorale() or self.isConsorts() is None or self.isConsorts():
        #     y = y_cur - self.getEspacement() * 2
        # elif not self.isConsorts():
        #     y = y_cur - 10
        
        y = y_cur - self.getDimCm(0.75)

        y = self.drawFields(y, x, "Fitsirihana ifotony natao ny : ", "", True, self.getDataDemandeKey("date_crl"))
        
        self.setFontText(self.font_arial, 12)        
        self.drawString(x, y, "(Reconnaissance locale effectuée le)")
        
        # if self.isMorale() or self.isConsorts() is None or self.isConsorts():
        #     y -= self.getDimCm(2)
        # elif not self.isConsorts():
        #     y -= self.getEspacement()

        y -= (self.getDimCm(0.75) * 2)
        
        y = self.drawFields(y, x, "Androany faha", "", True)

        font_last = self.font_arial_bold
        size_last = 12
        self.setFontText(font_last, size_last)

        x_last = self.getDemiX() + (self.getDemiX() / 2)

        x_s = x_last - (self.getWidthText("Ny Ben'ny tanàna,", font_last, size_last) / 2)
        self.drawString(x_s, y, "Ny Ben'ny tanàna,")
        
        x_s = x_last - (self.getWidthText("Le Maire,", font_last, size_last) / 2)
        y -= self.getEspacement()
        self.drawString(x_s, y, "Le Maire,")
        return y_cur
    
    def getDemandeur(self):
        aDataDemandeur = []
        aDemandeur = self.getDataDemandeur()
        if not aDemandeur:
            return[]
            
        for demandeur in aDemandeur:
            if 'nom' in demandeur.keys() and demandeur["nom"] and demandeur["nom"] != "": # pers_phys
                aDataDemandeur.append(demandeur["nom"])
            elif 'denomination' in demandeur.keys() and demandeur["denomination"] and demandeur["denomination"] != "": # pers_mor
                aDataDemandeur.append(demandeur["denomination"])
        
        return aDataDemandeur
    
    def drawQrCode(self):
        oCanvas = self.getCanvas()        

        qr_width = self.getDimCm(2.6)
        qr_height = self.getDimCm(2.7)

        qr_x = (self.getX() - qr_width) - self.getDimCm(2.15)
        qr_y = self.getDimCm(1.15)

        data = self.getDataQrCode()

        img_qr_code = DrawQrCode().draw(data)
        if self.isExist(img_qr_code):
            oCanvas.drawImage(img_qr_code, qr_x, qr_y, mask='auto', width=qr_width, height=qr_height)
            os.remove(img_qr_code)

    def isExist(self, path):
        return os.path.exists(path)
    
    def haveCin(self, typeDemandeur):
        aDemandeur = self.getDataDemandeur()
        type_pi = ""
        
        for demandeur in aDemandeur:
            if demandeur["type_pers_phys"] == typeDemandeur:
                type_pi = demandeur["type_pi"]
                self.setDataDemandeurPersPhys(demandeur)
                break
                
        return True if type_pi == "cni" else False
    
    def setDataDemandeurPersPhys(self, demandeur):
        demandeur["date_pi"] = demandeur["acn_date"]
        demandeur["lieu_pi"] = demandeur["acn_lieu"] 
        demandeur["num_pi"] = demandeur["acn_num"]
            
        if demandeur["type_pi"] == "cni":
            demandeur["date_pi"] = demandeur["cni_date"]
            demandeur["lieu_pi"] = demandeur["cni_lieu"] 
            demandeur["num_pi"] = demandeur["cni_num"]
        
        self.demandeurPersPhys = demandeur
        
    def getDataDemandeurPersPhys(self):
        return self.demandeurPersPhys
        
    
    def isMorale(self):
        type_demandeur = self.getDataDemandeKey("type_demandeur")
        return True if type_demandeur == "morale" else False
    
    def drawFormProprietairePhysique(self, y):
        x = self.getDemiX() + self.getDimCm(1.35)
        y = self.getDimPoint(self.getY()) - self.getDimCm(2.9)
        
        #bolHavCni = self.haveCin(self.type_pers_phys_demandeur)
        #aDemandeur = self.getDataDemandeurPersPhys()

        aDemandeur = self.getDataDemandeur()[0]
        
        nom = self.toUpper(self.getDatakey(aDemandeur, "nom"))
        if self.isConsorts() is None:
            pass
        elif self.isConsorts():
            nom += " (et consorts*)"

        y = self.drawFields(y, x, "Anarana", "(Nom) : ", True, nom)
        y = self.drawFields(y, x, "Fanampiny", "(Prénom(s)) : ", True, self.getDatakey(aDemandeur, "prenom"))

        # y = self.drawFields(y, x, "Teraka tamin'ny: ", "", True, self.getDatakey(aDemandeur, "naissance_date_show"))
        # y = self.drawFields(y, x, "Tao: ", "", True, self.toTitle(self.getDatakey(aDemandeur, "naissance_lieu"))) 
        
        # if bolHavCni:
        y = self.drawFields(y, x, "Karapanondro n°", "(CIN) : ", True, self.getDatakey(aDemandeur, "cni_num"))
        self.drawString(x, y+8, "Na kopia nahaterahana ")
        self.setFontText(self.font_arial_italic, 9)
        self.drawString(x + self.getWidthText("Na kopia nahaterahana ", self.font_arial, 12), y+8, "(Acte de naissance)")

        y -=12
        # else:
        #     y = self.drawFields(y, x, "Kopia nahaterahana", "(Acte de naissance) : ", True, self.getDatakey(aDemandeur, "num_pi"))
            
        y = self.drawFields(y, x, "Tamin'ny", "(Du) : ", True, self.getDatakey(aDemandeur, "cni_date"))
        y = self.drawFields(y, x, "Tao", "(à) : ", True, self.toTitle(self.getDatakey(aDemandeur, "cni_lieu")))
        y = self.drawFields(y, x, "Fonenana", "(Adresse) : ", True, self.getDatakey(aDemandeur, "adresse"))

        if self.isConsorts() is None:
            pass
        elif not self.isConsorts():
            y = self.drawConjoint(y)

        return y

    def drawConjoint(self, y):
        x = self.getDemiX() + self.getMarginLeft()
        y -= self.getDimCm(1)

        widthPlaceCjt = self.getDemiX() - self.getMarginLeft() * 2
        x_c = x + ((widthPlaceCjt - self.getWidthText("Conjoint", self.font_cur, self.size_cur)) / 2) 
        self.drawString(x_c, y, "Conjoint") 
        
        y -= 4
        oCanvas = self.getCanvas()
        oCanvas.setDash([])
        oCanvas.line(x, y, x + widthPlaceCjt, y)

        bolHavCni = self.haveCin(self.type_pers_phys_conjoint) 
        aDemandeur = self.getDataDemandeurPersPhys()
            
        y = self.drawField(y, x, "Anarana", "(Nom): ", True, self.toUpper(self.getDatakey(aDemandeur, "nom")))
        y = self.drawField(y, x, "Fanampiny", "(Prénom): ", True, self.getDatakey(aDemandeur, "prenom"))
        
        if bolHavCni:
            y = self.drawField(y, x, "Karapanondro n°", "(CIN): ", True, self.getDatakey(aDemandeur, "num_pi"))
        else:
            y = self.drawField(y, x, "Kopia nahaterahana", "(Acte de naissance): ", True, self.getDatakey(aDemandeur, "num_pi"))
            
        y = self.drawField(y, x, "Tamin'ny", "(du): ", True, self.getDatakey(aDemandeur, "date_pi"))
        y = self.drawField(y, x, "Tao", "(à): ", True, self.getDatakey(aDemandeur, "lieu_pi"))

        return y

    def drawFormProprietaireMorale(self, y):
        aDemandeur = self.getDataDemandeur()[0]
        x = self.getDemiX() + self.getMarginLeft()
        y -= 5
        
        y = self.drawField(y, x, "Karazany", "(Type): ", True, self.getDatakey(aDemandeur, "type"))
        y = self.drawField(y, x, "Anarana", "(Dénomination): ", True, self.getDatakey(aDemandeur, "denomination"))
        y = self.drawField(y, x, "Fahazoandalana lah", "(Ref.acte): ", True, self.getDatakey(aDemandeur, "numero_pm"))
        y = self.drawField(y, x, "Tamin'ny", "(du): ", True, self.getDatakey(aDemandeur, "date_acte"))
        y = self.drawField(y, x, "Adiresy", "(Adresse): ", True, self.getDatakey(aDemandeur, "adresse"))

        return y - self.getEspacement()