# -*- coding: utf-8 -*-

from .ThirdPageMain import ThirdPageMain


class ThirdPageOgcf(ThirdPageMain):
    
    def __init__(self, oCanvas, aData):
        ThirdPageMain.__init__(self, oCanvas, aData)
    
    def drawFormIdentParc(self, y):
        oCanvas = self.getCanvas()
        x = self.getMarginLeft()
        y -= 5
        
        y = self.drawField(y, x, "Faritra", "(Région): ", value=self.toUpper(self.getDataDemandeKey("region")))
        y = self.drawField(y, x, "Distrika", "(District): ", value=self.toUpper(self.getDataDemandeKey("district")))
        y = self.drawField(y, x, "Kaominina", "(Commune): ", value=self.toUpper(self.getDataDemandeKey("commune")))
        y = self.drawField(y, x, "Fokontany", "(Quartier): ", value=self.toUpper(self.getDataDemandeKey("fokontany")))
        y = self.drawField(y, x, "Vohitra", "(Hameau): ", value=self.toTitle(self.getDataDemandeKey("hameau")))
        y = self.drawField(y, x, "Toerana", "(Lieu-dit): ", value=self.getDataDemandeKey("lieu_dit"))
        
        y -= self.getDimCm(1.35)
        self.setFonTexte("bold")
        oCanvas.setDash(1,2)
        self.drawString(x, y, "Zara-tany: ")
        oCanvas.line(x + self.getWidthText("Zara-tany:", self.font_bold, self.size_cur) + self.espace_mot, y - self.espace_doted, x + ((self.getDemiX() - self.getMarginLeft() * 2) / 2), y - self.espace_doted)
        
        self.setFonTexte()
        self.drawString(x + self.getWidthText("Zara-tany:", self.font_bold, self.size_cur) + self.espace_mot, y, self.getDataDemandeKey("id_certificat"))
        
        self.setFonTexte("bold")
        self.drawString(x + ((self.getDemiX() - self.getMarginLeft() * 2) / 2), y, "Fangatahana N°: ")
        oCanvas.line(((self.getDemiX() - self.getMarginLeft() * 2) / 2) + x + self.getWidthText("Fangatahana N°: ", self.font_bold, self.size_cur), y - self.espace_doted, self.getDemiX() - self.getMarginLeft(), y - self.espace_doted)
        
        self.setFonTexte()
        self.drawString(x + ((self.getDemiX() - self.getMarginLeft() * 2) / 2) + self.getWidthText("Fangatahana N°: ", self.font_bold, self.size_cur) + self.espace_mot, y, self.getDataDemandeKey("id_registre"))
        
        oCanvas.setDash([])
        
        y = self.drawField(y, x, "Velarany", "(Superficie): ", value=self.getTexteSuperficie())
        y = self.drawField(y, x, "Karazan-tany", "(Catégorie): ", value=self.getCategorieTerrain())
        y = self.drawField(y, x, "Zava-misy", "(Consistance): ", value="")

        y -= self.getDimCm(1.35)
        self.setFonTexte("bold")
        self.drawString(x, y, "Mpifanila")
        self.setFonTexte()
        self.drawString(x + self.getWidthText("Mpifanila", self.font_bold, self.size_cur) + self.espace_mot, y, "(Voisins): ")
        
        y = self.drawField(y, x, "", "Avaratra (Nord): ", value=self.getDataDemandeKey("v_nord"))
        y = self.drawField(y, x, "", "Atsimo (Sud): ", value=self.getDataDemandeKey("v_sud"))
        y = self.drawField(y, x, "", "Andrefana (Ouest): ", value=self.getDataDemandeKey("v_ouest"))
        y = self.drawField(y, x, "", "Atsinanana (Est): ", value=self.getDataDemandeKey("v_est"))
        
        y -= self.getDimCm(1.35)
        self.setFonTexte("bold")
        self.drawString(x, y, "Zo aman'andraikitra")
        self.setFonTexte()
        self.drawString(x + self.getWidthText("Zo aman'andraikitra", self.font_bold, self.size_cur) + self.espace_mot, y, "(Charges et droits grevant la parcelle): ")
        
        oCanvas.setDash(1,2)
        
        self.drawCharges(y)
        
        y = self.drawDotedEnd(y)
        y = self.drawDotedEnd(y)
        y = self.drawDotedEnd(y)
        y = self.drawDotedEnd(y)
        y = self.drawDotedEnd(y)
        y = self.drawDotedEnd(y)
        
        oCanvas.setDash([])
        
        return y