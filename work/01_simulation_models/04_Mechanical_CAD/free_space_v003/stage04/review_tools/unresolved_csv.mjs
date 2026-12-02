import fs from 'node:fs/promises';
import { Workbook } from '@oai/artifact-tool';
const wb=Workbook.create();
if (process.argv.includes('--help-csv')) {
  console.log(wb.help('workbook.toCSV', {include:'index,examples,notes',maxChars:2000}).ndjson);
} else {
  const output=process.argv[2];
  const p=JSON.parse(await fs.readFile(`${output}/parameters_resolved.json`,'utf8'));
  const s=wb.worksheets.add('Unresolved');
  const old=await fs.readFile('../../../free_space_v002/stage02/unresolved_parameters.csv','utf8');
  const prior=await Workbook.fromCSV(old,{sheetName:'Prior'});
  const previous=prior.worksheets.getItemAt(0).getUsedRange().values;
  const rows=[['parameter_id','component_id','parameter','proxy_value','required_evidence','impact'],...previous.slice(1)];
  const keys=['rf_center_thickness_mm','wafer_proxy_thickness_mm','oap_back_from_optical_center_mm','oap_mount_clocking_deg','upa_envelope_diameter_mm','upa_clearance_hole_mm','viewport_proxy_flange_thickness_mm','viewport_proxy_glass_inset_mm','source_proxy_front_from_focus_mm','aperture_proxy_housing_length_mm','lmr_proxy_outer_diameter_mm','lmr_proxy_depth_mm','iris_proxy_diameter_mm','iris_proxy_depth_mm','spectrometer_proxy_front_setback_mm','detector_keepout_mm','shutter_controller_proxy_dimensions_mm','gauge_proxy_envelope_mm'];
  keys.forEach((key,j)=>rows.push([`S4-${String(j+1).padStart(2,'0')}`,'v003 proxy',key,Array.isArray(p[key])?JSON.stringify(p[key]):p[key],'Manufacturer drawing / verified optical-to-mechanical datum','Nominal envelope only; update parameters and rebuild after confirmation.']));
  s.getRange(`A1:F${rows.length}`).values=rows;
  console.log((await wb.inspect({kind:'table',range:'Unresolved!A1:F6',include:'values',tableMaxRows:6,tableMaxCols:6})).ndjson);
  console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!',options:{useRegex:true,maxResults:20}})).ndjson);
  // Runtime has no documented CSV exporter: serialize the authored cell matrix.
  // Keep CSV, as requested; do not manufacture an extra XLSX deliverable.
  const csv=s.getUsedRange().values.map(row=>row.map(v=>'"'+String(v??'').replaceAll('"','""')+'"').join(',')).join('\r\n')+'\r\n';
  await fs.writeFile(`${output}/unresolved_parameters.csv`,'\uFEFF'+csv,'utf8');
  const verified=await Workbook.fromCSV(csv,{sheetName:'Check'});
  const saved=verified.worksheets.getItemAt(0).getUsedRange().values;
  if(saved.length!==rows.length || saved[0].length!==6) throw new Error('CSV shape mismatch');
  console.log(JSON.stringify({csv_rows:rows.length-1,csv_columns:6}));
}
