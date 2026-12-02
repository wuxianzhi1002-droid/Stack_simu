"""Single-worker local optical simulation service."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from threading import Lock, Event
import hashlib
import io
import json
import uuid
from functools import lru_cache
import numpy as np
from flask import Flask, jsonify, request, send_from_directory, Response
from simulator import DEFAULT, ROOT, simulate, validate, Cancelled, KERNEL_VERSION

HERE = Path(__file__).resolve().parent
OUTPUT = ROOT / "work/04_results_and_datasets/optical_spectrum_web_multi_roi_20261009"
app = Flask(__name__,static_folder=str(HERE/"static"),static_url_path="/static")
app.config["MAX_CONTENT_LENGTH"] = 32768
pool = ThreadPoolExecutor(max_workers=1)
lock = Lock()
jobs = {}
active = None


def snapshot(job):
    return {k:v for k,v in job.items() if k not in ("cancel","result")}


def compute(job_id):
    global active
    job = jobs[job_id]
    def progress(value,message):
        with lock:
            job.update(progress=round(value,1),message=message)
    try:
        result = simulate(job["parameters"],progress,job["cancel"].is_set)
        folder = OUTPUT / job_id
        folder.mkdir(parents=True,exist_ok=False)
        (folder/"result.json").write_text(json.dumps(result,ensure_ascii=False),encoding="utf-8")
        np.savez_compressed(folder/"spectrum.npz",wavelength_nm=result["wavelength_nm"],
                            spectrum=result["spectrum"],plane_spectrum=result["plane_spectrum"],
                            parameters_json=json.dumps(result["parameters"]),checks_json=json.dumps(result["checks"]))
        np.savez_compressed(folder/"multi_roi.npz",wavelength_nm=result["wavelength_nm"],
                            roi_spectra=np.array([c["spectrum"] for c in result["roi_channels"]]),
                            roi_ids=np.array([c["id"] for c in result["roi_channels"]]),
                            roi_centers_um=np.array([[c["x_um"],c["y_um"]] for c in result["roi_channels"]]),
                            roi_center_gaps_um=np.array([c["center_gap_um"] for c in result["roi_channels"]]),
                            parameters_json=json.dumps(result["parameters"]),checks_json=json.dumps(result["checks"]))
        with lock:
            job.update(state="done",progress=100,message="计算完成",result=result,
                       elapsed_seconds=result["elapsed_seconds"])
    except Cancelled:
        with lock:
            job.update(state="cancelled",message="计算已停止")
    except Exception as error:
        app.logger.exception("Simulation failed")
        with lock:
            job.update(state="error",message=f"{type(error).__name__}: {error}")
    finally:
        with lock:
            active = None


@app.get("/")
def index():
    return send_from_directory(HERE/"static","index.html")


@lru_cache(maxsize=1)
def plotly_source():
    from plotly.offline import get_plotlyjs
    return get_plotlyjs()


@app.get("/assets/plotly.js")
def plotting_library():
    return Response(plotly_source(),mimetype="application/javascript")


@app.get("/api/defaults")
def defaults():
    return jsonify(DEFAULT)


@app.get("/api/status")
def status():
    with lock:
        return jsonify(kernel_version=KERNEL_VERSION,active_job=active)


@app.get("/api/reference")
def reference():
    source = ROOT/"work/04_results_and_datasets/open_optics_accuracy_20261008_run01/fullband_spectrum.npz"
    a = np.load(source)
    archived_parameters = dict(DEFAULT,roi_layout="single",pupil_radial=64,pupil_azimuthal=256,roi_radial=12,roi_azimuthal=48)
    return jsonify(parameters=archived_parameters,wavelength_nm=a["wavelength_nm"].tolist(),
                   spectrum=a["R"].tolist(),plane_spectrum=None,
                   checks={"status":"archived","description":"2026-10-08已保存的硬边光斑光谱：N512、pupil64×256、ROI12×48、谱节点0.625 nm；不是网页默认联合加密配置。"},
                   warnings=["初始图为历史名义光谱；修改参数后须点击计算，才会得到新结果。"],
                   elapsed_seconds=None,random_noise=False,
                   provenance=str(source.relative_to(ROOT)),
                   source_sha256=hashlib.sha256(source.read_bytes()).hexdigest())


@app.post("/api/jobs")
def create_job():
    global active
    try:
        parameters = validate(request.get_json(silent=True))
    except ValueError as error:
        return jsonify(error=str(error)),400
    with lock:
        if active:
            return jsonify(error="已有计算正在运行，请等待或停止该任务。",job_id=active),409
        job_id = datetime.now().strftime("%Y%m%dT%H%M%S")+"_"+uuid.uuid4().hex[:8]
        jobs[job_id] = dict(id=job_id,state="running",progress=0,
                            message="准备计算",parameters=parameters,cancel=Event())
        active = job_id
        pool.submit(compute,job_id)
    return jsonify(id=job_id),202


@app.get("/api/jobs/<job_id>")
def get_job(job_id):
    with lock:
        job = jobs.get(job_id)
        if job is None:
            return jsonify(error="任务不存在。"),404
        return jsonify(snapshot(job))


@app.post("/api/jobs/<job_id>/cancel")
def cancel_job(job_id):
    with lock:
        job = jobs.get(job_id)
        if job is None:
            return jsonify(error="任务不存在。"),404
        job["cancel"].set()
    return jsonify(ok=True)


@app.get("/api/jobs/<job_id>/result")
def result(job_id):
    with lock:
        job = jobs.get(job_id)
        if job is None:
            return jsonify(error="任务不存在。"),404
        if job["state"] != "done":
            return jsonify(error="任务尚无完成结果。"),409
        return jsonify(job["result"])


@app.get("/api/jobs/<job_id>/download/<kind>")
def download(job_id,kind):
    with lock:
        job = jobs.get(job_id)
        if job is None or job["state"] != "done":
            return jsonify(error="任务尚无完成结果。"),404
        result = job["result"]
    if kind == "csv":
        stream = io.StringIO()
        stream.write("# parameters="+json.dumps(result["parameters"],ensure_ascii=False)+"\n")
        stream.write("# checks="+json.dumps(result["checks"],ensure_ascii=False)+"\n")
        channels=result["roi_channels"]
        stream.write("wavelength_nm,"+",".join("ROI_"+c["id"] for c in channels)+",parallel_tmm\n")
        for row in zip(result["wavelength_nm"],*[c["spectrum"] for c in channels],result["plane_spectrum"]):
            stream.write(",".join(f"{x:.12g}" for x in row)+"\n")
        return Response("\ufeff"+stream.getvalue(),mimetype="text/csv",
                        headers={"Content-Disposition":f'attachment; filename="{job_id}.csv"'})
    if kind in ("npz","json"):
        return send_from_directory(OUTPUT/job_id,"multi_roi.npz" if kind=="npz" else "result.json",as_attachment=True)
    return jsonify(error="下载格式无效。"),400


if __name__ == "__main__":
    app.run(host="127.0.0.1",port=8767,threaded=True,debug=False,use_reloader=False)
