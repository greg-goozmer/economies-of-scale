from pathlib import Path
from copy import deepcopy
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

root=Path(__file__).resolve().parents[1]
out=Path.home()/'Desktop/ЛР7_Масштаб'
out.mkdir(exist_ok=True)
source=Path.home()/'Desktop/Учеба(5 сем)/РИП/РПЗ_Жеребенков_ИУ5-54Б_с_диаграммой_прецедентов.docx'
doc=Document(source)
heading=next(p for p in doc.paragraphs if p.text.startswith('5.') and 'Расч' in p.text)
new=deepcopy(heading._p)
heading._p.addprevious(new)
from docx.text.paragraph import Paragraph
title=Paragraph(new,heading._parent)
for run in title.runs:run.text=''
title.add_run('5. Диаграмма развертывания').font.name='Times New Roman'
pic=heading.insert_paragraph_before()
pic.alignment=WD_ALIGN_PARAGRAPH.CENTER
pic.add_run().add_picture(str(root/'docs/costs_deployment.png'),width=Inches(6.0))
caption=heading.insert_paragraph_before('Рисунок 5 – Диаграмма развертывания приложения «Масштаб»')
caption.alignment=WD_ALIGN_PARAGRAPH.CENTER
for r in caption.runs:r.font.name='Times New Roman';r.font.size=Pt(14)
text=heading.insert_paragraph_before('Приложение «Масштаб» развёрнуто в двух режимах. GitHub Pages предоставляет статическую PWA с демонстрационными издержками. Для работы с реальными данными клиент телефона обращается по HTTPS к Node.js на ноутбуке, который проксирует домены /api к FastAPI и /s3 к MinIO. PostgreSQL хранит пользователей, издержки и лайки; Redis хранит серверные сессии. Сертификат содержит IP-адрес ноутбука в SAN; клиенту требуется доверие локальному центру сертификации.')
text.paragraph_format.first_line_indent=Inches(.49)
for r in text.runs:r.font.name='Times New Roman';r.font.size=Pt(14)
for r in heading.runs:r.text=r.text.replace('5.','6.',1)
doc.save(out/'РПЗ_Жеребенков_ИУ5-54Б_ЛР7.docx')
(out/'ЛР7_инструкция.txt').write_text((root/'frontend/docs/lab7_show.md').read_text(encoding='utf-8'),encoding='utf-8-sig')
import shutil
for filename in ['costs_deployment.png','costs_deployment.svg','costs_database.mdj']:
 shutil.copy2(root/'docs'/filename,out/filename)
shutil.copy2(root/'frontend/.certs/costs-root-ca.cer',out/'costs-root-ca.cer')
print(out)
