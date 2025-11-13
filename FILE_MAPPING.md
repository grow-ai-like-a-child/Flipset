# 文件对应关系表

本文档记录了新GitHub代码库结构与原有文件的对应关系。

## 一、数据文件映射

| 新路径 | 原路径 | 状态 |
|--------|--------|------|
| `data/processed/main_experiment/models_L2_error_type_summary.csv` | `Main find/103_valid_models.csv` | ✅ 已复制并重命名 |
| `data/processed/main_experiment/l2_accuracy.csv` | `Analysis_Results/L2Accuracy/L2ACC.csv` | ✅ 已复制并重命名 |
| `data/processed/control_experiment/l1_accuracy.csv` | `Analysis_Results/L1Accuracy/L1ACC.csv` | ✅ 已复制并重命名 |
| `data/processed/control_experiment/mental_rotation_accuracy.csv` | `Analysis_Results/MR Accuracy/MRACC.csv` | ✅ 已复制并重命名 |
| `data/raw/main_experiment/main_experiment_items.csv` | `New_analysis/merged_with_flags_and_failflags (3) - single.csv` (合并后) | ✅ 已合并并重命名 |
| `data/raw/main_experiment/main_experiment_summary.json` | `Raw_Data/summary_detailed.json` | ✅ 已复制并重命名 |
| `data/raw/control_experiment/control_experiment_summary.json` | 从`69_Control/`生成 | ✅ 已生成 |

## 二、代码文件映射

### 数据处理脚本

| 新路径 | 原路径 | 修改说明 |
|--------|--------|----------|
| `code/data_processing/generate_models_summary.py` | `Main find/create_103_models_csv.py` | ✅ 已重写，从item-level数据生成summary |
| `code/data_processing/generate_control_accuracies.py` | `Scripts/generate_csv.py` | ✅ 已重写，从69_Control生成L1和MR准确率 |
| `code/data_processing/generate_l2_accuracy.py` | 新建 | ✅ 新建，从main_experiment_summary.json生成L2准确率 |

### 可视化脚本

| 新路径 | 原路径 | 修改说明 |
|--------|--------|----------|
| `code/visualization/plot_figure2_error_type_distribution.py` | `Main find/create_pie_chart.py` | ✅ 已重写，从models_L2_error_type_summary.csv读取数据 |
| `code/visualization/plot_figure3_control_experiment.py` | `generate_combined_control_experiment.py` | ✅ 已重写，自动识别重叠模型（14个） |
| `code/visualization/plot_figure4_egocentric_vs_confusable.py` | `New_analysis/fig/parrot图生成.py` | ✅ 已重写，支持命令行参数，修复路径 |
| `code/visualization/plot_figureA1_error_curves_by_condition.py` | `New_analysis/fig/12消融.py` | ✅ 已重写，从main_experiment_items.csv读取数据 |

## 三、图片文件映射

| 新路径 | 原路径 | 状态 |
|--------|--------|------|
| `figures/figure2_error_type_distribution.pdf` | `Main find/error_type_breakdown_103_models_pie.pdf` | ✅ 已生成（新版本） |
| `figures/figure3_control_experiment.pdf` | `figs/combined_control_experiment.pdf` | ✅ 已生成（新版本，14个重叠模型） |
| `figures/figure4_egocentric_vs_confusable.pdf` | 需生成 | ✅ 已生成 |
| `figures/figureA1_error_curves_by_condition.pdf` | 需生成 | ✅ 已生成 |

## 四、配置文件

| 新路径 | 说明 | 状态 |
|--------|------|------|
| `README.md` | 项目说明文档 | ✅ 已创建并更新 |
| `FILE_MAPPING.md` | 文件映射关系文档 | ✅ 本文档 |

## 五、主要修改内容

### 1. 路径修复
- 所有硬编码路径已改为相对路径（基于项目根目录）
- 使用 `Path(__file__).parent.parent.parent` 获取项目根目录
- 输出文件统一保存到 `figures/` 目录

### 2. 代码改进
- **数据处理脚本**：
  - `generate_models_summary.py`: 从item-level数据计算每个模型的错误类型分布
  - `generate_control_accuracies.py`: 从69_Control原始数据生成L1和MR准确率CSV
  - `generate_l2_accuracy.py`: 从main_experiment_summary.json生成L2准确率CSV
  
- **可视化脚本**：
  - `plot_figure2_error_type_distribution.py`: 从CSV读取数据，动态计算错误类型分布
  - `plot_figure3_control_experiment.py`: 自动识别L1、L2、MR三个任务都有数据的重叠模型（14个）
  - `plot_figure4_egocentric_vs_confusable.py`: 完全重写，支持命令行参数，自动查找数据文件
  - `plot_figureA1_error_curves_by_condition.py`: 从item-level数据直接读取，不区分pipeline

### 3. 文件命名规范化
- 所有图表文件统一使用`figureX_`或`figureAX_`前缀
- 数据文件使用描述性名称（如`models_L2_error_type_summary.csv`）

## 六、使用说明

### 生成所有图片
```bash
cd flipset_benchmark
python3 code/visualization/plot_figure2_error_type_distribution.py
python3 code/visualization/plot_figure3_control_experiment.py
python3 code/visualization/plot_figure4_egocentric_vs_confusable.py
python3 code/visualization/plot_figureA1_error_curves_by_condition.py
```

### 数据处理流程
```bash
# 1. 生成模型汇总（从item-level数据）
python3 code/data_processing/generate_models_summary.py

# 2. 生成Control实验准确率（从69_Control原始数据）
python3 code/data_processing/generate_control_accuracies.py

# 3. 生成L2准确率（从main_experiment_summary.json）
python3 code/data_processing/generate_l2_accuracy.py
```

## 七、实验设计说明

### Main Experiment
- **模型数量**: 103个模型
- **任务**: Level-2 VPT (L2)
- **数据来源**: `data/raw/main_experiment/main_experiment_items.csv`

### Control Experiment
- **模型数量**: 53个模型
- **任务**: Level-1 VPT (L1) 和 Mental Rotation (MR)
- **数据来源**: `data/raw/control_experiment/control_experiment_summary.json`（从69_Control生成）
- **重叠模型**: 14个模型在L1、L2、MR三个任务中都有数据（用于Figure 3分析）
