from pathlib import Path
import subprocess,json,os,sys,time
p=Path(__file__).resolve().parent
root=Path(r"D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64")
steps=[("compile",[str(root/"comsolcompile.exe"),"Stage0MinimalRay.java","Stage0Reopen.java"]),("solve",[str(root/"comsolbatch.exe"),"-np","4","-inputfile","Stage0MinimalRay.class","-batchlog","stage0_solve_comsol.log","-batchlogout","-nosave"]),("reopen",[str(root/"comsolbatch.exe"),"-np","4","-inputfile","Stage0Reopen.class","-batchlog","stage0_reopen_comsol.log","-batchlogout","-nosave"])]
results=[]
for name,cmd in steps:
 start=time.time()
 with (p/("stage0_"+name+"_stdout.log")).open("wb") as out,(p/("stage0_"+name+"_stderr.log")).open("wb") as err:
  r=subprocess.run(cmd,cwd=p,stdout=out,stderr=err)
 results.append({"step":name,"argv":cmd,"exit_code":r.returncode,"elapsed_s":round(time.time()-start,3)})
 (p/"stage0_command_results.json").write_text(json.dumps(results,indent=2),encoding="utf8")
 print(name,r.returncode,flush=True)
 if r.returncode:sys.exit(r.returncode)
