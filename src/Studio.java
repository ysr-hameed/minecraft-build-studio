package studio;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import static net.minecraft.class_2246.*;
import static java.lang.Math.*;
import java.util.*;
import java.nio.file.*;
public class Studio implements ModInitializer {
 public static volatile double[] cam,pose;
 public static volatile int shown=-1, captured=-1,limit;
 static java.nio.ByteBuffer buf;
 static java.io.OutputStream os;
 static Process proc;
 static byte[] pixels;
 static List<double[]> shots;
 public static void grab(){
  int f=shown;
  if(f<1||f==captured||f>limit)return;
  try{
  if(os==null){
   proc=new ProcessBuilder("ffmpeg","-loglevel","error","-n","-f","rawvideo","-pix_fmt","rgba","-s","720x1280","-r","24","-i","-","-vf","vflip,format=yuv420p","-threads","2","-preset","ultrafast","-crf","13","-c:v","libx264","raw.mkv").redirectError(new java.io.File("grab.log")).start();
   os=proc.getOutputStream();pixels=new byte[1280*720*4];buf=java.nio.ByteBuffer.allocateDirect(pixels.length);
  }
  buf.clear();org.lwjgl.opengl.GL11.glReadPixels(0,0,720,1280,6408,5121,buf);
  buf.get(pixels);os.write(pixels);
  if(f%48==0)System.out.println("FRAME "+f);
  if(f==limit){os.close();proc.waitFor();System.out.println("DONE");}
  captured=f;
  }catch(Exception e){throw new RuntimeException(e);}
 }
 
 public void onInitialize(){ServerTickEvents.END_SERVER_TICK.register(this::tick);}
 int x=-50,y=70,z=69,t=-1;
 class_3218 w;
 class_3222 p;
 double px=-4,py=0,pz=-.4;
 void set(int a,int b,int c,class_2248 m){w.method_8501(new class_2338(x+a,y+b,z+c),(m==field_28673||m==field_28674)?(class_2680)m.method_9564().method_11657(class_2397.field_11200,true):m.method_9564());}
 int i=0,held=-1,total; float yaw=180,pitch=0;
 List<String> steps;
 void tick(MinecraftServer s){
 if(s.method_3760().method_14571().isEmpty())return;
 p=s.method_3760().method_14571().get(0);w=s.method_30002();
 if(!s.method_27050(class_5218.field_24188).toAbsolutePath().normalize().equals(Path.of("saves/StudioTake").toAbsolutePath().normalize())){cam=null;pose=null;return;}
 if(t<0){
 if(!Files.isRegularFile(Path.of("setup")))return;
 if(!Files.exists(Path.of("go"))||Files.exists(Path.of("raw.mkv")))return;
 try{Files.delete(Path.of("setup"));}catch(Exception e){return;}
 try{steps=Files.readAllLines(Path.of("plan"));
 shots=Files.readAllLines(Path.of("timeline")).stream().map(l->Arrays.stream(l.split(" ")).mapToDouble(Double::parseDouble).toArray()).toList();}catch(Exception e){throw new RuntimeException(e);}
 Random r=new Random(41);
 for(int a=-17;a<=17;a++)for(int c=-12;c<=22;c++){
 for(int b=20;b>=0;b--)set(a,b,c,field_10124);
 for(int b=-4;b<0;b++)set(a,b,c,field_10219);
 if(abs(a)>6||abs(c)>9){int n=r.nextInt(24);if(n<7)set(a,0,c,n==0?field_10449:n==1?field_10182:field_10479);}
 }
 try{for(String line:Files.readAllLines(Path.of("site"))){String[] v=line.split(" ");set(Integer.parseInt(v[0]),Integer.parseInt(v[1]),Integer.parseInt(v[2]),(class_2248)class_2246.class.getField("field_"+v[3]).get(null));}}catch(Exception e){throw new RuntimeException(e);}
 limit=shots.size();System.out.println("READY");t=0;
 }
 if(t>=limit){if(captured==limit){cam=null;pose=null;p.method_5875(false);}return;}
 if(t>0&&captured<t)return;
 if(Files.exists(Path.of("go"))&&t<limit)t++;
 double[] q=shots.get(max(0,t-1));
 double dx=q[7]-q[10],dz=q[9]-q[12];
 cam=new double[]{x+.5+q[7],y+q[8],z+.5+q[9],180-toDegrees(atan2(dx,dz)),toDegrees(atan2(q[8]-q[11],hypot(dx,dz))),t};
 w.method_29199((long)q[13]);
 px=q[1];py=q[2];pz=q[3];
 p.method_5875(true);p.method_18800(0,0,0);
 float goal=(float)toDegrees(atan2(px-q[4],q[6]-pz)),look=(float)toDegrees(atan2(py+1.1-q[5],hypot(px-q[4],pz-q[6])));
 yaw+=max(-25,min(25,IEEEremainder(goal-yaw,360)));pitch+=max(-15,min(15,look-pitch));
 p.method_14251(w,x+.5+px,y+py,z+.5+pz,yaw,pitch);p.method_5847(yaw);p.method_5636(yaw);
 try{
 while(i<(int)q[0]){
 String[] row=steps.get(i).split(" "); int id=Integer.parseInt(row[4]);i++;
 if(id==0)continue;
 class_2248 m=(class_2248)class_2246.class.getField("field_"+id).get(null);
 if(held!=id){p.method_6122(class_1268.field_5808,new class_1799(m));held=id;}
 p.method_6104(class_1268.field_5808);
 set(Integer.parseInt(row[1]),Integer.parseInt(row[2]),Integer.parseInt(row[3]),m);
 System.out.println("PLACE "+(i-1)+" "+t);
 }
 }catch(Exception e){throw new RuntimeException(e);}
 pose=new double[]{x+.5+px,y+py,z+.5+pz};
 }
}
