import copy, csv, os
from openpyxl import Workbook
from openpyxl.styles import Alignment

from DataFeatureProcess.Package_Encode import EncodeAllFeatures


class FeatTypeStat:
    def __init__(self, featureDict, sampleDataDict, singleValueFeatList=None):
        """
        featureDict: 合併前、所有開關都還是真實狀態的 featureDict（建議傳入 originalFeatureDict）
        sampleDataDict: 用於探測欄位名稱的小樣本 dataDict
        singleValueFeatList: 單一數值特徵名稱清單（供拆分檔名縮短成 SingleValueCombine 使用）
        """
        self.featureDict = featureDict
        self.sampleDataDict = sampleDataDict
        self.singleValueFeatList = singleValueFeatList

    def countEnabledFeatureType(self, targetDict=None):
        """
        統計傳入的 featureDict 中，有多少個 feature type 被開啟(True)，並列出名稱。
        若未傳入 targetDict，預設統計初始化時存的 self.featureDict。
        """
        featDict = targetDict if targetDict is not None else self.featureDict
        enabledFeatureList = []

        for groupName, groupDict in featDict.items():
            if groupName == 'llmEmbeddingFeature':
                if groupDict.get('Usage') is True:
                    for key, value in groupDict.items():
                        if key in ('Usage', 'modelDirPath', 'blockSize'):
                            continue
                        if isinstance(value, list) and value[0] is True:
                            enabledFeatureList.append(f'{groupName}.{key}')
                continue
            if 'Usage' in groupDict:
                if groupDict.get('Usage') is True:
                    enabledFeatureList.append(f'{groupName}.Usage')
                continue
            for key, value in groupDict.items():
                if value is True or (isinstance(value, list) and value[0] is True):
                    enabledFeatureList.append(f'{groupName}.{key}')

        return len(enabledFeatureList), enabledFeatureList

    def _buildAllOffFeatureDict(self, baseDict):
        """
        把 iFeature/pFeature/ampFeature/ovpFeature/llmEmbeddingFeature 底下每個 feature type 開關關閉，
        centerGDPFeature 整個關閉，保留其餘參數結構。
        """
        offDict = copy.deepcopy(baseDict)
        for groupName in ['iFeature', 'pFeature', 'ampFeature', 'ovpFeature', 'llmEmbeddingFeature']:
            if groupName not in offDict:
                continue
            for key, value in offDict[groupName].items():
                if key in ('modelDirPath', 'Usage', 'blockSize'):
                    continue
                if isinstance(value, list):
                    value[0] = False
                else:
                    offDict[groupName][key] = False
        offDict['centerGDPFeature']['Usage'] = False
        return offDict

    def _getRealEnabledFeatureTypeList(self, featDict):
        """列出真正會產生欄位的 feature type（(groupName, key) tuple 清單）"""
        enabledList = []
        for groupName in ['iFeature', 'pFeature', 'ampFeature', 'ovpFeature']:
            if groupName not in featDict:
                continue
            for key, value in featDict[groupName].items():
                if value is True or (isinstance(value, list) and value[0] is True):
                    enabledList.append((groupName, key))
        if featDict['centerGDPFeature'].get('Usage') is True:
            enabledList.append(('centerGDPFeature', 'Usage'))
        if featDict['llmEmbeddingFeature'].get('Usage') is True:
            for key, value in featDict['llmEmbeddingFeature'].items():
                if key in ('Usage', 'modelDirPath', 'blockSize'):
                    continue
                if isinstance(value, list) and value[0] is True:
                    enabledList.append(('llmEmbeddingFeature', key))
        return enabledList

    def discoverFeatureTypeColumnMap(self):
        """
        對每個真正開啟的 feature type，各自單獨開啟、encode 一次，
        建立 feature type 名稱 -> 欄位名稱清單 的對照表。
        """
        realEnabledList = self._getRealEnabledFeatureTypeList(self.featureDict)
        allOffTemplate = self._buildAllOffFeatureDict(self.featureDict)

        featureTypeColumnMap = {}
        for groupName, key in realEnabledList:
            singleFeatureDict = copy.deepcopy(allOffTemplate)
            if isinstance(singleFeatureDict[groupName][key], list):
                singleFeatureDict[groupName][key][0] = True
            else:
                singleFeatureDict[groupName][key] = True

            singleEncodeObj = EncodeAllFeatures()
            singleEncodeObj.featureDict = singleFeatureDict
            singleDf = singleEncodeObj.dataEncodeOutPut(dataDict=self.sampleDataDict)
            columnList = [c for c in singleDf.columns if c != 'y']

            typeName = f'{groupName}.{key}'
            featureTypeColumnMap[typeName] = columnList

        return featureTypeColumnMap

    def saveFeatureTypeTable(self, featureTypeColumnMap, savePath, removeList=None):
        """
        依 discoverFeatureTypeColumnMap 動態抓出的欄位清單，統計每個 feature type 實際的 feature size，
        輸出成 xlsx。
        """
        removeSet = set(removeList) if removeList is not None else None

        rows = []
        for typeName, columnList in featureTypeColumnMap.items():
            groupName, displayName = typeName.split('.', 1)
            row = [groupName, displayName, len(columnList)]
            if removeSet is not None:
                row.append(sum(1 for column in columnList if column not in removeSet))
            rows.append(row)

        rows.sort(key=lambda r: (r[0], -r[2]))

        wb = Workbook()
        ws = wb.active
        header = ['Type', 'Feature Type', 'Feature Size']
        if removeSet is not None:
            header.append('Feature Number After Filtering')
        ws.append(header)
        for row in rows:
            ws.append(row)

        typeCol = 1
        headerRowOffset = 2
        centerAlign = Alignment(horizontal='center', vertical='center')

        startIdx = 0
        for i in range(1, len(rows) + 1):
            if i == len(rows) or rows[i][0] != rows[startIdx][0]:
                startRow = startIdx + headerRowOffset
                endRow = (i - 1) + headerRowOffset
                if endRow > startRow:
                    ws.merge_cells(start_row=startRow, start_column=typeCol, end_row=endRow, end_column=typeCol)
                ws.cell(row=startRow, column=typeCol).alignment = centerAlign
                startIdx = i

        wb.save(savePath)
        print(f"Feature Type 對照表已儲存到 {savePath}")

    def saveFeatureTypeCountCsv(self, savePath, count, count2, count3):
        """儲存合併前後三步驟的 feature type 數量統計到 csv"""
        with open(savePath, 'w', encoding='utf-8') as f:
            f.write("featureType Process,count\n")
            f.write(f"origin featureDict,{count}\n")
            f.write(f"after merged OVPC GAAC formula,{count2}\n")
            f.write(f"after merged all single value,{count3}\n")
        print(f"feature type 統計已儲存到 {savePath} 中")

    def _getFeatureTypeDisplayName(self, typeName):
        """把 feature type 名稱轉成表格用的顯示名稱"""
        groupName, key = typeName.split('.', 1)
        if key == 'Usage':
            return groupName[:-len('Feature')] if groupName.endswith('Feature') else groupName
        return key

    def saveFeatureTypeSizeCsv(self, mergedFeatTypeColumnMap, savePath):
        """橫向的 feature type 明細表：第一列為名稱，第二列為 feature size，mergedFeature 排最後"""
        allTypeKeys = list(mergedFeatTypeColumnMap.keys())
        otherTypeKeys = [k for k in allTypeKeys if not k.startswith('mergedFeature')]
        mergedTypeKeys = [k for k in allTypeKeys if k.startswith('mergedFeature')]
        orderedTypeKeys = otherTypeKeys + mergedTypeKeys

        featTypesRow = ['Feature Type']
        featSizesRow = ['feature size']
        for typeName in orderedTypeKeys:
            columnList = mergedFeatTypeColumnMap[typeName]
            displayName = self._getFeatureTypeDisplayName(typeName)
            featTypesRow.append(displayName)
            featSizesRow.append(len(columnList))

        with open(savePath, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(featTypesRow)
            writer.writerow(featSizesRow)
        print(f"{len(mergedFeatTypeColumnMap)} 類 feature type 明細表已儲存到 {savePath}")

    def _getFeatureTypeFileName(self, typeName):
        """把 feature type 名稱轉成適合當檔名的字串"""
        groupName, displayName = typeName.split('.', 1)
        if groupName == 'mergedFeature':
            if displayName == 'OVPC,GAAC,formula':
                displayName = 'OVPC_GAAC_formula'
            elif (self.singleValueFeatList and displayName == ','.join(self.singleValueFeatList)) or len(displayName) > 50:
                displayName = 'SingleValueCombine'
        return f'{groupName}.{displayName}'

    def saveEncodeDfSplitByFeatureType(self, encodeDf, featTypeColumnMap, saveDir):
        """把一份表格依 featureTypeColumnMap 拆分，每個 feature type 各自存成一個 csv（含 y 欄位）"""
        os.makedirs(saveDir, exist_ok=True)
        savedCount = 0
        for typeName, columnList in featTypeColumnMap.items():
            existColumnList = [c for c in columnList if c in encodeDf.columns]
            if not existColumnList:
                continue
            selectColumnList = existColumnList + (['y'] if 'y' in encodeDf.columns else [])
            fileName = self._getFeatureTypeFileName(typeName)
            typeCsvPath = os.path.join(saveDir, f'{fileName}.csv')
            encodeDf[selectColumnList].to_csv(typeCsvPath)
            savedCount += 1
        print(f"{savedCount} 個 feature type 的 csv 已儲存到 {saveDir}")