# 대시보드 집계표 만들기: 저장소 맨 위 폴더에서 실행 (Releases의 hc2023.zip을 같은 폴더에 받아 두기)
# 결과: data/q2_summary.csv, data/q2_summary.json (dashboard.html 안에도 같은 값이 들어 있음)
import zipfile, json, numpy as np, pandas as pd
with zipfile.ZipFile('hc2023.zip') as zf:
    m=[x for x in zf.namelist() if x.lower().endswith('.csv')][0]
    raw=pd.read_csv(zf.open(m),encoding='cp949')
SEX={1:'남',2:'여'};SMK={1:'비흡연',2:'과거 흡연',3:'현재 흡연'};DRK={0:'비음주',1:'음주'}
AGE={c:(f"{(c-1)*5}~{(c-1)*5+4}세" if c<18 else "85세 이상") for c in range(5,19)}
df=pd.DataFrame({'성별':raw['성별코드'].map(SEX),'연령대':raw['연령대코드(5세단위)'].map(AGE),
  'ggt':raw['감마지티피'],'흡연':raw['흡연상태'].map(SMK),'음주':raw['음주여부'].map(DRK)})
q=df.dropna(subset=['ggt','흡연','성별','음주']).copy()
q['이상']=np.where(q['성별']=='남',q['ggt']>63,q['ggt']>35)
print('분석 인원',len(q))
rows=[]
for sx in ['전체','남','여']:
  for dk in ['전체','음주','비음주']:
    for ag in ['전체']+list(AGE.values()):
      s=q
      if sx!='전체': s=s[s['성별']==sx]
      if dk!='전체': s=s[s['음주']==dk]
      if ag!='전체': s=s[s['연령대']==ag]
      for sm in SMK.values():
        t=s[s['흡연']==sm]; n=len(t)
        r=dict(sex=sx,drink=dk,age=ag,smk=sm,n=n)
        if n:
          r.update(med=float(t['ggt'].median()),q1=float(t['ggt'].quantile(.25)),q3=float(t['ggt'].quantile(.75)),
                   abn=int(t['이상'].sum()),male=int((t['성별']=='남').sum()),drk=int((t['음주']=='음주').sum()))
        else: r.update(med=None,q1=None,q3=None,abn=0,male=0,drk=0)
        rows.append(r)
out=pd.DataFrame(rows); out.to_csv('data/q2_summary.csv',index=False,encoding='utf-8-sig')
json.dump({'ages':list(AGE.values()),'rows':rows},open('data/q2_summary.json','w'),ensure_ascii=False)
print(len(rows)); print(out[(out.age=='전체')].to_string())
