<CsoundSynthesizer>
<CsOptions>
</CsOptions>
<CsInstruments>

	sr = 44100  
	ksmps = 10
	nchnls = 2	
	0dbfs = 1

	giSine		ftgen	0, 0, 65536, 10, 1				; sine wave

;***************************************************
	instr 1
	a1	oscili	1, 440, giSine
		outs a1, a1
	endin


</CsInstruments>
<CsScore>


;	start	dur	
i1	0	0.5	
i1	^+1	0.5	
i1	^+1	0.5	
i1	^+1	0.5	
i1	^+1	0.5	
i1	^+1	0.5	
i1	^+1	0.5	
e

</CsScore>
</CsoundSynthesizer>