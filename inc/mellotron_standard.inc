
inum		= iNote
kcps		= icps
iattack		= 0.01
irelease	= 1.7
ienvLen		= iattack + irelease	; total envelope length
;p3		= (p3 < 1.0 && p3 > 0 ? p3*1.35 : p3) ; slightly lengthen short notes
iattack2	= (iattack/ienvLen)*iDur	; relative attack time for notes shorter than envelope length
irelease2	= (irelease/ienvLen)*iDur	; relative release time, as above

	iattack		= (iDur < ienvLen ? iattack2 : iattack)
	irelease	= (iDur < ienvLen ? irelease2 : irelease)  
	amp		linenr	1, iattack, irelease, 0.01
	adclk		linseg	0, 0.001, 1, 7.5, 1, 0.3, 0, 1, 0	; declick for mello samples (8 seconds tape) 
	amp		= amp * iamp * adclk
