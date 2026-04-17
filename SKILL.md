---
name: tt-gallery-export
description: >
  将飞书多维表格中 TT图文工作流跑批结果按 batch_id 筛选，合并生成 HTML 产品画廊文件。
  当用户提到以下任何场景时，必须触发此 skill：
  - 将某次跑批/batch结果转成HTML、导出HTML
  - 按 batch_id 筛选图文结果并生成页面
  - 合并工作流跑批的图文结果
  - 查看/导出 TT图文跑批结果
  - "把 XXX 的结果转成html"
  - "导出 XXX 的跑批结果"
  即使用户没有明确说"HTML"或"画廊"，只要意图是查看或导出某次 batch_id 的图文跑批结果，都应触发此 skill。
---

# TT图文跑批结果 → HTML 产品画廊

将飞书多维表格（Base）中 TT图文工作流跑批结果按 `batch_id` 筛选，自动合并生成格式统一的 HTML 产品画廊文件。

---

## ⚙️ 配置项（后续更新请修改此区块）

### 数据源配置

| 配置项 | 值 | 说明 |
|--------|-----|------|
| `APP_TOKEN` | `SVS7bLVX4axwiysf1eRliFuXgFd` | 多维表格 app_token，对应 [TT图文表格](https://bytedance.sg.larkoffice.com/base/SVS7bLVX4axwiysf1eRliFuXgFd) |
| `TABLE_ID` | `tbl6xU6GP6P2MKnh` | 数据表 ID（当前对应 `photomode_20260413` 表） |
| `FILTER_FIELD` | `batch_id` | 用于筛选跑批批次的字段名 |

> **更新数据源时**：如果换了新表格或新的数据表页面，只需修改上面的 `APP_TOKEN` 和 `TABLE_ID`。
> 如果筛选字段名变了（如从 `batch_id` 改为 `run_id`），修改 `FILTER_FIELD`。

### HTML 展示字段配置

以下字段决定了 HTML 卡片中展示哪些内容。如需增减字段，修改此表并同步更新 `scripts/generate_gallery.py` 中的 `build_card()` 函数。

| 字段名 | 类型 | 用途 | 卡片中位置 |
|--------|------|------|-----------|
| `product_id` | 文本 | 产品ID | 卡片头部 |
| `product_name` | 文本 | 产品名称 | 产品信息区（第1行） |
| `product_category` | 文本 | 产品分类 | 产品信息区（第2行） |
| `product_description` | 文本 | 产品描述 | 产品信息区（第3行） |
| `title` | 文本 | AI生成标题 | 标题区 |
| `content` | 文本 | AI生成营销文案 | 文案区 |
| `debug_url` | 文本 | 工作流调试链接 | 链接区 |
| `lst_ref_image_urls` | 文本(JSON数组) | 商品参考图片URL列表 | 📷 参考图片区 |
| `image_1` ~ `image_10` | 文本 | AI生成的单独图片URL | ⭐ AI生成图片区 |
| `all_images` | 文本(逗号分隔) | AI生成的所有图片URL | ⭐ AI生成图片区（与image_N去重合并） |
| `lst_prompts` | 文本(JSON数组) | 生图Prompt列表 | 📝 Prompts折叠区 |

> **增加新字段时**：在上表添加一行，然后在 `generate_gallery.py` 的 `build_card()` 函数中添加对应的 HTML 渲染逻辑。
> **删除字段时**：从上表移除，并在 `build_card()` 中删除对应代码。

---

## 完整执行流程

收到用户请求后（例如 "将 260414-盲盒new 的结果转成html"），按以下步骤自动执行，无需额外确认：

### Step 1: 提取参数

从用户输入中提取 batch_id 值。用户可能的表述：
- `"将 260414-盲盒new 的结果转成html"` → batch_id = `260414-盲盒new`
- `"导出 batch 260415-测试 的跑批结果"` → batch_id = `260415-测试`
- `"把 xxx 转成html"` → batch_id = `xxx`

如果用户同时指定了不同的表格或 table_id，覆盖上方配置项中的默认值。

### Step 2: 分页获取数据

```bash
SKILL_DIR="<this skill's directory path>"
python3 "$SKILL_DIR/scripts/fetch_records.py" \
  --app-token <APP_TOKEN> \
  --table-id <TABLE_ID> \
  --batch-id "<batch_id>" \
  --output records.json
```

脚本自动分页（每页 10 条），合并所有结果，输出 JSON 文件。

### Step 3: 生成 HTML

```bash
python3 "$SKILL_DIR/scripts/generate_gallery.py" \
  --input records.json \
  --batch-id "<batch_id>" \
  --output "product_gallery_<batch_id>.html"
```

### Step 4: 上传并汇报

1. 使用 `upload_file` 上传 HTML 文件
2. 向用户报告：
   - 文件下载链接
   - 总记录数 / 成功数（有 title + content）/ 未完成数
   - 有参考图片 / AI生成图片 / Prompts 的记录数

---

## HTML 输出格式规范

### 页面风格

- **页面头部**: 白色干净背景，深色文字，浅灰色统计卡片，底部分隔线
- **整体风格**: 简洁、专业、无渐变色

### 卡片格式一致性要求

每个产品卡片**必须包含以下全部 9 个区块**，无论字段是否有数据：

| 区块 | 有数据 | 无数据 |
|------|--------|--------|
| 产品名称 (Product Name) | 名称文本 | `[未填写]` 灰色斜体 |
| 产品分类 (Category) | 分类文本 | `[未填写]` 灰色斜体 |
| 产品描述 (Description) | 描述内容 | `[未填写]` 灰色斜体 |
| 标题 (Title) | 标题文本 | `[未生成]` 灰色斜体 |
| 营销文案 (Content) | 文案内容 | `[未生成]` 灰色斜体 |
| 工作流调试链接 | 可点击链接 | `[无调试链接]` 灰色斜体 |
| 📷 参考图片 | 缩略图网格 + 数量 | `[暂无参考图片]` 虚线框 |
| ⭐ AI生成图片 | 缩略图网格 + 数量 | `[暂无AI生成图片]` 虚线框 |
| 📝 生图Prompts | 可折叠文本块 | `[暂无Prompts]` |

### 页面布局

- **头部**: 白色背景，标题 "TT图文跑批结果 - {batch_id}"，统计卡片（总数/成功/未完成），生成时间
- **卡片边框**: 成功=绿色，未完成=橙色
- **图片**: 缩略图 150px 高度，点击 Lightbox 放大，ESC 关闭
- **技术**: 纯静态 HTML，CSS/JS 内联，零外部依赖，响应式

---

## 依赖

- `lark-base-skill`（`builtin/skills/lark-base-skill/`）：读取多维表格数据
