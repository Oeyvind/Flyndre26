
; hipass filter with amplitude compensation
; a1 is used as input and output

	kfreq		limit	kfreq, 20, 5000
	adenorm		rand	giDenorm
	a1		= a1 + adenorm
	a1		butterhp a1, kfreq
	kampComp	table kfreq, giHipassAmpCompensate
	a1		= a1 * kampComp

