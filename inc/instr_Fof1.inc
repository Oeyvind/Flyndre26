
#include "inc/synth_fof1.inc"
afof1	= afof

kcps	= kcps*0.999
#include "inc/synth_fof1.inc"
afof2	= afof

kcps	= kcps*1.001
#include "inc/synth_fof1.inc"
afof3	= afof

a1		= (afof1 + afof2) * amp
a2		= (afof1 + afof3) * amp

