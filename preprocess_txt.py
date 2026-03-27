import re
import json
import os


def convert_txt_to_json():
    txt_path = "中国共产党简史.txt"
    json_path = "book_data.json"

    if not os.path.exists(txt_path):
        print(f"❌ 找不到文件: {txt_path}")
        return

    content = ""
    # 自动探测和兼容不同的中文文本编码（核心修复点）
    for enc in ['utf-8', 'gbk', 'gb2312', 'utf-16']:
        try:
            with open(txt_path, 'r', encoding=enc) as f:
                content = f.read()
            print(f"✅ 成功使用 {enc} 编码读取文本！")
            break
        except UnicodeDecodeError:
            continue

    if not content:
        print("❌ 读取失败，文本编码无法识别。")
        return

    # 按章节切分
    parts = re.split(r'(第[一二三四五六七八九十百]+章)', content)

    chapters = []
    # 提取前言
    if parts[0].strip():
        chapters.append({
            "title": "前言 / 序",
            "content": parts[0].strip()
        })

    for i in range(1, len(parts), 2):
        chapter_num = parts[i].strip()
        raw_text = parts[i + 1].strip() if i + 1 < len(parts) else ""

        lines = raw_text.split('\n')
        real_title = chapter_num
        content_lines = []

        if lines:
            first_line = lines[0].strip()
            # 如果第一行存在且不是很长，说明是具体的章节名
            if 0 < len(first_line) <= 40:
                real_title = f"{chapter_num} {first_line}"
                lines = lines[1:]  # 剩下的全都是正文

        for line in lines:
            if line.strip():
                content_lines.append(line.strip())

        chapters.append({
            "title": real_title,
            "content": "\n\n".join(content_lines)  # 用双换行符拼接，保证排版好看
        })

    # 保存为 JSON 文件
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump({"chapters": chapters}, f, ensure_ascii=False, indent=4)

    print(f"🎉 转换完成！共提取了 {len(chapters)} 个章节，已保存至: {json_path}")


if __name__ == '__main__':
    convert_txt_to_json()