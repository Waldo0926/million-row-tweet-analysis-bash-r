[![类型](https://img.shields.io/badge/%E7%B1%BB%E5%9E%8B-%E6%95%B0%E6%8D%AE%E5%88%86%E6%9E%90-2563eb?style=for-the-badge)](#)
[![技术](https://img.shields.io/badge/%E6%8A%80%E6%9C%AF-Bash_%C2%B7_Python_%C2%B7_R-7c3aed?style=for-the-badge)](#)
[![许可证](https://img.shields.io/badge/%E8%AE%B8%E5%8F%AF%E8%AF%81-MIT-16a34a?style=for-the-badge)](LICENSE)
# 百万级推文 Bash + R 流式分析

[English](README.md)

这是一个针对 **147 万行 Sentiment140 风格推文数据**的流式数据分析项目，结合 Unix/Bash pipeline、CSV 安全的 Python 流式解析边界，以及 base R 的时间序列聚合与可视化。

> **项目背景：** 本仓库是我在 2026 年基于 Monash University FIT1043 *Introduction to Data Science* 中相关数据处理工作的**作品集重构版本**。它不是原始作业提交，也不包含作业题目、rubric、课程答案、截图、学生身份信息或课程发放的原始大型数据文件。

## 这个项目展示什么

- 不完整解压、直接流式处理 gzip 大型数据集；
- Unix 工具链：`grep`、`sort`、`uniq`、`wc`、`tr`、`awk`、重定向与 command substitution；
- 正确处理“推文文本自身含逗号”的标准 CSV；
- 按 sentiment 分类进行关键词统计；
- shell pipeline 文本切词、停用词过滤和词频统计；
- timestamp 提取和真实时间范围验证；
- base R 时间解析、每日聚合、CSV 输出和可视化；
- 针对 quoted comma、社交媒体 handle 等边界情况的自动测试。

## 为什么重构后加入一个很小的 Python CSV 解析器

原始探索性写法曾使用：

```bash
awk -F',' '{print $6}'
```

课堂练习中这种方法非常直观，但它**并不是严格正确的 CSV 解析器**。推文文本可能使用引号包裹，同时文本内部本身可以出现逗号；此时简单按逗号切分会截断或错误读取文本字段。

因此，公开作品集版本保留 Unix pipeline 的核心方式，但仅在 CSV 输入边界使用 Python 标准库 `csv`：

```bash
python3 scripts/stream_csv.py data.csv.gz --field text --sentiment 0 \
  | grep -iwF -- "coffee" \
  | wc -l
```

这样仍然是流式处理，也不需要把整份数据加载进内存，同时避免了 CSV 解析错误。

## 数据集概况

基于原课程准备的数据文件重新验证得到：

| 指标 | 结果 |
| --- | ---: |
| 总记录数 | **1,471,793** |
| 唯一用户数 | **626,684** |
| 文件第一条记录时间 | 2009-04-06 22:19:49 |
| 文件最后一条记录时间 | 2009-06-16 08:40:50 |
| 全局最早时间 | **2009-04-06 22:19:49** |
| 全局最晚时间 | **2009-06-25 10:28:31** |

“最后一条记录”并不是整个数据集的最晚时间，这说明文件**没有严格按照时间全局排序**。因此要获取真实日期范围，不能只读取 head / tail，而应该扫描并比较全部 timestamp。

## 按 sentiment 的关键词分析

对正确解析后的 tweet text 做忽略大小写、整词匹配：

| 关键词 | Negative | Positive |
| --- | ---: | ---: |
| `coffee` | 2,311 | 3,662 |
| `work` | 40,102 | 17,288 |

这些只是关键词与 sentiment 标签的共现统计，并不代表因果关系或完整语义。讽刺、否定、引用以及上下文都会影响真实含义。

## Australia 文本提及的每日变化

Pipeline 从 tweet text 中提取整词 `Australia`，并排除 `@australia123` 这类 handle。CSV 安全的重构版本在参考数据中得到 **1,286** 条记录，其中 **2009-06-06** 为峰值，达到 **97** 条。

![Australia 每日推文数量](results/australia_daily_activity_reference.png)

仓库中的图片是基于聚合 CSV 生成的参考预览；正式 workflow 中由 [`r/daily_activity.R`](r/daily_activity.R) 使用 base R 完成 timestamp 解析、每日聚合、CSV 输出与绘图。

## 架构

```mermaid
flowchart LR
    A[CSV / CSV.GZ] --> B[Python csv 流式解析边界]
    B --> C1[Bash: grep / sort / uniq / wc]
    B --> C2[提取关键词对应 timestamp]
    C1 --> D1[关键词 sentiment CSV]
    C1 --> D2[Top words]
    C2 --> E[R: POSIXct 时间解析]
    E --> F[每日聚合]
    F --> G[CSV + PNG]
```

## 仓库结构

```text
million-row-tweet-analysis-bash-r/
├── .github/workflows/ci.yml
├── config/
│   └── stopwords.txt
├── data/
│   ├── README.md
│   └── raw/                      # 已 git-ignore
├── r/
│   └── daily_activity.R
├── results/
│   ├── reference_summary.csv
│   ├── keyword_sentiment.csv
│   ├── australia_daily_counts.csv
│   └── australia_daily_activity_reference.png
├── scripts/
│   ├── stream_csv.py
│   ├── date_range.py
│   ├── extract_mentions.py
│   ├── profile_dataset.sh
│   ├── keyword_sentiment.sh
│   ├── top_words.sh
│   ├── extract_country_timestamps.sh
│   └── run_all.sh
└── tests/
    ├── fixtures/
    └── test_streaming.py
```

## 数据

脚本要求 Sentiment140 风格、无 header 的六列 CSV：

1. sentiment / target（`0` = negative，`4` = positive）
2. tweet id
3. timestamp
4. query flag
5. user
6. tweet text

公开 Sentiment140 数据集包含约 160 万条推文，字段结构一致：

https://www.kaggle.com/datasets/kazanova/sentiment140

课程使用的 147 万行版本不会在公开仓库中重新分发。详细说明见 [`data/README.md`](data/README.md)。

## 环境要求

Shell / Python 阶段：

- Python 3.10+
- Bash
- `grep`、`sort`、`uniq`、`wc`、`tr`、`awk`
- `gzip`

最后的每日聚合 / 绘图：

- R / `Rscript`

R 脚本只使用 base R，不需要额外安装 R package。

## 快速运行

### 1. 把数据放到 `data/raw/`

例如：

```text
data/raw/training.1600000.processed.noemoticon.csv.gz
```

### 2. 查看数据概况

```bash
bash scripts/profile_dataset.sh \
  data/raw/training.1600000.processed.noemoticon.csv.gz
```

### 3. 比较一个关键词在正负 sentiment 中的数量

```bash
bash scripts/keyword_sentiment.sh \
  data/raw/training.1600000.processed.noemoticon.csv.gz \
  coffee
```

示例输出：

```text
Keyword,Negative,Positive
coffee,2311,3662
```

### 4. 查看高频词

```bash
bash scripts/top_words.sh \
  data/raw/training.1600000.processed.noemoticon.csv.gz \
  0 \
  10
```

将 sentiment 改为 `4` 即可查看 positive tweets。

### 5. 提取 Australia 并用 R 生成每日图表

```bash
bash scripts/extract_country_timestamps.sh \
  data/raw/training.1600000.processed.noemoticon.csv.gz \
  australia \
  results/australia_timestamps.txt

Rscript r/daily_activity.R \
  results/australia_timestamps.txt \
  results/australia_daily_counts.csv \
  results/australia_daily_activity.png
```

### 6. 一次运行整个流程

```bash
bash scripts/run_all.sh \
  data/raw/training.1600000.processed.noemoticon.csv.gz \
  results/generated
```

### 7. 运行测试

```bash
python -m unittest discover -s tests -v
```

仓库中的测试数据是人工生成的小型 fixture，故意包含带逗号的 quoted tweet text 和 `@australia123`，用于测试边界情况，不包含真实课程数据。

## 工程说明

### 流式处理而不是完全解压

Pipeline 可以直接处理 `.gz` 输入，避免产生大型中间 CSV，也不需要一次性把全部记录加载到内存。

### CSV 正确性

CSV parsing 与 shell field processing 被刻意分离。`scripts/stream_csv.py` 使用标准 `csv.reader`，只把真正需要的字段发送给后续 Unix pipeline。

### 日期排序

`date_range.py` 会扫描全部 timestamp 并计算全局最小值和最大值。由于 `PDT` 等时区缩写在不同平台上的解析支持并不一致，因此排序时先移除该缩写，再解析剩余时间字段。

### Country mention 不等于地理位置

这里的 `Australia` 指的是**推文文本中出现 Australia 这个词**，并不代表发帖者身处澳大利亚。该数据没有提供足以支持这种地理结论的可靠字段。

## 局限性

- Sentiment140 使用 distant supervision 生成 sentiment 标签，不是每条推文都经过人工验证；
- 单纯关键词统计无法理解否定、讽刺和上下文；
- 当前 stop-word pipeline 很轻量，没有 stemming / lemmatisation；
- 课程准备的文件是公开 Sentiment140 风格数据的子集 / 变体，其他版本的统计数量可能不同。

## 学术诚信说明

本仓库是课程结束后的作品集重构，明确排除了 Monash 教学材料、作业题目、rubric、官方答案、截图和原始提交文档。公开的是可独立展示的数据工程方法，而不是课程答案库。

## License

本仓库代码使用 [MIT License](LICENSE)。数据集本身的许可和再分发条款仍由原始数据提供者决定。
