# ساعت آلمانی برای فارسی‌زبان‌ها

فارسی می‌گوید «دو و نیم»؛ یعنی نیم‌ساعت از دو گذشته. آلمانی برعکس
می‌گوید: **halb drei** یعنی نیم‌ساعت مانده به سه — یعنی **۲:۳۰، نه ۳:۳۰**.
همین یک وارونگی، کنار Viertel vor/nach و fünf vor halb و ein Uhr و
um drei Uhr، جایی است که زبان‌آموز فارسی‌زبان (و ایجنتی که از حافظه جواب
می‌دهد) اشتباه می‌کند.

این پروژه ساعت آلمانی را قطعی می‌کند: یک اسکیل ایجنت + موتور پایتون
بدون هیچ وابستگی که ساعت را می‌گوید، می‌خواند، متن زبان‌آموز را چک
می‌کند (DTM-01 تا DTM-10) و تمرین و کارت آنکی می‌سازد — همهٔ توضیح‌ها
به فارسی.

```bash
python3 skills/deutsch-time-fa/scripts/deutsch_time_fa.py say 14:30
python3 skills/deutsch-time-fa/scripts/deutsch_time_fa.py parse halb drei
python3 skills/deutsch-time-fa/scripts/deutsch_time_fa.py explain 3:25
python3 skills/deutsch-time-fa/scripts/deutsch_time_fa.py quiz --seed 7
```

نصب در Claude Code و Claude.ai و Cursor در [README.md](README.md) آمده است.
تست‌ها: `python3 -m unittest discover -s tests` — ۲۶ تست، شامل
رفت‌وبرگشت کامل هر ۱۴۴۰ دقیقهٔ روز در هر دو سبک رسمی و محاوره‌ای.

مجوز MIT — محمد عباسی.
