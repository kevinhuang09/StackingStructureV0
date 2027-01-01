# 1. EnvPath set
import os, sys
currentDir = os.path.dirname(os.path.abspath(__file__))
parent = os.path.abspath(os.path.join(currentDir, ".."))
if parent not in sys.path:
    sys.path.append(parent)

# 2. Base Python Package import 
import json, copy

# 3. Project Module import
from EnvSet.EnvSetup import EnvSetup
EnvSetup.applyAll(disablePlot = True, useVscodeParentPath = False)
from DataFeatureProcess.MergeFeat import MergeFeat
from DataFeatureProcess.Package_Encode import EncodeAllFeatures
from DataFeatureProcess.FeatureStat import FeatureStat
from DataFeatureProcess.LoadDataset import LoadDataset
from DataFeatureProcess.FeatTypeStat import FeatTypeStat
from DatasetProcess.DatasetSplitter import DatasetSplitter
from DataFeatureProcess.FastaSeqCountStat import FastaSeqCountStat
from mainProgram.FeatureTypeConfig import featureDict
# ======================================================================================================================
# 基本路徑
rawFeatPath = "../Data-NeuroP/RawFeature/" # 內含原始 encoding 的表格 
featTypePath = rawFeatPath + "FeatureType/"
featEncodePath = rawFeatPath + "EncodeData/"
nmlzPath = rawFeatPath + "NmlzData/"
filterPath = rawFeatPath + "FilteredData/"
paramPath = "../Data-NeuroP/param/"  # 內含檔案: featureTypeDict.pkl, normalize.pkl

for path in [rawFeatPath, featTypePath, featEncodePath, 
             nmlzPath, filterPath, paramPath]:
    os.makedirs(path, exist_ok = True)
encodePlmCachePath = rawFeatPath + "PlmEmbData/"

normalizeMethodList = ['standard', 'robust']  # normalization 目前先用standard 可自行改list

mainDatasetNegFastaPath = "../Data-NeuroP/MainDatasetNeg.fasta"
mainDatasetPosFastaPath = "../Data-NeuroP/MainDatasetPos.fasta"
indpNegFastaPath = "../Data-NeuroP/DS_IndpNeg.fasta"
indpPosFastaPath = "../Data-NeuroP/DS_IndpPos.fasta"
fastaStatPath = "../Data-NeuroP/fastaSeqCount.csv"
splitFastaDir = '../Data-NeuroP/SplitFasta/'
featTypeStatPath = featTypePath + 'FeatureTypeCount.csv'

ldObj = LoadDataset(minSeqLength=5)
mainDatasetNegSeqDict = ldObj.readFasta(mainDatasetNegFastaPath)
mainDatasetPosSeqDict = ldObj.readFasta(mainDatasetPosFastaPath)
indpNegSeqDict = ldObj.readFasta(indpNegFastaPath)
indpPosSeqDict = ldObj.readFasta(indpPosFastaPath)
# ds -> seq
# 刪除 identity 用 random 切割
splitter = DatasetSplitter(test_size=0.1, random_state=42, identity=0.6)
trainNegSeqDict, valNegSeqDict = splitter.splitSeqDictByCluster(mainDatasetNegSeqDict, paramPath + 'cdhit_neg')
trainPosSeqDict, valPosSeqDict = splitter.splitSeqDictByCluster(mainDatasetPosSeqDict, paramPath + 'cdhit_pos')

# DS->Seq
# 直接放到class中就好
splitFastaItems = {
    'DS_Train': (trainPosSeqDict, trainNegSeqDict), # 用list不要用tuple
    'DS_Val':   (valPosSeqDict,   valNegSeqDict),
    'DS_Indp':  (indpPosSeqDict,  indpNegSeqDict),
}
DatasetSplitter.saveSplitFastaSet(splitFastaItems, splitFastaDir)

# 只需要少量序列來辨識每個 feature type 產生的欄位名稱，不需要整個 DS_Train
columnDiscoverySampleSize = 5
columnDiscoverySampleDataDict = {
    0: dict(list(trainNegSeqDict.items())[:columnDiscoverySampleSize]),
    1: dict(list(trainPosSeqDict.items())[:columnDiscoverySampleSize]),
    -1: None
}

trainDataDict = {0 : trainNegSeqDict, 1 : trainPosSeqDict, -1 : None}
indpDataDict = {0 : indpNegSeqDict, 1 : indpPosSeqDict, -1 : None}
valDataDict = {0 : valNegSeqDict, 1 : valPosSeqDict, -1 : None}

b_saveFastaSeqCountStat = True
# 印出並儲存當前序列數量統計
fastaStatObj = FastaSeqCountStat(
    fastaStatPath=fastaStatPath,
    enable=b_saveFastaSeqCountStat
)

Seq_TrainCsvPath = rawFeatPath + 'Seq_Train.csv'
Seq_IndpCsvPath = rawFeatPath + 'Seq_Indp.csv'
Seq_ValCsvPath = rawFeatPath + 'Seq_Val.csv'
FastaSeqCountStat.saveDataDictToCsv(trainDataDict, Seq_TrainCsvPath)
FastaSeqCountStat.saveDataDictToCsv(indpDataDict, Seq_IndpCsvPath)
FastaSeqCountStat.saveDataDictToCsv(valDataDict, Seq_ValCsvPath)

originfeatDict = copy.deepcopy(featureDict)

featTypeStatObj = FeatTypeStat(
    featureDict=originfeatDict,
    sampleDataDict=columnDiscoverySampleDataDict,
)

count, names = featTypeStatObj.countEnabledFeatureType(featureDict)
print(f"featureDict 啟用的 feature type 數量: {count}")

featTypeColumnMap = featTypeStatObj.discoverFeatureTypeColumnMap()

merger = MergeFeat(featureDict)

merger.mergedFeat_GFO()
count2, names2 = featTypeStatObj.countEnabledFeatureType(featureDict)
print(f"OVPC_GAAC_formula 啟用的 feature type 數量: {count2}")

merger.mergedFeat_Single()
count3, names3 = featTypeStatObj.countEnabledFeatureType(featureDict)
print(f"singleValueCombine 啟用的 feature type 數量: {count3}")

# 儲存這三步驟的 feature type 數量統計
featTypeStatObj.saveFeatureTypeCountCsv(featTypeStatPath, count, count2, count3)

# 組成合併後的欄位對照表，存 xlsx 與橫向 csv
mergedFeatTypeColumnMap = merger.buildMergedFeatureTypeColumnMap(featTypeColumnMap)
featTypeTablePath = featTypePath + 'FeatureTypeTable.xlsx'
featTypeStatObj.saveFeatureTypeTable(featureTypeColumnMap=mergedFeatTypeColumnMap,
                                     savePath=featTypeTablePath)

featTypeSizePath = featTypePath + 'FeatureTypeSize.csv'
featTypeStatObj.saveFeatureTypeSizeCsv(mergedFeatTypeColumnMap, featTypeSizePath)

# ======================================================================================================================
# Encode
encodeObj = EncodeAllFeatures()

encodeObj.dataEncodeSetup(saveFeatureDict=featureDict,  # normalization 前傳出來
                          saveJsonPath=paramPath + f'featureTypeDict.json',  # 把 featureDict 存至 json 檔
                          loadJsonPath=None,  # 讀取 featureDict 的 pkl 檔
                          b_loadJson=False)  # True: 讀取 featureDict 的 pkl 檔 (loadJsonPath), False: 把 featureDict 存至 pkl 檔 (saveJsonPath)

# json 存的是「合併顯示」版本（給 Main_MLStkLv1.py 判斷有哪些 real enabled feature type 用），
# 但實際 encode 要換回 originalFeatureDict，OVPC/GAAC/formula/27 個單一數值特徵才會真的產生欄位
encodeObj.featureDict = originfeatDict

# LLM embedding(ESM/T5)是凍結參數的預訓練模型，不需要（也不能）用自己的資料集重新訓練，
# 但推論時的 padding 長度(blockSize)要統一，才能確保 DS_Train/DS_Indp/DS_Val 用同一套標準去算 embedding，
# 因此在這裡先算出全部資料集中最長序列的長度，動態設定進 plmEmbFeature 的 blockSize
if 'PlmEmbFeature' in originfeatDict:
    AllSeqDict = {**trainNegSeqDict, **trainPosSeqDict,
                **indpNegSeqDict, **indpPosSeqDict,
                **valNegSeqDict, **valPosSeqDict}
    originfeatDict['plmEmbFeature']['blockSize'] = max(len(seq) for seq in AllSeqDict.values())

encodeDS_TrainDf = encodeObj.dataEncodeOutPut(dataDict = trainDataDict)
encodeDS_IndpDf = encodeObj.dataEncodeOutPut(dataDict = indpDataDict)
encodeDS_ValDf = encodeObj.dataEncodeOutPut(dataDict = valDataDict)

# 儲存 encode 之後的大表格
# os.makedirs(featureStatPath, exist_ok=True)
encodeDS_TrainCsvPath = featEncodePath + f'AllFeature_Train.csv'
encodeDS_IndpCsvPath = featEncodePath + f'AllFeature_Indp.csv'
encodeDS_ValCsvPath = featEncodePath + f'AllFeature_Val.csv'
encodeDS_TrainDf.to_csv(encodeDS_TrainCsvPath)
encodeDS_IndpDf.to_csv(encodeDS_IndpCsvPath)
encodeDS_ValDf.to_csv(encodeDS_ValCsvPath)
print(f"encode 後的資料已儲存到 {encodeDS_TrainCsvPath}、{encodeDS_IndpCsvPath} 與 {encodeDS_ValCsvPath}")

# ======================================================================================================================
# normalization：依 normalizeMethodList 逐一執行，分別存檔給 Main_MLStkLv1.py 讀取
for normalizeMethod in normalizeMethodList:
    nmlzScalerPath = paramPath + f'{normalizeMethod}Scaler.pkl'

    trainNmlzDf = encodeObj.dataNormalization(encodeTrainDf=encodeDS_TrainDf,
                                              encodeIndpDf=None,  # train scaler存起來，indp 另外做
                                              normalization=normalizeMethod,
                                              saveNmlzScalerPklPath=nmlzScalerPath,
                                              loadNmlzScalerPklPath=None,
                                              b_loadPkl=False)
    indpNmlzDf = encodeObj.dataNormalization(encodeTrainDf=None,
                                             encodeIndpDf=encodeDS_IndpDf,
                                             normalization=normalizeMethod,
                                             saveNmlzScalerPklPath=None,
                                             loadNmlzScalerPklPath=nmlzScalerPath,
                                             b_loadPkl=True)  # indp test set 永遠使用 training set 存好的 NmlzScaler.pkl 檔
    valNmlzDf = encodeObj.dataNormalization(encodeTrainDf=None,
                                            encodeIndpDf=encodeDS_ValDf,
                                            normalization=normalizeMethod,
                                            saveNmlzScalerPklPath=None,
                                            loadNmlzScalerPklPath=nmlzScalerPath,
                                            b_loadPkl=True)  # DS_Val 同樣永遠使用 training set 存好的 NmlzScaler.pkl 檔
    trainNmlzCsvPath = ""
    indpNmlzCsvPath = ""
    valNmlzCsvPath = ""
    if normalizeMethod == "standard":
        trainNmlzCsvPath = nmlzPath + 'AllFeature_Train_StdNmlz.csv'
        indpNmlzCsvPath = nmlzPath + "AllFeature_Indp_StdNmlz.csv"
        valNmlzCsvPath = nmlzPath + "AllFeature_Val_StdNmlz.csv"
    elif normalizeMethod == "robust":
        trainNmlzCsvPath = nmlzPath + 'AllFeature_Train_RbtNmlz.csv'
        indpNmlzCsvPath = nmlzPath + "AllFeature_Indp_RbtNmlz.csv"
        valNmlzCsvPath = nmlzPath + "AllFeature_Val_RbtNmlz.csv"
    trainNmlzDf.to_csv(trainNmlzCsvPath)
    indpNmlzDf.to_csv(indpNmlzCsvPath)
    valNmlzDf.to_csv(valNmlzCsvPath)
    print(f"[{normalizeMethod}] normalize 後的資料已儲存到 {trainNmlzCsvPath}、{indpNmlzCsvPath} 與 {valNmlzCsvPath}")

    # 依 feature type 拆分 normalize 後的大表格，每個 feature type 各自存成一個 csv，train/indp/val 各自一個資料夾
    # nmlzFeatureTypeSplitBaseDir = normalPath + f"/{normalizeMethod}/allFeature/"
    # saveEncodeDfSplitByFeatureType(trainNmlzDf, mergedFeatureTypeColumnMap, nmlzFeatureTypeSplitBaseDir + 'DS_Train/')
    # saveEncodeDfSplitByFeatureType(indpNmlzDf, mergedFeatureTypeColumnMap, nmlzFeatureTypeSplitBaseDir + 'DS_Indp/')
    # saveEncodeDfSplitByFeatureType(valNmlzDf, mergedFeatureTypeColumnMap, nmlzFeatureTypeSplitBaseDir + 'DS_Val/')

    # ==================================================================================================================
    # Feature Stat 分析：找出數值過度集中（top1percent 過高）的 feature 並過濾掉，MotifBitVec 系列 feature 受保護不被過濾
    featStatObj = FeatureStat(dataDf=trainNmlzDf)
    featStatObj.sdAnalysis(saveFigPath = nmlzPath + f"Analysis_Std.jpg")
    featAnalysisXlsxPath = nmlzPath + f"FeatureAnalysis.xlsx"
    featStatObj.featureValuePct_analysis(saveFinalExcel=featAnalysisXlsxPath)

    filteredTrainNmlzDf, removeList = featStatObj.processData(xlsxPath=featAnalysisXlsxPath,
                                                                  columnName='top1percent', number='+0.98',
                                                                  protectFeatSubstringList=['MotifBitVec'])
    # os.makedirs(mlDataPath, exist_ok=True)
    # featureStatObj.processDataLog(logPath=mlDataPath + f'{dataName}_{normalizeMethod}_')

    filteredIndpNmlzDf = indpNmlzDf.drop(columns=removeList)  # DS_Indp 用訓練集算出的 removeList 同步過濾，欄位才會跟訓練集一致
    filteredValNmlzDf = valNmlzDf.drop(columns=removeList)  # DS_Val 用訓練集算出的 removeList 同步過濾，欄位才會跟訓練集一致

    # 儲存過濾後的大表格
    # os.makedirs(filterPath + f"{normalizeMethod}/", exist_ok = True)
    # filterTrainNmlzPath = filterPath + f"{normalizeMethod}/" + f'Train.csv'
    # filterIndpNmlzPath = filterPath + f"{normalizeMethod}/" + f'Indp.csv'
    # filterValNmlzPath = filterPath + f"{normalizeMethod}/" + f'Val.csv'
    # filteredTrainNmlzDf.to_csv(filterTrainNmlzPath)
    # filteredIndpNmlzDf.to_csv(filterIndpNmlzPath)
    # filteredValNmlzDf.to_csv(filterValNmlzPath)

    # 被過濾掉的 feature 名稱清單，以及依所屬 feature type 分組的清單
    methodLabel = normalizeMethod.capitalize()
    removeFeatListPath = filterPath + f'RemoveFeatureList-{methodLabel}.json'
    with open(removeFeatListPath, 'w', encoding = "utf-8") as f:
        json.dump(removeList, f, ensure_ascii = False, indent = 2)

    columnToFeatType = {column: typeName for typeName, columnList in mergedFeatTypeColumnMap.items() for column in columnList}
    removeFeatTypeDict = {}
    for column in removeList:
        typeName = columnToFeatType.get(column, 'unknown')
        removeFeatTypeDict.setdefault(typeName, []).append(column)

    removefeatureDictPath = filterPath + f"RemoveFeatureDict-{methodLabel}.json"
    with open(removefeatureDictPath, 'w', encoding='utf-8') as f:
        json.dump(removeFeatTypeDict, f, ensure_ascii=False, indent=2)

    featTypeFilterSummaryPath = os.path.join(
        filterPath + f"FeatureTypeTable-Filtering-{methodLabel}.xlsx"
    )
    featTypeStatObj.saveFeatureTypeTable(featureTypeColumnMap=mergedFeatTypeColumnMap,
                                         savePath=featTypeFilterSummaryPath,
                                         removeList=removeList)

    # 依 feature type 拆分過濾後的大表格，每個 feature type 各自存成一個 csv，train/indp/val 各自一個資料夾
    filteredFeatTypeSplitBaseDir = filterPath + f"SingleFeature-{normalizeMethod}/"
    featTypeStatObj.saveEncodeDfSplitByFeatureType(filteredTrainNmlzDf, mergedFeatTypeColumnMap, filteredFeatTypeSplitBaseDir + 'DS_Train/')
    featTypeStatObj.saveEncodeDfSplitByFeatureType(filteredIndpNmlzDf, mergedFeatTypeColumnMap, filteredFeatTypeSplitBaseDir + 'DS_Indp/')
    featTypeStatObj.saveEncodeDfSplitByFeatureType(filteredValNmlzDf, mergedFeatTypeColumnMap, filteredFeatTypeSplitBaseDir + 'DS_Val/')