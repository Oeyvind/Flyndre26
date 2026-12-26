
#include "inc/synth_fofClean.inc"
afof1	= afof

kcps	= kcps*0.999
#include "inc/synth_fofClean.inc"
afof2	= afof

kcps	= kcps*1.001
#include "inc/synth_fofClean.inc"
afof3	= afof

a1		= (afof1 + afof2) * amp * 0.65
a2		= (afof1 + afof3) * amp * 0.65

