import os

from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from secrets import token_hex
from datetime import datetime


class Pdf:
    
    margin_top = margin_left = cm
    x = 842
    y = 595.22
    font_cur = "Times-Roman"
    font_arial = "Arial"
    font_arial_italic = "Arial-Italic"
    font_arial_bold = "Arial-Bold"
    font_helvetica = "Helvetica"
    font_helvetica_bold = "Helvetica-Bold"
    font_bold = "timesBold"
    font_italic = "Times-Italic"
    size_title = 14
    size_cur = 12
    espace_mot = 3
    espace_doted = 2
    pointInCm = 0.0353
    
    type_pers_phys_demandeur = "DM"
    type_pers_phys_conjoint = "CJ"
    type_pers_phys_codemandeur = "CD"

    lstChiffreRomain = ['i', 'v', 'x'] 

    def __init__(self, oCanvas):
        self.setCanvas(oCanvas)
        self.initFont()
        
    def initFont(self):
        pdfmetrics.registerFont(TTFont('timesBold', os.path.join(os.path.dirname(__file__), "..", "font", "TIMESBD0.ttf")))
        pdfmetrics.registerFont(TTFont('Times-Italic', os.path.join(os.path.dirname(__file__), "..", "font", "TIMES_ITALIC.ttf")))
        pdfmetrics.registerFont(TTFont('Arial', os.path.join(os.path.dirname(__file__), "..", "font", "arial.ttf")))
        pdfmetrics.registerFont(TTFont('Arial-Bold', os.path.join(os.path.dirname(__file__), "..", "font", "arial-bold.ttf")))
        pdfmetrics.registerFont(TTFont('Arial-Italic', os.path.join(os.path.dirname(__file__), "..", "font", "Arial italic.ttf")))
        pdfmetrics.registerFont(TTFont('Helvetica', os.path.join(os.path.dirname(__file__), "..", "font", "Helvetica Roman.ttf")))
        pdfmetrics.registerFont(TTFont('Helvetica-Bold', os.path.join(os.path.dirname(__file__), "..", "font", "Helvetica bold.ttf")))
    
    def setCanvas(self, oCanvas):
        self.oCanvas = oCanvas
        
    def getCanvas(self):
        return self.oCanvas
    
    def getEspacement(self):
        return self.getDimCm(0.75)
    
    def getMarginTop(self):
        return self.margin_top
    
    def getMarginLeft(self):
        return self.margin_left
    
    def getX(self):
        return self.x
    
    def getY(self):
        return self.y
    
    def getDemiX(self):
        return self.getX() / 2
        
    def savePdf(self):
        self.getCanvas().save()
    
    def getDimCm(self, val_cm):
        return cm * val_cm
    
    def getDimPoint(self, val_point):
        val_cm = self.pointInCm * val_point
        return cm * val_cm
        
    def drawRect(self, x, y, width, height):
        self.getCanvas().rect(x, y, width, height, stroke=1, fill=0)

    def drawRectBlack(self, x, y, width, height):
        self.getCanvas().setFillColorRGB(0, 0, 0)
        self.getCanvas().rect(x, y, width, height, stroke=1, fill=1)
    
    def drawString(self, x, y, str_string):
        self.getCanvas().drawString(x, y, str_string)
        
    def getWidthText(self, texte, font, size):
        return stringWidth(texte, font, size)

    def isValueToLongAsDotted(self, value, dottedSpaced):
        sizeValue = self.getWidthText(value, self.font_cur, self.size_cur)
        if sizeValue > dottedSpaced:
            return True

    def getFirstPartByLength(self, value, dottedSpaced):
        aValue = value.split(" ")
        totalLength = 0
        textResult = ""
        for i in range(len(aValue)):
            part = aValue[i]
            sizeValue = self.getWidthText(part, self.font_cur, self.size_cur)
            totalLength += sizeValue
            if dottedSpaced < totalLength or totalLength > dottedSpaced - 25:
                return textResult

            textResult = textResult+" "+part

        return textResult

    def getSecondPartByLength(self, value, dottedSpaced):
        value = value.replace(self.getFirstPartByLength(value, dottedSpaced).strip(), "")
        return value

    def drawField(self, y, x, field_1, field_2, bol_second=False, value=""):
        oCanvas = self.getCanvas()
        y -= self.getEspacement()
        self.setFonTexte("bold")
        self.drawString(x, y, field_1)
        self.setFonTexte()
        self.drawString(x + self.getWidthText(field_1, self.font_bold, self.size_cur) + self.espace_mot, y, field_2)

        self.drawString(
            x + self.getWidthText(field_2, self.font_cur, self.size_cur) + self.getWidthText(field_1, self.font_bold, self.size_cur) + self.espace_mot,
            y, value)

        self.drawDotted(
            self.getWidthText(field_1, self.font_bold, self.size_cur) + self.getWidthText(field_2, self.font_cur,
                                                                                          self.size_cur),
            y - self.espace_doted, bol_second)

        return y

    def drawFieldsWtDot(self, y, x, field_1, field_2):
        font_field_1 = self.font_arial
        font_field_3 = self.font_bold
        size_field_1 = 12
        font_field_2 = self.font_arial_italic
        size_field_2 = 9

        self.setFontText(font_field_3, size_field_1)
        self.drawString(x, y, field_1)

        self.setFontText(font_field_2, size_field_2)
        self.drawString(x + self.getWidthText(field_1, font_field_1, size_field_1) + self.espace_mot, y, field_2)
        
        y -= self.getEspacement()
        return y

    def drawFields(self, y, x, field_1, field_2, bol_second=False, value=""):
        font_field_1 = self.font_arial
        font_field_3 = self.font_bold
        size_field_1 = 12
        font_field_2 = self.font_arial_italic
        size_field_2 = 9

        self.setFontText(font_field_3, size_field_1)
        self.drawString(x, y, field_1)

        self.setFontText(font_field_2, size_field_2)

        widthLabelBold = self.getWidthText(field_1, font_field_1, size_field_1) + self.espace_mot
        self.drawString(x + widthLabelBold, y, field_2)

        self.setFontText(font_field_1, size_field_1)
        widthLabelItalic = self.getWidthText(field_2, self.font_arial_italic, size_field_2) + widthLabelBold

        xStartDotted = self.getWidthText(field_1, font_field_1, size_field_1) + self.getWidthText(field_2, font_field_2, size_field_2) + self.espace_mot + 6
        xStopDotted = self.getDemiX() - self.getDotEnd()
        dottedSpaced = xStopDotted - xStartDotted

        if self.isValueToLongAsDotted(value, dottedSpaced):
            self.drawString(x + widthLabelItalic, y, self.getFirstPartByLength(value, dottedSpaced))
        else:
            self.drawString(x + widthLabelItalic, y, value)

        self.drawDotted(xStartDotted, y - self.espace_doted, bol_second )

        if self.isValueToLongAsDotted(value, dottedSpaced):
            y -= self.getEspacement()
            # self.drawString(self.getDimCm(1.35), y,self.getSecondPartByLength(value, dottedSpaced))
            # print(x)
            self.drawString(x, y,self.getSecondPartByLength(value, dottedSpaced))
            # self.drawDotted(self.getDimCm(0.35), y - self.espace_doted, False)
            # print(x - self.getMarginLeft())
            # self.drawDotted(x - self.getMarginLeft(), y - self.espace_doted, False)
            self.drawDotted2(x - self.getMarginLeft(), y- self.espace_doted, False)

        y -= self.getEspacement()
        return y
    
    def drawFields2(self, y, x, field_1, field_2, bol_second=False, value=""):
        font_field_1 = self.font_arial
        size_field_1 = 12
        font_field_2 = self.font_arial_italic
        size_field_2 = 9

        self.setFontText(font_field_1, size_field_1)
        self.drawString(x, y, field_1)

        self.setFontText(font_field_2, size_field_2)

        widthLabelBold = self.getWidthText(field_1, font_field_1, size_field_1) + self.espace_mot
        self.drawString(x + widthLabelBold, y, field_2)

        self.setFontText(font_field_1, size_field_1)
        widthLabelItalic = self.getWidthText(field_2, self.font_arial_italic, size_field_2) + widthLabelBold

        xStartDotted = self.getWidthText(field_1, font_field_1, size_field_1) + self.getWidthText(field_2, font_field_2, size_field_2) + self.espace_mot + 6
        xStopDotted = self.getDemiX() - self.getDotEnd()
        dottedSpaced = xStopDotted - xStartDotted

        if self.isValueToLongAsDotted(value, dottedSpaced):
            self.drawString(x + widthLabelItalic, y, self.getFirstPartByLength(value, dottedSpaced))
        else:
            self.drawString(x + widthLabelItalic, y, value)

        self.drawDotted(xStartDotted, y - self.espace_doted, bol_second )

        if self.isValueToLongAsDotted(value, dottedSpaced):
            y -= self.getEspacement()
            self.drawString(self.getDimCm(1.35), y,self.getSecondPartByLength(value, dottedSpaced))
            self.drawDotted(self.getDimCm(0.35), y - self.espace_doted, False)

        y -= self.getEspacement()
        return y
    
    def drawLines(self):
        oCanvas = self.getCanvas()
        x = self.getDemiX()
        y = self.getY()
        oCanvas.setDash(4,2)
        oCanvas.line(x, 0, x, y)
    
    def drawLine(self, x_start, x_stop, y):
        oCanvas = self.getCanvas()
        oCanvas.line(x_start, y, x_stop, y)

    def getDotEnd(self):
        return self.getDimCm(1.5)
    
    def drawDotted(self, x, y, bol_second=False):
        oCanvas = self.getCanvas()
        x_stop = self.getDemiX() - self.getDotEnd()
        x_start = x + self.getMarginLeft()
        if bol_second:
            x_stop = self.getX() - self.getDotEnd()
            x_start = self.getDemiX() + self.getMarginLeft() + x

        oCanvas.setDash(1,2)
        oCanvas.line(x_start, y, x_stop, y)
        oCanvas.setDash([])

    def drawDotted2(self, x, y, bol_second=False):
        oCanvas = self.getCanvas()
        x_stop = x + self.getDemiX() - self.getDimCm(1.75)
        x_start = x + self.getMarginLeft()
        if bol_second:
            x_stop = self.getX() - self.getDotEnd()
            x_start = self.getDemiX() + self.getMarginLeft() + x
        # sizeValue = self.getWidthText(value, self.font_cur, self.size_cur)
        # x_stop = x + self.getMarginLeft() + sizeValue + self.getDimCm(0.5)
        # print(self.getDimCm(1.5))
        # print("getX ", self.getX())
        # print("getDIM ", self.getDemiX())
        # print("size: ",sizeValue)
        # print("x_start: ",x_start)  
        # print("x_stop: ",x_stop) 
        # print("y: ",y)
        oCanvas.setDash(1,2)
        oCanvas.line(x_start, y, x_stop, y)
        oCanvas.setDash([])
    
    def getNamePdf(self):
        return token_hex(10) + ".pdf"  
    
    def setFonTexte(self, font_weight="normal", type="normal"):
        oCanvas = self.getCanvas()
        
        font_family = self.font_cur if font_weight == "normal" else self.font_bold
        font_size = self.size_cur if type == "normal" else self.size_title
        
        oCanvas.setFont(font_family, font_size)

    def setFontText(self, font_family=font_cur, font_size=size_cur):
        oCanvas = self.getCanvas()
        oCanvas.setFont(font_family, font_size)
    
    def getDataDemandeKey(self, key_val):
        aData = self.getData()["demande"]
        if type(aData) == type(False):
            return ""
        val = ""
        if key_val in aData.keys():
            val = str(aData[key_val]) if aData[key_val] else ""
        return val
    
    def getDataDemandeKeyFin(self, key_val):
        if 'fin' in self.getData(): 
            aData = self.getData()["fin"]["demande"]
            if type(aData) == type(False):
                return ""
            val = ""
            if key_val in aData.keys():
                val = str(aData[key_val]) if aData[key_val] else ""
            return val
        else:
            return ""
        
    def getDataDemandeKeyDebut(self, key_val):
        if 'debut' in self.getData(): 
            aData = self.getData()["debut"]["demande"]
            if type(aData) == type(False):
                return ""
            val = ""
            if key_val in aData.keys():
                val = str(aData[key_val]) if aData[key_val] else ""
            return val
        else:
            return ""


    def getDataDemandeurKey(self, key_val):
        aDataList = self.getData()["demandeur"]

        if type(aDataList) == type(False) or len(aDataList) == 0:
            return ""

        aData = aDataList[0]
        val = ""
        if key_val in aData.keys():
            val = str(aData[key_val]) if aData[key_val] else ""
        return val

    def setData(self, aData):
        self.aData = aData
    
    def getData(self):
        return self.aData
    
    def getDataDemandeur(self):
        return self.getData()["demandeur"]
    
    # def getDataCodeDemandeur(self):
    #     return self.getData()["codemandeur"]
    
    def getDatakey(self, aData, key_val):
        if type(aData) == type(False):
            return ""
        val = ""
        if key_val in aData.keys():
            val = aData[key_val] if aData[key_val] else ""
        return val
    
    def formatToInt(self, value):
        return "{:,}".format(round(float(value))).replace(",", " ") if value else ""

    def getFormattedDate(self, date):
        if date == '' or date is None:
            return ''
        
        date_formats = ["%Y-%m-%d", "%Y-%m-%dT%H:%M:%S.%fZ", "%d/%m/%Y", "%m/%d/%Y", "%Y%m%d", "%Y-%m-%d %H:%M:%S"]
        
        for format_string in date_formats:
            try:
                parsed_date = datetime.strptime(date, format_string)
                
                formatted_date = parsed_date.strftime("%d/%m/%Y")
                
                return formatted_date
            except ValueError:
                pass
        
        return ""

    def getStrSuperficie(self, superficie):
        ha, a, ca = superficie

        formatted_ha = f'{ha}ha'
        formatted_a = f'{a}a'
        formatted_ca = f'{ca}ca'

        formatted_superficie = f'{formatted_ha} {formatted_a} {formatted_ca}'

        return formatted_superficie


    def formatCin(self, cin):
        if len(cin) != 12:
            return cin

        aCin = list(cin)
        aCin.insert(3, "-")
        aCin.insert(7, "-")
        aCin.insert(11, "-")
        return "".join(aCin)


    def getDataQrCode(self):
        aDemandeur = self.getDataDemandeur()[0]

        id_certificat = self.getDataDemandeKey("id_certificat")
        nom_prenom = f"{self.toUpper(self.getDatakey(aDemandeur, 'nom'))} {self.getDatakey(aDemandeur, 'prenom')}"
        n_cin = self.formatCin(self.getDataDemandeurKey("cni_num"))
        superficie = self.getSuperficieQRcode()
        region = self.getDataDemandeKey("region")
        district = self.getDataDemandeKey("district")
        commune = self.getDataDemandeKey("commune")
        labelPiece = "Kopia" if self.getDataDemandeurKey("is_mineur") else "Karapanondro"
        coordX = round(float(self.getDataDemandeKey("x")), 2)
        coordY = round(float(self.getDataDemandeKey("y")), 2)

        date_dmd = self.getFormattedDate(self.getDataDemandeKey("date_dmd"))
        date_rl = self.getFormattedDate(self.getDataDemandeKey("date_crl"))
        
        return (id_certificat, nom_prenom, labelPiece, n_cin, superficie, region, district, commune, coordX, coordY, date_dmd, date_rl)


    def roundProperly(self, scalar):
        if round(scalar, 1) == round(scalar):
            return round(scalar)
        return round(scalar, 1)

    def getSuperficieQRcode(self):
        surfaceM2 = self.getDataDemandeKey("superficie")
        if not surfaceM2:
            return ""

        surfaceM2 = round(float(surfaceM2))

        ha = surfaceM2 // 10000

        sHa = ha * 10000
        a = (surfaceM2 - sHa) // 100

        sA = a * 100
        ca = surfaceM2 - float(sHa) - float(sA)

        strSuperficie = ""
        if ha > 0:
            strSuperficie += "%s ha" % str(round(ha))
        if a > 0:
            strSuperficie += " %s a" % str(round(a))
        if ca > 0:
            strSuperficie += " %s ca" % str(self.roundProperly(ca))

        return strSuperficie

    def getSuperficie(self):
        surfaceM2 = self.getDataDemandeKey("superficie")
        if not surfaceM2:
            return ("", "", "")
        
        surfaceM2 = round(float(surfaceM2))
        
        ha = surfaceM2 // 10000
        
        sHa = ha * 10000
        a = (surfaceM2 - sHa) // 100
        
        sA = a * 100
        ca =  surfaceM2 - float(sHa) - float(sA)
        return (str(int(ha)).zfill(2), str(int(a)).zfill(2), str(round(ca)).zfill(2))
    
    def isConsorts(self):
        bolConsort = None
        aDemandeur = self.getDataDemandeur()[1]
        if not aDemandeur:
            return bolConsort
            
        for demandeur in aDemandeur:
            if demandeur["type_pers_phys"] == self.type_pers_phys_demandeur:
                continue
            elif demandeur["type_pers_phys"] == self.type_pers_phys_codemandeur:
                bolConsort = True
                break
            elif demandeur["type_pers_phys"] == self.type_pers_phys_conjoint:
                bolConsort = False
                break
                
        return bolConsort
    
    def getCategorieTerrain(self):  
        return self.getDataDemandeKey('categorie_terrain')

    def getConsistanceTerrain(self):
        return self.getDataDemandeKey('consistance')

    def calculFontSize(self, lstData, lstWidth, lstFontSize=[10, 9, 8]):
        lstFontSize.sort(reverse=True) 
        
        curFontSize = lstFontSize[0] 
        lastFontSize = lstFontSize[-1]
        
        for i in range(len(lstData)):
            for j in range(len(lstFontSize)):
                if curFontSize == lastFontSize :
                    break
                    
                widthText = self.getWidthText(lstData[i], self.font_cur, lstFontSize[j])
                if (lstWidth[i] - 20) <  widthText :
                    curFontSize = lstFontSize[j + 1]
        
        return curFontSize

    def toUpper(self, strVal):
        return strVal.upper() if strVal else ''
    
    def toTitle(self, strVal):
        if not strVal:
            return '' 

        lstVal = strVal.split(' ') 
        lstVal = [val for val in lstVal if val.strip() != '']

        for i, value in enumerate(lstVal):
            if self.isChiffreRomain(value):
                lstVal[i] = self.toUpper(value)
            else:
                lstVal[i] = value.title()

        return ' '.join(lstVal) if lstVal else ''
    
    def isChiffreRomain (self, val):
        if not val:
            return False

        val = val.strip().lower()

        if len(val) > 5:
            return False

        for chiffreRomain in self.lstChiffreRomain:
            val = val.replace(chiffreRomain, '')
        
        return (val.strip() == '')