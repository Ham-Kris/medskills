# MedSkills Categories

这是医学 skills 仓库的粗粒度导航，只用于帮助缩小检索范围，不应整体复制进上下文。

## 主要类别

- 临床与医学文档：clinical、soap、prior-auth、reports、ehr、fhir、usmle
- 生信与组学：bio-、rna、scrna、single-cell、spatial、variant、vcf、gatk、gwas
- 药物发现与药理：drug、admet、pharmacovigilance、chem、compound、target、binding
- 蛋白与结构生物学：protein、alphafold、antibody、foldseek、docking、design
- 医学数据库与检索：pubmed、clinicaltrials、fda、chembl、uniprot、database、search
- 医疗器械与法规：fda、iso、iec、mdr、qms、risk、part-11、regulatory
- 通用科研工作流：visualization、statistics、bayesian、review、scientific-writing

## 对应一级路由

- 临床：临床与医学文档 + 一部分医学数据库/影像/病例类技能
- 生信：生信与组学 + 蛋白结构中偏分析流程的技能
- 药物：药物发现与药理 + 一部分蛋白设计/化学分析技能
- 法规：医疗器械与法规 + 一部分 FDA/QMS 文档技能

## 检索建议

- 优先用“任务目标 + 领域关键词”检索，例如：
  - `lung cancer biomarker discovery rnaseq`
  - `acmg variant interpretation vcf clinical`
  - `drug repurposing target validation chembl`
  - `fda software validation medical device`
- 如果结果太宽，追加数据类型、疾病、物种、平台或交付物：
  - 数据类型：`fastq`、`bam`、`vcf`、`anndata`
  - 交付物：`report`、`workflow`、`visualization`
