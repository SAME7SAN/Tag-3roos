#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
مستخرج قاموس تاج العروس - بناء على اكتشاف العلامتين { }
المؤلف: فكرة الصديق العزيز - برمجة: مساعدك
يعمل على جميع أجزاء تاج العروس بصيغة HTML من المكتبة الشاملة
"""

from bs4 import BeautifulSoup
import re
import csv
import os
import glob

def extract_words_from_html(filepath):
    """يستخرج الكلمات حسب قاعدة { } من ملف واحد"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    soup = BeautifulSoup(content, 'html.parser')
    pages = soup.find_all('div', class_='PageText')
    if not pages:
        # لو لم يجد PageText يأخذ كل النص
        full_text = soup.get_text(separator=' ')
    else:
        full_text = "\n".join([p.get_text(separator=' ') for p in pages])

    # القاعدة الذهبية التي اكتشفتها أنت:
    # أي كلمة بعد { أو } هي كلمة معجمية
    pattern = re.compile(r'[{}]\s*([^\s{}،:؛.()\[\]<>ـ\n]+)')
    arabic_re = re.compile(r'[\u0621-\u064A]')

    matches = pattern.findall(full_text)
    cleaned = []
    for w in matches:
        w = w.strip('،:؛.()[]<>ـ"\'“”')
        w = re.sub(r'^[^؀-ۿ]+', '', w)
        w = re.sub(r'[^؀-ۿ]+$', '', w)
        if len(w) >= 2 and arabic_re.search(w):
            cleaned.append(w)
    return cleaned

def main():
    print("="*60)
    print("مستخرج قاموس تاج العروس - 40 جزء")
    print("بناء على قاعدة { } التي اكتشفها صديقنا المبدع")
    print("="*60)

    # ابحث عن كل ملفات htm في المجلد الحالي
    files = glob.glob("*.htm") + glob.glob("*.html") + glob.glob("*.HTM")
    files = sorted(files)
    
    if not files:
        print("لم أجد أي ملفات html/htm في هذا المجلد!")
        print("ضع هذا البرنامج في نفس المجلد الذي فيه أجزاء تاج العروس")
        return

    print(f"وجدت {len(files)} ملف: {files}\n")

    all_entries = []
    for filepath in files:
        part_name = os.path.basename(filepath)
        words = extract_words_from_html(filepath)
        unique_in_file = len(set(words))
        print(f"{part_name}: {len(words)} كلمة ({unique_in_file} فريدة)")
        for w in words:
            no_tash = re.sub(r'[\u064B-\u065F\u0670]', '', w)
            root_simple = re.sub(r'^[وكفبل]+', '', no_tash)
            all_entries.append((w, no_tash, root_simple, part_name))

    # حذف التكرار مع الاحتفاظ بأول ظهور
    seen = {}
    unique_list = []
    for w, no_tash, root_simple, part in all_entries:
        if w not in seen:
            seen[w] = part
            unique_list.append((w, no_tash, root_simple, part))

    print("\n" + "="*60)
    print(f"الإجمالي الخام: {len(all_entries)} كلمة")
    print(f"القاموس النهائي الفريد: {len(unique_list)} كلمة")
    print("="*60)

    # حفظ CSV كامل بالتشكيل
    out_full = 'taj_al_arous_COMPLETE.csv'
    with open(out_full, 'w', encoding='utf-8-sig', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['id','word','word_no_tashkeel','root_simple','first_seen_part'])
        for idx, (w, no_tash, root_simple, part) in enumerate(unique_list, 1):
            writer.writerow([idx, w, no_tash, root_simple, part])
    
    # حفظ CSV مبسط للبحث
    out_simple = 'taj_simple_for_search.csv'
    with open(out_simple, 'w', encoding='utf-8-sig', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['word_no_tashkeel'])
        for _, no_tash, _, _ in unique_list:
            writer.writerow([no_tash])

    print(f"\nتم الحفظ بنجاح:")
    print(f"1- {out_full} (كامل بالتشكيل)")
    print(f"2- {out_simple} (مبسط للبحث)")
    print("\nبارك الله في جهدك ونفع بك اللغة العربية!")

if __name__ == "__main__":
    main()