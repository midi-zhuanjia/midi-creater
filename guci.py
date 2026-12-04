# -*- coding: utf-8 -*-
"""
歌词文本清洗脚本。

对 GECI_FOLDER 下的 txt 歌词文件：
  - 删除 karaoke.songname / karaoke.singer 标签行；
  - 删除所有非中文字符；
  - 每个汉字单独成行（供 zhuan.py 生成 MIDI 歌词使用）。
"""
import os
import re

# ==================== 参数设置区（改这里即可） ====================
GECI_FOLDER = './geci'  # 歌词 txt 所在文件夹
# ==============================================================

REMOVE_TAGS = ('karaoke.songname :=', 'karaoke.singer :=')


def process_txt_files(folder_path):
    """批量清洗文件夹内的歌词 txt 文件。"""
    # 遍历文件夹下的所有文件
    for filename in os.listdir(folder_path):
        if filename.endswith(".txt"):
            file_path = os.path.join(folder_path, filename)
            with open(file_path, 'r', encoding='utf-8') as file:
                lines = file.readlines()
            
            processed_lines = []
            for line in lines:
                # 删除包含指定字符串的行
                if any(tag in line for tag in REMOVE_TAGS):
                    continue
                
                # 删除所有非中文字符
                line = re.sub(r'[^\u4e00-\u9fa5]', '', line)
                
                # 将每个中文字按行排列
                processed_lines.extend(list(line))

            
            # 将处理后的内容写回文件
            with open(file_path, 'w', encoding='utf-8') as file:
                for line in processed_lines:
                    file.write(line + '\n')


if __name__ == '__main__':
    process_txt_files(GECI_FOLDER)