; load samples for cutsamples player
Sfname		strget	p5
Sdirfname	strcat	"samples/cuts/", Sfname
iftno		ftgen	0, 0, 0, 1, Sdirfname, 0, 0, 1
		chnset	iftno, Sfname	; write the table number to a named chn channel for later reference
