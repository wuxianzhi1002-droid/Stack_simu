import com.comsol.model.*;
import com.comsol.model.util.*;
import java.util.*;
public class MeasureSpotV6 {
 public static void main(String[] args) throws Exception {
  Model m=ModelUtil.load("audit","prism_candidate_v6_solved.mph");
  m.result().numerical().create("val","Ray");
  m.result().numerical("val").set("data","ray1");
  m.result().numerical("val").set("innerinput","last");
  for(int o=1;o<=3;o++) {
   m.result().numerical("val").set("expr","gop.fs");
   double[][] fs=m.result().numerical("val").getReal(false,o);
   m.result().numerical("val").set("expr","gop.lambda0");
   m.result().numerical("val").set("unit","nm");
   double[][] wavelength=m.result().numerical("val").getReal(false,o);
   m.result().numerical("val").set("expr","qx");
   m.result().numerical("val").set("unit","mm");
   double[][] x=m.result().numerical("val").getReal(false,o);
   m.result().numerical("val").set("expr","qy");
   double[][] y=m.result().numerical("val").getReal(false,o);
   m.result().numerical("val").set("expr","qz");
   double[][] z=m.result().numerical("val").getReal(false,o);
   TreeMap<String,double[]> groups=new TreeMap<>();
   for(int i=0;i<fs.length;i++) {
    String key=String.format(java.util.Locale.ROOT,"%.6f",wavelength[i][0]);
    double[] v=groups.computeIfAbsent(key,k->new double[11]);
    int status=(int)Math.round(fs[i][0]); if(status>=0&&status<=4)v[status]++;
    if(status==2){v[5]+=x[i][0];v[6]+=y[i][0];v[7]+=z[i][0];v[8]+=x[i][0]*x[i][0];v[9]+=y[i][0]*y[i][0];v[10]+=z[i][0]*z[i][0];}
   }
   for(Map.Entry<String,double[]> entry:groups.entrySet()) {
    double[] v=entry.getValue();
    if(v[2]>0) System.out.printf(java.util.Locale.ROOT,"SPOT case=%d wavelength=%s sx_mm=%.6f sy_mm=%.6f sz_mm=%.6f%n",o,entry.getKey(),Math.sqrt(Math.max(0,v[8]/v[2]-Math.pow(v[5]/v[2],2))),Math.sqrt(Math.max(0,v[9]/v[2]-Math.pow(v[6]/v[2],2))),Math.sqrt(Math.max(0,v[10]/v[2]-Math.pow(v[7]/v[2],2))));
    System.out.printf(java.util.Locale.ROOT,"CASE=%d LAMBDA_NM=%s STATUS_UNRELEASED=%.0f ACTIVE=%.0f FROZEN=%.0f STUCK=%.0f LOST=%.0f FROZEN_MEAN_XYZ_MM=%.6f,%.6f,%.6f%n",o,entry.getKey(),v[0],v[1],v[2],v[3],v[4],v[2]>0?v[5]/v[2]:Double.NaN,v[2]>0?v[6]/v[2]:Double.NaN,v[2]>0?v[7]/v[2]:Double.NaN);
   }
  }
  ModelUtil.remove("audit");
 }
}
