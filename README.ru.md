# Sava ReelKit — локальная сборка Reels

Проект для монтажа вертикальных видео из собственных кадров и готовых ИИ-клипов.
Вход: JSON со сценами, временными метками, репликами и (необязательно) локальной
озвучкой. Выход: MP4 9:16, SRT, обложка, HTML/CSV-раскадровка, контроль качества.

**Версия 0.1.0, ранний прототип.** Python 3.10+, FFmpeg/ffprobe; без API-ключа, без
GPU и без отправки файлов во внешние сервисы.

```bash
python3 examples/make_demo.py
python3 reelkit.py validate examples/project.json
python3 reelkit.py render examples/project.json --out demo
python3 reelkit.py qa demo/reel.mp4
```

Файлы в demo: reel.mp4, cover.jpg, captions.srt, storyboard.html, storyboard.csv,
frames/, qa.json. Пример синтетический, без живых людей и личных данных.
Для нового монтажа задавай свои клипы в project.json (см. английский README).
Рендер не публикует материал и не генерирует новые лица или движения.

Список 24 сторонних инструментов: docs/ecosystem.md. Это каталог кандидатов,
а не утверждение, что все они установлены. Подключать отдельно после проверки
лицензии, совместимости, разрешений и расходов.
