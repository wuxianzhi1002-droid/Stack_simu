"""Transfer the three previously validated large seed/environment archives once."""
from concurrent.futures import ThreadPoolExecutor
import cloud_ops as ops

if __name__=='__main__':
    results=ops.ROOT/'work/04_results_and_datasets'
    files=[(ops.OUT/'cloud_bundle.tar.gz','cloud_bundle.tar.gz','ef66379cab163077bfcd1822984390de2131ca3d01a0aece8d8f9e0453172b83'),
           (results/'system_realism_stage2_scxm685_migration_20261020_v1/python_offline_v1/python_packages.tar',
            'python_packages.tar','08fb76a79cf921c87fe0ee38e14bdd84297a21818de0dc84ea08f791883f86d2'),
           (results/'system_realism_stage2_account_migration_20261020_v1/offline_environment_v4/wheels.tar',
            'wheels.tar','8d4f1a8df2a1e9b3a4cb9f78b3b16d83373880992ef69b72ab5e1815943e1cbf')]
    # Core Python hash comes from its persisted original manifest, not a guessed digest.
    import json
    core=json.loads((files[1][0].parent/'manifest.json').read_text())
    files[1]=(files[1][0],files[1][1],core['archive_sha256'])
    for path,name,digest in files:assert ops.sha(path)==digest,name
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(lambda item:ops.upload(item[0],item[1]),files))
