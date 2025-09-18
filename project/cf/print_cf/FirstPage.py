import os
import json

from .Pdf import Pdf
from .DrawMap import DrawMap
from .printmap import CertificatFoncierPrintMap
from .QCode import DrawQrCode
from reportlab.lib.units import cm


class FirstPage(Pdf):
    
    heightMapTitle = 14.12
    pathImgNord = "images/nord.png" 
    pathImgScaleBar = "images/scalebar.png"
    pathImgMap = "images/test.png"
    legends = "utils/legendes.json"
    widthMapContener = 323
    heightContener = 435

    aData = {
        "demande": False
    }

    def __init__(self, oCanvas):
        Pdf.__init__(self, oCanvas)
        self.current_scale = None
    
    def drawInfo(self):
        self.drawTitle()
        self.drawForm()
        self.drawCf()
        self.drawEnd()
        self.drawQrCode()
        #return y
    
    def drawpdf(self):
        if not self.drawMap():
            return False

        self.drawInfo()
        self.drawLines()
        self.drawLeftTexteMap()
        self.getCanvas().showPage()

        return True
    
    def drawTitle(self):
        x = self.getDemiX()
        y = self.getDimPoint(self.getY())

        xWithMarginLeft = self.getDemiX() + self.getMarginLeft()
        width= self.getDemiX() - self.getMarginLeft() * 2

        fontText = self.font_arial_bold
        sizeText = 11.5

        self.setFontText(fontText, sizeText)

        yText = y - self.getDimCm(1.55)

        x = xWithMarginLeft + ((width - self.getWidthText("REPOBLIKAN'I MADAGASIKARA", fontText, sizeText)) / 2)
        self.drawString(x, yText, "REPOBLIKAN'I MADAGASIKARA")
        
        x = xWithMarginLeft + ((width - self.getWidthText("Fitiavana - Tanindrazana - Fandrosoana", fontText, sizeText)) / 2) 
        self.drawString(x, yText - self.getDimCm(0.5), "Fitiavana - Tanindrazana - Fandrosoana")
    
    def drawForm(self):
        y = self.getDimPoint(self.getY()) - self.getDimCm(3.50)
        x = self.getDemiX() + self.getDimCm(1.05)

        y = self.drawFields(y, x, "FARITRA", " (Région) : ", True, self.toUpper(self.getDataDemandeKey("region")))
        y = self.drawFields(y, x, "DISTRIKA", " (District) : ", True, self.toUpper(self.getDataDemandeKey("district")))
        y = self.drawFields(y, x, "KAOMININA ", " (Commune) : ", True, self.toUpper(self.getDataDemandeKey("commune")))
        y = self.drawFields(y, x, "FOKONTANY", " (Quartier) : ", True, self.toUpper(self.getDataDemandeKey("fokontany")))
    
    def drawCf(self):
        oCanvas = self.getCanvas()

        widthRect = self.getDimCm(12.45)
        heightRect = self.getDimCm(3.85)
        xRect = (self.getDemiX() + self.getDimCm(0.05)) + self.getDimCm(0.9)
        yRect = (self.getDimPoint(self.getY()) - (heightRect + self.getDimCm(0.05))) - self.getDimCm(9.9)
        oCanvas.setLineWidth(self.getDimPoint(1))
        
        self.drawRect(xRect, yRect, widthRect, heightRect)

        font_Title = self.font_bold
        size_title = 36
        self.setFontText(font_Title, size_title)
        
        yRectTop = yRect + heightRect
        xTitle = xRect + ((widthRect - self.getWidthText("KARA-TANY", font_Title, size_title)) / 2)
        yTitle = (yRectTop - (heightRect / 2))
        self.drawString(xTitle, yTitle - (size_title - 25), "KARA-TANY")
        
        font_subTitle = self.font_bold
        size_subTitle = 22
        self.setFontText(font_subTitle, size_subTitle)

        xSubTitle = xRect + ((widthRect - self.getWidthText("Certificat Foncier", font_subTitle, size_subTitle)) / 2)
        ySubTitle = yTitle - self.getDimCm(1.15)
        self.drawString(xSubTitle, ySubTitle - (size_subTitle - 11), "Certificat Foncier")
        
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

        qr_x = self.getDemiX() + self.getDimCm(1.15)
        qr_y = self.getDimCm(3.2)

        qr_width = self.getDimCm(2.6)
        qr_height = self.getDimCm(2.7)

        data = self.getDataQrCode()

        img_qr_code = DrawQrCode().draw(data)
        if self.isExist(img_qr_code):
            oCanvas.drawImage(img_qr_code, qr_x, qr_y, mask='auto', width=qr_width, height=qr_height)
            os.remove(img_qr_code)
        
    def drawEnd(self):
        oCanvas = self.getCanvas()

        font_end = self.font_cur
        size_end = 10

        self.setFontText(font_end, size_end)

        x_end = self.getDemiX()
        y_end = self.getDimCm(4.5)
        x_stop = x_stop = self.getX() - self.getDimCm(1.5)
        
        oCanvas.setDash(1,2)

        self.drawString(x_end + ((self.getDemiX() - self.getMarginLeft() * 2) / 2), y_end, "KARA-TANY N°: ")
        oCanvas.line(x_end + ((self.getDemiX() - self.getMarginLeft() * 2) / 2) + self.getWidthText("KARA-TANY N°: ", font_end, size_end), y_end - self.espace_doted, x_stop, y_end - self.espace_doted)
        self.drawString(self.getWidthText("KARA-TANY Nu: ", font_end, size_end) + x_end + ((self.getDemiX() - self.getMarginLeft() * 2) / 2), y_end, self.getDataDemandeKey("id_certificat"))
        
        y_end = self.getDimCm(3.75)
        self.drawString(x_end + ((self.getDemiX() - self.getMarginLeft() * 2) / 2) - self.getDimCm(0.54), y_end, "FANGATAHANA N°: ")
        oCanvas.line(x_end + ((self.getDemiX() - self.getMarginLeft() * 2) / 2) - self.getDimCm(0.54) + self.getWidthText("FANGATAHANA N°: ", font_end, size_end), y_end - self.espace_doted, x_stop, y_end - self.espace_doted)
        self.drawString(self.getWidthText("FANGATAHANA Nu: ", font_end, size_end) + x_end + ((self.getDemiX() - self.getMarginLeft() * 2) / 2) - self.getDimCm(0.54), y_end, self.getDataDemandeKey("id_registre"))
        
        oCanvas.setDash([])

    def roundProperly(self, scalar):
        if round(scalar, 1) == round(scalar):
            return round(scalar)
        return round(scalar, 1)

    def getScaleForScaleBar(self, typescale):
        notation_values = [0, self.roundProperly(typescale['value']), self.roundProperly(typescale['value'] * 2)]
        scale_bar_label = {
            'first_value' : f"{notation_values[0]}",
            'second_value' : f"{notation_values[1]}",
            'third_value' : f"{notation_values[2]} {typescale['unite']}",
        }

        return scale_bar_label

    def drawMapOld(self):
        oDrawMap = DrawMap()
        imgPath = oDrawMap.draw()
        
        scale = oDrawMap.getScaleForScaleBar()
        self.setScale(scale)

        y = self.drawTitleMap()
        y = self.drawImageMap(y, imgPath, False, False)

        return True

    def setIdParcelle(self, id_parcelle):
        self.id_parcelle = id_parcelle

    def getIdParcelle(self):
        return self.id_parcelle

    def drawMap(self):
        oDrawMap = CertificatFoncierPrintMap(self.widthMapContener, self.heightContener)
        oDrawMap.setParcelleId(self.getIdParcelle())
        imgPath = oDrawMap.execPrint()

        if not imgPath:
            return False

        scale = self.getScaleForScaleBar(oDrawMap.getTypeScale())
        self.setScale(scale)

        y = self.drawTitleMap()
        y = self.drawImageMap(y, imgPath, False, False)

        return True


    def setScale(self, scale):
        self.current_scale = scale
    
    def drawTitleMap(self):
        x_cur = self.getMarginLeft()
        y = self.getDimPoint(self.getY()) - self.getDimCm(1.55)
        
        width= self.getDemiX() - self.getMarginLeft() * 2
        
        self.setFontText(self.font_arial_bold, 11.5)
        
        x = x_cur + ((width - self.getWidthText("Ampahany amin'ny sarin-tany", self.font_arial_bold, 11.5)) / 2) 
        self.drawString(x, y, "Ampahany amin'ny sarin-tany") 
        
        return y
    
    def drawImageMap(self, y, linkMap, linkScale, aDataLegend):
        oCanvas = self.getCanvas()        
        
        x = self.getDimCm(0)
        y = self.getDimPoint(self.getY())

        widthRect = self.getDimCm(12.5)
        heightRect = self.getDimCm(18.3)
        
        xRect = x + self.getDimCm(1.4)
        yRect = ((y - heightRect) - self.getDimCm(0.05)) - self.getDimCm(2.1)

        oCanvas.setLineWidth(self.getDimPoint(1.5))
        self.drawRect(xRect, yRect, widthRect, heightRect)

        widthRect = self.getDimCm(11.5)
        heightRect = self.getDimCm(17.3)
        
        xRect = x + self.getDimCm(1.9)
        yRect = ((y - heightRect) - self.getDimCm(0.05)) - self.getDimCm(2.6)

        oCanvas.setLineWidth(self.getDimPoint(1))
        self.drawRect(xRect, yRect, widthRect, heightRect)

        border_width = self.getDimCm(0.05)

        height_difference = self.getDimCm(1.5)

        if self.isExist(linkMap):
            xStart = xRect + border_width
            yStart = 85
            oCanvas.drawImage(linkMap, xStart, yStart, mask='auto', width=self.widthMapContener, height=self.heightContener)
            os.remove(linkMap)

        xScaleBar = x + xRect + self.getDimCm(0.5)
        yScaleBar = self.getDimCm(1.5)

        margeYbar = 5
        self.drawRect(xScaleBar, yScaleBar+margeYbar, self.getDimCm(1), self.getDimCm(0.1))
        self.drawRectBlack(xScaleBar + self.getDimCm(1), yScaleBar+margeYbar, self.getDimCm(1), self.getDimCm(0.1))
        self.setFontText(self.font_helvetica, 6)

        self.drawString(xScaleBar, yScaleBar + self.getDimCm(0.4), str(self.current_scale['first_value']))
        self.drawString((xScaleBar + self.getDimCm(0.9)), yScaleBar + self.getDimCm(0.4), str(self.current_scale['second_value']))
        self.drawString((xScaleBar + self.getDimCm(1.8)), yScaleBar + self.getDimCm(0.4), str(self.current_scale['third_value']))
        
        self.setFontText(self.font_helvetica_bold, 6)
        mapPosition = (yRect + height_difference) - border_width

        xLegend = x + self.getDimCm(8.75)
        yLegend = mapPosition + self.getDimCm(0.3)

        self.drawString(xLegend, yLegend, 'Légende :')

        self.setFontText(self.font_helvetica_bold, 6)
        legends = self.getValuesLegends()

        iconWidth = self.getDimCm(0.6)
        iconHeight = self.getDimCm(0.2)

        self.setFontText(self.font_helvetica, 6)
        for legend in legends:
            link_legend = self.getLinkLegend(legend['icon'])
            if self.isExist(link_legend):
                oCanvas.drawImage(link_legend,
                                  xLegend,
                                  yLegend - 12,
                                  mask='auto',
                                  width=iconWidth,
                                  height=iconHeight )

            self.drawString(xLegend + iconWidth + 5, yLegend - 12, legend['label'])
            yLegend -= 9

        nordWidth = self.getDimCm(0.65)
        nordHeight = self.getDimCm(1.3)

        if self.isExist(self.getLinkNord()):
            oCanvas.drawImage(self.getLinkNord(), x + self.getDimCm(14.1), self.getDimCm(1.14), mask='auto', width=nordWidth, height=nordHeight)
        
        return y

    def drawImage(self, imgWidth, imgHeigth, id_parc):
        oDrawParcelle = DrawParcelle(id_parc, imgWidth, imgHeigth)
        oDrawParcelle.setDebug(False)
        return  oDrawParcelle.draw()
    
    def isExist(self, path):
        return os.path.exists(path)
    
    def getLinkMap(self):
        return os.path.join(os.path.dirname(__file__), "..", self.pathImgMap) 
        
    def getLinkNord(self):
        return os.path.join(os.path.dirname(__file__), "..", self.pathImgNord) 
    
    def getLinkScaleBar(self):
        return os.path.join(os.path.dirname(__file__), "..", self.pathImgScaleBar)
    
    def getJsonLegendsFile(self):
        return os.path.join(os.path.dirname(__file__), "..", self.legends)
    
    def getLinkLegend(self, link):
        return os.path.join(os.path.dirname(__file__), "..", link)
    
    def getValuesLegends(self):
        json_legend_path = self.getJsonLegendsFile()
        with open(json_legend_path, 'r') as json_file:
            json_content = json.load(json_file)

        return json_content['legendes']
    
    def drawLeftTexteMap(self):
        oCanvas = self.getCanvas()
        oCanvas.rotate(90)

        self.setFontText(self.font_arial, 9)
        self.drawString(self.getDimCm(3.14), -self.getDemiX() + self.getDimCm(0.37), "Projection utilisée pour les coordoonnées cartographiques: LABORDE - MADAGASCAR ")
    
    def getDataDemande(self):
        aData = self.getData()
        return aData["demande"] 