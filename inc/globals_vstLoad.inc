

giVSTStringSynth 	vstinit "dll/StringSynth.dll", 0

giVSTSolinaViolin 	vstinit "dll/Wombat Solina Violin.dll", 0

;giVSTSolinaViola 	vstinit "dll/Wombat Solina Viola.dll", 0

	ktrig init 1
	if ktrig == 0 goto end	; do pycall only once but at k-pass
	kbogus = 0
	pycall	"evtCaller.setCsoundVstPluginsReady", kbogus
	ktrig = 0
end:

