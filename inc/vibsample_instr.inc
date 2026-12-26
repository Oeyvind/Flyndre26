;****************************************************************
; vib sample playback 
;****************************************************************


;*************************************
; sample select, from midi note number (and velocity)
ivelKeyFt	table	iVel, giVibVelocitySplit	; velocity split choosing keysplit ftable 
ifno		table	iNote, ivelKeyFt		; keysplit choosing sample ftable 
ifno1		table	iNote, giVibKeySplitMed		; use static (non-velocity) ftable for original key of the samples
iorig		table	ifno1, giVibOrig
;ifilt		table	iVel, giVibVelocityFilt
;ifilt		= icps + (ifilt*icps) + 1000
;ifilt		= (ifilt > 21000 ? 21000 : ifilt)
;ifamp		= (iVel < 50 ? 0.7 : 1.0)
;ifamp		= (iVel > 100 ? 1.7 : ifamp)

	a1	loscil	amp, kcps, ifno, iorig
	adenorm	rand	giDenorm
	a1	= a1 + adenorm

;	a1	butterlp a1, ifilt

;*************************************


