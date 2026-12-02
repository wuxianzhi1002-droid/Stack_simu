from pathlib import Path
import subprocess,json,time,sys
p=Path(__file__).resolve().parent;r=Path(r"D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64")
steps=[("compile_reopen_v2",[str(r/"comsolcompile.exe"),"Stage0ReopenV2.java"]),("reopen_v2",[str(r/"comsolbatch.exe"),"-np","4","-inputfile","Stage0ReopenV2.class","-batchlog","stage0_reopen_v2_comsol.log","-batchlogout","-nosave"])]
res=[]
for name,cmd in steps:
 start=time.time()
 with (p/("stage0_"+name+"_stdout.log")).open("wb") as out,(p/("stage0_"+name+"_stderr.log")).open("wb") as err:r0=subprocess.run(cmd,cwd=p,stdout=out,stderr=err)
 res.append({"step":name,"argv":cmd,"exit_code":r0.returncode,"elapsed_s":round(time.time()-start,3)})
 (p/"stage0_reopen_v2_command_results.json").write_text(json.dumps(res,indent=2),encoding="utf8");print(name,r0.returncode,flush=True)
 if r0.returncode:sys.exit(r0.returncode)
