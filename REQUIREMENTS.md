# 需求说明（简）

> **完整产品需求文档（背景、用户故事、界面概要等）**见 [project-info/product-requirements.md](project-info/product-requirements.md)。  
> **技术架构通俗说明**见 [project-info/technical-architecture.md](project-info/technical-architecture.md)。

## 核心功能（项目必须覆盖的能力）
1. **数据接入与固定划分**：在选定人脸数据集上构建训练/测试划分，供实验复现。  
2. **预处理**：将人脸图像转为统一尺寸与数值范围，供降维或 CNN 使用。  
3. **降维表示**：支持 PCA；支持 KPCA（手搓，网页可选核 `rbf`/`poly`/`sigmoid`）。  
4. **识别/分类**：在投影空间或深度特征空间进行最近邻；可选线性 SVM；可选 CNN 嵌入 + 距离。  
5. **评估与演示**：CLI 跑通 ORL 基线；Streamlit **测试**页可选数据集、降维、分类器，展示第一/第二结果准确率、训练/推理耗时（页面以 **ms** 展示）、相对 PCA+欧氏 NN 基线的提升幅度、PCA 累积方差贡献率 / KPCA 核空间能量累积比；Top-2 为全体训练样本中欧氏距离最近的两个身份。  
6. **历史与配置（演示向）**：单张识别历史 JSON；可选 Kimi/智谱 API 键通过 `.env` 管理并自检。  
7. **离线论文图（可选）**：通过 `system/other/precompute_thesis_figures.py` 预计算图表到 `cache/thesis_figures/`，网页端不直接承载对比报告页。

## 非功能（摘要）
- 本地原型响应可接受；不在日志中记录敏感个人信息明文。  
- `data/`、`Lin_try/` 不直接改；协作与边界见 `project-info/change-boundary.md`。
- 需求/功能文档应记录实现细节：关键步骤、核心数学公式、关键变量含义与关联代码文件，保证非技术读者也能逐步复盘实现过程。
- Yale B 数据源固定为 `data/耶鲁人脸数据库B/Yale Face Database B（剪切版）/`，不再自动扫描其它候选路径。

## 追溯
- 总述：[project-info/product-requirements.md](project-info/product-requirements.md)  
- 架构：[project-info/technical-architecture.md](project-info/technical-architecture.md)  
- 模块级说明：各 `project-info/*.md`（入口见根目录 [INDEX.md](INDEX.md)）。
