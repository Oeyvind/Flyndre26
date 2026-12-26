;****************************************************************
; marimba sample playback 
;****************************************************************


;*************************************
ifno	table iVel, giMarimbaVeloSplit
iorig	= 440 * semitone(-4)

a1,a2	loscil	amp, icps, ifno, iorig

	adenorm	rand	giDenorm
	a1	= a1 + adenorm
	a2	= a2 + adenorm


;*************************************


