; interpolate the value of a chn control channel from it's current value to a target value set by p-field to thins instrument
iDur		= p3
iTarget		= p4
Schname		strget	p5
iCurrent	chnget	Schname

;print iCurrent, iDur, iTarget

kSig		line iCurrent, iDur, iTarget
		chnset	kSig, Schname

