# 검증: 집계표 405행을 다른 계산 경로(원자료 코드 + numpy)로 다시 계산해 대조. 저장소 맨 위 폴더에서 실행
# 다른 계산 경로: 글자 변환 없이 원자료 코드 + numpy로 직접 계산해 대시보드 집계표(405행)와 대조
import zipfile, json, numpy as np, pandas as pd
with zipfile.ZipFile('hc2023.zip') as zf:
    m=[x for x in zf.namelist() if x.lower().endswith('.csv')][0]
    raw=pd.read_csv(zf.open(m),encoding='cp949',usecols=['성별코드','연령대코드(5세단위)','감마지티피','흡연상태','음주여부'])
r=raw.dropna(subset=['감마지티피','흡연상태','성별코드','음주여부'])
sex=r['성별코드'].to_numpy(); age=r['연령대코드(5세단위)'].to_numpy(); g=r['감마지티피'].to_numpy(float)
smk=r['흡연상태'].to_numpy(); drk=r['음주여부'].to_numpy()
abn=np.where(sex==1,g>63,g>35)
S={'전체':None,'남':1,'여':2}; D={'전체':None,'음주':1,'비음주':0}; K={'비흡연':1,'과거 흡연':2,'현재 흡연':3}
d=json.load(open('data/q2_summary.json'))
A={a:c for c,a in zip(range(5,19),d['ages'])}
bad=0
for row in d['rows']:
    mk=smk==K[row['smk']]
    if S[row['sex']] is not None: mk&=sex==S[row['sex']]
    if D[row['drink']] is not None: mk&=drk==D[row['drink']]
    if row['age']!='전체': mk&=age==A[row['age']]
    x=np.sort(g[mk]); n=len(x)
    exp=dict(n=n,abn=int(abn[mk].sum()),male=int((sex[mk]==1).sum()),drk=int((drk[mk]==1).sum()))
    if n:
        exp.update(med=float(np.percentile(x,50)),q1=float(np.percentile(x,25)),q3=float(np.percentile(x,75)))
    for k,v in exp.items():
        if row[k]!=v and not (isinstance(v,float) and abs(row[k]-v)<1e-9):
            bad+=1; print('불일치',row,k,v)
print('행 수',len(d['rows']),'불일치',bad,'분석 인원',len(r))
