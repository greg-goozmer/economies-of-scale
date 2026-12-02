from pathlib import Path
from hashlib import sha256
from html import escape
import json

root=Path(__file__).resolve().parents[1]
uid=lambda s:sha256(('costs-usecases-economists:'+s).encode()).hexdigest()[:24]
ref=lambda o:{'$ref':o['_id']}
cases=[
 ('catalog','Просмотреть каталог\nиздержек',0),('filter','Отфильтровать каталог\nпо коду издержки',0),
 ('feed','Просмотреть ленту,\nописание и параметры',0),('next','Перейти к следующей\nиздержке',0),
 ('register','Зарегистрироваться',0),('login','Войти в систему',0),
 ('create','Создать черновик:\nназвание, фото, видео',1),('resume','Открыть свой\nсохранённый черновик',1),
 ('publish','Указать описание, тип, код\nи опубликовать издержку',1),('delete','Удалить свою\nиздержку',1),
 ('like','Поставить или отменить\nлайк издержке',1),('logout','Выйти из системы',1)]
names=['Экономист','Экономист\n(после входа)']
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="1040" viewBox="0 0 1240 1040"><rect width="1240" height="1040" fill="white"/><g fill="white" stroke="black" stroke-width="1.5" font-family="Arial" font-size="20">', '<rect x="190" y="160" width="840" height="820"/>','<text x="610" y="195" fill="black" stroke="none" text-anchor="middle" font-size="23" font-weight="bold">Масштаб — интерфейс издержек</text>']
for j,cx in enumerate([90,1140]):
 svg += [f'<circle cx="{cx}" cy="455" r="18"/>',f'<path d="M{cx} 473 v45 m-30 -25 h60 m-30 25 l-25 34 m25 -34 l25 34" fill="none"/>']
 for k,line in enumerate(names[j].split('\n')):
  svg.append(f'<text x="{cx}" y="{585+k*25}" fill="black" stroke="none" text-anchor="middle">{line}</text>')
svg += ['<path d="M1140 432 V80 H90 V408" fill="none"/>','<path d="M90 432 L78 408 L102 408 Z"/>']
for key,text,col in cases:
 y=260+(cases.index((key,text,col))%6)*120;cx=410 if col==0 else 810
 points=f'130,500 210,{y} 240,{y}' if col==0 else f'1100,500 1010,{y} 980,{y}'
 svg += [f'<polyline points="{points}" fill="none"/>',f'<ellipse cx="{cx}" cy="{y}" rx="170" ry="43"/>']
 lines=text.split('\n')
 for k,line in enumerate(lines):
  yy=y+7 if len(lines)==1 else y-4+k*24
  svg.append(f'<text x="{cx}" y="{yy}" text-anchor="middle" fill="black" stroke="none" font-size="19">{escape(line)}</text>')
svg.append('</g></svg>')
for rel in ['docs/costs_database.mdj','frontend/docs/costs_database.mdj']:
 path=root/rel; project=json.loads(path.read_text(encoding='utf-8-sig'))
 old=next(m for m in project['ownedElements'] if m.get('name','').startswith('ЛР6 Прецеденты'))
 model={'_type':'UMLModel','_id':old['_id'],'_parent':ref(project),'name':'ЛР6 Прецеденты экономистов','ownedElements':[]}
 diagram={'_type':'UMLUseCaseDiagram','_id':uid('diagram'),'_parent':ref(model),'name':'ЛР6 Экономисты — две колонки','ownedViews':[]}; model['ownedElements'].append(diagram)
 def classifier(key,kind,title,x,y,w,h):
  obj={'_type':kind,'_id':uid(key),'_parent':ref(model),'name':title.replace('\n',' ')};model['ownedElements'].append(obj)
  view={'_type':kind+'View','_id':uid(key+'view'),'_parent':ref(diagram),'model':ref(obj),'left':x,'top':y,'width':w,'height':h,'font':'Arial;19;0','wordWrap':True,'showShadow':False,'subViews':[]}
  nc={'_type':'UMLNameCompartmentView','_id':uid(key+'nc'),'_parent':ref(view),'model':ref(obj),'left':x,'top':y,'width':w,'height':h,'wordWrap':True,'subViews':[]}
  lab={'_type':'LabelView','_id':uid(key+'lab'),'_parent':ref(nc),'text':title,'left':x+5,'top':y+10,'width':w-10,'height':h-20,'font':'Arial;19;0','wordWrap':True,'horizontalAlignment':2}
  nc['subViews'].append(lab);nc['nameLabel']=ref(lab);view['subViews'].append(nc);view['nameCompartment']=ref(nc)
  for prop,cls in [('attributeCompartment','UMLAttributeCompartmentView'),('operationCompartment','UMLOperationCompartmentView')]+([('extensionPointCompartment','UMLExtensionPointCompartmentView')] if kind=='UMLUseCase' else []):
   child={'_type':cls,'_id':uid(key+prop),'_parent':ref(view),'model':ref(obj),'visible':False};view['subViews'].append(child);view[prop]=ref(child)
  diagram['ownedViews'].append(view);return obj,view
 subject=classifier('subject','UMLUseCaseSubject','Масштаб — интерфейс издержек',190,160,840,820)
 actors=[classifier('economist','UMLActor',names[0],30,430,120,190),classifier('authenticated','UMLActor',names[1],1060,430,160,210)]
 ellipses=[];segments=[]
 for i,(key,title,col) in enumerate(cases):
  y=260+(i%6)*120;cx=410 if col==0 else 810
  obj,view=classifier(key,'UMLUseCase',title,cx-170,y-43,340,86)
  points=[(130,500),(210,y),(240,y)] if col==0 else [(1100,500),(1010,y),(980,y)]
  ellipses.append((key,cx,y));segments.append((key,points))
  assoc={'_type':'UMLAssociation','_id':uid(key+'assoc'),'_parent':ref(model)}
  for end,target in [('end1',actors[col][0]),('end2',obj)]: assoc[end]={'_type':'UMLAssociationEnd','_id':uid(key+end),'_parent':ref(assoc),'reference':ref(target)}
  model['ownedElements'].append(assoc)
  diagram['ownedViews'].append({'_type':'UMLAssociationView','_id':uid(key+'edge'),'_parent':ref(diagram),'model':ref(assoc),'tail':ref(actors[col][1]),'head':ref(view),'lineStyle':1,'points':';'.join(f'{x}:{y}' for x,y in points)})
 gen={'_type':'UMLGeneralization','_id':uid('inherit'),'_parent':ref(actors[1][0]),'source':ref(actors[1][0]),'target':ref(actors[0][0])};actors[1][0]['ownedElements']=[gen]
 diagram['ownedViews'].append({'_type':'UMLGeneralizationView','_id':uid('inheritview'),'_parent':ref(diagram),'model':ref(gen),'tail':ref(actors[1][1]),'head':ref(actors[0][1]),'lineStyle':1,'points':'1140:430;1140:80;90:80;90:430'})
 for key,points in segments:
  for other,cx,cy in ellipses:
   if key==other:continue
   for (ax,ay),(bx,by) in zip(points,points[1:]):
    px,py=(ax-cx)/170,(ay-cy)/43;dx,dy=(bx-ax)/170,(by-ay)/43
    t=max(0,min(1,-(px*dx+py*dy)/(dx*dx+dy*dy)))
    assert (px+t*dx)**2+(py+t*dy)**2>1,(key,other)
 project['ownedElements']=[model if m['_id']==old['_id'] else m for m in project['ownedElements']]
 ids=[];refs=[]
 def audit(n):
  if isinstance(n,dict):
   if '_id' in n:ids.append(n['_id'])
   if '$ref' in n:refs.append(n['$ref'])
   for v in n.values():audit(v)
  elif isinstance(n,list):
   for v in n:audit(v)
 audit(project);assert len(ids)==len(set(ids)) and set(refs)<=set(ids)
 path.write_text(json.dumps(project,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for folder in [root/'docs',root/'frontend/docs']:(folder/'costs_usecases.svg').write_text('\n'.join(svg),encoding='utf-8')
print('12 cases in two columns; no foreign-ellipse intersections; model references valid')
