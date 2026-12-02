"""Archive exact primary-source pages and used installed catalog record."""
from pathlib import Path
import argparse,datetime,hashlib,json,sys
from nominal_train import ANALYSIS
sys.path.insert(0,str(ANALYSIS/'commercial_oap_validation_20261019_v1'))
from collect_vendor_assets import fetch
PAGES={
 'EO_25469':'https://www.edmundoptics.com/p/254mm-dia-x-2032mm-efl-enhanced-deep-uv-duv-90-off-axis-mirror/51231/',
 'EO_34242':'https://www.edmundoptics.com/p/25mm-dia-uncoated-fused-silica-wedged-window/3629/',
 'Energetiq_FAQ':'https://www.energetiq.com/faq',
 'POP_coordinates':'https://ansyshelp.ansys.com/public/Views/Secured/Zemax/v251/en/OpticStudio_User_Guide/OpticStudio_Help/topics/Physical_Optics_Propagation_POP_Results.html',
 'POP_physical_surface':'https://ansyshelp.ansys.com/public/Views/Secured/Zemax/v251/en/OpticStudio_User_Guide/OpticStudio_Help/topics/Physical_Optics.html'}
def digest(data):return hashlib.sha256(data).hexdigest()
def main(out):
    out=out.resolve();out.mkdir(parents=True,exist_ok=False)
    report={'time':datetime.datetime.now().astimezone().isoformat(),'sources':[],'collector_sha256':digest(Path(__file__).read_bytes())}
    for name,url in PAGES.items():
        row={'id':name,'url':url}
        try:
            data,info=fetch(url);target=out/(name+'.html');target.write_bytes(data)
            row.update(info,path=str(target),sha256=digest(data),bytes=len(data))
        except Exception as ex:row['error']=str(ex)
        report['sources'].append(row);print(name,row.get('bytes',row.get('error')),flush=True)
    cat=Path('D:/Users/wuxianzhi/Documents/Zemax/Glasscat/CORNING.AGF');data=cat.read_bytes()
    lines=data.decode('utf-8-sig').splitlines();start=next(i for i,t in enumerate(lines) if t.startswith('NM C79-80 '))
    stop=next(i for i in range(start+1,len(lines)) if lines[i].startswith('NM '))
    extract='\n'.join(lines[start:stop])+'\n';target=out/'C79-80_record.agf';target.write_text(extract,encoding='utf-8')
    report['catalog']={'original':str(cat),'original_sha256':digest(data),'extract':str(target),'extract_sha256':digest(target.read_bytes()),
                       'lines_one_based':[start+1,stop],'bulk_absorption_record_present':any(t.startswith('IT ') for t in lines[start:stop])}
    (out/'catalog_sources.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return 0 if all('sha256' in r for r in report['sources']) else 1
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);sys.exit(main(p.parse_args().output))
