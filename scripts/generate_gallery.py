#!/usr/bin/env python3
"""
将多维表格记录生成 HTML 产品画廊页面。
每个产品卡片格式完全统一，字段为空时显示占位提示。

用法:
  python3 generate_gallery.py \
    --input records.json \
    --batch-id "260414-盲盒new" \
    --output product_gallery.html
"""
import argparse
import json
import html as html_mod
from datetime import datetime


# ── 辅助函数 ──────────────────────────────────────────────

def parse_json_field(val):
    """解析可能是 JSON 字符串的字段，返回列表"""
    if val is None:
        return []
    if isinstance(val, list):
        return val
    if isinstance(val, str):
        val = val.strip()
        if not val or val in ('[]', '""', '""\n""'):
            return []
        try:
            parsed = json.loads(val)
            return [x for x in parsed if x] if isinstance(parsed, list) else []
        except (json.JSONDecodeError, ValueError):
            return []
    return []


def get_ai_images(fields):
    """从 image_1~image_10 和 all_images 获取去重的 AI 生成图片列表"""
    imgs, seen = [], set()
    for i in range(1, 11):
        url = fields.get(f"image_{i}")
        if url and url.strip() and url.strip() not in seen:
            imgs.append(url.strip())
            seen.add(url.strip())
    all_img = fields.get("all_images")
    if all_img and isinstance(all_img, str):
        for u in all_img.strip().split(","):
            u = u.strip()
            if u and u not in seen:
                imgs.append(u)
                seen.add(u)
    return imgs


def is_valid_text(val):
    """判断文本字段是否有有效内容"""
    if not val:
        return False
    v = val.strip()
    return bool(v) and v not in ('""', '""\n""', "None", "null")


def clean_text(val):
    """清理文本内容，无效返回 None"""
    if not is_valid_text(val):
        return None
    v = val.strip()
    if v.startswith('""') and v.endswith('""'):
        v = v[2:-2].strip()
    return v or None


def esc(text):
    """HTML 转义"""
    return html_mod.escape(str(text)) if text else ""


# ── 卡片 HTML 生成 ────────────────────────────────────────

def build_card(idx, item):
    """生成单个产品卡片 HTML"""
    f = item.get("fields", item)

    product_id = f.get("product_id", "N/A")
    product_name = clean_text(f.get("product_name"))
    product_category = clean_text(f.get("product_category"))
    product_description = clean_text(f.get("product_description"))
    title = clean_text(f.get("title"))
    content = clean_text(f.get("content"))
    debug_url = f.get("debug_url")
    ref_images = parse_json_field(f.get("lst_ref_image_urls"))
    prompts = parse_json_field(f.get("lst_prompts"))
    ai_images = get_ai_images(f)

    is_success = bool(title and content)
    card_cls = "card-success" if is_success else "card-fail"
    badge_cls = "badge-success" if is_success else "badge-fail"
    badge_txt = "&#10003; 成功" if is_success else "&#9679; 未完成"

    # 新增：产品名称、分类、描述
    name_h = esc(product_name) if product_name else '<span class="placeholder">[未填写]</span>'
    category_h = esc(product_category) if product_category else '<span class="placeholder">[未填写]</span>'
    desc_h = esc(product_description).replace("\n", "<br>") if product_description else '<span class="placeholder">[未填写]</span>'

    title_h = esc(title) if title else '<span class="placeholder">[未生成]</span>'
    content_h = esc(content).replace("\n", "<br>") if content else '<span class="placeholder">[未生成]</span>'

    # 调试链接
    if debug_url and debug_url.strip():
        debug_h = f'<a href="{esc(debug_url)}" target="_blank" class="debug-link">&#128279; 工作流调试链接</a>'
    else:
        debug_h = '<span class="debug-link-empty placeholder">[无调试链接]</span>'

    # 参考图片
    if ref_images:
        imgs_h = "".join(
            f'<img src="{esc(u)}" alt="参考图 {i+1}" class="thumb" onclick="openLightbox(this.src)" loading="lazy">'
            for i, u in enumerate(ref_images)
        )
        ref_sec = f'''<div class="image-section">
            <h4 class="section-label ref-label">&#128247; 参考图片 ({len(ref_images)})</h4>
            <div class="image-grid">{imgs_h}</div>
        </div>'''
    else:
        ref_sec = '''<div class="image-section">
            <h4 class="section-label ref-label">&#128247; 参考图片 (0)</h4>
            <div class="empty-placeholder"><span class="placeholder">[暂无参考图片]</span></div>
        </div>'''

    # AI 生成图片
    if ai_images:
        ai_h = "".join(
            f'<img src="{esc(u)}" alt="AI生成图 {i+1}" class="thumb ai-thumb" onclick="openLightbox(this.src)" loading="lazy">'
            for i, u in enumerate(ai_images)
        )
        ai_sec = f'''<div class="image-section">
            <h4 class="section-label ai-label">&#9733; AI生成图片 ({len(ai_images)})</h4>
            <div class="image-grid">{ai_h}</div>
        </div>'''
    else:
        ai_sec = '''<div class="image-section">
            <h4 class="section-label ai-label">&#9733; AI生成图片 (0)</h4>
            <div class="empty-placeholder"><span class="placeholder">[暂无AI生成图片]</span></div>
        </div>'''

    # Prompts
    if prompts:
        items_h = "".join(f'<div class="prompt-item">{esc(p)}</div>' for p in prompts)
        prompt_sec = f'''<div class="prompts-section">
            <details>
                <summary><span class="section-label prompt-label">&#128221; 生图Prompts ({len(prompts)})</span></summary>
                <div class="prompts-content">{items_h}</div>
            </details>
        </div>'''
    else:
        prompt_sec = '''<div class="prompts-section">
            <details>
                <summary><span class="section-label prompt-label">&#128221; 生图Prompts (0)</span></summary>
                <div class="prompts-content"><div class="prompt-item"><span class="placeholder">[暂无Prompts]</span></div></div>
            </details>
        </div>'''

    return f'''    <div class="card {card_cls}">
        <div class="card-header">
            <div class="card-header-left">
                <span class="card-index">#{idx+1}</span>
                <span class="product-id">ID: {esc(product_id)}</span>
            </div>
            <div class="card-header-right">
                <span class="badge {badge_cls}">{badge_txt}</span>
            </div>
        </div>
        <div class="card-body">
            <div class="field">
                <label>产品名称 (Product Name)</label>
                <div class="product-name-text">{name_h}</div>
            </div>
            <div class="field">
                <label>产品分类 (Category)</label>
                <div class="product-category-text">{category_h}</div>
            </div>
            <div class="field">
                <label>产品描述 (Description)</label>
                <div class="product-desc-text">{desc_h}</div>
            </div>
            <div class="field">
                <label>标题 (Title)</label>
                <div class="title-text">{title_h}</div>
            </div>
            <div class="field">
                <label>营销文案 (Content)</label>
                <div class="content-text">{content_h}</div>
            </div>
            {debug_h}
            {ref_sec}
            {ai_sec}
            {prompt_sec}
        </div>
    </div>
'''


# ── HTML 模板 ─────────────────────────────────────────────

CSS = '''*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, "Noto Sans SC", sans-serif; background: #f0f2f5; color: #1a1a2e; line-height: 1.6; }
.page-header { background: #ffffff; color: #1a1a2e; padding: 40px 24px 32px; text-align: center; border-bottom: 1px solid #e5e7eb; }
.page-header h1 { font-size: 28px; font-weight: 700; margin-bottom: 16px; letter-spacing: .5px; color: #1a1a2e; }
.stats-bar { display: flex; justify-content: center; gap: 32px; flex-wrap: wrap; margin-bottom: 12px; }
.stat { background: #f5f6f8; border: 1px solid #e5e7eb; border-radius: 12px; padding: 12px 28px; text-align: center; min-width: 120px; }
.stat .num { font-size: 32px; font-weight: 800; display: block; line-height: 1.1; color: #1a1a2e; }
.stat .label { font-size: 13px; color: #666; margin-top: 4px; display: block; }
.gen-time { font-size: 13px; color: #999; margin-top: 8px; }
.container { max-width: 1100px; margin: 0 auto; padding: 24px 16px 60px; }
.card { background: #fff; border-radius: 14px; box-shadow: 0 2px 12px rgba(0,0,0,.06); margin-bottom: 28px; overflow: hidden; border-left: 5px solid #ccc; transition: box-shadow .2s; }
.card:hover { box-shadow: 0 6px 24px rgba(0,0,0,.10); }
.card-success { border-left-color: #22c55e; }
.card-fail { border-left-color: #f97316; }
.card-header { display: flex; justify-content: space-between; align-items: center; padding: 14px 20px; background: #fafbfc; border-bottom: 1px solid #eee; }
.card-header-left { display: flex; align-items: center; gap: 12px; }
.card-index { font-weight: 700; font-size: 15px; color: #333; }
.product-id { font-family: "SF Mono","Fira Code","Consolas",monospace; font-size: 13px; color: #666; background: #f0f2f5; padding: 3px 10px; border-radius: 6px; }
.badge { display: inline-block; padding: 4px 14px; border-radius: 20px; font-size: 12px; font-weight: 600; }
.badge-success { background: #dcfce7; color: #15803d; }
.badge-fail { background: #fff7ed; color: #c2410c; }
.card-body { padding: 20px; }
.field { margin-bottom: 16px; }
.field label { display: block; font-size: 12px; font-weight: 600; color: #888; text-transform: uppercase; letter-spacing: .5px; margin-bottom: 4px; }
.product-name-text { font-size: 16px; font-weight: 600; color: #1a1a2e; }
.product-category-text { font-size: 14px; color: #555; }
.product-desc-text { font-size: 14px; color: #444; line-height: 1.7; max-height: 120px; overflow-y: auto; padding-right: 8px; }
.title-text { font-size: 18px; font-weight: 600; color: #1a1a2e; }
.content-text { font-size: 14px; color: #444; line-height: 1.7; max-height: 160px; overflow-y: auto; padding-right: 8px; }
.placeholder { color: #bbb; font-style: italic; }
.debug-link { display: inline-block; font-size: 13px; color: #2563eb; text-decoration: none; margin-bottom: 16px; padding: 4px 0; border-bottom: 1px dashed #2563eb; }
.debug-link:hover { color: #1d4ed8; border-bottom-color: #1d4ed8; }
.debug-link-empty { display: inline-block; font-size: 13px; margin-bottom: 16px; padding: 4px 0; }
.image-section { margin-top: 16px; margin-bottom: 12px; }
.section-label { font-size: 14px; font-weight: 600; margin-bottom: 10px; padding: 6px 12px; border-radius: 8px; display: inline-block; }
.ref-label { background: #eff6ff; color: #2563eb; }
.ai-label { background: #fef3c7; color: #b45309; }
.prompt-label { background: #f0fdf4; color: #15803d; cursor: pointer; user-select: none; }
.prompt-label:hover { background: #dcfce7; }
.image-grid { display: flex; flex-wrap: wrap; gap: 10px; padding: 4px 0; }
.thumb { height: 150px; width: auto; max-width: 220px; object-fit: cover; border-radius: 8px; border: 2px solid #e5e7eb; cursor: pointer; transition: transform .15s, box-shadow .15s; background: #f8f8f8; }
.thumb:hover { transform: scale(1.04); box-shadow: 0 4px 16px rgba(0,0,0,.12); }
.ai-thumb { border-color: #fbbf24; }
.empty-placeholder { padding: 16px; color: #bbb; font-style: italic; background: #fafbfc; border: 1px dashed #ddd; border-radius: 8px; text-align: center; margin-top: 8px; }
.prompts-section { margin-top: 16px; }
.prompts-section details { border: 1px solid #e5e7eb; border-radius: 10px; overflow: hidden; }
.prompts-section summary { padding: 8px 14px; border-radius: 10px; list-style: none; }
.prompts-section summary::-webkit-details-marker { display: none; }
.prompts-section summary::before { content: "\\25B6  "; font-size: 11px; transition: transform .2s; display: inline-block; }
.prompts-section details[open] summary::before { transform: rotate(90deg); }
.prompts-content { padding: 12px 16px; background: #f9fafb; border-top: 1px solid #e5e7eb; }
.prompt-item { font-size: 13px; color: #555; margin-bottom: 10px; padding: 8px 12px; background: #fff; border-radius: 6px; border: 1px solid #eee; line-height: 1.6; word-break: break-word; }
.prompt-item:last-child { margin-bottom: 0; }
.lightbox-overlay { display: none; position: fixed; inset: 0; background: rgba(0,0,0,.85); z-index: 9999; justify-content: center; align-items: center; cursor: zoom-out; padding: 24px; }
.lightbox-overlay.active { display: flex; }
.lightbox-overlay img { max-width: 92vw; max-height: 92vh; object-fit: contain; border-radius: 8px; box-shadow: 0 0 40px rgba(0,0,0,.5); }
.lightbox-close { position: fixed; top: 18px; right: 24px; color: #fff; font-size: 36px; cursor: pointer; z-index: 10000; line-height: 1; opacity: .8; transition: opacity .15s; background: none; border: none; }
.lightbox-close:hover { opacity: 1; }
.page-footer { text-align: center; color: #999; font-size: 12px; padding: 24px; border-top: 1px solid #e5e7eb; margin-top: 20px; }
@media (max-width: 700px) { .page-header h1 { font-size: 20px; } .stats-bar { gap: 12px; } .stat { padding: 10px 18px; min-width: 90px; } .stat .num { font-size: 24px; } .card-body { padding: 14px; } .title-text { font-size: 16px; } .thumb { height: 100px; max-width: 140px; } .container { padding: 12px 8px 40px; } }'''

JS = '''function openLightbox(src){var lb=document.getElementById('lightbox');document.getElementById('lightbox-img').src=src;lb.classList.add('active');document.body.style.overflow='hidden';}
function closeLightbox(){var lb=document.getElementById('lightbox');lb.classList.remove('active');document.body.style.overflow='';}
document.addEventListener('keydown',function(e){if(e.key==='Escape')closeLightbox();});'''


def generate_html(items, batch_id, output_file):
    """生成完整 HTML 文件"""
    total = len(items)
    success = sum(
        1 for it in items
        if clean_text(it.get("fields", it).get("title"))
        and clean_text(it.get("fields", it).get("content"))
    )
    fail = total - success
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cards = "\n".join(build_card(i, it) for i, it in enumerate(items))

    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>TT图文跑批结果 - {esc(batch_id)}</title>
<style>{CSS}</style>
</head>
<body>
<div class="page-header">
    <h1>TT图文跑批结果 - {esc(batch_id)}</h1>
    <div class="stats-bar">
        <div class="stat"><span class="num">{total}</span><span class="label">总记录数</span></div>
        <div class="stat"><span class="num">{success}</span><span class="label">成功</span></div>
        <div class="stat"><span class="num">{fail}</span><span class="label">未完成</span></div>
    </div>
    <div class="gen-time">生成时间: {now_str}</div>
</div>
<div class="container">
{cards}
</div>
<div class="page-footer">Batch: {esc(batch_id)} &middot; {total} products &middot; Generated by Mira</div>
<div class="lightbox-overlay" id="lightbox" onclick="closeLightbox()">
    <button class="lightbox-close" onclick="closeLightbox()">&times;</button>
    <img id="lightbox-img" src="" alt="Preview">
</div>
<script>{JS}</script>
</body>
</html>'''

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html)

    size = len(html.encode("utf-8"))
    # 统计信息
    ref_count = sum(1 for it in items if parse_json_field(it.get("fields", it).get("lst_ref_image_urls")))
    ai_count = sum(1 for it in items if get_ai_images(it.get("fields", it)))
    pr_count = sum(1 for it in items if parse_json_field(it.get("fields", it).get("lst_prompts")))

    stats = {
        "file": output_file,
        "size_bytes": size,
        "total": total,
        "success": success,
        "fail": fail,
        "has_ref_images": ref_count,
        "has_ai_images": ai_count,
        "has_prompts": pr_count,
    }
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    return stats


def main():
    parser = argparse.ArgumentParser(description="Generate HTML product gallery from records JSON")
    parser.add_argument("--input", required=True, help="Input records JSON file")
    parser.add_argument("--batch-id", required=True, help="Batch ID for page title")
    parser.add_argument("--output", required=True, help="Output HTML file path")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        items = json.load(f)

    print(f"Generating HTML for {len(items)} records (batch: {args.batch_id})...")
    generate_html(items, args.batch_id, args.output)
    print(f"Done! File saved to {args.output}")


if __name__ == "__main__":
    main()
