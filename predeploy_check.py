#!/usr/bin/env python3
"""部署前防呆：不得有舊公司名、個人姓名、LINE 連結、pdf 字樣；須有 GA4、三行廣告、維護署名與免責聲明；CNAME 正確。"""
import glob, os, sys
d = sys.argv[1] if len(sys.argv) > 1 else "."
errs = []
BAN = ["仁禾管理顧問", "劉靜渡", "line.me", "LINE 官方帳號", ".pdf", "PDF", "pdf", "——"]
for p in glob.glob(os.path.join(d, "**", "*"), recursive=True):
    if not os.path.isfile(p) or "/.git/" in p or os.path.basename(p).startswith(("shot_", "_")) or not p.endswith((".html", ".txt", ".xml", ".svg")):
        continue
    t = open(p, encoding="utf-8", errors="ignore").read()
    for b in BAN:
        if b in t:
            errs.append(f"{os.path.relpath(p, d)}: 含「{b}」")
    if "<\\/script>" in t:
        errs.append(f"{p}: script 結尾被跳脫")
    if p.endswith(".html"):
        if "G-7374EDFKBH" not in t: errs.append(f"{p}: 缺少 GA4")
        if '仁禾資訊管理<br><a href="mailto:tommyliu2009@gmail.com">tommyliu2009@gmail.com</a><br>Line 帳號: tommyliu2009' not in t: errs.append(f"{p}: 缺少三行廣告")
        if "維護：仁禾資訊管理" not in t: errs.append(f"{p}: 缺少維護署名")
        if "本網站僅供參考，非政府官方網站" not in t: errs.append(f"{p}: 缺少免責聲明")
        if 'rel="canonical" href="https://sme.subsidyking.tw/' not in t: errs.append(f"{p}: canonical 錯誤")
if open(os.path.join(d, "CNAME")).read().strip() != "sme.subsidyking.tw": errs.append("CNAME 錯誤")
if errs:
    print("\n".join(errs)); sys.exit(1)
print("部署前檢查通過")
