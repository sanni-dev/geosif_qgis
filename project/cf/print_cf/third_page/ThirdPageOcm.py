# -*- coding: utf-8 -*-

from .ThirdPageMain import ThirdPageMain


class ThirdPageOcm(ThirdPageMain):
    
    def __init__(self, oCanvas, aData):
        ThirdPageMain.__init__(self, oCanvas, aData)
    
    def drawFormIdentParc(self, y):
        oCanvas = self.getCanvas()
        x = self.getDimCm(1.35)
        y = self.getDimPoint(self.getY()) - self.getDimCm(2.9)

        espacement = self.getDimCm(0.75)
        
        y = self.drawFields(y, x, "Faritra", "(Région) : ", value=self.toUpper(self.getDataDemandeKey("region")))
        y = self.drawFields(y, x, "Distrika", "(District) : ", value=self.toUpper(self.getDataDemandeKey("district")))
        y = self.drawFields(y, x, "Kaominina", "(Commune) : ", value=self.toUpper(self.getDataDemandeKey("commune")))
        y = self.drawFields(y, x, "Fokontany", "(Quartier) : ", value=self.toUpper(self.getDataDemandeKey("fokontany")))
        y = self.drawFields(y, x, "Tanàna", "(Village) : ", value=self.toTitle(self.getDataDemandeKey("hameau")))
        # y = self.drawFields(y, x, "Vohitra", "(Hameau) : ", value=self.toTitle(self.getDataDemandeKey("hameau")))
        #y = self.drawFields(y, x, "Toerana", "(Lieu-dit) : ", value=self.getDataDemandeKey("lieu_dit"))
        
        y -= espacement

        y = self.drawFields(y, x, "Kara-tany n°", "(Certificat n°) : ", value=self.getDataDemandeKey("id_certificat"))
        y = self.drawFields(y, x, "Fangatahana n°", "(Demande  n°) : ", value=self.getDataDemandeKey("id_registre"))
        y = self.drawFields(y, x, "Velarany", "(Superficie) : ", value=self.getTexteSuperficie())
        y = self.drawFields(y, x, "Karazan-tany", "(Catégorie) : ", value=self.getCategorieTerrain())
        y = self.drawFields(y, x, "Zava-misy", "(Consistance) : ", value=self.getDataDemandeKey('consistance'))

        y -= espacement

        y = self.drawFieldsWtDot(y, x, "Mpifanila", "(Voisins)")
        y = self.drawFields2(y, x, "Avaratra", "(Nord) : ", value=self.getDataDemandeKey("v_nord"))
        y = self.drawFields2(y, x, "Atsimo", "(Sud) : ", value=self.getDataDemandeKey("v_sud"))
        y = self.drawFields2(y, x, "Atsinanana", "(Est) : ", value=self.getDataDemandeKey("v_est"))
        y = self.drawFields2(y, x, "Andrefana", "(Ouest) : ", value=self.getDataDemandeKey("v_ouest"))

        y -= espacement

        y = self.drawFields(y, x, "Zo aman'andraikitra", "(Charges et droits grevant la parcelle) : ")

        oCanvas.setDash(1,2)
        
        self.drawCharges(y)

        y = self.drawDotedEnd(y)

        oCanvas.setDash([])
        
        return y