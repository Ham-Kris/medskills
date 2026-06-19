# Routing Rules

这是 `medskills-index` 的一级路由说明，用于把请求先分到较小候选集，再做检索排序。

## 设计原则

- 先分流，再排序
- 允许跨域双命中，不强制单标签
- 默认保持简单规则，避免过度工程
- 路由失败时回退全库检索

## 四个主域

### 临床

适用任务：
- 病例、诊断、病历、SOAP、出院小结、prior auth、患者沟通
- 临床试验设计、影像判读、病理报告、医疗记录结构化

常见关键词：
- `clinical`
- `patient`
- `diagnosis`
- `soap`
- `ehr`
- `fhir`
- `radiology`
- `pathology`
- `trial`

### 生信

适用任务：
- 测序分析、表达矩阵、VCF、GWAS、单细胞、空间组学、蛋白组

常见关键词：
- `bio`
- `rna`
- `scrna`
- `single-cell`
- `vcf`
- `variant`
- `gwas`
- `anndata`
- `omics`
- `genome`

### 药物

适用任务：
- 药物发现、靶点、化合物、对接、ADMET、药物警戒、药代、分子设计

常见关键词：
- `drug`
- `compound`
- `target`
- `admet`
- `chem`
- `pharma`
- `docking`
- `binding`
- `repurposing`

### 法规

适用任务：
- FDA、ISO、IEC、QMS、MDR、21 CFR Part 11、验证、合规、风险管理

常见关键词：
- `fda`
- `iso`
- `iec`
- `regulatory`
- `compliance`
- `qms`
- `validation`
- `risk`
- `part-11`

## 操作建议

- 命中最高主域明显领先时，优先在该域内检索。
- 若第二主域分数接近第一主域，可同时保留两域候选。
- 对跨域任务，优先打开一个主技能和一个相邻辅助技能。
