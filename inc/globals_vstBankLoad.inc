
      	vstbankload giVSTSolinaViolin, "dll/SolinaViolinStraightFlyndra.fxb"
      	vstinfo	giVSTSolinaViolin
      	vstprogset giVSTSolinaViolin, 5

;      	vstbankload giVSTSolinaViola, "dll/SolinaViolaStraightFlyndra.fxb"
;     	vstinfo	giVSTSolinaViola
;      	vstprogset giVSTSolinaViola, 6

      	vstbankload giVSTStringSynth, "dll/StringSynthStraightFlyndra.fxb"
      	vstinfo	giVSTStringSynth
      	vstprogset giVSTStringSynth, 40
	
	ktrig init 1
	if ktrig == 0 goto end	; do pycall only once but at k-pass
	kbogus = 0
	pycall	"evtCaller.setCsoundVstPluginBanksReady", kbogus
	ktrig = 0
end:

      
