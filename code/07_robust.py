"""07 - Robustness analyses for the selected solution (primary model: class-invariant variances, Limitation Awareness
categorical, two-stage starts). Each refit is compared with the pooled solution by Hungarian alignment of profile
vectors (cosine, RMSD) and, where the same cases are classified, the adjusted Rand index.
parts: subscales | missing | regions | europe | multitool | classvar
usage: python 07_robust.py K PART"""
import sys, json, pickle, time, numpy as np, pandas as pd
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import mixlpa as M
from sklearn.metrics import adjusted_rand_score
from config import OUT; O = str(OUT); k = int(sys.argv[1]); part = sys.argv[2]
A = pd.read_pickle(f'{O}/analysis.pkl'); spec = json.load(open(f'{O}/spec2.json')); CONT = spec['CONT']
F = pickle.load(open(f'{O}/final_k{k}.pkl', 'rb')); LAB = json.load(open(f'{O}/labels_k{k}.json')); names = LAB['names']
P0 = F['prm']; V0 = M.profile_vectors(P0, 0, spec['catz']['pooled']); cls0 = pd.Series(F['cls'], index=A.index)
fn = f'{O}/robust_k{k}_{part}.json'
out = json.load(open(fn)) if __import__('os').path.exists(fn) else {}
def fit_sub(S, cont=CONT, var_mode='equal', n_init=500, n_final=100, seed=99):
    D = M.Data(S[cont].values, S['cat'].values, C=5); Z = [S[cont + ['z_limitation_aware']].values]
    sr = M.search(D, k, Z, n_init=n_init, n_final=n_final, master_seed=seed, var_mode=var_mode)
    lls = sr['lls']; st = M.stats(D, sr['best'], k, var_mode=var_mode)
    return D, sr, st, dict(rep10=int((lls >= lls.max() - 10).sum()), n_final=int(len(lls)))
def compare(S, sr, st, catz, idx_cont=None):
    V = M.profile_vectors(sr['best']['prm'], 0, catz)
    V0c = V0 if idx_cont is None else V0[:, idx_cont]
    Vc = V if idx_cont is None else V[:, idx_cont]
    al = M.align(V0c, Vc)
    lab = sr['best']['R'][0].argmax(1)
    common = cls0.loc[S.index].values
    return dict(n=int(len(S)), cos={names[i]: float(c) for i, c in zip(al['ref'], al['cos'])}, rmsd={names[i]: float(r) for i, r in zip(al['ref'], al['rmsd'])},
                sizes={names[i]: float(np.mean(lab == j)) for i, j in zip(al['ref'], al['new'])}, ARI=float(adjusted_rand_score(common, lab)),
                entropy=st['entropy'], min_size=st['min_size'], profiles={names[i]: V[j].tolist() for i, j in zip(al['ref'], al['new'])})
t = time.time()
if part == 'subscales':
    SUB = ['z_eth_reg', 'z_eth_integrity', 'z_eth_privacy', 'z_eth_norms']
    cont = CONT[:3] + SUB + CONT[4:]
    S = A.dropna(subset=SUB)
    D, sr, st, rep = fit_sub(S, cont)
    V = M.profile_vectors(sr['best']['prm'], 0, spec['catz']['pooled'])
    # align on the six shared indicators (use, cap, trust, emo+, emo-, limitation)
    shared_new = [0, 1, 2, 7, 8, 9]; shared_old = [0, 1, 2, 4, 5, 6]
    al = M.align(V0[:, shared_old], V[:, shared_new]); lab = sr['best']['R'][0].argmax(1)
    ct = pd.crosstab(cls0.loc[S.index].values, lab, normalize='index')
    out['subscales'] = dict(n=int(len(S)), **rep, entropy=st['entropy'], min_size=st['min_size'], cos_shared={names[i]: float(c) for i, c in zip(al['ref'], al['cos'])},
                            ARI=float(adjusted_rand_score(cls0.loc[S.index].values, lab)), crosstab_rowpct=(ct * 100).round(1).values.tolist(),
                            matched={names[i]: int(j) for i, j in zip(al['ref'], al['new'])}, profiles=V.tolist(), indicators=cont + ['limitation(z)'])
elif part == 'missing':
    SA = pd.read_pickle(f'{O}/sampleA.pkl'); sp = json.load(open(f'{O}/spec.json')); ITEMS = sp['ITEMS']
    ALL = sorted(set(sum(ITEMS.values(), []))); U = SA[SA['user'] == 1].copy(); U['miss'] = U[ALL].isna().mean(axis=1)
    out['missing'] = {}
    for thr in [0.20, 0.50, 0.70]:
        S = U[U['miss'] <= thr].copy()
        for c, items in ITEMS.items():
            sub = S[items]; m = sub.mean(axis=1); m[sub.notna().sum(axis=1) < np.ceil(len(items) * 0.5)] = np.nan; S[c] = m
            S['z_' + c] = S.groupby('wave')[c].transform(lambda s: (s - s.mean()) / s.std(ddof=1))
        S = S[S[CONT + ['z_limitation_aware']].notna().all(axis=1)].copy(); S['cat'] = S['Q22e'].astype(int) - 1
        D, sr, st, rep = fit_sub(S)
        V = M.profile_vectors(sr['best']['prm'], 0, spec['catz']['pooled']); al = M.align(V0, V); lab = pd.Series(sr['best']['R'][0].argmax(1), index=S.index)
        common = S.index.intersection(A.index)
        out['missing'][str(thr)] = dict(n=int(len(S)), **rep, cos={names[i]: float(c) for i, c in zip(al['ref'], al['cos'])}, rmsd={names[i]: float(r) for i, r in zip(al['ref'], al['rmsd'])},
                                        ARI_common=float(adjusted_rand_score(cls0.loc[common].values, lab.loc[common].values)),
                                        sizes={names[i]: float(np.mean(lab.values == j)) for i, j in zip(al['ref'], al['new'])})
        print(thr, out['missing'][str(thr)]['n'], out['missing'][str(thr)]['cos'], round(out['missing'][str(thr)]['ARI_common'], 3), flush=True)
elif part == 'regions':
    out['regions'] = {}
    for reg in ['Europe', 'Latin America & Caribbean', 'MENA', 'Asia', 'Sub-Saharan Africa']:
        S = A[A.region == reg]; D, sr, st, rep = fit_sub(S, n_init=500, n_final=100)
        out['regions'][reg] = dict(**compare(S, sr, st, spec['catz']['pooled']), **rep)
        print(reg, out['regions'][reg]['n'], {kk: round(v, 3) for kk, v in out['regions'][reg]['cos'].items()}, round(out['regions'][reg]['ARI'], 3), flush=True)
elif part == 'europe':
    out['europe'] = {}
    E = A[A.region == 'Europe']
    for w in (1, 2):
        S = E[E.wave == w]; D, sr, st, rep = fit_sub(S, n_init=500, n_final=100)
        out['europe'][f'w{w}'] = dict(**compare(S, sr, st, spec['catz'][str(w)]), **rep)
    # prevalence by wave within Europe from the pooled model (posterior)
    R = F['R']; m = (A.region == 'Europe').values
    out['europe']['pooled_model_prevalence'] = {f'w{w}': R[m & (A.wave.values == w)].mean(0).tolist() for w in (1, 2)}
    print(out['europe']['pooled_model_prevalence'], {w: out['europe'][w]['cos'] for w in ['w1', 'w2']})
elif part == 'multitool':
    S = A[(A.wave == 2) & (A.multi_tool == 0)]; D, sr, st, rep = fit_sub(S, n_init=500, n_final=100)
    out['multitool'] = dict(**compare(S, sr, st, spec['catz']['2']), **rep)
    print(out['multitool']['n'], out['multitool']['cos'], out['multitool']['sizes'])
elif part == 'classvar':
    # class-specific variances (registered variance structure) with Limitation Awareness categorical; admissibility rule
    out['classvar'] = {}
    for w in (1, 2):
        S = A[A.wave == w]; D = M.Data(S[CONT].values, S['cat'].values, C=5); Z = [S[CONT + ['z_limitation_aware']].values]
        sr = M.search(D, k, Z, n_init=500, n_final=100, master_seed=5 + w, var_mode='class')
        fm = sr['finals_meta']; adm = [f for f in fm if f['minvar'] >= .02]
        res = dict(n_final=len(fm), n_admissible=len(adm), best_ll=fm[0]['ll'], best_minvar=fm[0]['minvar'])
        if adm:
            # refit the best admissible solution
            best_adm = [d for d in sr['distinct'] if float(d['prm']['var'].min()) >= .02]
            if best_adm:
                b = M.fit(D, best_adm[0]['prm'], var_mode='class'); st = M.stats(D, b, k, var_mode='class')
                srb = dict(best=b)
                res.update(compare(S, srb, st, spec['catz'][str(w)]))
                res['rep10_admissible'] = int(sum(1 for f in adm if f['ll'] >= adm[0]['ll'] - 10))
        out['classvar'][f'w{w}'] = res
        print(w, {kk: v for kk, v in res.items() if kk not in ('profiles',)}, flush=True)
elif part == 'ars':
    # response-style sensitivity: all seven indicators residualised on the agreement-with-unrelated-items index
    # (within wave), limitation awareness then treated as continuous; class-invariant variances
    S = A.dropna(subset=['ars_z']).copy(); IND7 = CONT[:3] + ['z_limitation_aware'] + CONT[3:]
    for c in IND7:
        for w in (1, 2):
            m = S.wave == w; b = np.polyfit(S.loc[m, 'ars_z'], S.loc[m, c], 1)
            r = S.loc[m, c] - np.polyval(b, S.loc[m, 'ars_z']); S.loc[m, c + '_r'] = (r - r.mean()) / r.std()
    R7 = [c + '_r' for c in IND7]
    D = M.Data(S[R7].values); Z = [S[R7].values]
    sr = M.search(D, k, Z, n_init=500, n_final=100, master_seed=31, var_mode='equal'); st = M.stats(D, sr['best'], k)
    V = sr['best']['prm']['mu'][0]                                     # order: use, cap, trust, lim, eth, emo+, emo-
    V0r = V0[:, [0, 1, 2, 6, 3, 4, 5]]                                 # reorder pooled profile vectors to the same order
    al = M.align(V0r, V); lab = sr['best']['R'][0].argmax(1)
    out['ars'] = dict(n=int(len(S)), rep10=int((sr['lls'] >= sr['lls'].max() - 10).sum()), entropy=st['entropy'],
                      cos={names[i]: float(c) for i, c in zip(al['ref'], al['cos'])}, ARI=float(adjusted_rand_score(cls0.loc[S.index].values, lab)),
                      profiles={names[i]: V[j].tolist() for i, j in zip(al['ref'], al['new'])}, order=IND7,
                      sizes={names[i]: float(np.mean(lab == j)) for i, j in zip(al['ref'], al['new'])})
    print(out['ars']['cos'], out['ars']['ARI'], {kk: np.round(v, 2).tolist() for kk, v in out['ars']['profiles'].items()})
elif part == 'nine':
    # registered robustness comparison: the nine-indicator specification (outcomes and skills added as indicators)
    cont9 = CONT + ['z_outcomes', 'z_skills']
    S = A.dropna(subset=['z_outcomes', 'z_skills'])
    D, sr, st, rep = fit_sub(S, cont9)
    V = M.profile_vectors(sr['best']['prm'], 0, spec['catz']['pooled'])          # 8 continuous + limitation
    sh_new = [0, 1, 2, 3, 4, 5, 8]
    al = M.align(V0, V[:, sh_new]); lab = sr['best']['R'][0].argmax(1)
    out['nine'] = dict(n=int(len(S)), **rep, entropy=st['entropy'], min_size=st['min_size'], cos={names[i]: float(c) for i, c in zip(al['ref'], al['cos'])},
                       rmsd={names[i]: float(r) for i, r in zip(al['ref'], al['rmsd'])}, ARI=float(adjusted_rand_score(cls0.loc[S.index].values, lab)),
                       sizes={names[i]: float(np.mean(lab == j)) for i, j in zip(al['ref'], al['new'])}, profiles={names[i]: V[j].tolist() for i, j in zip(al['ref'], al['new'])},
                       indicators=cont9 + ['limitation(z)'])
    print(out['nine']['cos'], out['nine']['rmsd'], out['nine']['ARI'], out['nine']['sizes'])
out.setdefault('_secs', {})[part] = round(time.time() - t)
json.dump(out, open(fn, 'w'), indent=1)
