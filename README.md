# OpenSPG Schema实体标记工具

一个基于Streamlit的Web应用，用于分析OpenSPG schema中定义的实体在源文档中的分布情况。

## 功能特性

- 📁 **多格式支持** - 支持txt/yaml格式的schema文件和docx/pdf/markdown格式的源文档
- 🎨 **彩色标记** - 使用不同颜色高亮显示匹配的关键字
- 📊 **统计分析** - 显示每个实体和属性的匹配次数统计
- 🔍 **智能匹配** - 支持不区分大小写的关键字匹配
- 📱 **响应式设计** - 适配不同屏幕尺寸的现代化界面
- 🛠️ **调试支持** - 提供控制台日志输出，便于调试schema解析过程
- 📝 **示例文件** - 内置示例文件，便于快速上手体验

## 安装要求

- Python 3.11+
- Poetry (用于依赖管理)

## 安装步骤

1. 克隆或下载项目到本地
2. 在项目根目录下安装依赖：

```bash
poetry install
```

## 运行应用

```bash
poetry run streamlit run app.py
```

应用将在浏览器中自动打开，默认地址为 `http://localhost:8501`

## 使用方法

### 1. 准备Schema文件

支持两种格式的schema定义文件：

**TXT格式示例：**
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

**YAML格式示例：**
```yaml
SafetyManagement:
  chinese_name: "安全管理"
  properties:
    description:
      chinese_name: "描述"
    name:
      chinese_name: "名称"
```

### 2. 上传文件

1. 在左侧边栏上传schema定义文件（txt或yaml格式）
2. 上传源文档（docx、pdf或markdown格式）

### 3. 查看结果

- **左侧面板**：显示解析出的实体和属性列表
- **右侧面板**：显示标记后的文档内容和统计信息

### 4. 使用示例文件

项目提供了示例文件供快速体验：
- `example_schema.txt` - 示例schema定义文件
- `example_document.md` - 示例源文档文件

可以直接上传这些文件来测试应用功能。

## 项目结构

```
mark-doc-entity/
├── app.py              # 主应用文件
├── pyproject.toml      # Poetry配置文件
├── poetry.lock         # Poetry锁定文件
├── README.md           # 项目说明文档
├── example_schema.txt  # 示例schema文件
├── example_document.md # 示例文档文件
└── .gitignore          # Git忽略文件
```

## 技术栈

- **Streamlit** - Web应用框架
- **python-docx** - Word文档处理
- **PyPDF2** - PDF文档处理
- **PyYAML** - YAML文件解析
- **pandas** - 数据处理和展示
- **Poetry** - 依赖管理

## 开发

### 安装开发依赖

```bash
poetry install --with dev
```

### 代码格式化

```bash
poetry run black app.py
```

### 代码检查

```bash
poetry run flake8 app.py
```

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request来改进这个项目！