"""Compare engineering response knots against manufacturer PDF curves and rerank local Fisher bounds."""
from hashlib import sha256
from urllib.request import urlopen
from pmma_baseline import OUT, NOMINAL, detector
from designs import csv_table, quadrature_jacobian, noise_variance, TOL, PARAMS
from freeze import read, save
import numpy as np
import pymupdf

CURVES = (
    ("Si", "https://www.hamamatsu.com/content/dam/hamamatsu-photonics/sites/documents/99_SALES_LIBRARY/ssd/s1337_series_kspd1032e.pdf",
     1, 43, (85.611,249.126,190.,1000.), (324.667,140.341,0.,.7), (250,1050)),
    ("InGaAs", "https://www.hamamatsu.com/content/dam/hamamatsu-photonics/sites/documents/99_SALES_LIBRARY/ssd/g12180_series_kird1121e.pdf",
     2, 27, (83.360,267.589,800.,1900.), (575.660,391.431,0.,1.2), (900,1700)),
)

def interpolate_curve(page, index, x_coord, y_coord, wave):
    path=page.get_drawings()[index]
    if path["dashes"]!="[] 0" or not (1.25<path["width"]<1.35):
        raise ValueError("The manufacturer PDF drawing layout changed")
    t=np.linspace(0,1,121)
    samples=[]
    for kind,*points in path["items"]:
        xy=np.array([list(p) for p in points])
        if kind=="c":
            coeff=np.stack(((1-t)**3,3*t*(1-t)**2,3*t**2*(1-t),t**3),axis=1)
            samples.append(coeff@xy)
        elif kind=="l":
            samples.append(xy[:1]+t[:,None]*(xy[1:]-xy[:1]))
        else:
            raise ValueError(kind)
    points=np.concatenate(samples)
    def convert(x,c):
        a,b,lo,hi=c
        return lo+(hi-lo)*(x-a)/(b-a)
    order=np.argsort(points[:,0],kind="stable")
    wavelength=convert(points[order,0],x_coord)
    response=convert(points[order,1],y_coord)
    if wavelength[0]>wave[0] or wavelength[-1]<wave[-1]:
        raise ValueError("Incomplete detector curve coverage")
    return np.maximum(np.interp(wave,wavelength,response),0.)

def main():
    devices={}; sources={}
    for name,url,page,index,x,y,(lo,hi) in CURVES:
        with urlopen(url,timeout=30) as resource:
            data=resource.read()
        with pymupdf.open(stream=data,filetype="pdf") as document:
            plotted=document[page]
            w=np.arange(float(lo),float(hi)+1)
            response=interpolate_curve(plotted,index,x,y,w)
        devices[name]=(w,response)
        sources[name]={"url":url,"pdf_sha256":sha256(data).hexdigest(),"page":page+1}
    w=np.arange(250.,1701.)
    sw,sr=devices["Si"]; iw,ir=devices["InGaAs"]
    sr=np.interp(w,sw,sr,left=0,right=0)
    ir=np.interp(w,iw,ir,left=0,right=0)
    comparison=read(OUT/"design_b.json")
    baseline=detector(w,"II")[0]
    actual=np.where(w>1000,ir,sr)
    error=actual-baseline
    rows=[{"wavelength_nm":x,"Si_pdf_A_W":s,"InGaAs_pdf_A_W":i,"selected_pdf_A_W":a,"selected_used_A_W":b,
           "pdf_minus_used_A_W":e} for x,s,i,a,b,e in zip(w,sr,ir,actual,baseline,error)]
    csv_table(OUT/"b_detector_datasheet_vector.csv",rows)

    def alternate(wave,mode):
        resp,dark,rsh,cj=detector(wave,mode)
        manufacturer=np.interp(wave,w,actual)
        if mode=="I":
            manufacturer=np.where(wave<=1000,resp,manufacturer)
        return manufacturer,dark,rsh,cj

    sensitivity=[]
    for row in comparison["metrics"]:
        wave=np.asarray(row["wavelengths_nm"])
        j=quadrature_jacobian(wave,NOMINAL,row["material"])["j_phys"]
        var=noise_variance(wave,NOMINAL,row["material"],wide=True,detector_fn=alternate)
        scaled=(j/np.sqrt(var)[...,None]).reshape(-1,8)*TOL
        _,s,vh=np.linalg.svd(scaled,full_matrices=False)
        transform=(vh.T/s)*TOL[:,None]
        sigma=np.linalg.norm(transform,axis=1)
        record={"design":row["design"],"max_selected_curve_difference_A_W":
                float(max(abs(alternate(wave,row["material"])[0]-detector(wave,row["material"])[0])))}
        for key,v,prior in zip(PARAMS,sigma,row["crlb_1sigma"],strict=True):
            record[f"sigma_{key}"]=float(v)
            record[f"sigma_ratio_{key}"]=float(v/prior)
        sensitivity.append(record)

    csv_table(OUT/"b_detector_datasheet_sensitivity.csv",sensitivity)
    document={"pdf_sources":sources,"max_absolute_curve_difference_A_W":float(max(abs(error))),
              "rms_curve_difference_A_W":float(np.sqrt(np.mean(error**2))),
              "ratio_range_over_selected_K10":[min(r[k] for r in sensitivity for k in r if k.startswith("sigma_ratio")),
                                               max(r[k] for r in sensitivity for k in r if k.startswith("sigma_ratio"))],
              "PyMuPDF_version":str(pymupdf.VersionBind)}
    save(OUT/"b_detector_datasheet_validation.json",document)
    print(document,flush=True)

if __name__=="__main__":
    main()

