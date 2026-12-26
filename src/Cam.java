package studio.m;
import studio.Studio;
import net.minecraft.*;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
@Mixin(class_4184.class)
public abstract class Cam {
 @Shadow private boolean field_18719;
 @Shadow protected abstract void method_19327(double x,double y,double z);
 @Shadow protected abstract void method_19325(float yaw,float pitch);
 @Inject(method="method_19321",at=@At("TAIL"))
 private void shoot(CallbackInfo ci){
 double[] p=Studio.cam;if(p==null)return;
 field_18719=true;
 Studio.shown=(int)p[5];double[] xyz=Studio.pose;var pp=class_310.method_1551().field_1724;if(xyz!=null&&pp!=null){pp.method_23327(xyz[0],xyz[1],xyz[2]);pp.field_6014=pp.field_6038=xyz[0];pp.field_6036=pp.field_5971=xyz[1];pp.field_5969=pp.field_5989=xyz[2];}
 method_19327(p[0],p[1],p[2]);method_19325((float)p[3],(float)p[4]);
 }
}
