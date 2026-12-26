package studio.m;
import studio.Studio;
import net.minecraft.class_1041;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
@Mixin(class_1041.class)
public class Grab {
 @Inject(method="method_15998",at=@At("HEAD"))
 private void record(CallbackInfo ci){Studio.grab();}
}
