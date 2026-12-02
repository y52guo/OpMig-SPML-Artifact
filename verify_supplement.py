"""Recompute the supplementary paper tables from compact frozen ledgers."""
import csv
from pathlib import Path
from statistics import mean
import json

def verify(root):
    directory = root / 'evidence' / 'supplement'
    def read(name):
        with (directory / name).open(encoding='utf8', newline='') as f:
            return list(csv.DictReader(f))
    tokens = read('candidate_tokens.csv')
    means = {}
    for size in ('Small', 'Medium', 'Large', 'All'):
        by_method = {}
        for method in ('Direct', 'Agent'):
            rows = [r for r in tokens if r['method']==method and (size=='All' or r['size']==size)]
            total = sum(int(r['total_tokens']) for r in rows)
            passes = sum(int(r['smoke']) for r in rows)
            by_method[method] = dict(n=len(rows), mean=round(total/len(rows)), total=total,
                                      passes=passes, tokens_per_pass=total/passes)
        means[size] = by_method
    large = means['Large']
    reduction = 100*(1-large['Agent']['tokens_per_pass']/large['Direct']['tokens_per_pass'])
    assert round(reduction,1)==70.8
    assert [(m['Direct']['mean'], m['Agent']['mean']) for m in means.values()] == [(13289,51963),(45528,113719),(169130,395595),(69644,172637)]
    ablations = {}
    for name, smoke_key, token_key in [('stratified','corrected_smoke_pass','original_tokens'),('operator','smoke','total_tokens')]:
        table = {}
        data = read(name+'_ablation.csv')
        for arm in ('A0','A1','A2','A3'):
            rows = [r for r in data if r['arm']==arm]
            assert len({r['repository'] for r in rows})==len(rows)==6
            # Infrastructure interruptions remain in the six allocated cases.
            table[arm] = [sum(r[k]=='1' for r in rows) for k in ('initial_build','build',smoke_key)] + [round(mean(int(r[token_key]) for r in rows))]
        ablations[name] = table
    assert list(ablations['stratified'].values())==[[3,3,3,59829],[4,4,4,175225],[4,5,4,77669],[3,5,4,198568]]
    assert list(ablations['operator'].values())==[[0,0,0,76792],[1,1,1,219538],[0,2,2,149242],[0,2,2,300746]]
    numerics = read('paired_numerics.csv')
    assert len(numerics)==5 and sum(r['verdict']=='PASS' for r in numerics)==4
    assert [(int(r['float_entries']),int(r['violating_float_entries']),float(r['atol']),float(r['rtol'])) for r in numerics]==[(2048,0,1e-4,1e-3),(16000,0,1e-5,1e-4),(90000,0,1e-4,1e-3),(90000,0,1e-4,1e-3),(90000,1,1e-4,1e-3)]
    cass = read('cass_larger12.csv')
    native = {r['task'] for r in cass if r['method']=='native' and r['platform_aware']=='1'}
    counts = {}
    for method in ('hipify','direct','cass7b','boundx'):
        rows = [r for r in cass if r['method']==method]
        assert len({r['task'] for r in rows})==len(rows)==12 and len(native)==10
        counts[method] = [sum(r['build']=='1' for r in rows),sum(r['platform_aware']=='1' for r in rows),sum(r['platform_aware']=='1' and r['task'] in native for r in rows)]
    assert list(counts.values())==[[11,10,10],[11,10,10],[10,9,9],[12,10,10]]
    return dict(table5=means,large_token_reduction_percent=reduction,ablations=ablations,numerical_pairs_passed=4,table9=counts)

if __name__=='__main__':
    print(json.dumps(verify(Path(__file__).resolve().parent),indent=2))
