"""Append LR7 deployment to both existing StarUML projects, preserving earlier diagrams."""
from pathlib import Path
from hashlib import sha256
from html import escape
import json

ROOT = Path(__file__).resolve().parents[1]
uid = lambda s: sha256(('costs-lr7-deployment:' + s).encode()).hexdigest()[:24]
ref = lambda o: {'$ref': o['_id']}
name = 'ЛР7 Развертывание Масштаб'
nodes = [
 ('phone', 'Телефон / компьютер', 30, 70, 390, 240, ['React + Redux Toolkit + Axios', 'PWA: manifest, service worker, Cache API', 'Гость / создатель издержек']),
 ('pages', 'GitHub Pages · HTTPS :443', 520, 70, 440, 240, ['Статические HTML, CSS, JS, фото, видео', 'React PWA · только COSTS_MOCK', '/economies-of-scale-frontend/']),
 ('vite', 'Ноутбук · Node.js / Vite :3443', 30, 440, 390, 220, ['TLS: сертификат DNS localhost + LAN IP', 'React SPA и обратный прокси', '/api → :8000 · /s3 → :9000']),
 ('api', 'Ноутбук · FastAPI :8000', 520, 440, 440, 220, ['Домен /api/costs · 7 методов', 'Домен /api/users · вход / выход / регистрация', 'SQLAlchemy ORM · проверка cookie-сессии']),
 ('postgres', 'Docker · PostgreSQL :15432', 1030, 70, 390, 240, ['users · costs · cost_likes', 'Пользователи, издержки и лайки']),
 ('redis', 'Docker · Redis :16379', 1030, 440, 390, 220, ['cost_session:SHA256(token) → user_id', 'Срок сессии TTL 3600 секунд']),
 ('minio', 'Docker · MinIO S3 :9000', 520, 810, 440, 200, ['Бакет costs', 'Изображения PNG · видео MP4']),
]
edges = [
 ('phone','pages','HTTPS :443 · статика / PWA',[(420,155),(520,155)]),
 ('phone','vite','HTTPS :3443 · LAN Wi-Fi',[(225,310),(225,440)]),
 ('vite','api','HTTP :8000 · /api · JSON / multipart',[(420,540),(520,540)]),
 ('api','postgres','PostgreSQL / TCP :15432',[(960,490),(995,490),(995,190),(1030,190)]),
 ('api','redis','RESP / TCP :16379',[(960,580),(1030,580)]),
 ('api','minio','S3 / HTTP :9000 · загрузка файлов',[(850,660),(850,810)]),
 ('vite','minio','HTTP :9000 · /s3/costs/*',[(225,660),(225,910),(520,910)]),
]
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1450" height="1060" viewBox="0 0 1450 1060"><rect width="1450" height="1060" fill="white"/><g font-family="Arial" fill="#111" font-size="17">', '<text x="725" y="32" text-anchor="middle" font-size="25" font-weight="bold">Масштаб — развертывание ЛР7</text>']
for key,title,x,y,w,h,components in nodes:
 svg += [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#f4f4f4" stroke="#111"/>', f'<text x="{x+15}" y="{y+32}" font-weight="bold">{escape(title)}</text>']
 for i,text in enumerate(components):
  svg.append(f'<text x="{x+15}" y="{y+75+i*31}">{escape(text)}</text>')
for a,b,label,points in edges:
 svg.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in points)+'" fill="none" stroke="#111" stroke-width="2"/>')
 # Route labels are placed in the space beside the corresponding segment.
 labels={('phone','pages'):(425,115),('phone','vite'):(35,390),('vite','api'):(425,490),('api','postgres'):(1040,360),('api','redis'):(1040,705),('api','minio'):(855,755),('vite','minio'):(35,855)}
 x,y=labels[(a,b)]
 for i,chunk in enumerate(label.split(' · ')):
  svg.append(f'<text x="{x}" y="{y+i*20}" font-size="10">{escape(chunk)}</text>')
svg.append('</g></svg>')
for rel in ['docs/costs_database.mdj','frontend/docs/costs_database.mdj']:
 path=ROOT/rel
 project=json.loads(path.read_text(encoding='utf-8-sig'))
 project['ownedElements']=[e for e in project['ownedElements'] if e.get('name')!=name]
 model={'_type':'UMLModel','_id':uid('model'),'_parent':ref(project),'name':name,'ownedElements':[]}
 diagram={'_type':'UMLDeploymentDiagram','_id':uid('diagram'),'_parent':ref(model),'name':'ЛР7 HTTPS, Pages и хранилища','ownedViews':[]}
 model['ownedElements'].append(diagram)
 objects={};views={}
 for key,title,x,y,w,h,components in nodes:
  node={'_type':'UMLNode','_id':uid(key),'_parent':ref(model),'name':title,'ownedElements':[]}
  model['ownedElements'].append(node); objects[key]=node
  view={'_type':'UMLNodeView','_id':uid(key+'view'),'_parent':ref(diagram),'model':ref(node),'left':x,'top':y,'width':w,'height':h,'font':'Arial;16;0','showShadow':False,'subViews':[]}
  comp={'_type':'UMLNameCompartmentView','_id':uid(key+'name'),'_parent':ref(view),'model':ref(node),'left':x,'top':y,'width':w,'height':45,'subViews':[]}
  label={'_type':'LabelView','_id':uid(key+'label'),'_parent':ref(comp),'left':x+5,'top':y+10,'width':w-10,'height':30,'font':'Arial;16;1','text':title,'horizontalAlignment':2}
  comp['subViews'].append(label);comp['nameLabel']=ref(label);view['subViews'].append(comp);view['nameCompartment']=ref(comp)
  diagram['ownedViews'].append(view);views[key]=view
  for i,text in enumerate(components):
   child={'_type':'UMLComponent','_id':uid(key+str(i)),'_parent':ref(node),'name':text}
   node['ownedElements'].append(child)
   cv={'_type':'UMLComponentView','_id':uid(key+str(i)+'v'),'_parent':ref(diagram),'model':ref(child),'containerView':ref(view),'left':x+12,'top':y+55+i*48,'width':w-24,'height':42,'font':'Arial;13;0','subViews':[]}
   nc={'_type':'UMLNameCompartmentView','_id':uid(key+str(i)+'nc'),'_parent':ref(cv),'model':ref(child),'subViews':[]}
   lab={'_type':'LabelView','_id':uid(key+str(i)+'lab'),'_parent':ref(nc),'text':text,'font':'Arial;13;0','left':x+20,'top':y+65+i*48,'width':w-40,'height':25}
   nc['subViews'].append(lab);nc['nameLabel']=ref(lab);cv['subViews'].append(nc);cv['nameCompartment']=ref(nc)
   diagram['ownedViews'].append(cv)
 for i,(a,b,label,points) in enumerate(edges):
  edge={'_type':'UMLCommunicationPath','_id':uid('edge'+str(i)),'_parent':ref(model),'name':label,'end1':{'_type':'UMLAssociationEnd','_id':uid('end1'+str(i)),'reference':ref(objects[a])},'end2':{'_type':'UMLAssociationEnd','_id':uid('end2'+str(i)),'reference':ref(objects[b])}}
  for end in ['end1','end2']:edge[end]['_parent']=ref(edge)
  model['ownedElements'].append(edge)
  diagram['ownedViews'].append({'_type':'UMLCommunicationPathView','_id':uid('edgev'+str(i)),'_parent':ref(diagram),'model':ref(edge),'tail':ref(views[a]),'head':ref(views[b]),'lineStyle':1,'points':';'.join(f'{x}:{y}' for x,y in points)})
 project['ownedElements'].append(model)
 ids=[];refs=[]
 def audit(n):
  if isinstance(n,dict):
   if '_id' in n:ids.append(n['_id'])
   if '$ref' in n:refs.append(n['$ref'])
   for v in n.values():audit(v)
  elif isinstance(n,list):
   for v in n:audit(v)
 audit(project)
 assert len(ids)==len(set(ids)) and set(refs)<=set(ids)
 path.write_text(json.dumps(project,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for folder in [ROOT/'docs',ROOT/'frontend/docs']:
 (folder/'costs_deployment.svg').write_text('\n'.join(svg),encoding='utf-8')
print('Deployment diagrams added; all model IDs and references validated.')
