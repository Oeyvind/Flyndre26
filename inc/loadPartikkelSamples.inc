; load samples for partikkel
Sfname		strget	p5
Sdirfname	strcat	"samples/cloudWav/", Sfname
isize		= 524288 ; 11.8 seconds long samples
iftno		ftgen	0, 0, isize, 1, Sdirfname, 0, 0, 1
		chnset	iftno, Sfname	; write the table number to a named chn channel for later reference
