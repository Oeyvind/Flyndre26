;****************************************************************
; vib sample playback 
;****************************************************************


;*************************************
; sample select, from midi note number (and velocity)
ivelKeyFt	table	iVel, giVibVelocitySplit	; velocity split choosing keysplit ftable 
ifno		table	iNote, ivelKeyFt		; keysplit choosing sample ftable 
ifno1		table	iNote, giVibKeySplitMed		; use static (non-velocity) ftable for original key of the samples
iorig		table	ifno1, giVibOrig
ifno		= ifno1 ;+ ivelSW
;ifilt		table	ivel, 243
;ifilt		= icps + (ifilt*icps) + 1000
;ifilt		= (ifilt > 21000 ? 21000 : ifilt)
;ifamp		table	ivel, 244

	a1	loscil	1, kcps, ifno, iorig
	adenorm	rand	giDenorm
	a1	= a1 + adenorm

;	a1	butterlp a1, ifilt

;*************************************


