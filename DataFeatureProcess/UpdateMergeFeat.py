class UpdateMergeFeat:
    # single features list
    SINGLE_VALUE_FEATURE_NAME_LIST = [
        "length", "calculate_mw", "calculate_charge", "isoelectric_point",
        "instability_index", "aromaticity", "aliphatic_index", "hydrophobic",
        "aasi", "argos", "bulkiness", "charge_phys", "charge_acid",
        "flexibility", "gravy", "levitt_alpha", "mss", "polarity",
        "refractivity", "tm_tend", "boman_index", "eisenberg",
        "hopp_woods", "janin", "kytedoolittle", "SE", "charge_density"
    ]

    def __init__(self, featureDict):
        self._featureDict = featureDict

    def updateMergedFeat_GFO(self):
        """
        GFO = GAAC、formula、OVPC 合併。
        關閉三個獨立開關，改在 mergedFeature 底下開啟 'GAAC,formula,OVPC'。
        """
        self._featureDict['iFeature']['GAAC'] = False
        self._featureDict['ampFeature']['formula'] = False
        self._featureDict['ovpFeature']['OVPC'] = False

        self._featureDict.setdefault('mergedFeature', {})
        self._featureDict['mergedFeature']['GAAC,formula,OVPC'] = True

        return self

    def updateMergedFeat_Single(self):
        """
        關閉單一數值型理化性質特徵，
        改在 mergedFeature 底下開啟 'singleCombined'。
        """
        print(f"singlevalue length : {len(self.SINGLE_VALUE_FEATURE_NAME_LIST)}")

        for group, sub_dict in self._featureDict.items():
            if isinstance(sub_dict, dict):
                for feat in self.SINGLE_VALUE_FEATURE_NAME_LIST:
                    if feat in sub_dict:
                        if isinstance(sub_dict[feat], list):
                            sub_dict[feat][0] = False
                        else:
                            sub_dict[feat] = False

        self._featureDict.setdefault('mergedFeature', {})
        self._featureDict['mergedFeature']['singleCombined'] = True

        return self
    
    def buildMergedFeatureTypeColumnMap(self, individualColumnMap):
        """
        以合併前的 feature type 欄位對照表為基礎，
        組出合併後兩個 merged feature type 各自的欄位清單。
        """
        mergedMap = individualColumnMap 

        # 1. OVPC + GAAC + formula 合併成一項
        ovpcGaacFormulaColumns = []
        for typeName in ['ovpFeature.OVPC', 'iFeature.GAAC', 'ampFeature.formula']:
            ovpcGaacFormulaColumns.extend(mergedMap.pop(typeName, []))
        mergedMap['mergedFeature.OVPC,GAAC,formula'] = ovpcGaacFormulaColumns

        # 2. 27 個單一數值特徵合併成一項
        singleValueColumns = []
        for feat in self.SINGLE_VALUE_FEATURE_NAME_LIST:
            for groupName in ['ampFeature', 'pFeature']:
                typeName = f'{groupName}.{feat}'
                if typeName in mergedMap:
                    singleValueColumns.extend(mergedMap.pop(typeName))
                    break

        mergedTypeName = f'mergedFeature.{",".join(self.SINGLE_VALUE_FEATURE_NAME_LIST)}'
        mergedMap[mergedTypeName] = singleValueColumns

        return mergedMap

    def getDict(self):
        """取得修改後的 featureDict"""
        return self._featureDict