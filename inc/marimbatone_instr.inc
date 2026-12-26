;****************************************************************
; marimba sample playback 
;****************************************************************


;*************************************
ifno		table iVel, giMarimbaVeloSplit
iorig		= 440 * semitone(-4)

a1,a2		loscil	amp, icps, ifno, iorig

; added fm tone after marimba fade out
isegment	= (p3 < 0.5 ? 0.5 : p3-0.2)	; duration dependent segment length for fm index
ifmIndx		= 0.16
kfmIndx		linseg	0, 0.2, 0, isegment, ifmIndx, 1, ifmIndx
afm1		oscil	kfmIndx*icps*0.1, icps/3, giSine
afm2		oscil	kfmIndx*icps*0.2, icps*3, giSine
afm3		oscil	kfmIndx*icps*0.3, icps*2, giTri
afm4		oscil	kfmIndx*icps*0.25, icps*4, giSine
afm5		oscil	kfmIndx*icps*0.15, icps*5, giSine

kfmAmpMod1	oscil	0.5, 0.4, giTri, rnd(1)		
kfmAmpMod2	oscil	0.5, 0.5, giTri, rnd(1)		
kfmAmpMod3	oscil	0.5, 0.3, giTri, rnd(1)		
kfmAmpMod4	oscil	0.5, 0.64, giTri, rnd(1)		
kfmAmpMod5	oscil	0.5, 0.46, giTri, rnd(1)		

kfmAmpMod1	= kfmAmpMod1 + 1
kfmAmpMod2	= kfmAmpMod2 + 1
kfmAmpMod3	= kfmAmpMod3 + 1
kfmAmpMod4	= kfmAmpMod4 + 1
kfmAmpMod5	= kfmAmpMod5 + 1

kfmAmp		= 1- (kfmIndx*0.3)
afm		= (afm1*kfmAmpMod1) + (afm2*kfmAmpMod2) + (afm3*kfmAmpMod3) + (afm4*kfmAmpMod4) + (afm5*kfmAmpMod5)
a3		oscil	amp*kfmAmp*0.6, icps+afm, giSine

	adenorm	rand	giDenorm
	a1	= a1+a3 + adenorm
	a2	= a2+a3 + adenorm


;*************************************


