package port;
public class Blur {
 public static class Builder {
  public Builder(int i){}
  public Builder setRadius(int i){return this;}
  public Builder setBackgroundColor(int i){return this;}
  public Builder setBackgroundCornerRadius(float f){return this;}
  public Blur build(){return new Blur();}
 }
}
