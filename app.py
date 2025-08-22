import streamlit as st
import re
import yaml
from docx import Document
import PyPDF2
from io import BytesIO
import pandas as pd
from typing import Dict, List, Tuple

def parse_schema_txt(content: str) -> Dict[str, List[str]]:
    """解析txt格式的schema文件，提取实体名称和属性名称"""
    entities = {}
    lines = content.strip().split('\n')
    
    current_entity = None
    current_entity_name = None
    in_properties_or_relations = False
    
    print("🔍 Schema解析日志:")
    
    for i, line in enumerate(lines, 1):
        original_line = line
        line = line.strip()
        if not line:
            continue
            
        print(f"第{i}行: {repr(original_line)}")
            
        # 匹配实体定义行，如：SafetyManagement(安全管理): EntityType
        entity_match = re.match(r'(\w+)\(([^)]+)\):\s*EntityType', line)
        if entity_match:
            current_entity = entity_match.group(1)
            current_entity_name = entity_match.group(2)
            entities[current_entity_name] = []
            in_properties_or_relations = False
            print(f"  ✅ 找到实体: {current_entity} -> {current_entity_name}")
            continue
            
        # 检查是否进入properties或relations区域
        if current_entity_name and ('properties:' in line or 'relations:' in line):
            in_properties_or_relations = True
            print(f"  📋 进入{'属性' if 'properties:' in line else '关系'}区域")
            continue
            
        # 匹配具体的属性定义（必须在properties或relations区域内，且有缩进）
        if current_entity_name and in_properties_or_relations and (original_line.startswith('\t') or original_line.startswith('  ')):
            print(f"  🔍 检查缩进行: 当前实体={current_entity_name}, 在属性区域={in_properties_or_relations}")
            # 匹配格式：属性名(中文名): 类型
            # 修正正则表达式以匹配双制表符缩进的属性
            prop_match = re.match(r'^\s*(\w+)\(([^)]+)\):\s*\w+', line)
            if prop_match:
                prop_name = prop_match.group(2)  # 获取中文名
                entities[current_entity_name].append(prop_name)
                print(f"  ✅ 找到属性: {prop_match.group(1)} -> {prop_name}")
            else:
                print(f"  ❌ 属性匹配失败: {line}")
        
        # 如果遇到新的实体定义，重置状态
        if not original_line.startswith('\t') and not original_line.startswith('  ') and ':' in line and 'EntityType' not in line:
            in_properties_or_relations = False
            print(f"  🔄 重置状态")
    
    print(f"\n📊 解析结果总结:")
    for entity_name, props in entities.items():
        print(f"- {entity_name}: {len(props)}个属性 {props}")
    
    return entities

def parse_schema_yaml(content: str) -> Dict[str, List[str]]:
    """解析yaml格式的schema文件"""
    try:
        data = yaml.safe_load(content)
        entities = {}
        
        # 这里需要根据实际的YAML结构来解析
        # 假设YAML结构类似于文本格式的层次结构
        for key, value in data.items():
            if isinstance(value, dict) and 'chinese_name' in value:
                entity_name = value['chinese_name']
                entities[entity_name] = []
                
                if 'properties' in value:
                    for prop_key, prop_value in value['properties'].items():
                        if isinstance(prop_value, dict) and 'chinese_name' in prop_value:
                            entities[entity_name].append(prop_value['chinese_name'])
                            
                if 'relations' in value:
                    for rel_key, rel_value in value['relations'].items():
                        if isinstance(rel_value, dict) and 'chinese_name' in rel_value:
                            entities[entity_name].append(rel_value['chinese_name'])
        
        return entities
    except Exception as e:
        st.error(f"YAML解析错误: {e}")
        return {}

def extract_text_from_docx(file) -> str:
    """从docx文件提取文本"""
    doc = Document(file)
    text = ""
    for paragraph in doc.paragraphs:
        text += paragraph.text + "\n"
    return text

def extract_text_from_pdf(file) -> str:
    """从PDF文件提取文本"""
    pdf_reader = PyPDF2.PdfReader(file)
    text = ""
    for page in pdf_reader.pages:
        text += page.extract_text() + "\n"
    return text

def highlight_keywords_in_text(text: str, keywords: List[str]) -> str:
    """在文本中高亮关键字"""
    # 定义颜色列表
    colors = [
        '#FF6B6B',  # 红色
        '#4ECDC4',  # 青色
        '#45B7D1',  # 蓝色
        '#96CEB4',  # 绿色
        '#FFEAA7',  # 黄色
        '#DDA0DD',  # 紫色
        '#98D8C8',  # 薄荷绿
        '#F7DC6F',  # 金色
        '#BB8FCE',  # 淡紫色
        '#85C1E9'   # 天蓝色
    ]
    
    highlighted_text = text
    keyword_stats = {}
    
    for i, keyword in enumerate(keywords):
        if not keyword.strip():
            continue
            
        color = colors[i % len(colors)]
        # 使用正则表达式进行不区分大小写的匹配
        pattern = re.escape(keyword)
        matches = re.findall(pattern, highlighted_text, re.IGNORECASE)
        keyword_stats[keyword] = len(matches)
        
        # 替换匹配的关键字为带颜色的HTML标签
        def replace_func(match):
            return f'<span style="background-color: {color}; padding: 2px 4px; border-radius: 3px; font-weight: bold;">{match.group()}</span>'
        
        highlighted_text = re.sub(pattern, replace_func, highlighted_text, flags=re.IGNORECASE)
    
    return highlighted_text, keyword_stats

def main():
    st.set_page_config(
        page_title="OpenSPG Schema实体标记工具",
        page_icon="🔍",
        layout="wide"
    )
    
    st.title("🔍 OpenSPG Schema实体标记工具")
    st.markdown("---")
    
    # 侧边栏 - 文件上传
    with st.sidebar:
        st.header("📁 文件上传")
        
        # Schema文件上传
        st.subheader("1. 上传Schema定义文件")
        schema_file = st.file_uploader(
            "选择schema文件",
            type=['txt', 'yaml', 'yml'],
            help="支持txt和yaml格式的schema定义文件"
        )
        
        # 源文档上传
        st.subheader("2. 上传源文档")
        doc_file = st.file_uploader(
            "选择源文档",
            type=['docx', 'pdf', 'md'],
            help="支持docx、pdf和markdown格式的文档"
        )
        
        # 分析按钮
        st.markdown("---")
        analyze_button = st.button(
            "🔍 开始分析",
            type="primary",
            use_container_width=True,
            disabled=not (schema_file and doc_file),
            help="上传两个文件后点击开始分析"
        )
    
    # 主内容区域
    if schema_file and doc_file and analyze_button:
        # 解析schema文件
        schema_content = schema_file.read().decode('utf-8')
        
        if schema_file.name.endswith('.txt'):
            entities = parse_schema_txt(schema_content)
        else:  # yaml文件
            entities = parse_schema_yaml(schema_content)
        
        if entities:
            # 提取文档文本
            if doc_file.name.endswith('.docx'):
                doc_text = extract_text_from_docx(doc_file)
            elif doc_file.name.endswith('.pdf'):
                doc_text = extract_text_from_pdf(doc_file)
            else:  # markdown
                doc_text = doc_file.read().decode('utf-8')
            
            if doc_text.strip():
                # 收集所有关键字
                all_keywords = []
                for entity_name, properties in entities.items():
                    all_keywords.append(entity_name)
                    all_keywords.extend(properties)
                
                # 高亮文本
                highlighted_text, keyword_stats = highlight_keywords_in_text(doc_text, all_keywords)
                
                # 使用tab组件显示不同内容
                tab1, tab2, tab3 = st.tabs(["🎨 标记后的文档内容", "📊 关键字匹配统计", "📋 Schema解析结果"])
                
                with tab1:
                    # 添加下载按钮
                    col1, col2 = st.columns([1, 4])
                    with col1:
                        # 创建完整的HTML文档
                        html_content = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>标记后的文档 - {doc_file.name}</title>
    <style>
        body {{
            font-family: 'Microsoft YaHei', Arial, sans-serif;
            line-height: 1.6;
            margin: 40px;
            background-color: #fafafa;
            color: #333;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background-color: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        .header {{
            text-align: center;
            margin-bottom: 30px;
            padding-bottom: 20px;
            border-bottom: 2px solid #e0e0e0;
        }}
        .content {{
            white-space: pre-wrap;
            word-wrap: break-word;
        }}
        .footer {{
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid #e0e0e0;
            text-align: center;
            color: #666;
            font-size: 12px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📄 标记后的文档</h1>
            <p>源文件: {doc_file.name}</p>
        </div>
        <div class="content">
{highlighted_text}
        </div>
        <div class="footer">
            <p>由 OpenSPG Schema实体标记工具 生成</p>
        </div>
    </div>
</body>
</html>
                        """
                        
                        st.download_button(
                            label="📥 下载HTML文件",
                            data=html_content,
                            file_name=f"marked_{doc_file.name.rsplit('.', 1)[0]}.html",
                            mime="text/html",
                            help="下载标记后的文档为HTML格式"
                        )
                    
                    # 显示标记后的内容
                    st.markdown(
                        f'<div style="height: 80vh; overflow-y: auto; padding: 20px; border: 1px solid #ddd; border-radius: 5px; background-color: #fafafa; width: 100%;">{highlighted_text}</div>',
                        unsafe_allow_html=True
                    )
                
                with tab2:
                    stats_data = []
                    for entity_name, properties in entities.items():
                        entity_count = keyword_stats.get(entity_name, 0)
                        stats_data.append({
                            '类型': '实体',
                            '名称': entity_name,
                            '匹配次数': entity_count
                        })
                        
                        for prop in properties:
                            prop_count = keyword_stats.get(prop, 0)
                            stats_data.append({
                                '类型': '属性',
                                '名称': prop,
                                '匹配次数': prop_count
                            })
                    
                    if stats_data:
                        # 计算总体统计
                        total_matches = sum(keyword_stats.values())
                        unique_keywords_found = len([k for k, v in keyword_stats.items() if v > 0])
                        
                        col_stat1, col_stat2, col_stat3 = st.columns(3)
                        with col_stat1:
                            st.metric("总匹配次数", total_matches)
                        with col_stat2:
                            st.metric("匹配到的关键字", unique_keywords_found)
                        with col_stat3:
                            st.metric("总关键字数", len(all_keywords))
                        
                        st.markdown("---")
                        df = pd.DataFrame(stats_data)
                        # 根据数据行数动态设置表格高度，最小300px，最大70vh
                        table_height = min(max(len(stats_data) * 35 + 100, 300), int(0.7 * 1600))  # 假设视口高度800px
                        st.dataframe(df, use_container_width=True, height=table_height)
                
                with tab3:
                    st.success(f"成功解析到 {len(entities)} 个实体")
                    
                    # 显示解析结果
                    for entity_name, properties in entities.items():
                        with st.expander(f"🏷️ {entity_name}", expanded=True):
                            st.write(f"**属性数量:** {len(properties)}")
                            if properties:
                                st.write("**属性列表:**")
                                for prop in properties:
                                    st.write(f"• {prop}")
                            else:
                                st.write("暂无属性")
            else:
                st.error("无法从文档中提取文本内容")
        else:
            st.error("未能解析到任何实体，请检查schema文件格式")
    
    elif schema_file and doc_file and not analyze_button:
        # 文件已上传但未点击分析按钮
        st.info("📁 文件已上传完成，请点击左侧的 **🔍 开始分析** 按钮进行分析")
        
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("📄 已上传的Schema文件")
            st.write(f"**文件名:** {schema_file.name}")
            st.write(f"**文件类型:** {schema_file.type}")
            
        with col2:
            st.subheader("📄 已上传的源文档")
            st.write(f"**文件名:** {doc_file.name}")
            st.write(f"**文件类型:** {doc_file.type}")
    
    else:
        # 显示使用说明
        st.header("📖 使用说明")
        
        st.markdown("""
        ### 功能介绍
        这个工具可以帮助您分析OpenSPG schema中定义的实体在源文档中的分布情况。
        
        ### 使用步骤
        1. **上传Schema定义文件** - 支持txt和yaml格式
        2. **上传源文档** - 支持docx、pdf和markdown格式
        3. **点击开始分析按钮** - 上传完成后点击左侧的"🔍 开始分析"按钮
        4. **查看解析结果** - 系统会自动提取实体和属性名称
        5. **查看标记结果** - 在源文档中高亮显示匹配的关键字
        
        ### Schema文件格式示例
        ```
        SafetyManagement(安全管理): EntityType
            properties:
                description(描述): Text
                name(名称): Text
                riskPreventionMeasures(风险预防措施): Text
            relations:
                appliedTo(应用于): TunnelConstruction
                implementedAt(实施于): ConstructionSite
        ```
        
        ### 特性
        - 🎨 **彩色标记** - 不同的关键字使用不同颜色高亮
        - 📊 **统计分析** - 显示每个关键字的匹配次数
        - 🔍 **智能匹配** - 支持不区分大小写的关键字匹配
        - 📱 **响应式设计** - 适配不同屏幕尺寸
        """)

if __name__ == "__main__":
    main()