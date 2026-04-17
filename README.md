# TT图文跑批结果 → HTML 产品画廊

一键将飞书多维表格（Base）中 TT 图文工作流的跑批结果，按 `batch_id` 筛选并合并生成格式统一的 HTML 产品画廊文件。

## 功能特性

- 按 `batch_id` 自动分页拉取全部记录（支持数百条数据）
- 生成纯静态 HTML，零外部依赖，可直接在浏览器中打开
- 每个产品卡片格式完全一致（9 个区块），缺失字段自动占位
- 图片点击 Lightbox 放大，ESC 关闭
- 响应式布局，移动端友好

## 产品卡片包含字段

| 区块 | 对应字段 |
|------|---------|
| 产品名称 | `product_name` |
| 产品分类 | `product_category` |
| 产品描述 | `product_description` |
| AI生成标题 | `title` |
| AI生成文案 | `content` |
| 调试链接 | `debug_url` |
| 参考图片 | `lst_ref_image_urls` |
| AI生成图片 | `image_1`~`image_10` / `all_images` |
| 生图Prompts | `lst_prompts` |

## 安装到 Mira

在 Mira 对话中发送：

```
帮我安装这个 skill：https://github.com/<your-username>/tt-gallery-export
```

或下载 Release 中的 `.skill` 文件，在 Mira 中安装。

## 使用方式

安装后，在 Mira 中直接说：

```
将 "260414-盲盒new" 的结果转成html
```

Mira 会自动执行完整流程：筛选数据 → 分页拉取 → 生成 HTML → 上传文件。

## 配置更新

如需更换数据源或调整展示字段，编辑 `SKILL.md` 中的 **⚙️ 配置项** 区块即可，无需修改代码。

## 文件结构

```
tt-gallery-export/
├── SKILL.md                      # Skill 定义与配置
├── README.md                     # 本文件
└── scripts/
    ├── fetch_records.py          # 分页拉取多维表格数据
    └── generate_gallery.py       # 生成 HTML 画廊页面
```

## License

MIT
