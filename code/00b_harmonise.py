"""
00b_harmonise.py — rebuild harmonised dataset, composites, samples.
Targets to replicate (from submitted manuscript):
  Sample A = 45,569 (W1 22,913; W2 22,656); users W1 15,885, W2 19,592
  Sample B = 29,144 ; LPA complete-case (9 indicators) = 27,807
"""
import pandas as pd, numpy as np, json
from pathlib import Path
from config import DATA as D, OUT as O

w1 = pd.read_pickle(D/'w1.pkl'); w2 = pd.read_pickle(D/'w2.pkl')
w1['wave'] = 1; w2['wave'] = 2
# harmonise user variable
w1['user'] = (pd.to_numeric(w1['Q13'], errors='coerce') == 1).astype(float)
w1.loc[w1['Q13'].isna(), 'user'] = np.nan
w2['user'] = (pd.to_numeric(w2['Q13a'], errors='coerce') == 1).astype(float)
w2.loc[w2['Q13a'].isna(), 'user'] = np.nan
df = pd.concat([w1, w2], ignore_index=True)
df['age'] = pd.to_numeric(df['Q3'], errors='coerce')

# ---------- country -> ISO3 + region ----------
C = {
'Afghanistan':('AFG','Asia'),'Albania':('ALB','Europe'),'Algeria':('DZA','MENA'),'Andorra':('AND','Europe'),
'Angola':('AGO','Sub-Saharan Africa'),'Antigua & Barbuda':('ATG','Latin America & Caribbean'),'Argentina':('ARG','Latin America & Caribbean'),
'Armenia':('ARM','Asia'),'Australia':('AUS','Oceania'),'Austria':('AUT','Europe'),'Azerbaijan':('AZE','Asia'),
'Bahamas':('BHS','Latin America & Caribbean'),'Bahrain':('BHR','MENA'),'Bangladesh':('BGD','Asia'),'Belgium':('BEL','Europe'),
'Bolivia':('BOL','Latin America & Caribbean'),'Bosnia & Herzegovina':('BIH','Europe'),'Botswana':('BWA','Sub-Saharan Africa'),
'Brazil':('BRA','Latin America & Caribbean'),'Bulgaria':('BGR','Europe'),'Cameroon':('CMR','Sub-Saharan Africa'),'Canada':('CAN','North America'),
'Cape Verde':('CPV','Sub-Saharan Africa'),'Central African Republic':('CAF','Sub-Saharan Africa'),'Chad':('TCD','Sub-Saharan Africa'),
'Chile':('CHL','Latin America & Caribbean'),'China':('CHN','Asia'),'Colombia':('COL','Latin America & Caribbean'),'Comoros':('COM','Sub-Saharan Africa'),
'Costa Rica':('CRI','Latin America & Caribbean'),'Cote d’Ivoire':('CIV','Sub-Saharan Africa'),'Croatia':('HRV','Europe'),'Cuba':('CUB','Latin America & Caribbean'),
'Cyprus':('CYP','Europe'),'Czech Republic':('CZE','Europe'),'Denmark':('DNK','Europe'),'Djibouti':('DJI','MENA'),'Dominica':('DMA','Latin America & Caribbean'),
'Dominican Republic':('DOM','Latin America & Caribbean'),'East Timor':('TLS','Asia'),'Ecuador':('ECU','Latin America & Caribbean'),'Egypt':('EGY','MENA'),
'El Salvador':('SLV','Latin America & Caribbean'),'Equatorial Guinea':('GNQ','Sub-Saharan Africa'),'Estonia':('EST','Europe'),'Ethiopia':('ETH','Sub-Saharan Africa'),
'Fiji':('FJI','Oceania'),'Finland':('FIN','Europe'),'France':('FRA','Europe'),'Gabon':('GAB','Sub-Saharan Africa'),'Gambia':('GMB','Sub-Saharan Africa'),
'Georgia':('GEO','Asia'),'Germany':('DEU','Europe'),'Ghana':('GHA','Sub-Saharan Africa'),'Greece':('GRC','Europe'),'Guatemala':('GTM','Latin America & Caribbean'),
'Guinea':('GIN','Sub-Saharan Africa'),'Guyana':('GUY','Latin America & Caribbean'),'Hungary':('HUN','Europe'),'Iceland':('ISL','Europe'),'India':('IND','Asia'),
'Indonesia':('IDN','Asia'),'Iran':('IRN','MENA'),'Iraq':('IRQ','MENA'),'Israel':('ISR','MENA'),'Italy':('ITA','Europe'),'Jamaica':('JAM','Latin America & Caribbean'),
'Japan':('JPN','Asia'),'Jordan':('JOR','MENA'),'Kazakhstan':('KAZ','Asia'),'Kenya':('KEN','Sub-Saharan Africa'),'Korea North':('PRK','Asia'),'Korea South':('KOR','Asia'),
'Kosovo':('XKX','Europe'),'Latvia':('LVA','Europe'),'Lebanon':('LBN','MENA'),'Lesotho':('LSO','Sub-Saharan Africa'),'Libya':('LBY','MENA'),'Lithuania':('LTU','Europe'),
'Luxembourg':('LUX','Europe'),'Macedonia':('MKD','Europe'),'Malawi':('MWI','Sub-Saharan Africa'),'Malaysia':('MYS','Asia'),'Mali':('MLI','Sub-Saharan Africa'),
'Malta':('MLT','Europe'),'Mauritania':('MRT','MENA'),'Mexico':('MEX','Latin America & Caribbean'),'Monaco':('MCO','Europe'),'Montenegro':('MNE','Europe'),
'Morocco':('MAR','MENA'),'Mozambique':('MOZ','Sub-Saharan Africa'),'Namibia':('NAM','Sub-Saharan Africa'),'Nepal':('NPL','Asia'),'New Zealand':('NZL','Oceania'),
'Niger':('NER','Sub-Saharan Africa'),'Nigeria':('NGA','Sub-Saharan Africa'),'Norway':('NOR','Europe'),'Oman':('OMN','MENA'),'Pakistan':('PAK','Asia'),
'Palestinian State*':('PSE','MENA'),'Paraguay':('PRY','Latin America & Caribbean'),'Peru':('PER','Latin America & Caribbean'),'Poland':('POL','Europe'),
'Portugal':('PRT','Europe'),'Qatar':('QAT','MENA'),'Romania':('ROU','Europe'),'Russia':('RUS','Europe'),'Rwanda':('RWA','Sub-Saharan Africa'),
'Saudi Arabia':('SAU','MENA'),'Senegal':('SEN','Sub-Saharan Africa'),'Serbia':('SRB','Europe'),'Singapore':('SGP','Asia'),'Slovakia':('SVK','Europe'),
'Slovenia':('SVN','Europe'),'Somalia':('SOM','Sub-Saharan Africa'),'South Africa':('ZAF','Sub-Saharan Africa'),'Spain':('ESP','Europe'),'Sri Lanka':('LKA','Asia'),
'Sweden':('SWE','Europe'),'Switzerland':('CHE','Europe'),'Syria':('SYR','MENA'),'Taiwan':('TWN','Asia'),'Tajikistan':('TJK','Asia'),'Tanzania':('TZA','Sub-Saharan Africa'),
'Thailand':('THA','Asia'),'The Netherlands':('NLD','Europe'),'The Philippines':('PHL','Asia'),'Tunisia':('TUN','MENA'),'Turkey':('TUR','MENA'),
'Turkmenistan':('TKM','Asia'),'Uganda':('UGA','Sub-Saharan Africa'),'Ukraine':('UKR','Europe'),'United Arab Emirates':('ARE','MENA'),'United Kingdom':('GBR','Europe'),
'United States of America':('USA','North America'),'Uzbekistan':('UZB','Asia'),'Vatican City (Holy See)':('VAT','Europe'),'Vietnam':('VNM','Asia'),'Yemen':('YEM','MENA'),
'Zambia':('ZMB','Sub-Saharan Africa'),'Zimbabwe':('ZWE','Sub-Saharan Africa'),
}
df['iso3'] = df['Q4'].map(lambda x: C.get(x,(np.nan,np.nan))[0])
df['region'] = df['Q4'].map(lambda x: C.get(x,(np.nan,np.nan))[1])

# ---------- item sets ----------
ITEMS = {
 'use_intensity': ['Q15'] + [f'Q18{c}' for c in 'abcdefghijkl'],
 'cap_perceived': [f'Q19{c}' for c in 'abcdefghij'],
 'trust_positive': ['Q24a','Q24d','Q24e','Q24f','Q24g'],
 'limitation_aware': ['Q22e'],
 'ethics_awareness': ['Q21a','Q21b','Q21c','Q21d','Q22a','Q22b','Q22c','Q22d','Q22f','Q22h','Q22j','Q23a','Q23b','Q23c','Q23d'],
 'emo_positive': ['Q32b','Q32e','Q32g','Q32h','Q32i','Q32l','Q32m'],
 'emo_negative': ['Q32a','Q32c','Q32d','Q32f','Q32j','Q32n','Q32o'],
 'outcomes': [f'Q26{c}' for c in 'abcdefghij'] + [f'Q27{c}' for c in 'abcdefghi'],
 'skills': ['Q27j'] + [f'Q28{c}' for c in 'abcdefghi'] + [f'Q29{c}' for c in 'abcdefghi'],
}
SUBSCALES = {
 'eth_reg': ['Q21a','Q21b','Q21c','Q21d'], 'eth_integrity': ['Q22a','Q22b','Q22c','Q22d'],
 'eth_privacy': ['Q22f','Q22h','Q22j'], 'eth_norms': ['Q23a','Q23b','Q23c','Q23d'],
}
ALL_ITEMS = sorted(set(sum(ITEMS.values(), [])))
for c in ALL_ITEMS + ['Q33','Q35a','Q35b','Q35c','Q35d','Q35e','Q12','Q16','Q39','Q2','Q6','Q7','Q8','Q10','Q11']:
    df[c] = pd.to_numeric(df[c], errors='coerce')

# ---------- samples ----------
df['valid_age'] = df['age'].between(18, 99)
A = df[df['valid_age']].copy()
print("Sample A:", len(A), A['wave'].value_counts().to_dict())
print("users in A:", A[A['user']==1]['wave'].value_counts().to_dict())
print("use rate A by wave:", A.groupby('wave')['user'].mean().round(4).to_dict())
U = A[A['user']==1].copy()
U['miss_rate'] = U[ALL_ITEMS].isna().mean(axis=1)
B = U[U['miss_rate'] <= 0.30].copy()
print("Sample B:", len(B), "excluded:", len(U)-len(B), B['wave'].value_counts().to_dict())

def composite(d, items):
    sub = d[items]
    n_ok = sub.notna().sum(axis=1)
    m = sub.mean(axis=1)
    m[n_ok < np.ceil(len(items)*0.5)] = np.nan
    return m
for k, items in {**ITEMS, **SUBSCALES}.items():
    B[k] = composite(B, items)
    B['z_'+k] = B.groupby('wave')[k].transform(lambda s: (s - s.mean())/s.std(ddof=1))
IND9 = ['z_use_intensity','z_cap_perceived','z_trust_positive','z_limitation_aware','z_ethics_awareness','z_emo_positive','z_emo_negative','z_outcomes','z_skills']
IND7 = IND9[:7]
print("complete on 9:", B[IND9].notna().all(axis=1).sum(), " complete on 7:", B[IND7].notna().all(axis=1).sum())
L9 = B[B[IND9].notna().all(axis=1)]
print("region sizes in 9-complete:", L9['region'].value_counts().to_dict())
B.to_pickle(O/'sampleB.pkl'); A.to_pickle(O/'sampleA.pkl')
json.dump({'ITEMS':ITEMS,'SUBSCALES':SUBSCALES,'IND9':IND9,'IND7':IND7}, open(O/'spec.json','w'), indent=1)
