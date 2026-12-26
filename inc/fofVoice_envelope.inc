

kAtckTrig	trigger kampTrigger, 0.3, 0	; upwards trig
kRelTrig	trigger kampTrigger, 0.3, 1	; downwards trig
kRelFlag	init 1
kAtck		init 1
kRel		init 1
kEnv		init 1
if kAtckTrig > 0 kgoto attackR
if kRelTrig > 0 kgoto releaseR
goto envelopes

attackR:
reinit	attack
kRelFlag = 0
kgoto attack
releaseR:
reinit	release
kRelFlag = 1
kgoto release

envelopes:
if kRelFlag == 1 kgoto release
kRel		= 1
attack:
istart		= i(kEnv)
iAtckTime	= 0.1
kAtck		linseg istart, iAtckTime, 1, 1, 1
kVel		init 0
kVel		peak kampTrigger
kAtck		= kAtck*kVel	; to make the envelope velocity sensitive, not needed in release
rireturn
kgoto contin
release:
istart		= 1;i(kEnv)
kRel		linseg istart, 2.5, 0, 1, 0
rireturn
kgoto contin

contin:
kEnv	= kAtck * kRel
kamp	= kEnv * 84				; amp in decibel

