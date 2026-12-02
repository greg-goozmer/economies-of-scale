from pathlib import Path
import json,shutil
import pypdfium2 as pdf
from docx import Document
from docx.shared import Cm,Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

root=Path(__file__).resolve().parents[1]
out=Path.home()/'Desktop/Правки_ЛР5_ЛР6_РПЗ_02_12_2026'
work=root/'local_lab_artifacts/rpz_dec02'
pages=pdf.PdfDocument(work/'final.pdf')
proof={}
for i,pg in enumerate(pages):
 text=pg.get_textpage().get_text_range()
 if 'СОДЕРЖАНИЕ' in text and i<4:proof['structure']=i
 if '(1)' in text and 'где' in text:proof['calc']=i
 if '3.10' in text and 'Оформить' in text:proof['tasks_end']=i
 if '3.1' in text and 'Назначение' in text:proof['purpose_tasks']=i
for key,filename in [('structure','03_Разделы_РПЗ.png'),('calc','04_Расчёт_ГОСТ.png'),('purpose_tasks','05_Задачи_и_50_экономистов.png'),('tasks_end','06_Задачи_продолжение.png')]:
 pages[proof[key]].render(scale=1.5).to_pil().save(out/filename)
shutil.copy2(root/'frontend/docs/costs_usecases.png',out/'02_Прецеденты_экономисты_две_колонки.png')
im=pages[proof['purpose_tasks']].render(scale=1.5).to_pil()
im.crop((0,0,im.width,int(im.height*.48))).save(out/'07_ТЗ_50_экономистов.png')
shutil.copy2(work/'final.pdf',out/'РПЗ_Жеребенков_ИУ5-54Б_исправлено_02_12_2026.pdf')
shutil.copy2(root/'docs/costs_database.mdj',out/'costs_database.mdj')
shutil.copy2(root/'frontend/docs/costs_usecases.svg',out/'costs_usecases.svg')
shutil.copy2(work/'gost.pdf',out/'Требования_к_оформлению_по_ссылке_преподавателя.pdf')

doc=Document()
sec=doc.sections[0];sec.page_width=Cm(21);sec.page_height=Cm(29.7);sec.left_margin=Cm(2);sec.right_margin=Cm(2);sec.top_margin=Cm(1.5);sec.bottom_margin=Cm(1.5)
for name in ['Normal','Heading 1','Heading 2']:
 s=doc.styles[name];s.font.name='Times New Roman';s.font.size=Pt(14);s.font.color.rgb=None;s.paragraph_format.space_after=Pt(5)
doc.styles['Normal'].paragraph_format.line_spacing=1.15
entries=[
 ('1 ЛР5 — четыре страницы в README','Кратко описаны плитка, лента, вход/регистрация и добавление издержки. Исправление опубликовано в ветке react обоих репозиториев; ниже — реальный скриншот GitHub.','01_README_четыре_страницы.png',17),
 ('2 ЛР6 — прецеденты в две колонки','Действия расположены в две колонки. Участники названы по теме: «Экономист» и «Экономист (после входа)». Связи не проходят через чужие овалы; права действующего API сохранены.','02_Прецеденты_экономисты_две_колонки.png',17),
 ('3 РПЗ — названия и порядок разделов','РПЗ перестроено по структуре в GitHub преподавателя. Введение, заключение и список источников оформлены без номеров; основные разделы пронумерованы. Оглавление обновлено в Word.','03_Разделы_РПЗ.png',15.3),
 ('4 РПЗ — расчёт по правилам оформления','Сохранены 12 редактируемых формул. Указаны исходные данные для 50 экономистов, единицы и расшифровки обозначений после «где»; формулы по центру, номера справа. Расчёт: подраздел 3.2.','04_Расчёт_ГОСТ.png',15.3),
 ('5 ТЗ — форматирование задач','Десять задач оформлены автоматическим многоуровневым списком Word 3.1–3.10. В каждом пункте названы действия и технологии. Назначение изложено одним абзацем.','05_Задачи_и_50_экономистов.png',15.3),
 ('5 ТЗ — продолжение списка задач','Окончание списка подтверждает нумерацию 3.9 и 3.10 и состав задач по документации и двум репозиториям.','06_Задачи_продолжение.png',15.3),
 ('6 ТЗ — 50 экономистов и тема «Издержки»','В назначении указаны ровно 50 экономистов. То же число использовано во введении и расчёте; предметные поля — тип и код издержки.','07_ТЗ_50_экономистов.png',17),
]
for i,(title,text,image,width) in enumerate(entries):
 if i:doc.add_page_break()
 p=doc.add_paragraph(title,'Heading 1');p.paragraph_format.keep_with_next=True
 p=doc.add_paragraph(text);p.paragraph_format.keep_with_next=True
 p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.add_run().add_picture(str(out/image),width=Cm(width))
footer=sec.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)
doc.save(out/'Исправления_ЛР5_ЛР6_РПЗ_со_скриншотами.docx')
(out/'Основания_и_что_исправлено.txt').write_text('''Основания (проверены 02.12.2026):
1. Структура РПЗ: https://github.com/iu5git/Web#структура-рпз
2. Оформление: https://drive.google.com/file/d/1bmQMZeqCY9WmmqQviDvA0rju7a1RgMh_/view
   Стр. 1: A4, TNR 14, поля 3/1/2/2 см, интервал 1,5, абзац 1,25 см.
   Стр. 2: структурные элементы без номеров; разделы с новой страницы; точка после номера не ставится.
   Стр. 3: формулы отдельно, пустая строка сверху/снизу, исходные данные, единицы, «где» без двоеточия, расшифровки с новой строки; номер справа.
   Стр. 4–5: таблицы, повторение шапок, подписи и ссылки на рисунки.
3. Образец Бромберга: https://github.com/iu5git/Web/blob/main/reports/РПЗ%20Бромберг%20ИУ5-54Б.docx
   Использован как образец автоматического многоуровневого списка задач; состав и технологии взяты из собственного проекта.

Коротко для преподавателя:
Добавил в README описание четырёх страниц. Перестроил прецеденты в две колонки и заменил общие роли на экономистов. Привёл названия и порядок разделов РПЗ к требованиям курса. Оформил расчёт для 50 экономистов по указанным правилам: исходные данные, редактируемые формулы, единицы и расшифровки. Назначение ТЗ оставил одним абзацем. Задачи оформил автоматическим списком 3.1–3.10 с технологиями. Подготовил подтверждающие скриншоты.

РПЗ: Введение → Предметная область → Архитектура → Алгоритмы → Описание интерфейса → Заключение → Список использованных источников → Приложение А (ТЗ) → Приложение Б (методы).
В README преподавателя в двух приложениях повторяется буква А; в документе использованы последовательные А и Б.
''',encoding='utf-8-sig')
print(out)
