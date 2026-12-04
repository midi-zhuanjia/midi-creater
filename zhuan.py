# -*- coding: utf-8 -*-
"""
简谱 TXT → MIDI 转换脚本。

用法：
  1. 把简谱 txt 放进 MIDI_FOLDER 文件夹；
  2. （可选）把歌词 txt 放进 GECI_FOLDER 文件夹；
  3. 运行本脚本，生成同名 .mid 文件。
"""
import os
import re

import mido
from mido import MidiFile, MidiTrack, Message, MetaMessage

# ==================== 参数设置区（改这里即可） ====================
MIDI_FOLDER = './midi'    # 简谱 txt 所在文件夹（生成的 .mid 也放这里）
GECI_FOLDER = './geci'    # 歌词 txt 所在文件夹
TICKS_PER_BEAT = 480      # 每个四分音符的 tick 数
VELOCITY = 80             # 音符力度（0-127）
# ==============================================================

def txt_to_midi(txt_file, midi_file, lyrics_file=None):
    """把单个简谱 txt 文件转换为 MIDI 文件。"""
    # 打开并读取txt文件
    with open(txt_file, 'r', encoding='utf-8') as file:
        lines = file.readlines()
    
    # 获取第一行的数值并赋值给变量key
    key = int(lines[0].strip())
    
    # 获取第二行的BPM值
    bpm = float(lines[1].strip())
    
    # 获取第三行的节拍
    time_signature = lines[2].strip()
    numerator, denominator = map(int, time_signature.split('/'))
    
    # 计算每个tick的时长（以微秒为单位）
    tempo = mido.bpm2tempo(bpm)  # 每分钟的微秒数
    ticks_per_beat = TICKS_PER_BEAT
    
    # 创建一个新的MIDI文件和一个轨道
    mid = MidiFile()
    track = MidiTrack()
    mid.tracks.append(track)
    
    # 设置BPM
    track.append(MetaMessage('set_tempo', tempo=int(tempo)))  # 确保tempo是整数
    
    # 设置节拍
    track.append(MetaMessage('time_signature', numerator=numerator, denominator=denominator, clocks_per_click=24, notated_32nd_notes_per_beat=8))
    
    # 简谱 1-7 对应的 MIDI 音高（C 大调：C D E F G A B）
    pitch_map = {i + 1: n for i, n in enumerate([60, 62, 64, 65, 67, 69, 71])}
    
    # 从第四行开始读取音符
    lyrics = []
    for line in lines[3:]:
        line = line.strip()
        
        # 取行首数字作为音高，没有数字视为休止
        match = re.match(r'\d+', line)
        
        pitch = int(match.group()) if match else 0
        
        # 检查是否有#号
        add_one = '#' in line
        
        # 音高调整：每个 + 升八度，每个 - 降八度
        adjustment = (line.count('+') - line.count('-')) * 12
        
        # 计算基础持续时间（以ticks为单位）
        duration = ticks_per_beat
        
        # 计算持续时间调整值
        duration *= 2 ** line.count('*')
        duration *= 1.5 ** line.count('8')
        duration /= 2 ** line.count('.')
        
        # 将持续时间转换为MIDI ticks
        midi_duration = int(duration)
        
        if pitch == 0:
            # 插入一个note_off音符，音高为60
            track.append(Message('note_off', note=60, velocity=VELOCITY, time=midi_duration))
            lyrics.append('-')
        elif pitch in pitch_map:
            note = pitch_map[pitch] + key + adjustment
            if add_one:
                note += 1  # 该行有 `#`，音高加 1
            track.append(Message('note_on', note=note, velocity=VELOCITY, time=0))
            track.append(Message('note_off', note=note, velocity=VELOCITY, time=midi_duration))
            lyrics.append('-')

   
    # 从歌词文件夹读取歌词
    if lyrics_file and os.path.exists(lyrics_file):
        with open(lyrics_file, 'r', encoding='utf-8') as file:
            lyrics_lines = file.readlines()  
    else:
        print(f"Warning: Lyrics file {lyrics_file} not found.")
        lyrics_lines = []
    
    # 提取歌词中的中文字
    chinese_lyrics = []
    for line in lyrics_lines:
        line = line.strip()
        if line == '' or '0' in line or '9' in line:
            chinese_lyrics.append('-')  # 如果该行为空或包含0或9，则歌词为'-'
        else:
            chinese_lyrics.extend(re.findall(r'[\u4e00-\u9fa5]', line))
    
    # 将歌词添加到MIDI文件中
    lyric_index = 0
    for i, lyric in enumerate(lyrics):
        if lyric == '-' and lyric_index < len(chinese_lyrics):
            lyrics[i] = chinese_lyrics[lyric_index]
            lyric_index += 1
    
    # 添加歌词到MIDI轨道
    for lyric in lyrics:
        track.append(MetaMessage('lyrics', text=lyric.encode('utf-8').decode('latin-1'), time=0))

    # 保存MIDI文件
    mid.save(midi_file)

def collect_lyrics_files(folder_path):
    """收集歌词文件夹下所有 txt 文件（按路径排序）。"""
    result = []
    for root, _, files in os.walk(folder_path):
        for file in sorted(files):
            if file.endswith('.txt'):
                result.append(os.path.join(root, file))
    return result


def find_lyrics_file(txt_filename, lyrics_files):
    """优先使用同名歌词文件；否则退回第一个歌词文件。"""
    for path in lyrics_files:
        if os.path.basename(path) == txt_filename:
            return path
    return lyrics_files[0] if lyrics_files else None


def process_folder(folder_path, lyrics_folder_path):
    """批量转换文件夹内所有简谱 txt。"""
    lyrics_files = collect_lyrics_files(lyrics_folder_path)
    for filename in sorted(os.listdir(folder_path)):
        if filename.endswith('.txt'):
            txt_file = os.path.join(folder_path, filename)
            midi_file = os.path.join(folder_path, filename[:-4] + '.mid')
            txt_to_midi(txt_file, midi_file, find_lyrics_file(filename, lyrics_files))


if __name__ == '__main__':
    process_folder(MIDI_FOLDER, GECI_FOLDER)