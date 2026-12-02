"""One-shot new-instance disk initialization, explicitly authorized after identity change."""
import json
from collect_nodes import ROOT,OUT,save,sha
from cloud_ops import run

if __name__=='__main__':
    receipt=OUT/'current_disk_authorization.json'
    save(receipt,{'user_authorized':True,'scope':'Current blank /dev/vdb 20GiB only',
         'expected_hostname':'cvm-para-ubuntu-20261020195904','previous_disk_not_reformatted':True,
         'expected_previous_UUID_absent':'512de354-80a6-49bc-a0a5-751e7167721b',
         'status':'STARTING_UNKNOWN_DO_NOT_RETRY'})
    source=ROOT/'work/06_environment/04_Environment_Config/rented_gpu_host_20261020_v1/prepare_disk.sh'
    script="test \"$(hostname)\" = cvm-para-ubuntu-20261020195904 || exit 90\n"+source.read_text()
    target=OUT/'authorized_current_disk.sh'
    with target.open('x',encoding='utf-8',newline='\n') as f:f.write(script)
    folder=run('initialize_current_disk','bash -s',timeout=60,input=script.encode())
    text=(folder/'stdout.log').read_text()
    assert 'AUTHORIZED_FORMAT_AND_MOUNT_COMPLETE' in text
    uuid=[line.split('=',1)[1] for line in text.splitlines() if line.startswith('DATA_DISK_UUID=')][0]
    assert uuid!='512de354-80a6-49bc-a0a5-751e7167721b'
    save(OUT/'current_disk_complete.json',{'pass':True,'uuid':uuid,'evidence':str(folder),
         'script_sha256':sha(target),'previous_disk_not_modified':True})
    print(json.dumps({'disk_pass':True,'uuid':uuid}),flush=True)
