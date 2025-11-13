#!/usr/bin/env python3
"""
从 main_experiment_items.csv 生成 models_L2_error_type_summary.csv
计算每个模型的正确率和各种错误率
"""

import pandas as pd
from pathlib import Path
import sys


def get_model_series(model_name):
    """从模型名称提取系列信息（用于排序）"""
    model_lower = model_name.lower()
    if 'internvl' in model_lower:
        return 'InternVL'
    elif 'llava' in model_lower:
        return 'LLaVA'
    elif 'qwen' in model_lower:
        return 'Qwen'
    elif 'video' in model_lower:
        return 'Video'
    elif 'blip' in model_lower:
        return 'BLIP'
    elif 'instructblip' in model_lower:
        return 'InstructBLIP'
    elif 'gemma' in model_lower:
        return 'Gemma'
    elif 'deepseek' in model_lower:
        return 'DeepSeek'
    elif 'vila' in model_lower:
        return 'VILA'
    elif 'chat-univi' in model_lower:
        return 'Chat-UniVi'
    elif 'transcore' in model_lower:
        return 'TransCore'
    elif 'nvlm' in model_lower:
        return 'NVLM'
    elif 'paligemma' in model_lower:
        return 'PaLI'
    elif 'falcon' in model_lower:
        return 'Falcon'
    elif 'omni' in model_lower:
        return 'OmniLMM'
    elif 'xverse' in model_lower:
        return 'XVERSE'
    elif 'minigpt' in model_lower:
        return 'MiniGPT'
    elif 'molmo' in model_lower:
        return 'Molmo'
    elif 'fuyu' in model_lower:
        return 'Fuyu'
    elif 'wemm' in model_lower:
        return 'WeMM'
    elif '360vl' in model_lower:
        return '360VL'
    elif 'visualglm' in model_lower:
        return 'VisualGLM'
    elif 'moondream' in model_lower:
        return 'Moondream'
    elif 'aquila' in model_lower:
        return 'Aquila'
    elif 'parrot' in model_lower:
        return 'Parrot'
    elif 'internlm' in model_lower:
        return 'InternLM'
    elif 'mgm' in model_lower:
        return 'MGM'
    elif 'llama' in model_lower:
        return 'Llama'
    elif 'openflamingo' in model_lower:
        return 'OpenFlamingo'
    elif 'aria' in model_lower:
        return 'Aria'
    elif 'pixtral' in model_lower:
        return 'Pixtral'
    elif 'janus' in model_lower:
        return 'Janus'
    elif 'phi' in model_lower:
        return 'Phi'
    elif 'emu' in model_lower:
        return 'Emu'
    elif 'yi' in model_lower:
        return 'Yi'
    elif 'glm' in model_lower:
        return 'GLM'
    elif 'monkey' in model_lower:
        return 'Monkey'
    elif 'mplug' in model_lower:
        return 'mPLUG'
    else:
        return 'Other'


def generate_103_valid_models(item_level_file, output_file, parameter_source_file=None):
    """
    从item_level数据生成models_L2_error_type_summary.csv
    
    Args:
        item_level_file: main_experiment_items.csv路径
        output_file: 输出文件路径
        parameter_source_file: 可选的参数量来源文件（现有的models_L2_error_type_summary.csv）
    """
    project_root = Path(__file__).parent.parent.parent
    
    # 读取item_level数据
    print(f"📖 读取数据: {item_level_file}")
    df = pd.read_csv(project_root / item_level_file)
    
    print(f"   原始数据: {len(df)} 行, {df['model'].nunique()} 个模型")
    print()
    
    # 映射pipeline名称（'Image Only' -> 'Image_only'）
    pipeline_mapping = {
        'Image Only': 'Image_only',
        'Single': 'Single',
        'Total': 'Total'
    }
    df['pipeline_mapped'] = df['pipeline'].map(pipeline_mapping).fillna(df['pipeline'])
    
    # 按模型和pipeline分组计算统计信息
    results = []
    
    for (model, pipeline), group in df.groupby(['model', 'pipeline_mapped']):
        total = len(group)
        
        # 计算正确率（correct_flag=1 或 error_type='1'）
        correct_count = len(group[group['correct_flag'] == 1])
        overall_accuracy = correct_count / total if total > 0 else 0
        
        # 计算各种错误率
        error_counts = group['error_type'].value_counts()
        
        egocentric_count = int(error_counts.get('Egocentric', 0))
        confusable_count = int(error_counts.get('Confusable', 0))
        random_count = int(error_counts.get('Random', 0))
        fail_count = int(error_counts.get('Fail', 0))
        
        egocentric_rate = egocentric_count / total if total > 0 else 0
        confusable_rate = confusable_count / total if total > 0 else 0
        random_rate = random_count / total if total > 0 else 0
        fail_rate = fail_count / total if total > 0 else 0
        
        results.append({
            'Model': model,
            'overall_accuracy': overall_accuracy,
            'Egocentric_rate': egocentric_rate,
            'Confusable_rate': confusable_rate,
            'Random_rate': random_rate,
            'Fail_rate': fail_rate,
            'pipline': pipeline  # 注意：保持原拼写错误
        })
    
    result_df = pd.DataFrame(results)
    
    # 如果有参数量来源文件，合并参数量信息
    if parameter_source_file and Path(parameter_source_file).exists():
        print(f"📖 读取参数量信息: {parameter_source_file}")
        param_df = pd.read_csv(project_root / parameter_source_file)
        param_dict = dict(zip(param_df['Model'], param_df['parameter_size']))
        
        result_df['parameter_size'] = result_df['Model'].map(param_dict)
        
        # 检查哪些模型没有参数量信息
        missing_params = result_df[result_df['parameter_size'].isna()]
        if len(missing_params) > 0:
            print(f"⚠️  警告: {len(missing_params)} 个模型没有参数量信息:")
            for _, row in missing_params.iterrows():
                print(f"     - {row['Model']} ({row['pipline']})")
            print()
    else:
        print("⚠️  警告: 未提供参数量来源文件，parameter_size列将为空")
        result_df['parameter_size'] = None
        print()
    
    # 添加Series列用于排序
    result_df['Series'] = result_df['Model'].apply(get_model_series)
    
    # 按Series和overall_accuracy排序
    result_df = result_df.sort_values(['Series', 'pipline', 'overall_accuracy'], 
                                      ascending=[True, True, False])
    
    # 删除临时列
    result_df = result_df.drop('Series', axis=1)
    
    # 保存结果
    output_path = project_root / output_file
    output_path.parent.mkdir(parents=True, exist_ok=True)
    result_df.to_csv(output_path, index=False)
    
    print(f"✅ 文件已保存: {output_path}")
    print(f"   包含 {len(result_df)} 个模型")
    print()
    
    # 验证数据
    print("📊 数据验证:")
    print(f"   - 总行数: {len(result_df)}")
    print(f"   - 模型数: {result_df['Model'].nunique()}")
    print(f"   - 管道类型: {sorted(result_df['pipline'].unique())}")
    print(f"   - 有参数量信息的模型: {result_df['parameter_size'].notna().sum()}")
    print()
    
    # 显示前几行
    print("前5行数据预览:")
    print(result_df.head().to_string())
    print()
    
    return result_df


def main():
    project_root = Path(__file__).parent.parent.parent
    
    item_level_file = "data/raw/main_experiment/main_experiment_items.csv"
    output_file = "data/processed/main_experiment/models_L2_error_type_summary.csv"
    parameter_source_file = "data/processed/main_experiment/models_L2_error_type_summary.csv"  # 从现有文件获取参数量
    
    # 检查输入文件是否存在
    if not (project_root / item_level_file).exists():
        print(f"❌ 错误: 输入文件不存在: {item_level_file}")
        sys.exit(1)
    
    # 如果参数量来源文件不存在，仍然可以生成（只是没有参数量）
    if not (project_root / parameter_source_file).exists():
        print(f"⚠️  警告: 参数量来源文件不存在: {parameter_source_file}")
        print("   将生成没有参数量信息的文件")
        parameter_source_file = None
    
    generate_103_valid_models(item_level_file, output_file, parameter_source_file)


if __name__ == "__main__":
    main()

