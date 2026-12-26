
#define instr_MTsamploop(A) #

ifno$A		table	inum, giMT_$A_Split
iorig$A		table	inum, giMT_$A_Orig

ilen$A		tableng	ifno$A
ilen$A		= ilen$A /sr

kratio$A	= kcps / iorig$A

iStart$A	= 0.9
iLopDur$A	= 3;ilen * 0.6
iXfade$A	= iLopDur$A * 0.2

	a1	flooper	iamp, kratio$A, iStart$A, iLopDur$A, iXfade$A, ifno$A

a1		= a1 * amp
a2		= a1

#
