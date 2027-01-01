ifeatureDict = {"AAC": True,
                "AAINDEX": False,  # 注意!!需等長
                "CKSAAGP": [True, 5],
                "CTDC": True,
                "CTDD": True,
                "CTDT": True,
                "CTriad": True,  # 會產生feature 343個
                "DDE": True,
                "DPC": True,
                "GAAC": True,
                "GDPC": True,
                "GTPC": True,
                "KSCTriad": [True, 0],  # 會產生feature 343個
                "QSOrder": [False, 30, 0.1],
                "TPC": False,  # 會有8000個feature 不建議開啟
                "SOCN": [False, 3],
                "APAAC": [True, 3, 0.05],
                "Geary": [True, 3],
                "Moran": [True, 3],
                "NMBroto": [True, 3],
                "CKSAAP": [True, 3],  # 會產生feature 1600個
                "BINARY": False,  # 注意!!需等長
                "PAAC": [True, 3, 0.05]
                }

PfeatureDict = {"DDOR": True,
                "RRI": True,
                "SER": True,
                "SEP": True,
                "SE": True,
                "QSO": [True, 3, 0.1]
                }  # gap=3 w=0.1

AMPfeatureDict = {"length": True,
                  "calculate_mw": [True, True],  # [0] = on(True)/off [1] = amide
                  "calculate_charge": [True, 7, True],  # [0] = on(True)/off [1] = ph, [2] = amide
                  "charge_density": [True, 7, True],  # [0] = on(True)/off [1] = ph, [2] = amide
                  "isoelectric_point": [True, True],  # [0] = on(True)/off [1] = amide
                  "instability_index": True,
                  "aromaticity": True,
                  "aliphatic_index": True,
                  "hydrophobic": True,
                  "aasi": True,
                  "abhprk": [True, 5],  # [0] = on(True)/off [1] = window
                  "argos": True,
                  "bulkiness": True,
                  "charge_phys": True,
                  "charge_acid": True,
                  "cougar": [True, 5],  # [0] = on(True)/off [1] = window
                  "ez": [True, 5],  # [0] = on(True)/off [1] = window
                  "flexibility": True,
                  "gravy": True,
                  "levitt_alpha": True,
                  "mss": True,
                  "msw": [True, 5],  # [0] = on(True)/off [1] = window
                  "pepArc": True,
                  "polarity": True,
                  "refractivity": True,
                  "tm_tend": True,
                  "z3": [True, 5],  # [0] = on(True)/off [1] = window
                  "z5": [True, 5],  # [0] = on(True)/off [1] = window
                  "formula": True,  # C,H,N,O,S atom composition
                  "boman_index": True,
                  "eisenberg": True,
                  "hopp_woods": True,
                  "janin": True,
                  "kytedoolittle": True
                  }

OVPfeatureDict = {"OVPC": True,
                  "OVP": [True, 4, 4]  # 兩個數為 N, C 端胺基酸數目  N= C=
                  }

MotifBitVecfeatureDict = {"Usage": False,
                          "motifList": ['FKK', 'LKL', 'KKLL', 'KWK', 'VLK',
                                        'CY'
                                        ''
                                        'CR', 'CRR', 'RFC', 'RRR', 'LKKL']
                          }

centerGDPDict = {"Usage": False, "UseGap": False, "gap_size": -1}  # 若是預測每個 amino acid 的 label 在使用

onlyUseTraditionalFeat = True
modelDirPath = None
plmEmbFeatureDict = {"blockSize": None,      # padding 長度，Main script 會依全部資料集算好後動態設定
                          "ESM_150M": [True, "esm2_t30_150M_UR50D"],
                          "ESM_35M": [True, "esm2_t12_35M_UR50D"],
                          "ESM_650M": [True, "esm2_t33_650M_UR50D"],
                          "ESM_3B": [True, "esm2_t36_3B_UR50D"],
                          "ESM_1b_650M": [True, "esm1b_t33_650M_UR50S"],
                          "T5_ProstT5": [True, "Rostlab/ProstT5"],
                          "T5_XL_UniRef50": [True, "Rostlab/prot_t5_xl_uniref50"],
                          "T5_XL_Bfd": [True, "Rostlab/prot_t5_xl_bfd"],
                          "Ankh_Base": [True, "ElnaggarLab/ankh-base"],
                          "Ankh_Large": [True, "ElnaggarLab/ankh-large"],
                          "Bert_ProtBert": [True, "Rostlab/prot_bert"],
                          "Bert_ProtBertBfd": [True, "Rostlab/prot_bert_bfd"],
                          "ProteinGLM_10B_mlm": [True, "biomap-research/proteinglm-10b-mlm"],  # 4352維，proteinglm/ 這個鏡像 org 缺 model.safetensors.index.json，須用 biomap-research
                          "ProteinGLM_7B_clm": [True, "proteinglm/proteinglm-7b-clm"],  # 4096維，此模型 proteinglm/ org 底下檔案齊全，可直接用
                          # ESMC (EvolutionaryScale esm SDK，架構跟 ESM2 不同，FeatureStat_llmEmbedding.py 尚未支援推論，先關閉保留位置)
                          "ESMC_300M": [False, "esmc_300m"],
                          "ESMC_600M": [False, "esmc_600m"],
                          }

featureDict = {'iFeature': ifeatureDict,
               'pFeature': PfeatureDict,
               'ampFeature': AMPfeatureDict,
               'ovpFeature': OVPfeatureDict,
               'centerGDPFeature': centerGDPDict}

if not onlyUseTraditionalFeat:
    featureDict['plmEmbFeature'] = plmEmbFeatureDict
