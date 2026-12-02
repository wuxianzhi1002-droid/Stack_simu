import com.comsol.model.*;
import com.comsol.model.util.*;
import java.util.Arrays;
public class AuditEchelle {
  public static void main(String[] args) throws Exception {
    Model model = ModelUtil.load("audit", "cross_grating_echelle_solved_v1.mph");
    System.out.println("STUDIES=" + Arrays.toString(model.study().tags()));
    for (String tag : model.sol().tags()) {
      System.out.println("SOLUTION=" + tag + " EMPTY=" + model.sol(tag).isEmpty() + " PVALS=" + Arrays.toString(model.sol(tag).getPVals()));
    }
    for (String tag : model.result().tags()) {
      System.out.println("PLOT=" + tag + " LABEL=" + model.result(tag).label());
    }
    ModelUtil.remove("audit");
  }
}
