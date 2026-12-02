"""Independent serialization repair; no change to optical inputs or diagnostic formulas."""
from pathlib import Path
source=Path(__file__).with_name('diagnose_reflection.py')
text=source.read_text(encoding='utf-8').replace("folder=OUT/'reflection_diagnostic_01'","folder=OUT/'reflection_diagnostic_02'")
text=text.replace("row['reflection_law_pass']=row['reflection_law_vector_error_max']<1e-10 and side_product.max()<0", "row['reflection_law_pass']=bool(row['reflection_law_vector_error_max']<1e-10 and side_product.max()<0)")
text=text.replace("row['forward_3_to_5_pass']=segments['3_to_5'].min()>0", "row['forward_3_to_5_pass']=bool(segments['3_to_5'].min()>0)")
exec(compile(text,str(source)+' [serialization v2]','exec'),{'__name__':'__main__','__file__':__file__})
