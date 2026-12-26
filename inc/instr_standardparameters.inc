; standard parameters used in all (normal, eg. not effects or other global) instruments
	iVoiceGroup	= p4
	iNote		= p5
;print iNote
	icps		= 440 * semitone(iNote-69)	; cps from midi note number
	iVel		= p6 	; midi velocity
	iVel2		table iVel, giStandardVelocityCurve	; midi velocity, scaled via ftable
	iamp		= iVel2*iampScale
	iExpression1= p7	
	iDur		= (p3 < 0 ? 1000 : p3)	; hack to allow negative p3 in envelopes
	ipan		= p8

