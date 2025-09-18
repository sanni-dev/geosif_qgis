# -*- coding: utf-8 -*-

from project.utils.db import Db
from config import Config
from datetime import datetime


class Data:

    def __init__(self):
        self.db = Db()
        self.config = Config()

    def setDataParcelle(self, dctData):
        self.dctData = dctData
    
    def getFormData(self):
        return self.dctData['form_data']
    
    def getFormEmpty(self):
        return self.dctData['form_empty']
    
    def getChoicesFormEmpty(self):
        return self.getValueByKey('choices', {}, False)
    
    def getDefaultLangageFormEmpty(self):
        return self.getValueByKey('default_language', '', False)
    
    def getKoboPVRCName(self):
        return self.config.getKoboPVRCName()
    
    def getNumCFInDb(self, id_parcelle):
        sql = """
            SELECT 
                numero_cf
            FROM certificat_foncier
            WHERE id_parcelle = '%s'
        """ % id_parcelle

        res = self.db.selectAsArray(sql)

        if res:
            return res[0]['numero_cf']
        
        return ''
    
    def getData(self, idParcelle):
        sql = """ 
            SELECT kfd.json as form_data, (SELECT
                json
            FROM kobo_form_empty
            WHERE UNACCENT(LOWER(title)) LIKE UNACCENT(LOWER('%{1}%'))
            ORDER BY date_modified DESC
            LIMIT 1 ) as form_empty, 
            round(st_area2d(geom_cf)) as area,
            st_x(st_centroid(geom_cf)) as x, st_y(st_centroid(geom_cf)) as y
            FROM kobo_form_data kfd
            INNER JOIN parcelle p ON p.id = kfd.id_parcelle
            WHERE kfd.id_parcelle = '{0}' 
            LIMIT 1 
        """.format(idParcelle, self.getKoboPVRCName())

        res = self.db.selectAsArray(sql)
        if not res:
            return False
        
        data = res[0]
        return data if data['form_data'] and data['form_empty'] else False
    
    def getDataFromEntite(self, code):
        sql = """ 
            SELECT nom
            FROM entite_admin
            WHERE id = '{}'
        """.format(code)

        res = self.db.selectAsArray(sql)
        if not res:
            return False

        return res[0]['nom']

    def getValueByKey(self, key, defaultValue='', bFormData=True):
        dctData = self.getFormData() if bFormData else self.getFormEmpty()
        value = dctData.get(key)
        
        if value is None:
            return defaultValue
        
        if isinstance(value, str):
            return value.strip()
        
        return value
    
    def getLabelInChoices(self, value, name):
        if not value:
            return ''

        dctChoices = self.getChoicesFormEmpty()
        lstData = dctChoices.get(name)
        if not lstData:
            return ''
        
        langage = self.getDefaultLangageFormEmpty()
        if not langage:
            return ''
        
        for data in lstData:
            if data['name'] == value:
                dctLabel = data['label']
                return dctLabel.get(langage, '')
        
        return ''
    
    def getDataDemandeur(self):
        return {
            "nom": self.getValueByKey('demandeur/nom_dem'),
            "prenom": self.getValueByKey('demandeur/prenom_dem'),
            "sexe": self.getFormatSexe(self.getValueByKey('demandeur/sexe_dem')),
            # "date_naissance": self.getDate(self.getValueByKey('demandeur/date_naissance_dem')),
            "date_naissance": self.getPrecisionDateNaissance(self.getValueByKey('demandeur/precision_date_naissance_dem'), self.getValueByKey('demandeur/date_naissance_dem')),
            "lieu_naissance": self.getValueByKey('demandeur/lieu_naissance_dem'),
            "type_pers_phys": "DM",
            "type_pi": "cni",
            "naissance_date_show": self.getDate(self.getValueByKey('demandeur/date_naissance')),
            "naissance_lieu": self.getValueByKey('demandeur/lieu_naissance'),
            # "precision_naissance": self.getValueByKey('demandeur/precision_date_naissance_dem'),
            "adresse": self.getValueByKey('demandeur/adresse_dem'),
            "acn_date": "",
            "acn_lieu": "",
            "acn_num": "",
            "is_mineur": self.isDemandeurMineur(),
            "cni_date": self.getDatePieceIdentDemandeur(),
            "cni_lieu": self.getLieuPieceIdentDemandeur(),
            "cni_num": self.getNumeroPieceIdentDemandeur(),
            "nom_pere": self.getValueByKey('demandeur/nom_pere_dem'),
            "prenom_pere": self.getValueByKey('demandeur/prenom_pere_dem'),
            "nom_mere": self.getValueByKey('demandeur/nom_mere_dem'),
            "prenom_mere": self.getValueByKey('demandeur/prenom_mere_dem'),
            "nom_conjoint": self.getValueByKey('demandeur/nom_conjoint_dem'),
            "prenom_conjoint": self.getValueByKey('demandeur/prenom_conjoint_dem')
        }
    
    # "cni_date": self.getDate(self.getValueByKey('demandeur/date_cni_dem')),
    # "cni_lieu": self.getValueByKey('demandeur/lieu_cni_dem'),
    # "cni_num": self.getValueByKey('demandeur/n_cni_dem'),

    def getNumeroPieceIdentDemandeur(self):
        if self.isDemandeurMineur():
            return self.getValueByKey('demandeur/num_acte_naissance_dem')
        else:
            return self.getValueByKey('demandeur/n_cni_dem')

    def getDatePieceIdentDemandeur(self):
        if self.isDemandeurMineur():
            return self.getDate(self.getValueByKey('demandeur/date_acte_naissance_dem'))
        else:
            return self.getDate(self.getValueByKey('demandeur/date_cni_dem'))

    def getLieuPieceIdentDemandeur(self):
        if self.isDemandeurMineur():
            return self.getValueByKey('demandeur/lieu_acte_naissance_dem')
        else:
            return self.getValueByKey('demandeur/lieu_cni_dem')

    def isDemandeurMineur(self):
        if str(self.getValueByKey('collecteur/mineur')).lower() == "oui" and str(self.getValueByKey('collecteur/mineur_marie')).lower() == "non" and str(self.getValueByKey('demandeur/n_cni_dem')).lower() == "":
            return True
        return False

    def getDemandeur(self):
        demandeur = [self.getDataDemandeur(), []]
        if len(self.getValueByKey('codemandeur/liste_codem')) > 0:
            demandeur = self.getCodemandeurList()
        
        return demandeur
    
    def getFormatSexe(self, sexe):
        if sexe == "femme":
            return "Vavy"
        elif sexe == "homme":
            return "Lahy"
        else:
            return ""
    
    def getFormattedDate(self, date, year=None):
        if date == '' or date is None:
            return ''
        
        if year:
            sql = """
                SELECT to_char(date('%s'),'yyyy')
            """ % date
        else:
            sql = """
                SELECT to_char(date('%s'),'dd/mm/yyyy')
            """ % date

        res = self.db.selectAsArray(sql)

        if not res:
            return ''
        
        return res[0]['to_char']
        
        # date_formats = ["%Y-%m-%d", "%Y-%m-%dT%H:%M:%S.%fZ", "%d/%m/%Y", "%m/%d/%Y", "%Y%m%d", "%Y-%m-%d %H:%M:%S"]
        
        # for format_string in date_formats:
        #     try:
        #         parsed_date = datetime.strptime(date, format_string)
                
        #         formatted_date = parsed_date.strftime("%d/%m/%Y")
                
        #         return formatted_date
        #     except ValueError:
        #         pass
        
        # return ""
    
    def getFormattedDateYear(self, date):
        if date == '' or date is None:
            return ''
        
        date_formats = ["%Y-%m-%d", "%Y-%m-%dT%H:%M:%S.%fZ", "%d/%m/%Y", "%m/%d/%Y", "%Y%m%d", "%Y-%m-%d %H:%M:%S"]
        
        for format_string in date_formats:
            try:
                parsed_date = datetime.strptime(date, format_string)
                
                formatted_date = parsed_date.strftime("%d/%m/%Y")
                
                return formatted_date[-4:]
            except ValueError:
                pass
        
        return ""
    
    def getConjointDemandeur(self):
        return [
            self.getDemandeur(),
            {
                "nom": self.getValueByKey('demandeur/nom_conjoint_dem'),
                "prenom": self.getValueByKey('demandeur/prenom_conjoint_dem'),
                "type_pers_phys": "CJ",
                "type_pi": "cni",
                "naissance_date_show": "",
                "naissance_lieu": "",
                "adresse": "",
                "acn_date": "",
                "acn_lieu": "",
                "acn_num": "",
                "cni_date": self.getDate(self.getValueByKey('demandeur/date_cni_conjoint')),
                "cni_lieu": self.getValueByKey('demandeur/lieu_cni_conjoint'),
                "cni_num": self.getValueByKey('demandeur/n_cni_conjoint')
        }]
    
    def getCodemandeur(self):
        pass

    def getDataFromKeyCodemandeur(self, codem, key):
        detail_codem = 'codemandeur/liste_codem/details_codem/' + key
        codem_info = 'codemandeur/liste_codem/' + key

        if detail_codem in codem:
            return codem[detail_codem]
        elif codem_info in codem:
            return codem[codem_info]
        else:
            return ''
        
    def getDate(self, date, year=None):
        if date == '':
            return ''
        
        return self.getFormattedDate(date, year)
    
    def getDateYear(self, date):
        if date == '':
            return ''
        
        return self.getFormattedDateYear(date)


    def getNumeroCINCoDemandeur(self, codem):
        if self.isCoDemandeurMineur(codem):
            return ""
        else:
            return self.getDataFromKeyCodemandeur(codem, 'n_cni_codem')


    def getNumeroActeCoDemandeur(self, codem):
        if not self.isCoDemandeurMineur(codem):
            return ""
        else:
            return self.getDataFromKeyCodemandeur(codem, 'num_acte_naissance_codem')

    def getDatePieceIdentCoDemandeur(self, codem):
        if self.isCoDemandeurMineur(codem):
            return self.getDate(self.getDataFromKeyCodemandeur(codem, 'date_acte_naissance_codem'))
        else:
            return self.getDate(self.getDataFromKeyCodemandeur(codem, 'date_cni_codem'))

    def getLieuPieceIdentCoDemandeur(self, codem):
        if self.isCoDemandeurMineur(codem):
            return self.getDataFromKeyCodemandeur(codem, 'lieu_acte_naissance_codem')
        else:
            return self.getDataFromKeyCodemandeur(codem, 'lieu_cni_codem')

    def isCoDemandeurMineur(self, codem):
        if str(self.getDataFromKeyCodemandeur(codem, 'mineur_codem')).lower() == "oui" and str(self.getDataFromKeyCodemandeur(codem, 'mineur_marie_codem')).lower() == "non":
            return True
        return False
    
    def getPrecisionDateNaissance(self, precision, date_naissance):
        date_naissance_final = ''
        if precision == "inconnue":
            date_naissance_final = "Illisible"
        elif precision == "precision_annee" or precision == "precision_mois":
            date_naissance_final = "vers " + self.getDate(date_naissance, True)
        elif precision == "precision_ok":
            date_naissance_final = self.getDate(date_naissance)

        return date_naissance_final


    def getCodemandeurList(self):
        list_codem = self.getValueByKey('codemandeur/liste_codem')
        list_data_codem = []

        for codem in list_codem:
            if not "codemandeur/liste_codem/details_codem/nom_codem" in codem.keys():
                continue

            cni_date = self.getDatePieceIdentCoDemandeur(codem)
            cni_lieu = self.getLieuPieceIdentCoDemandeur(codem)
            date_naissance_value = self.getDataFromKeyCodemandeur(codem, 'date_naissance_codem')
            # naissance_date = self.getDate(self.getDataFromKeyCodemandeur(codem, 'date_naissance_codem'))
            precision_date_naissance = self.getDataFromKeyCodemandeur(codem, 'precision_date_naissance_codem')
            naissance_date = self.getPrecisionDateNaissance(precision_date_naissance, date_naissance_value)

            naissance_lieu = self.getDataFromKeyCodemandeur(codem, 'lieu_naissance_codem')
            nom_pere = self.getDataFromKeyCodemandeur(codem, 'nom_pere_codem')
            prenom_pere = self.getDataFromKeyCodemandeur(codem, 'prenom_pere_codem')
            nom_mere = self.getDataFromKeyCodemandeur(codem, 'nom_mere_codem')
            prenom_mere = self.getDataFromKeyCodemandeur(codem, 'prenom_mere_codem')
            nom_conjoint = self.getDataFromKeyCodemandeur(codem, 'nom_conjoint_dem')
            prenom_conjoint = self.getDataFromKeyCodemandeur(codem, 'prenom_conjoint_dem')
            sexe = self.getFormatSexe(self.getDataFromKeyCodemandeur(codem, 'sexe_codem'))

            data_codem = {
                "nom": self.getDataFromKeyCodemandeur(codem, 'nom_codem'),
                "prenom": self.getDataFromKeyCodemandeur(codem, 'prenom_codem'),
                "type_pers_phys": "CD",
                "type_pi": "cni",
                "naissance_date_show": naissance_date,
                "naissance_lieu": naissance_lieu,
                "adresse": self.getDataFromKeyCodemandeur(codem, 'adresse_codem'),
                "acn_date": "",
                "acn_lieu": "",
                "acn_num": self.getNumeroActeCoDemandeur(codem),
                "cni_date": self.getDatePieceIdentCoDemandeur(codem),
                "cni_lieu": self.getLieuPieceIdentCoDemandeur(codem),
                "cni_num": self.getNumeroCINCoDemandeur(codem),
                "date_naissance": naissance_date,
                "lieu_naissance": naissance_lieu,
                "precision_date_naissance": precision_date_naissance,
                "nom_pere": nom_pere,
                "prenom_pere": prenom_pere,
                "nom_mere": nom_mere,
                "prenom_mere": prenom_mere,
                "nom_conjoint": nom_conjoint,
                "prenom_conjoint": prenom_conjoint,
                "sexe": sexe
            }
            list_data_codem.append(data_codem)

        return [
            self.getDataDemandeur(),
            list_data_codem
        ]
    
    # "cni_date": cni_date,
    # "cni_lieu": cni_lieu,

    def getVoisin(self, key, middle_key, other_key):
        value = self.getValueByKey(key)
        if not value:
            return ''
        
        if value == 'personne_physique':
            value = self.getValueByKey(middle_key)
        elif value == 'autre':
            value = self.getValueByKey(other_key)

        traducted_value = self.getTraductedVoisin(value)
        
        return traducted_value
        #return self.getLabelInChoices(value, 'voisin')
    
    def mergeLabelAndPrecision(self, label, precision):
        label = label[0:label.rfind("(")]
        if not precision:
            return label
        
        return '{} : {}'.format(label, precision)

    def getListLabel(self, splitText, name, key, other_key, precision_key=False):
        value = self.getValueByKey(key)
        if not value:
            return ''
        
        lstValues = value.split(splitText)
        lstLabel = []
        bOther = False

        for val in lstValues:
            if val.strip() == 'autre':
                bOther = True
                continue
            # else:
            #     label = val
            #     lstLabel.append(label)
            
            label = self.getLabelInChoices(val, name)
            if not label:
                continue

            if precision_key:
                label = self.mergeLabelAndPrecision(label, self.getValueByKey(precision_key))

            lstLabel.append(label)

        otherValue = self.getValueByKey(other_key)
        if bOther and otherValue:
            lstLabel.append(otherValue)

        return ", ".join(lstLabel)

    def getListLabelConsistance(self, splitText, name, key, other_key, precision_key=False):

        value = self.getValueByKey(key)
        if not value:
            return ''

        lstValues = value.split(splitText)
        lstLabel = []
        bOther = False

        for val in lstValues:
            if val.strip() == 'autre':
                bOther = True
                continue
            # else:
            #     label = val
            #     lstLabel.append(label)

            label = self.getLabelInChoices(val, name)
            if not label:
                continue

            if precision_key:
                label = self.mergeLabelAndPrecision(label, self.getValueByKey(precision_key))

            lstLabel.append(label)

        otherValue = self.getValueByKey(other_key)
        if bOther and otherValue:
            lstLabel.append(otherValue)

        return ", ".join(lstLabel)

    def getCategorieTerrain(self):
        return self.getListLabel(
            ' ',
            'cat_terrain',
            'description_du_terrain/type_terrain',
            'description_du_terrain/autre_terrain'
        )
    
    def getConsistanceTerrain(self):
        return self.getListLabelConsistance(
            ' ',
            'affectation',
            'description_du_terrain/affectation',
            'description_du_terrain/autre_affectation'
        )
    
    def getTraductedVoisin(self, voisin):
        voisin_traductions = {
            'route': 'Làlana',
            'riviere': 'Renirano'
        }

        return voisin_traductions.get(voisin, voisin)
    
    def getTraductedConsistance(self):
        consistance = self.getConsistanceTerrain()

        consistance_traductions = {
            'riz': 'Voly vary',
            'mais': 'Voly katsaka',
            'manioc': 'Voly mangahazo',
            'arachide': 'Voly voanjo',
            'taro': 'Voly saonjo',
            'ananas': 'Voly mananasy',
            'habitation': 'Trano fonenana',
            'arbre': 'Voly hazo'
        }

        return consistance_traductions.get(consistance, consistance)
    
    def getTraductedCategory(self):
        category = self.getCategorieTerrain()

        category_traductions = {
            'riziere': 'Tanimbary',
            'champs': 'Tanimboly',
            'boisement': 'Taninkazo',
            'elevage': 'Toerana fiompiana',
            'jachere': 'Tany maka aina'
        }

        return category_traductions.get(category, category)
    
    def getCharges(self):
        return self.getListLabel(
            ' ',
            'charges',
            'description_du_terrain/charges',
            'description_du_terrain/autre_charge',
            'description_du_terrain/precision_charge'
        )
    
    def getCodeEntite(self, id):
        sql = """ 
            SELECT code
            FROM entite_admin
            WHERE id = '{}'
        """.format(id)

        res = self.db.selectAsArray(sql)
        if not res:
            return False

        return res[0]['code']
    
    def getNumCertificat(self, id_parcelle):
        sql = """
            SELECT numero_cf FROM public.certificat_foncier WHERE id_parcelle = '{0}' 
        """.format(id_parcelle)

        res = self.db.selectAsArray(sql)
        if not res or len(res) == 0:
            return ""
        return res[0]['numero_cf']
    
    def getNumDemande(self):
        code_district = self.getCodeEntite(self.getValueByKey('description_du_terrain/district_parcelle'))
        code_commune = self.getCodeEntite(self.getValueByKey('description_du_terrain/commune_parcelle'))

        num_sequentiel = self.getLastNumSequentiel()

        num_sequentiel = str(num_sequentiel).zfill(5)
        
        if code_district:
            num_demande = code_district + '-' + code_commune + '-F-' + num_sequentiel
        else:
            num_demande = code_commune + '-F-' + num_sequentiel
        
        return num_demande
    
    def getLastNumSequentiel(self, codecommune):
        sql = """ 
            select max(substr(cf.numero_cf,11)::integer) as numero_cf 
            from public.certificat_foncier cf, entite_admin e
            where
            left(cf.numero_cf,6)=e.code
            and e.id = '{0}'
            group by e.code
        """.format(codecommune)

        res = self.db.selectAsArray(sql)
        if not res:
            return 0

        return res[0]['numero_cf']
    
    def getDebutFin(self, idParcelleDebutFin):
        if 'debut' in idParcelleDebutFin and 'fin' in idParcelleDebutFin:
            return {
                'debut': self.get(idParcelleDebutFin['debut']),
                'fin': self.get(idParcelleDebutFin['fin']),
                'id_debut': self.getNumeroCF(idParcelleDebutFin['debut']),
                'id_fin': self.getNumeroCF(idParcelleDebutFin['fin'])
            }
        elif 'debut' in idParcelleDebutFin:
            return{
                'debut': self.get(idParcelleDebutFin['debut']),
                'id_debut': self.getNumeroCF(idParcelleDebutFin['debut'])
            }
        
    def getNumeroCF(self, id_parcelle):
        return self.getNumCFInDb(id_parcelle)


    
    def get(self, idParcelle):
        dctData = self.getData(idParcelle)
        if not (dctData and isinstance(dctData, dict)):
            return False
        
        self.setDataParcelle(dctData)
        
        # print("DCT DATA GET: ",dctData)
        # print("COLLECT: ",self.getValueByKey('collecteur/date_dmd'))
        # print("COLLECT: ",len(self.getValueByKey('codemandeur/liste_codem')))

        dataResult =  {
            "demande": {
                "region": self.getDataFromEntite(self.getValueByKey('description_du_terrain/region_parcelle')),
                "district": self.getDataFromEntite(self.getValueByKey('description_du_terrain/district_parcelle')),
                "commune": self.getDataFromEntite(self.getValueByKey('description_du_terrain/commune_parcelle')),
                "fokontany": self.getDataFromEntite(self.getValueByKey('description_du_terrain/fokontany_parcelle')),
                "hameau": self.getDataFromEntite(self.getValueByKey('description_du_terrain/hameau_parcelle')),
                "lieu_dit": self.getValueByKey('description_du_terrain/lieu_dit_parcelle'),
                "id_certificat": self.getNumCertificat(idParcelle),
                "id_registre": self.getValueByKey('collecteur/num_dmd'),
                "superficie": self.dctData['area'],
                "categorie_terrain": self.getCategorieTerrain(),
                "v_nord": self.getVoisin('voisins/nord', 'voisins/v_nord', 'voisins/nord_autre'),
                "v_sud": self.getVoisin('voisins/sud', 'voisins/v_sud', 'voisins/sud_autre'),
                "v_ouest": self.getVoisin('voisins/ouest', 'voisins/v_ouest', 'voisins/ouest_autre'),
                "v_est": self.getVoisin('voisins/est', 'voisins/v_est', 'voisins/est_autre'),
                "charges": self.getValueByKey('description_du_terrain/autre_charge'),
                "type_demandeur": "physique", # morale ou physique
                "x": self.dctData['x'],
                "y": self.dctData['y'],
                "consistance": self.getConsistanceTerrain(), #si True OCM sinon OGCF
                "num_decision": self.getValueByKey('collecteur/num_decision'),
                "date_decision": self.getDate(self.getValueByKey('collecteur/date_decision')),
                "date_crl": self.getDate(self.getValueByKey('collecteur/date_rl')),
                "num_dmd": self.getValueByKey('collecteur/num_dmd'),
                "date_dmd": self.getDate(self.getValueByKey('collecteur/date_dmd')),
                "control_num": self.getValueByKey('control_qualite/affichage_15j_num'),
                "control_date": self.getDate(self.getValueByKey('control_qualite/affichage_15j_date')),
                "id_parcelle": idParcelle,
                "code_demandeur": len(self.getValueByKey('codemandeur/liste_codem')) + 1
            },
            "demandeur": self.getDemandeur(),
            "anomalie": False,
            "motif": False
        }

        # print(dataResult)
        return dataResult
    # "consistance": self.getTraductedConsistance(), #si True OCM sinon OGCF