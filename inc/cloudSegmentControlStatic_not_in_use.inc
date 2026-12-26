
; channel names set via p-fields
	Schn		strget	p4	; output chn 
	imap		= p5		; mapping code, for realtime modification of cloud automation
					; all 'rDev' channels have	imap = 1
					; All 'Amp' channels have 	imap = 2
					; all 'GrRate' channels have 	imap = 3
					; all 'Transp' channels have	imap = 4
					; all 'Dur' channels hvae	imap = 5
					; 'grDist' channel have		imap = 6
					; 'rMask' channels have		imap = 7

; read values
	kParm	     	chnget	Schn
	printk2	kParm


; mapping for realtime control of cloud
	kTranspScale	chnget "CloudTranspScale"
	kRateScale	chnget "CloudRateScale"
	kTurbulence	chnget "CloudTurbulence"
	kTransparency	chnget "CloudTransparency"
		
	cggoto (imap == 3), grainrate
	cggoto (imap == 4), transposition
	cggoto (imap == 1), randomDeviation
	cggoto (imap == 5), graindur
	cggoto (imap == 6), grDist
	cggoto (imap == 7), rMask
	goto done

grainrate:
	kParm = (kParm * kRateScale) 					; grain rate scaling
	kParm = kParm - (kParm * kTransparency * 0.8) 			; transparency mapping
	goto done

transposition:
	kParm = (kParm * kTranspScale)					; grain transposition scaling		
	goto done

graindur:
	kTransparencyPow	pow 	kTransparency, 0.5		; convex curve mapping of transparency value
	kParm = kParm - (kParm * kTransparency * 0.98) 			; transparency mapping
	goto done

rMask:
	kParm = kParm + (kTransparency * 0.4) 			; transparency mapping
	kParm 	= (kTurbulence > 1 ? kParm + (kTurbulence-1) : kParm * kTurbulence) ; turbulence mapping
	kParm	limit kParm, 0, 0.95
	goto done

grDist:
;	kParm = kParm + (kTransparency * 0.3) 			; transparency mapping, grDist seems to make more grains ? do not make transparent
	kParm 	= (kTurbulence > 1 ? kParm + (kTurbulence-1) : kParm * kTurbulence) ; turbulence mapping
	kParm	limit kParm, 0, 1
	goto done

randomDeviation:
	; If turbulence < 1 : scale all stored rDev values.
	; If turbulence > 1 : add turbulence to all rDev values (even those stored with a value of zero)
	kParm 	= (kTurbulence > 1 ? kParm + (kTurbulence-1) : kParm * kTurbulence) ; turbulence mapping
	kParm	limit kParm, 0, 1
	goto done

done:
	chnset		kParm, Schn

