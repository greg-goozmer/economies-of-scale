"""Teacher-ordered RPZ; retain original cover, diagrams, editable math and API appendix."""
from pathlib import Path
from copy import deepcopy
import re, json
from docx import Document
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph

ROOT=Path(__file__).resolve().parents[1]
OUT=Path.home()/'Desktop/Правки_ЛР5_ЛР6_РПЗ_02_12_2026'
OUT.mkdir(exist_ok=True)
doc=Document(Path.home()/'Desktop/ЛР7_Масштаб/РПЗ_Жеребенков_ИУ5-54Б_ЛР7.docx')
old=list(doc.paragraphs)
diagrams={k:deepcopy(old[i]._p) for k,i in [('er',19),('classes',22),('sequence',25),('deployment',31)]}
maths=[deepcopy(p._p.xpath('.//m:oMath')[0]) for p in old if p._p.xpath('.//m:oMath')]
assert len(maths)==12
anchor=next(p._p for p in old if p.text.startswith('ПРИЛОЖЕНИЕ А'))
body=doc._element.body
start=old[18]._p
removing=False
for el in list(body):
 if el is start:removing=True
 if el is anchor:break
 if removing:body.remove(el)

for style in ['Normal','Heading 1','Heading 2','Heading 3','Caption']:
 if style not in doc.styles:doc.styles.add_style(style,1)
 s=doc.styles[style];s.font.name='Times New Roman';s.font.size=Pt(14);s.font.color.rgb=None
 s.paragraph_format.space_before=Pt(0);s.paragraph_format.space_after=Pt(0);s.paragraph_format.line_spacing=1.5
 s.paragraph_format.first_line_indent=Cm(1.25)
for sty in ['Heading 1','Heading 2','Heading 3']:
 s=doc.styles[sty];s.font.bold=True;s.paragraph_format.keep_with_next=True;s.paragraph_format.first_line_indent=0;s.paragraph_format.space_before=Pt(14);s.paragraph_format.space_after=Pt(21)
 s.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.LEFT
doc.styles['Heading 1'].paragraph_format.page_break_before=True
settings=doc.settings.element
hyph=OxmlElement('w:autoHyphenation');hyph.set(qn('w:val'),'true');settings.append(hyph)
for i,sec in enumerate(doc.sections):
 if sec.page_width>sec.page_height:
  sec.left_margin=Cm(2);sec.right_margin=Cm(2);sec.top_margin=Cm(3);sec.bottom_margin=Cm(1)
 else:sec.left_margin=Cm(3);sec.right_margin=Cm(1);sec.top_margin=Cm(2);sec.bottom_margin=Cm(2)
 sec.header_distance=Cm(1.25);sec.footer_distance=Cm(1.25)
 sec.different_first_page_header_footer=(i==0)
 for p in sec.header.paragraphs:p.clear()
 for p in sec.footer.paragraphs:
  p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.first_line_indent=0;p.paragraph_format.line_spacing=1
  for r in p.runs:r.font.name='Times New Roman';r.font.size=Pt(14)

def fmt(p,heading=False):
 f=p.paragraph_format;f.space_before=Pt(0);f.space_after=Pt(0);f.line_spacing=1.5;f.first_line_indent=Cm(1.25);f.left_indent=0;f.right_indent=0
 p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
 for r in p.runs:r.font.name='Times New Roman';r.font.size=Pt(14)
 return p
def add(text='',style=None):
 p=doc.add_paragraph(text.replace('`',''),style);anchor.addprevious(p._p)
 if not style:fmt(p)
 return p
def h(text,struct=False,sub=False):
 p=add(text,'Heading 2' if sub else 'Heading 1')
 if struct:p.alignment=WD_ALIGN_PARAGRAPH.CENTER
 p.paragraph_format.first_line_indent=0
 return p
def paras(text):
 for t in text.strip().split('\n\n'):add(t.strip())
def figure(key,number,title,width=16.5):
 if key in ['usecases','deployment']:
  p=add();p.add_run().add_picture(str(ROOT/'frontend/docs'/('costs_usecases.png' if key=='usecases' else 'costs_deployment.png')),width=Cm(width if key=='usecases' else min(width,14.4)))
 else:
  element=deepcopy(diagrams[key]);anchor.addprevious(element);p=Paragraph(element,doc._body)
  for shape in element.xpath('.//wp:extent'):
   oldx=int(shape.get('cx'));oldy=int(shape.get('cy'));newx=int(Cm(width));newy=int(oldy*newx/oldx);shape.set('cx',str(newx));shape.set('cy',str(newy))
   for sz in element.xpath('.//a:xfrm/a:ext'):sz.set('cx',str(newx));sz.set('cy',str(newy))
 p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.first_line_indent=0;p.paragraph_format.line_spacing=1;p.paragraph_format.keep_with_next=True
 cap=add(f'Рисунок {number} – {title}');cap.alignment=WD_ALIGN_PARAGRAPH.CENTER;cap.paragraph_format.first_line_indent=0;cap.paragraph_format.line_spacing=1;cap.paragraph_format.space_after=Pt(14)
def table(title,headers,rows,widths):
 p=add(title);p.paragraph_format.first_line_indent=0;p.paragraph_format.keep_with_next=True
 t=doc.add_table(rows=1,cols=len(headers));anchor.addprevious(t._tbl);t.style='Table Grid';t.autofit=False
 for c,w in zip(t.columns,widths):c.width=Cm(w)
 for c,text in zip(t.rows[0].cells,headers):c.text=text
 rep=OxmlElement('w:tblHeader');t.rows[0]._tr.get_or_add_trPr().append(rep)
 for row in rows:
  for c,text in zip(t.add_row().cells,row):c.text=str(text)
 for row in t.rows:
  row.height=Cm(.8)
  for c,w in zip(row.cells,widths):
   c.width=Cm(w)
   for p in c.paragraphs:
    p.alignment=WD_ALIGN_PARAGRAPH.LEFT;p.paragraph_format.first_line_indent=0;p.paragraph_format.line_spacing=1;p.paragraph_format.space_after=Pt(3)
    for r in p.runs:r.font.name='Times New Roman';r.font.size=Pt(12)
 return t

tasks=[
 'Разработать базовый дизайн и три страницы серверного интерфейса для издержек (Figma, HTML, CSS, FastAPI).',
 'Создать базу пользователей, издержек и лайков и подключить её к приложению (PostgreSQL, SQLAlchemy, Alembic).',
 'Разработать REST API издержек и загрузку изображений и видео (FastAPI, OpenAPI, MinIO).',
 'Реализовать регистрацию, аутентификацию и разграничение доступа экономистов (cookie-сессии, Redis, FastAPI).',
 'Разработать базовое приложение просмотра издержек (React, TypeScript, React-Bootstrap, Vite).',
 'Реализовать формы входа и добавления, фильтрацию, публикацию, удаление и лайки (Redux Toolkit, redux-thunk, Axios, генерация клиента из OpenAPI).',
 'Добавить адаптивную вёрстку, PWA и доступ к API ноутбука по HTTPS (CSS Grid, media queries, service worker, Node.js reverse proxy).',
 'Развернуть демонстрационную версию с локальными данными (GitHub Pages, HTTPS).',
 'Подготовить РПЗ, ТЗ, описание методов API и диаграммы системы (Microsoft Word, StarUML).',
 'Оформить два репозитория и отдельные ветки лабораторных работ (Git, GitHub, README).']

h('СОДЕРЖАНИЕ',True)
doc.paragraphs[-1:]  # content is inserted before the retained appendices
content_heading=Paragraph(anchor.getprevious(),doc._body)
content_heading.style=doc.styles['Normal'];content_heading.alignment=WD_ALIGN_PARAGRAPH.CENTER
content_heading.paragraph_format.page_break_before=True;content_heading.paragraph_format.first_line_indent=0
content_heading.paragraph_format.space_after=Pt(21)
for r in content_heading.runs:r.bold=True
p=add();p.paragraph_format.first_line_indent=0
f=OxmlElement('w:fldSimple');f.set(qn('w:instr'),'TOC \\o "1-2" \\h \\z \\u');p._p.append(f)
h('ВВЕДЕНИЕ',True)
paras('''По состоянию на 2 декабря 2026 г. учебный проект «Масштаб» охватывает каталог издержек, их публикацию и совместный просмотр. Расчётный контингент составляет 50 экономистов; при двух карточках за рабочий день каждый формирует общий поток 100 издержек в день. За пять лет при 250 рабочих днях в году это 125 000 карточек. Эти величины заданы как проектные допущения, а не как сведения о фактическом штате конкретной компании.

Цель работы — разработать систему ведения карточек издержек предприятия с веб-сервисом, базой данных и адаптивным веб-приложением. Назначение системы — предоставить 50 экономистам единое пространство для описания, классификации, публикации и просмотра издержек с изображениями и короткими видео. Приложение хранит код и тип издержки и поддерживает совместный просмотр материалов; бухгалтерские проводки, суммы платежей и расчёт прибыли в реализованный объём не входят.

К нефункциональным требованиям относятся сохранение связности данных, запрет изменения чужих карточек, отзыв серверной сессии при выходе, работа каталога и ленты с демонстрационными данными при недоступности API для экономиста без входа, адаптивность интерфейса и передача запросов через HTTPS. Для достижения цели выполнены следующие задачи.''')
for i,t in enumerate(tasks,1):
 p=add(t);p._p.set('data-introtask',str(i))

h('1 Предметная область')
paras('''Предметный пример — ведение сведений об издержках в планово-экономическом подразделении ресторанной сети «Кофемания». Основанием выбора служит опубликованный ABBYY кейс 2013 года: в нём описаны счета и договоры поставщиков, проверка извлечённых данных ответственными сотрудниками и передача материалов в электронное хранилище [1]. Это пример хозяйственного контекста, а не утверждение о внедрении «Масштаба» в данной компании. Численность 50 экономистов и их действия ниже относятся к учебной модели подразделения; опубликованный кейс не подтверждает такую численность.

Пользователь приложения — экономист предприятия. В модели рабочего процесса экономист подразделения описывает расходуемые ресурсы, экономист по планированию просматривает классифицированные статьи, а экономист по анализу затрат сопоставляет материалы по коду издержки. Эти наименования задают профессиональный контекст, но не создают дополнительных технических привилегий. Каждый экономист после входа получает одинаковые права на создание собственных материалов. До входа ему доступны только опубликованный каталог и лента. Отдельные роли администратора, модератора или руководителя с расширенными полномочиями в текущем API отсутствуют.

Издержка в приложении представлена карточкой: названием, кратким описанием, типом, кодом, изображением и видеороликом. Постоянные издержки (fixed costs) в пределах выбранного периода и диапазона деятельности не меняются вместе с выпуском; переменные издержки (variable costs) зависят от объёма деятельности [2]. В учебном наборе аренда кофемашины служит примером постоянной статьи, а кофейное зерно и молоко — переменных. Принятая классификация иллюстрирует назначение полей и не заменяет утверждённую учётную политику организации. Код cost_code — целочисленный классификационный признак, а не цена; фильтр задаёт включительный диапазон таких кодов.

Экономист начинает работу с просмотра плитки и уточняет нужные статьи полями «От» и «До». Открытие карточки переводит его в ленту с видео, описанием и параметрами. Для публикации экономист входит по имени и паролю. Затем задаёт название и два медиафайла, создаёт черновик, указывает описание, тип и код и публикует материал. Незавершённый черновик сохраняется на сервере и повторно открывается его автором. На одного экономиста допускается только один черновик; опубликованная карточка не переводится обратно в черновик. Удаление выполняется логически: запись остаётся в базе, но исключается из выдачи.

Связь экономиста с опубликованной карточкой дополнительно выражается лайком. Один пользователь может поставить не более одного лайка одной издержке и впоследствии отменить его. Лайк отражает интерес к материалу; он не означает согласование финансового документа. Авторизация на сервере проверяет владельца карточки при публикации и удалении. Скрытие кнопок в интерфейсе служит удобству пользователя и не заменяет проверку прав в API.

Границы системы ограничены публикацией и просмотром материалов об издержках. Она не исполняет платежи, не загружает реальные бухгалтерские документы из систем предприятия и не обеспечивает автоматическое распознавание счетов, описанное в исходном кейсе. Данные демонстрационного каталога обезличены. Основные участники и действия показаны на рисунке 1: слева размещены базовые действия экономиста, справа — действия после входа. Линия обобщения показывает наследование возможностей просмотра авторизованным экономистом. Матрица доступа и состав страниц закреплены в техническом задании приложения А.''')
figure('usecases',1,'Диаграмма прецедентов экономистов',17)

h('2 Архитектура')
paras('''Система разделена на клиентское React-приложение, обратный прокси Node.js, веб-сервис FastAPI и три хранилища. На рисунке 2 показаны два сценария развертывания. GitHub Pages публикует только статические файлы и демонстрационные объекты. Полный интерфейс с телефона обращается по HTTPS к IP-адресу ноутбука на порту 3443; прокси передаёт /api к FastAPI и /s3 к MinIO. Сертификат содержит IP-адрес в SAN. Внутренние API и хранилища доступны приложению на loopback-интерфейсе ноутбука.

Клиент содержит четыре страницы, общие компоненты карточек, фильтр, навигацию и Redux-хранилище. React обеспечивает отображение компонентов [3], Redux Toolkit хранит состояние экономиста, фильтры, список, ленту и черновик [4], Axios выполняет HTTP-запросы [5]. Методы домена издержек вызываются через сгенерированный по OpenAPI клиент в createAsyncThunk. Вход и выход выполняются обычным Axios с последующим изменением состояния Redux. Такая граница сохраняет реализацию требований лабораторных работ и не вводит Context или отдельную неподтверждённую ролевую модель.

FastAPI разделяет домены /api/users и /api/costs и проверяет входные данные схемами [6]. При создании карточки сервер принимает название, изображение и видео, назначает владельца, статус и дату. При публикации принимает описание, тип и код. PostgreSQL хранит связи пользователей, издержек и лайков; схема и ограничения представлены на рисунке 3. Типы данных соответствуют моделям SQLAlchemy и PostgreSQL [7]. Структура классов и страниц показана на рисунке 4. Назначение и поля таблиц приведены в таблицах 1–3.

Redis хранит идентификатор экономиста по хешу случайного токена сессии с ограниченным сроком действия. Cookie HttpOnly передаётся браузером автоматически. MinIO хранит изображения и видео отдельно от PostgreSQL; в costs записываются URL объектов. Уникальность пары пользователь–издержка исключает повторный лайк. Частичный уникальный индекс ограничивает число черновиков одного пользователя. Каскадное удаление не применяется; опубликованные материалы скрываются изменением статуса. Полное описание методов и типов данных приведено в приложении Б.''')
figure('deployment',2,'Диаграмма развертывания приложения «Масштаб»',17)
figure('er',3,'ER-диаграмма базы данных',17)
figure('classes',4,'Структура бэкенда и фронтенда',15)
table('Таблица 1 – Пользователи users',['Поле и тип','Назначение'],[
 ('user_id INTEGER PK','Идентификатор экономиста'),('user_name VARCHAR(50) UNIQUE','Имя учётной записи'),('user_password_hash VARCHAR(255)','Хеш пароля с солью')],[8,9])
table('Таблица 2 – Издержки costs',['Поле и тип','Назначение'],[
 ('cost_id INTEGER PK','Идентификатор издержки'),('cost_name VARCHAR(100)','Название'),('cost_description VARCHAR(500)','Описание, может отсутствовать у черновика'),('cost_status VARCHAR(10)','draft, published или deleted'),('cost_image_url VARCHAR(500)','URL изображения в MinIO'),('cost_video_url VARCHAR(500)','URL видеоролика в MinIO'),('cost_behavior VARCHAR(16)','fixed или variable'),('cost_code INTEGER','Неотрицательный код издержки'),('cost_created_at TIMESTAMPTZ','Дата создания'),('cost_creator_id INTEGER FK','Автор-экономист, ссылка на users'),('cost_formed_at TIMESTAMPTZ','Дата публикации')],[8,9])
table('Таблица 3 – Лайки cost_likes',['Поле и тип','Назначение'],[('cost_like_id INTEGER PK','Идентификатор связи'),('user_id INTEGER FK','Экономист, ссылка на users'),('cost_id INTEGER FK','Издержка, ссылка на costs'),('UNIQUE(user_id, cost_id)','Не более одного лайка пары')],[8,9])

h('3 Алгоритмы')
h('3.1 Обработка запросов экономиста',sub=True)
paras('''Последовательность основного сценария показана на рисунке 5. Экономист выполняет вход, получает список с фильтром, создаёт черновик с файлами, запрашивает сохранённые поля, публикует карточку, открывает ленту, переходит к следующей карточке и ставит лайк. В принятой модели это восемь HTTP-запросов на одну публикацию с просмотром. Регистрация, выход, повторные просмотры и отмена лайка в этот базовый сценарий нагрузки не включены; для них предусмотрен инженерный запас.

При проверке cookie сервер находит сессию в Redis и определяет экономиста. Отсутствие сессии запрещает изменение карточек. Получение каталога включает только опубликованные записи и применяет нижнюю и верхнюю границы кода. Публикация изменяет собственный черновик на опубликованную карточку; удаление устанавливает deleted. Во время запроса интерфейс блокирует кнопки и показывает индикатор. Идентификаторы запросов Redux защищают список и ленту от запоздалого ответа предыдущего запроса.

Если API недоступен, только экономист без входа получает демонстрационные карточки. Ошибки заполнения и доступа не маскируются mock-данными. После обновления страницы состояние Redux пересоздаётся без пользователя; cookie может сохраниться, но для интерфейса экономиста требуется повторный вход. Выход отзывает серверную сессию и сбрасывает фильтр.''')
figure('sequence',5,'Последовательность HTTP-запросов',13.5)
h('3.2 Расчёт аппаратных требований для 50 экономистов',sub=True)
add('Исходные данные: 50 экономистов, 2 карточки на одного экономиста за рабочий день, 8 часов работы, 250 рабочих дней в году, срок хранения 5 лет. Это расчётная модель, а не результат нагрузочного испытания. Проектная оценка размеров полей приведена в таблице 4; для строк UTF-8 принят запас до 4 байт на символ, для сгенерированных URL — латиница.')
table('Таблица 4 – Оценка объёма одной записи',['Объект','Состав','Объём, байт'],[
 ('costs','3 INTEGER: 12; 2 даты: 16; название: 400; описание: 2000; статус: 10; 2 URL: 1000; тип: 16','3454'),
 ('cost_likes','3 INTEGER по 4 байта','12'),('users','INTEGER: 4; имя UTF-8: 200; хеш ASCII: 255','459'),('S3 на карточку','Фото 2 МиБ, видео 8 МиБ, метаданные 2 × 1024 байта','10 487 808')],[2.5,12,2.5])
calculations=[
 ('Число карточек за день определяется числом экономистов и их дневной активностью.', 'где N_day — число новых карточек за рабочий день, карточек/день; 50 — число экономистов; 2 — число карточек на одного экономиста в день.'),
 ('В базовом сценарии 8 запросов на карточку и 8 рабочих часов в день; в каждом часе 3600 секунд.', 'где RPS — среднее число запросов в секунду; 100 — карточек в день; 8 в числителе — запросов на карточку; 8 в знаменателе — рабочих часов в день.'),
 ('Для оценки принимаются 20 запросов/с на ядро и коэффициент запаса 1,5. Производительность является допущением; совместное размещение API и хранилищ требует минимум 2 ядер.', 'где N_cores — расчётное число ядер; 0,0278 — средняя нагрузка, запросов/с; 1,5 — коэффициент запаса; 20 — принятая производительность ядра, запросов/с.'),
 ('На каждое из принятых двух ядер выделяется 4 ГБ оперативной памяти.', 'где RAM — объём оперативной памяти, ГБ; 4 — память на одно ядро, ГБ; 2 — принятое число ядер.'),
 ('Размер записи издержки оценивается по типам полей и максимальным проектным длинам из таблицы 4.', 'где S_costs — объём полезных полей одной издержки, байт; слагаемые последовательно учитывают целые числа, даты, название, описание, статус, URL и тип.'),
 ('Одна связь лайка содержит первичный ключ и два внешних ключа типа INTEGER по 4 байта.', 'где S_likes — объём полезных полей одной связи, байт; 4 — байт на INTEGER; 3 — число полей.'),
 ('На карточку приняты фото 2 МиБ, видео 8 МиБ и по 1024 байта метаданных на каждый из двух объектов.', 'где S_S3 — объём объектов одной карточки, байт; 1024² — число байтов в МиБ; 2 в последнем слагаемом — число объектов.'),
 ('При 100 новых карточках в день и 250 рабочих днях определяется годовое пополнение.', 'где N_year — число карточек за год; 100 — карточек в день; 250 — рабочих дней в году.'),
 ('Принимается 6 лайков на карточку и коэффициент 2 на служебные данные и индексы PostgreSQL. Один ГиБ равен 1024³ байтам.', 'где DB_year — годовой прирост PostgreSQL, ГиБ/год; 25 000 — карточек в год; 3454 — байт на издержку; 6 × 12 — байт на её лайки; 2 — коэффициент запаса.'),
 ('Годовой прирост объектов MinIO определяется 25 000 карточками и объёмом объектов одной карточки. Один ТиБ равен 1024⁴ байтам.', 'где S3_year — годовой прирост MinIO, ТиБ/год; 10 487 808 — байт на фото, видео и метаданные одной карточки.'),
 ('Для PostgreSQL учитываются 5 лет, 50 записей экономистов по 459 байт и резерв 10 ГиБ для БД и серверных сессий.', 'где Disk_DB — объём для PostgreSQL и резерва, ГиБ; 5 — лет хранения; 0,1642 — ГиБ/год; 50 — экономистов; 459 — байт на учётную запись; 10 — резерв, ГиБ.'),
 ('Для S3 учитываются 5 лет хранения при годовом приросте 0,2385 ТиБ. Логическое удаление не освобождает объекты автоматически.', 'где Disk_S3 — объём для MinIO, ТиБ; 5 — лет хранения; 0,2385 — годовой прирост, ТиБ/год.'),
]
for i,((before,after),math) in enumerate(zip(calculations,maths),1):
 p=add(before);p.paragraph_format.keep_with_next=True
 p=add();pf=p.paragraph_format;pf.first_line_indent=0;pf.line_spacing=1;pf.space_before=Pt(14);pf.space_after=Pt(14);pf.keep_with_next=True
 pf.tab_stops.add_tab_stop(Cm(8.5),WD_TAB_ALIGNMENT.CENTER);pf.tab_stops.add_tab_stop(Cm(17),WD_TAB_ALIGNMENT.RIGHT)
 p.add_run('\t');p._p.append(math);p.add_run(f'\t({i})')
 for j,definition in enumerate(after.split('; ')):
  p=add(definition + (';' if j<len(after.split('; '))-1 else ''))
  p.paragraph_format.first_line_indent=0
  p.paragraph_format.keep_with_next=j<len(after.split('; '))-1
  value=p.text;p.clear();pos=0
  for match in re.finditer(r'([A-Za-z]+)_([A-Za-z]+)',value):
   p.add_run(value[pos:match.start()]);r=p.add_run(match[1]);r.italic=True;r=p.add_run(match[2]);r.font.subscript=True;pos=match.end()
  p.add_run(value[pos:])
  if j:p.paragraph_format.left_indent=Cm(1.0)
add('Итоговая конфигурация: не менее 2 ядер, 8 ГБ оперативной памяти и SSD 2 ТБ. Это покрывает оценку 1,19 ТиБ медиа и 10,82 ГиБ БД с резервом; резервные копии размещаются отдельно. Средняя нагрузка не описывает одновременный пик 50 экономистов, поэтому перед промышленным внедрением требуется нагрузочная проверка. В техническом задании приложения А сохранены эти расчётные значения.')

h('4 Описание интерфейса')
paras('''Интерфейс содержит четыре страницы, объединённые нижней панелью «Лента», «Добавление», «Плитка», «Вход/Выход». Для экономиста без входа доступны просмотр и форма аутентификации. После входа активируются добавление, лайки и удаление собственных карточек. Каталог использует две колонки на телефоне, три на планшете и четыре на широком экране. Вводимые поля и кнопки сохраняют доступность при изменении ширины; нижнее меню остаётся в области приложения.

Плитка `/costs` предназначена для поиска опубликованных издержек. Каждая карточка содержит изображение, название, код и число лайков. Поля «От» и «До» принимают целые неотрицательные коды; пустая граница не ограничивает выборку. Два ползунка изменяют те же значения в диапазоне 20–44. Кнопка «Применить» отправляет фильтр в API, а «Сбросить» очищает его. До применения список остаётся прежним. Неверный диапазон блокирует применение; пустая выборка отображается сообщением. Нажатие карточки открывает её в ленте.

Лента `/costs/feed/:costId` показывает видео без звука с автоматическим повторением. Поверх видео расположены название, описание и параметры издержки. Кнопка «Ещё» раскрывает описание; «Параметры» показывает тип и код. «Далее» получает следующую карточку с сервера. После входа экономист может поставить или отменить лайк. Возврат через «Плитка» сохраняет введённые и применённые границы Redux; полная перезагрузка создаёт состояние заново.

Страница `/costs/login` объединяет вход и регистрацию. Экономист вводит имя учётной записи и пароль, выбирает «Войти» либо переключает форму на создание учётной записи. После успешной регистрации выполняется вход с теми же данными. Ошибка сервера отображается рядом с формой. После успешной аутентификации нижнее меню показывает «Выход»; это действие отзывает cookie-сессию и очищает фильтр.

Страница `/costs/draft` доступна после входа. На первом шаге экономист указывает название, изображение и видео; кнопка «Далее» создаёт черновик и загружает файлы. На втором шаге задаёт описание, тип и код и нажимает «Опубликовать». Сохранённый черновик восстанавливается после повторного открытия. Публикация открывает каталог. Удалить можно только свою карточку, и сервер повторно проверяет владельца.

В демо GitHub Pages страницы просмотра работают с локальными объектами и медиа, а операции записи отключены. Manifest и service worker позволяют установить PWA и повторно открыть закешированные материалы без сети. Такой режим предназначен для демонстрации интерфейса; для работы с настоящими данными используется HTTPS-прокси ноутбука. Перечень полей, действий и вызываемых методов закреплён в приложении А, а полные входные и выходные данные API — в приложении Б.''')
h('ЗАКЛЮЧЕНИЕ',True)
paras('''Разработана система «Масштаб» для ведения сведений об издержках предприятия. Выполнены проектирование интерфейса и БД, REST API, cookie-аутентификация с Redis, разделение прав экономистов, загрузка медиа в MinIO, четыре страницы React, хранение фильтров в Redux Toolkit и обращение к API через Axios. Добавлены адаптивность, PWA, демонстрация GitHub Pages и HTTPS-прокси для локальной сети. Подготовлены ТЗ, таблица методов и пять диаграмм в едином проекте StarUML.

Расчёт выполнен для 50 экономистов и пятилетнего хранения: приняты 2 ядра, 8 ГБ ОП и SSD 2 ТБ с отдельным резервным копированием. Проверены unit-тесты и браузерные сценарии публикации, лайков, удаления, фильтрации и автономного просмотра. Фактическое промышленное внедрение и отдельное нативное приложение не заявляются.

Демонстрация: https://greg-goozmer.github.io/economies-of-scale-frontend/ . Бэкенд: https://github.com/greg-goozmer/economies-of-scale . Фронтенд: https://github.com/greg-goozmer/economies-of-scale-frontend . Актуальные исправления находятся в ветке codex/costs-pwa обоих репозиториев.''')
h('СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ',True)
sources=[
 ('ABBYY. Сеть ресторанов «Кофемания»: история успеха. 2013','https://static2.abbyy.com/abbyycommedia/8403/kofemania.pdf'),
 ('OpenStax. Principles of Accounting, Volume 2: Managerial Accounting. Раздел 2.2 Cost Behavior Patterns','https://openstax.org/books/principles-managerial-accounting/pages/2-2-identify-and-apply-basic-cost-behavior-patterns'),
 ('React. Quick Start','https://react.dev/learn'),('Redux Toolkit. Getting Started','https://redux-toolkit.js.org/introduction/getting-started'),('Axios. Introduction','https://axios-http.com/docs/intro'),('FastAPI. Документация','https://fastapi.tiangolo.com/'),('PostgreSQL 15. Data Types','https://www.postgresql.org/docs/15/datatype.html')]
for i,(title,url) in enumerate(sources,1):
 p=add(f'{i}. {title} [Электронный ресурс]. URL: {url} (дата обращения: 02.12.2026).');p.paragraph_format.first_line_indent=0

# Appendix A: precise professional wording and Word-native 3.1–3.10 numbering.
for p in doc.paragraphs:
 if p._p is anchor:break
appendix=False
for p in list(doc.paragraphs):
 if p._p is anchor:appendix=True
 if not appendix:continue
 if p.text.startswith('3.') and 'Задачи' in p.text:
  tasks_heading=p
 if re.match(r'^3\.(?:[1-9]|10)\.',p.text):
  i=int(re.match(r'^3\.(\d+)\.',p.text)[1])-1;p.clear();p.add_run(tasks[i]);fmt(p)
  p._p.set('data-task',str(i))
 if p.text.startswith('2.') and 'Назначение' in p.text:purpose_next=True
 elif 'Система предназначена для' in p.text:
  p.clear();p.add_run('Система предназначена для ведения и просмотра сведений об издержках предприятия и рассчитана на 50 экономистов. Экономист просматривает опубликованные карточки и фильтрует их по коду; после входа создаёт черновик с изображением и видео, указывает описание, тип и код, публикует материал, удаляет собственные карточки и ставит или отменяет лайки. Система применяется для обмена описаниями статей издержек и не заменяет бухгалтерский учёт.');fmt(p)
 # Replace UI role names in all explanatory paragraphs, preserving technical field names.
 for r in p.runs:
  text=r.text
  for a,b in [('создателю','экономисту после входа'),('создателя','авторизованного экономиста'),('Создатель','Авторизованный экономист'),('создатель','авторизованный экономист'),('гостям','экономистам без входа'),('гостю','экономисту без входа'),('Гость','Экономист без входа'),('гостя','экономиста без входа')]:text=text.replace(a,b)
  r.text=text
 # Remove periods after hierarchical numbers in paragraph labels, per university guideline.
 if re.match(r'^\d+(?:\.\d+)*\.\s',p.text):
  first=next((r for r in p.runs if r.text),None)
  if first:first.text=re.sub(r'^(\d+(?:\.\d+)*)\.\s',r'\1 ',first.text)

numbering=doc.part.numbering_part.element
abstract_id=max([int(n.get(qn('w:abstractNumId'))) for n in numbering.findall(qn('w:abstractNum'))]+[0])+1
num_id=max([int(n.get(qn('w:numId'))) for n in numbering.findall(qn('w:num'))]+[0])+1
ab=OxmlElement('w:abstractNum');ab.set(qn('w:abstractNumId'),str(abstract_id))
ns=OxmlElement('w:nsid');ns.set(qn('w:val'),'5DA70201');ab.append(ns)
mt=OxmlElement('w:multiLevelType');mt.set(qn('w:val'),'multilevel');ab.append(mt)
for level,start,pattern in [(0,3,'%1'),(1,1,'%1.%2')]:
 lvl=OxmlElement('w:lvl');lvl.set(qn('w:ilvl'),str(level))
 for tag,val in [('start',start),('numFmt','decimal'),('lvlText',pattern),('lvlJc','left')]:
  e=OxmlElement('w:'+tag);e.set(qn('w:val'),str(val));lvl.append(e)
 pp=OxmlElement('w:pPr');ind=OxmlElement('w:ind');ind.set(qn('w:left'),'709' if level else '425');ind.set(qn('w:hanging'),'709' if level else '425');pp.append(ind);lvl.append(pp);ab.append(lvl)
numbering.insert(0,ab)
num=OxmlElement('w:num');num.set(qn('w:numId'),str(num_id));aid=OxmlElement('w:abstractNumId');aid.set(qn('w:val'),str(abstract_id));num.append(aid);numbering.append(num)
intro_ab=deepcopy(ab);intro_ab.set(qn('w:abstractNumId'),str(abstract_id+1))
intro_ab.find(qn('w:nsid')).set(qn('w:val'),'5DA70202')
for e in list(intro_ab.findall(qn('w:lvl'))):
 if e.get(qn('w:ilvl'))=='1':intro_ab.remove(e)
 else:e.find(qn('w:start')).set(qn('w:val'),'1');e.find(qn('w:lvlText')).set(qn('w:val'),'%1)')
numbering.insert(0,intro_ab)
intro_num=deepcopy(num);intro_num.set(qn('w:numId'),str(num_id+1));intro_num.find(qn('w:abstractNumId')).set(qn('w:val'),str(abstract_id+1));numbering.append(intro_num)
for p in doc.paragraphs:
 if p._p.get('data-introtask') is not None:
  del p._p.attrib['data-introtask'];np=OxmlElement('w:numPr');lev=OxmlElement('w:ilvl');lev.set(qn('w:val'),'0');ni=OxmlElement('w:numId');ni.set(qn('w:val'),str(num_id+1));np.extend([lev,ni]);p._p.get_or_add_pPr().insert(0,np)
  p.paragraph_format.left_indent=Cm(1.25);p.paragraph_format.first_line_indent=Cm(-1.25)
 if p is tasks_heading:pass
 if p._p is tasks_heading._p or p._p.get('data-task') is not None:
  level=0 if p._p is tasks_heading._p else 1
  if level==0:p.clear();p.add_run('Задачи')
  else:del p._p.attrib['data-task']
  np=OxmlElement('w:numPr');lev=OxmlElement('w:ilvl');lev.set(qn('w:val'),str(level));ni=OxmlElement('w:numId');ni.set(qn('w:val'),str(num_id));np.extend([lev,ni]);p._p.get_or_add_pPr().insert(0,np)
  p.paragraph_format.left_indent=Cm(1.25 if level else .75);p.paragraph_format.first_line_indent=Cm(-1.25 if level else -.75);p.paragraph_format.tab_stops.add_tab_stop(Cm(1.25 if level else .75))

# Normalize appendix prose, not its retained title blocks or landscape API tables.
app=False;tz_body=False
for p in doc.paragraphs:
 if p._p is anchor:app=True
 if not app:continue
 if re.match(r'^1\s+Цель',p.text):tz_body=True
 if tz_body and p.text.strip() and not p._p.xpath('.//w:sectPr'):
  fmt(p)
  if p._p.xpath('./w:pPr/w:numPr'):
   p.paragraph_format.left_indent=Cm(1.25);p.paragraph_format.first_line_indent=Cm(-1.25)
  if re.match(r'^\d+(?:\.\d+)*\s',p.text) and len(p.text)<90:
   p.paragraph_format.keep_with_next=True
  if p.text.startswith('6.1.3 '):p.clear();p.add_run('6.1.3 Python 3.12, FastAPI 0.141.1, SQLAlchemy 2.0.44, Alembic 1.17.1.');fmt(p)
  if p.text.startswith('6.1.7 '):p.clear();p.add_run('6.1.7 OpenAPI, Swagger UI, redis-py 5.2.1.');fmt(p)
for t in doc.tables:
 for row in t.rows:
  for c in row.cells:
   for p in c.paragraphs:
    for r in p.runs:r.font.name='Times New Roman'
# Preserve the compact original title blocks after changing the body's Normal style.
for p in doc.paragraphs:
 if p._p.xpath('.//w:sectPr'):break
 p.paragraph_format.line_spacing=1;p.paragraph_format.space_before=Pt(0);p.paragraph_format.space_after=Pt(0);p.paragraph_format.first_line_indent=0
 if not p.text.strip() and not p._p.xpath('.//w:drawing'):
  p.paragraph_format.line_spacing=Pt(7)
app_cover=False
for p in doc.paragraphs:
 if p._p is anchor:app_cover=True
 if app_cover and re.match(r'^1\s+Цель',p.text):break
 if app_cover:
  p.paragraph_format.line_spacing=1;p.paragraph_format.space_before=Pt(0);p.paragraph_format.space_after=Pt(0);p.paragraph_format.first_line_indent=0
  if p._p is not anchor:p.paragraph_format.page_break_before=False;p.paragraph_format.keep_with_next=False
  for br in p._p.xpath('.//w:br[@w:type="page"]'):br.getparent().remove(br)
 if app_cover and not p.text.strip():p.paragraph_format.line_spacing=Pt(7)
 if app_cover and p.text.strip().startswith('Листов '):
  p.clear();p.add_run('Листов 6')
for t in doc.tables:
 if t.cell(0,0).text.startswith(('Поле','Объект','№')):continue
 for row in t.rows:
  for c in row.cells:
   for p in c.paragraphs:
    p.paragraph_format.line_spacing=1;p.paragraph_format.space_before=Pt(0);p.paragraph_format.space_after=Pt(0)
    p.paragraph_format.first_line_indent=0;p.paragraph_format.left_indent=0;p.paragraph_format.right_indent=0
for p in doc.paragraphs:
 if p._p is anchor or p.text.upper().startswith('ПРИЛОЖЕНИЕ Б'):
  p.style=doc.styles['Heading 1'];p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.first_line_indent=0
  if p.text.upper().startswith('ПРИЛОЖЕНИЕ Б'):p.clear();p.add_run('ПРИЛОЖЕНИЕ Б\nМетоды веб-сервиса')
 if p.text.startswith('Таблица 1 – HTTP-методы'):p.clear();p.add_run('Таблица Б.1 – Методы веб-сервиса')
 if p._p is tasks_heading._p:
  for r in p.runs:r.bold=True
# Main table rows and API cells must not inherit body indentation and 1.5 spacing.
for t in doc.tables:
 is_api=t.cell(0,0).text.strip()=='№'
 is_main=t.cell(0,0).text.startswith(('Поле','Объект'))
 if is_api:
  widths=[1.6,2,3.8,3.8,6,8.5];t.autofit=False
  for c,w in zip(t.columns,widths):c.width=Cm(w)
  for row in t.rows:
   for c,w in zip(row.cells,widths):c.width=Cm(w)
 if is_api or is_main:
  for ri,row in enumerate(t.rows):
   row.height=Cm(.8)
   for c in row.cells:
    for p in c.paragraphs:
     p.paragraph_format.first_line_indent=0;p.paragraph_format.left_indent=0;p.paragraph_format.right_indent=0;p.paragraph_format.line_spacing=1;p.paragraph_format.tab_stops.clear_all()
     p.paragraph_format.keep_with_next=(ri<len(t.rows)-1) if is_main and len(t.rows)<6 else ri==0
     for r in p.runs:r.font.size=Pt(12)
  if is_api:
   for c in t.rows[0].cells:
    for p in c.paragraphs:p.alignment=WD_ALIGN_PARAGRAPH.CENTER
   for row in t.rows[1:]:
    for c in row.cells:
     for p in c.paragraphs:p.alignment=WD_ALIGN_PARAGRAPH.LEFT
# Explicit continuation labels for the six landscape parts of the API table.
api=next(t for t in doc.tables if t.cell(0,0).text.strip()=='№')
api_rows=[deepcopy(row._tr) for row in api.rows]
for group,indices in enumerate([[1,2,3],[4],[5],[6],[7],[8,9,10]]):
 if group:
  p=doc.add_paragraph('Продолжение таблицы Б.1');api._tbl.addprevious(p._p)
  fmt(p);p.paragraph_format.first_line_indent=0;p.paragraph_format.page_break_before=True;p.paragraph_format.keep_with_next=True
 clone=deepcopy(api._tbl)
 for row in list(clone.findall(qn('w:tr'))):clone.remove(row)
 clone.append(deepcopy(api_rows[0]))
 for idx in indices:clone.append(deepcopy(api_rows[idx]))
 api._tbl.addprevious(clone)
api._tbl.getparent().remove(api._tbl)
uf=OxmlElement('w:updateFields');uf.set(qn('w:val'),'true');settings.append(uf)
target=OUT/'РПЗ_Жеребенков_ИУ5-54Б_исправлено_02_12_2026.docx'
doc.save(target)
assert target.stat().st_size<5*1024*1024
audit={'output':str(target),'math_count':len(doc._element.xpath('.//m:oMath')),'task_items':10,'roles':['Экономист','Экономист (после входа)'],'structure':['ВВЕДЕНИЕ','1 Предметная область','2 Архитектура','3 Алгоритмы','4 Описание интерфейса','ЗАКЛЮЧЕНИЕ','СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ','Приложение А','Приложение Б']}
(ROOT/'local_lab_artifacts/rpz_dec02/audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
print(target)
