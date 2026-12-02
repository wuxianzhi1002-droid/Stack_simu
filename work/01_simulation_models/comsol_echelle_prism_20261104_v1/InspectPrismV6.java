import com.comsol.model.*;
import com.comsol.model.util.*;
import java.util.Arrays;
import java.io.File;

public class InspectPrismV6 {
  public static void main(String[] args) throws Exception {
    String path = "prism_candidate_v6_solved.mph";
    Model model = ModelUtil.load("audit", path);
    System.out.println("AUDIT_MODEL=" + path);
    System.out.println("STUDIES=" + Arrays.toString(model.study().tags()));
    System.out.println("SOLUTIONS=" + Arrays.toString(model.sol().tags()));
    for (String tag : model.sol().tags()) {
      System.out.println("SOLUTION=" + tag + " EMPTY=" + model.sol(tag).isEmpty());
      try { System.out.println("PVALS=" + Arrays.toString(model.sol(tag).getPVals())); }
      catch (Exception ex) { System.out.println("PVALS_ERROR=" + ex.getMessage()); }
    }
    System.out.println("RESULTS=" + Arrays.toString(model.result().tags()));
    for (String tag : model.result().tags()) {
      System.out.println("PLOT=" + tag + " LABEL=" + model.result(tag).label());
      try {
        model.result(tag).run();
        String exportTag = "export_" + tag;
        model.result().export().create(exportTag, tag, "Image");
        model.result().export(exportTag).set("pngfilename", "prism_v6_result_" + tag + ".png");
        model.result().export(exportTag).run();
        System.out.println("IMAGE_OK=" + tag);
      } catch (Exception ex) { System.out.println("IMAGE_ERROR=" + tag + " " + ex.toString()); }
    }
    ModelUtil.remove("audit");
  }
}
