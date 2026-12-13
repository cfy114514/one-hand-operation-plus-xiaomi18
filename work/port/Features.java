package port;
public final class Features {
 private static final Features F=new Features();
 public static Features getInstance(){return F;}
 public boolean getBoolean(String k){return false;}
 public String getString(String k){return k.endsWith("_CORNER_ROUND")?"1.0":"";}
 public int getInt(String k){return 0;}
}
