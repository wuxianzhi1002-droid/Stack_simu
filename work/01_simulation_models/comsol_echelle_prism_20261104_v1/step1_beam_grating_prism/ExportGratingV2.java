import com.comsol.model.*;
import com.comsol.model.util.*;
public class ExportGratingV2 {public static void main(String[] args) throws Exception {Model m=ModelUtil.load("g","D:/Program Files/COMSOL/COMSOL63/Multiphysics/applications/Ray_Optics_Module/Verification_Examples/diffraction_grating.mph");m.save("reference_grating.java","java");ModelUtil.remove("g");}}
