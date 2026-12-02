"""LR7 deployment in the classic UML node/component style of the supplied reference."""
from pathlib import Path
from hashlib import sha256
from html import escape
from copy import deepcopy
import json

ROOT=Path(__file__).resolve().parents[1]
uid=lambda key:sha256(('costs-deployment-reference:'+key).encode()).hexdigest()[:24]
ref=lambda obj:{'$ref':obj['_id']}
model_name='ЛР7 Развертывание Масштаб'
nodes=[
 ('phone','Телефон экономиста',45,30,310,190,None),
 ('github','GitHub 185.199.108.153',510,30,325,190,None),
 ('laptop','Ноутбук 10.12.160.97',25,280,820,1060,None),
 ('node','Node.js / Vite',95,550,420,190,'laptop'),
 ('fastapi','Python / FastAPI',245,870,530,170,'laptop'),
 ('docker','Docker',65,1140,750,180,'laptop'),
]
components=[
 ('mobile','Chrome / Safari\nPWA «Масштаб»',90,110,220,75,'phone'),
 ('pages','greg-goozmer.github.io\nReact PWA · mock',550,105,250,85,'github'),
 ('browser','Браузер\nReact / Redux',75,350,210,80,'laptop'),
 ('https','HTTPS-сервер :3443\nReact SPA · /api · /s3',135,620,340,85,'node'),
 ('backend','REST-сервис :8000\n/api/users · /api/costs',285,930,440,80,'fastapi'),
 ('minio','MinIO :9000\nS3 / HTTP',105,1210,190,90,'docker'),
 ('postgres','PostgreSQL :5432\nхост :15432',355,1210,240,90,'docker'),
 ('redis','Redis :6379\nхост :16379',635,1210,160,90,'docker'),
]
interfaces=[('frontend','/api',250,500),('rest','WEB API',460,805)]
edges=[
 ('pages','mobile','pages','dependency',[(310,147),(535,147)],'HTTPS :443',(380,128)),
 ('phone-api','mobile','frontend','association',[(200,185),(200,240),(50,240),(50,475),(235,475),(250,487)],'',None),
 ('browser-api','browser','frontend','association',[(175,430),(175,460),(250,460),(250,487)],'HTTPS :3443',(290,495)),
 ('frontend-node','frontend','node','association',[(250,513),(250,550)],'',None),
 ('node-rest','https','rest','association',[(305,705),(305,760),(460,760),(460,792)],'HTTP :8000 · /api',(490,775)),
 ('rest-api','rest','fastapi','association',[(460,818),(460,870)],'',None),
 ('proxy-s3','https','minio','association',[(135,680),(45,680),(45,1255),(90,1255)],'HTTP :9000\n/s3/costs/*',(62,815)),
 ('backend-minio','backend','minio','dependency',[(310,1010),(310,1040),(200,1100),(200,1210)],'HTTP :9000',(75,1105)),
 ('backend-pg','backend','postgres','dependency',[(500,1010),(500,1040),(330,1100),(330,1190),(475,1190),(475,1210)],'TCP :15432',(350,1120)),
 ('backend-redis','backend','redis','dependency',[(690,1010),(690,1040),(715,1100),(715,1210)],'RESP :16379',(580,1105)),
 ('deploy','artifact','node','dependency',[(635,620),(515,620)],'«deploy»',(540,603)),
]

svg=['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="1380" viewBox="0 0 900 1380">',
 '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="10" markerHeight="10" orient="auto-start-reverse"><path d="M1 1 L9 5 L1 9" fill="none" stroke="black" stroke-width="1"/></marker></defs>',
 '<rect width="900" height="1380" fill="white"/><g stroke="black" stroke-width="1.5" fill="white" font-family="Arial" font-size="22">']
def text(label,cx,y,size=22,bold=False,anchor='middle'):
 for i,line in enumerate(label.split('\n')):
  svg.append(f'<text x="{cx}" y="{y+i*(size+5)}" fill="black" stroke="none" font-size="{size}" text-anchor="{anchor}" font-weight="{"bold" if bold else "normal"}">{escape(line)}</text>')
for key,title,x,y,w,h,parent in nodes:
 d=15
 svg += [f'<rect x="{x+10}" y="{y+10}" width="{w+d}" height="{h}" fill="#f1f1f1" stroke="none"/>',
  f'<path d="M{x} {y} l{d} {-d} h{w} l{-d} {d} Z"/>',
  f'<path d="M{x+w} {y} l{d} {-d} v{h} l{-d} {d} Z"/>',f'<rect x="{x}" y="{y}" width="{w}" height="{h}"/>']
 text(title,x+w/2,y+32,23,True)
for key,source,target,kind,points,label,pos in edges:
 dash=' stroke-dasharray="6 5" marker-end="url(#arrow)"' if kind=='dependency' else ''
 svg.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in points)+'" fill="none"'+dash+'/>')
 if label:text(label,*pos,19,False,'start')
for key,label,x,y,w,h,parent in components:
 svg.append(f'<rect x="{x+8}" y="{y+8}" width="{w}" height="{h}" fill="#f2f2f2" stroke="none"/>')
 svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}"/>')
 for yy in [y+18,y+47]:svg.append(f'<rect x="{x-15}" y="{yy}" width="30" height="17"/>')
 text(label,x+w/2+6,y+(h-(len(label.split('\n'))-1)*27)/2+7,19 if key=='pages' else 21,True)
for key,label,x,y in interfaces:
 svg += [f'<circle cx="{x}" cy="{y}" r="13"/>',f'<path d="M{x-13} {y-16} A20 20 0 1 0 {x+13} {y-16}" fill="none"/>']
 text(label,x+30,y+(24 if key=='frontend' else 39),21,True,'start')
svg.append('<path d="M635 555 H710 L740 585 V665 H635 Z"/><path d="M710 555 V585 H740" fill="none"/>')
text('index.html\nReact / Redux',687,700,21,True)
text('Pages — только mock; ноутбук — API и хранилища',450,1370,17)
svg.append('</g></svg>')

for rel in ['docs/costs_database.mdj','frontend/docs/costs_database.mdj']:
 path=ROOT/rel;project=json.loads(path.read_text(encoding='utf-8-sig'))
 old=next(m for m in project['ownedElements'] if m.get('name')==model_name)
 model={'_type':'UMLModel','_id':old['_id'],'_parent':ref(project),'name':model_name,'ownedElements':[]}
 diagram={'_type':'UMLDeploymentDiagram','_id':uid('diagram'),'_parent':ref(model),'name':'ЛР7 Узлы и компоненты — по образцу','ownedViews':[]};model['ownedElements'].append(diagram)
 objects={};views={}
 def classifier(key,kind,title,x,y,w,h,parent=None):
  owner=objects[parent] if parent else model
  obj={'_type':kind,'_id':uid(key),'_parent':ref(owner),'name':title.replace('\n',' '),'ownedElements':[]};owner.setdefault('ownedElements',[]).append(obj)
  view={'_type':kind+'View','_id':uid(key+'view'),'_parent':ref(diagram),'model':ref(obj),'left':x,'top':y,'width':w,'height':h,'font':'Arial;21;0','fillColor':'#ffffff','lineColor':'#000000','showShadow':True,'wordWrap':True,'subViews':[]}
  if parent:
   view['containerView']=ref(views[parent]);views[parent].setdefault('containedViews',[]).append(ref(view))
  if kind=='UMLInterface':view['stereotypeDisplay']='icon with label';view['showShadow']=False
  if kind=='UMLComponent':view['stereotypeDisplay']='icon with label'
  nc={'_type':'UMLNameCompartmentView','_id':uid(key+'nc'),'_parent':ref(view),'model':ref(obj),'left':x,'top':y,'width':w,'height':50,'wordWrap':True,'subViews':[]}
  lab={'_type':'LabelView','_id':uid(key+'label'),'_parent':ref(nc),'text':title,'left':x+5,'top':y+8,'width':w-10,'height':50,'wordWrap':True,'horizontalAlignment':2,'font':'Arial;21;1'}
  nc['subViews'].append(lab);nc['nameLabel']=ref(lab);view['subViews'].append(nc);view['nameCompartment']=ref(nc)
  for prop,cls in [('attributeCompartment','UMLAttributeCompartmentView'),('operationCompartment','UMLOperationCompartmentView')]+([('receptionCompartment','UMLReceptionCompartmentView'),('templateParameterCompartment','UMLTemplateParameterCompartmentView')] if kind=='UMLInterface' else []):
   child={'_type':cls,'_id':uid(key+prop),'_parent':ref(view),'model':ref(obj),'visible':False};view['subViews'].append(child);view[prop]=ref(child)
  view['suppressAttributes']=True;view['suppressOperations']=True
  diagram['ownedViews'].append(view);objects[key]=obj;views[key]=view
  return obj
 for key,title,x,y,w,h,parent in nodes:classifier(key,'UMLNode',title,x,y,w,h,parent)
 for key,title,x,y,w,h,parent in components:classifier(key,'UMLComponent',title,x,y,w,h,parent)
 classifier('artifact','UMLArtifact','index.html\nReact / Redux',635,555,105,110,'laptop')
 for key,title,x,y in interfaces:classifier(key,'UMLInterface',title,x-16,y-16,32,32,'laptop')
 for key,source,target,kind,points,label,pos in edges:
  if kind=='association':
   edge={'_type':'UMLAssociation','_id':uid(key+'edge'),'_parent':ref(model),'name':label.replace('\n',' ')}
   for end,reference in [('end1',objects[source]),('end2',objects[target])]:edge[end]={'_type':'UMLAssociationEnd','_id':uid(key+end),'_parent':ref(edge),'reference':ref(reference)}
   view_type='UMLAssociationView'
  else:
   edge={'_type':'UMLDependency','_id':uid(key+'edge'),'_parent':ref(model),'source':ref(objects[source]),'target':ref(objects[target]),'name':label.replace('\n',' ')};view_type='UMLDependencyView'
  model['ownedElements'].append(edge)
  ev={'_type':view_type,'_id':uid(key+'edgeview'),'_parent':ref(diagram),'model':ref(edge),'tail':ref(views[source]),'head':ref(views[target]),'lineStyle':1,'font':'Arial;18;0','points':';'.join(f'{x}:{y}' for x,y in points),'subViews':[]}
  if label:
   lx,ly=pos
   lab={'_type':'EdgeLabelView','_id':uid(key+'edgelabel'),'_parent':ref(ev),'model':ref(edge),'hostEdge':ref(ev),'text':label,'left':lx,'top':ly-20,'width':230,'height':50,'font':'Arial;18;0'};ev['subViews'].append(lab);ev['nameLabel']=ref(lab)
  diagram['ownedViews'].append(ev)
 project['ownedElements']=[model if m['_id']==old['_id'] else m for m in project['ownedElements']]
 ids=[];refs=[]
 def walk(n):
  if isinstance(n,dict):
   if '_id' in n:ids.append(n['_id'])
   if '$ref' in n:refs.append(n['$ref'])
   for v in n.values():walk(v)
  elif isinstance(n,list):
   for v in n:walk(v)
 walk(project);assert len(ids)==len(set(ids)) and set(refs)<=set(ids)
 path.write_text(json.dumps(project,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for folder in [ROOT/'docs',ROOT/'frontend/docs']:(folder/'costs_deployment.svg').write_text('\n'.join(svg),encoding='utf-8')
print('Classic UML deployment generated; prior diagrams preserved; all IDs and references valid.')
