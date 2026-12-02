"""Recalculate the SPML 39-repository audit. Python standard library only."""
from pathlib import Path
from collections import Counter
from fractions import Fraction
from math import comb
import argparse
import csv
import hashlib
import json
import re
import zipfile

TABLE3 = {'Small': (13,6,6,7,7,12,12), 'Medium': (15,5,4,7,7,15,11),
          'Large': (11,1,1,1,1,8,8), 'Total': (39,12,11,15,15,35,31)}
TABLE4 = {('A','B'):(3,7,'0.3438','0.3438'),('A','C'):(0,20,'0.0000019','0.0000057'),
          ('B','C'):(1,17,'0.0001450','0.0002899')}
STRATA = ('Small','Medium','Large','Total')
SHA40 = re.compile(r'^[0-9a-f]{40}$')

def load_rows(root, name):
    with (root/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def open_json(root, member):
    rel = Path(member)
    if rel.is_absolute() or '..' in rel.parts:
        raise ValueError(f'Path outside audit bundle: {member}')
    return json.loads((root/rel).read_text(encoding='utf-8-sig'))

def table3(records, rows, prefix):
    grouped = {s:[r for r in records if r['size_stratum']==s or s=='Total'] for s in STRATA}
    return {s:(len(group),*(sum(rows[r['original_experiment_no'],a][prefix+'_'+k]=='PASS'
                               for r in group) for a in 'ABC' for k in ('build','smoke')))
            for s,group in grouped.items()}

def table4(records, rows, prefix):
    pairs={}
    for i,j in (('A','B'),('A','C'),('B','C')):
        grid=Counter((rows[r['original_experiment_no'],i][prefix+'_smoke']=='PASS',
                      rows[r['original_experiment_no'],j][prefix+'_smoke']=='PASS') for r in records)
        b,c=grid[True,False],grid[False,True]
        n=b+c
        exact=min(Fraction(1),Fraction(2*sum(comb(n,k) for k in range(min(b,c)+1)),2**n))
        pairs[i,j]=dict(b=b,c=c,both_pass=grid[True,True],neither_pass=grid[False,False],exact=exact)
    running=Fraction(0)
    for rank,key in enumerate(sorted(pairs,key=lambda x:pairs[x]['exact'])):
        running=min(Fraction(1),max(running,(len(pairs)-rank)*pairs[key]['exact']))
        pairs[key]['holm']=running
    return pairs

def classify(value):
    names={'BUILD_PASS':'PASS','BUILD_FAIL':'FAIL','SMOKE_PASS':'PASS','SMOKE_FAIL':'FAIL',
           'PASS':'PASS','FAIL':'FAIL','SKIPPED':'NOT_RUN','NOT_TESTED':'NOT_RUN','NOT_RUN':'NOT_RUN','—':'NOT_RUN'}
    return names.get(value,value)

def continuation_status(root, methods, chains):
    if not chains or 'continuation_evidence_class' not in chains[0]:
        return {}
    groups=Counter(x['continuation_evidence_class'] for x in chains)
    assert groups=={'EXACT_SELECTED_COMPILER':17,'HARNESS_RUNNER_CONTEXT_NOT_EXECUTABLE':6,'HISTORICAL_ROUTE_MATCH_ONLY':94}
    attach=root/'evidence/continuation'
    if attach.is_dir():
        proof=open_json(root,'evidence/continuation/toolchain_scope_counts.json')
        assert proof['original_100_same_route_counts']=={'original route observed':100,
            'within recorded process lifetime':76,'outside recorded process lifetime':24}
        route=load_rows(attach,'toolchain_batch_route_map.csv')
        assert len(route)==100
        for row in route:
            r=open_json(root,row['evidence'])
            assert r['run_id']==row['run'] and r['arm']==row['arm']
            assert r['compiler_banner_logged_in_job_response'] is False
        repairs=load_rows(attach,'repair_trace_39.csv')
        assert len(repairs)==39
        assert sum(x['controlled_initial_mandatory_build']=='FAIL' for x in repairs)==12
        assert sum(x['controlled_recovered_before_harness']=='YES' for x in repairs)==7
        assert sum(x['c17_lifecycle_initial_compile']=='FAIL' for x in repairs)==5
        assert sum(x['c17_lifecycle_repaired_build']=='PASS' for x in repairs)==3
        sph=load_rows(attach,'SPH_CUDA_HARNESS_CHANGE.csv')
        assert len(sph)==3 and {x['arm'] for x in sph}==set('ABC')
        for row in sph:
            assert row['october_build']=='FAIL' and row['november02_build']==row['november02_gpu_smoke']=='PASS'
            assert row['additional_model_calls']==row['additional_model_repair_rounds']=='0'
            assert row['frozen_file_hashes_unchanged']=='YES'
        for r in chains:
            for evidence in r['continuation_evidence_paths'].split(' | '):
                assert (root/evidence).is_file(),evidence
    return dict(groups)

def verify(root):
    reps=load_rows(root,'repository_manifest_39.csv')
    results=load_rows(root,'per_method_results_117.csv')
    chains=load_rows(root,'toolchain_manifest.csv')
    commits=load_rows(root,'commit_hash_verification.csv')
    ids={r['original_experiment_no'] for r in reps}
    assert len(ids)==len(reps)==39 and len({r['repository'] for r in reps})==39
    assert {int(r['paper_no']) for r in reps}==set(range(1,40))
    assert {int(i) for i in ids}==set(range(1,41))-{9}
    rows={(r['original_experiment_no'],r['arm']):r for r in results}
    chain_rows={(r['original_experiment_no'],r['arm']):r for r in chains}
    crows={r['original_experiment_no']:r for r in commits}
    assert len(results)==len(rows)==len(chains)==len(chain_rows)==117
    assert rows.keys()==chain_rows.keys()=={(i,a) for i in ids for a in 'ABC'}
    assert set(crows)==ids and len(commits)==39
    artifacts=(root/'evidence').is_dir()
    for r in reps:
        ident=r['original_experiment_no']
        commit=crows[ident]
        assert SHA40.fullmatch(commit['historical_commit_sha']) and commit['current_head_used']=='NO'
        assert commit['historical_commit_sha']==r['historical_commit_sha']
        assert commit['upstream_commit_existence'].startswith('verified_')
        loc=int(r['cuda_loc'])
        assert r['size_stratum']==('Small' if loc<=500 else 'Medium' if loc<=2000 else 'Large')
        if artifacts:
            manifest=open_json(root,commit['historical_manifest_ref'])
            config=open_json(root,commit['run_input_config_ref'])
            assert manifest['commit'].lower()==commit['historical_commit_sha']
            assert config['repository']['zip_sha256']==commit['selected_abc_or_ab_run_input_sha256']
        for a in 'ABC':
            m=rows[ident,a]
            assert m['repository']==r['repository'] and m['upstream_commit_sha']==r['historical_commit_sha']
            assert m['paper_reconciled_build']==r[a+'_build'] and m['paper_reconciled_smoke']==r[a+'_smoke']
            assert chain_rows[ident,a]['paper_selected_toolchain_class']==m['paper_result_compiler_class']
            for stage in ('original','paper_reconciled'):
                assert m[stage+'_build'] in ('PASS','FAIL') and m[stage+'_smoke'] in ('PASS','FAIL','NOT_RUN')
                assert not (m[stage+'_smoke']=='PASS' and m[stage+'_build']!='PASS')
            if not artifacts:continue
            result=open_json(root,m['bundled_result_ref'])
            if m['original_result_source']=='historical_selected':
                assert m['original_run_or_task_id']==result['run_id']
                assert m['method_execution_input_or_selected_artifact_sha256']==result['zip_sha256']
                assert classify(result['build_verdict'])==m['original_build']
                if m['original_build']=='PASS':
                    assert classify(result['functional_verdict'])==m['original_smoke']
                if a=='C':
                    assert int(m['opmig_model_repair_rounds'])==result['repair_rounds']
            else:
                smoke=open_json(root,m['bundled_log_ref'])
                assert classify(result['BUILD'])==m['original_build']
                assert classify(smoke['GPU_SMOKE'])==m['original_smoke']
            reval=m['historical_harness_reevaluation_ref']
            if reval:
                rr=open_json(root,reval)
                assert rr['run_id']==m['historical_harness_reevaluation_id'] and rr['original_run_id']==m['original_run_or_task_id']
                assert rr['frozen_tree_unchanged'] is True and rr['model_calls']==rr['additional_repair_rounds']==0
                assert classify(rr['build'])==m['paper_reconciled_build']
                assert classify(rr['smoke'])==m['paper_reconciled_smoke']
    histogram=Counter(int(r['opmig_model_repair_rounds']) for r in reps)
    trial=[r for r in reps if r['opmig_initial_mandatory_build'] in ('PASS','FAIL')]
    trial_recovered=sum(r['opmig_initial_mandatory_build']=='FAIL' and rows[r['original_experiment_no'],'C']['original_build']=='PASS' for r in trial)
    missing_start=len(reps)-len(trial)
    versioned=table3(reps,rows,'paper_reconciled')
    historical=table3(reps,rows,'original')
    paired=table4(reps,rows,'paper_reconciled')
    historical_pairs=table4(reps,rows,'original')
    t3_diffs={s:(versioned[s],TABLE3[s]) for s in STRATA if versioned[s]!=TABLE3[s]}
    t4_diffs={}
    for pair, row in paired.items():
        eb,ec,ep,eh=TABLE4[pair]
        pp=f"{float(row['exact']):.{len(ep.partition('.')[2])}f}"
        hh=f"{float(row['holm']):.{len(eh.partition('.')[2])}f}"
        got=(row['b'],row['c'],pp,hh)
        if got!=(eb,ec,ep,eh):t4_diffs[''.join(pair)]={'computed':got,'paper':(eb,ec,ep,eh)}
    pair_view=lambda values:{a+'/'+b:{**{k:v for k,v in item.items() if k not in {'exact','holm'}},
        'exact_p':float(item['exact']),'holm_p':float(item['holm'])} for (a,b),item in values.items()}
    recovered_source=[dict(repository=row['repository'],arm=row['arm'],original=row['original_build']+'/'+row['original_smoke'],
                           versioned=row['paper_reconciled_build']+'/'+row['paper_reconciled_smoke'],run=row['historical_harness_reevaluation_id'])
                      for row in results if row['historical_harness_reevaluation_id']]
    return {
        'repositories':len(reps),'method_rows':len(results),'historical_commit_verified':len(commits),
        'selected_toolchains':Counter(c['paper_selected_toolchain_class'] for c in chains),
        'historical_toolchains':Counter(c['original_toolchain_class'] for c in chains),
        'continuation_toolchain_evidence':continuation_status(root,results,chains),
        'table3_frozen_original':historical,'table3_harness_reevaluation_view':versioned,'table3_differences':t3_diffs,
        'table4_frozen_original':pair_view(historical_pairs),'table4_harness_reevaluation_view':pair_view(paired),'table4_differences':t4_diffs,
        'opmig_percentages':{'build':100*versioned['Total'][5]/39,'smoke':100*versioned['Total'][6]/39},
        'model_repair_rounds':sum(n*k for k,n in histogram.items()),'model_repair_histogram':dict(sorted(histogram.items())),
        'trial_mandatory_initial_build':{'observed':len(trial),'pass':sum(r['opmig_initial_mandatory_build']=='PASS' for r in trial),
                                        'fail':sum(r['opmig_initial_mandatory_build']=='FAIL' for r in trial),
                                        'recoveries_in_original_run':trial_recovered,'cohort_only':True},
        'rest_missing_same_protocol_initial_build':missing_start,
        'paper_initial_failure_claim_20_and_recovery_15':'not independently reproducible from same-protocol mandatory-target initial traces',
        'archived_reevaluations':recovered_source,'underlying_sidecars_checked':artifacts
    }

def check_zip(path):
    with zipfile.ZipFile(path) as z:
        bad=z.testzip()
        if bad:raise ValueError(f'ZIP member corrupted: {bad}')
        expected={}
        for line in z.read('SHA256SUMS.txt').decode('utf-8').splitlines():
            digest,name=line.split('  ',1)
            expected[name]=digest
        assert len(z.namelist())==len(expected)+1
        for name,digest in expected.items():
            with z.open(name) as f:
                assert hashlib.file_digest(f,'sha256').hexdigest()==digest,name

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--archive',type=Path)
    args=parser.parse_args()
    if args.archive:check_zip(args.archive)
    result=verify(args.directory)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if result['table3_differences'] or result['table4_differences']:
        raise SystemExit(2)

if __name__=='__main__':main()

