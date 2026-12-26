
#define instr_Samploop(A) #

ifno$A		table	inum, giVST_$A_Split
iorig$A		table	inum, giVST_$A_Orig

ilen$A		tableng	ifno$A
ilen$A		= ilen$A /sr

kratio$A	= kcps / iorig$A

iStart$A	= 0.9
iLopDur$A	= ilen$A * 0.7
iXfade$A	= iLopDur$A * 0.2

	a1	flooper	1, kratio$A, iStart$A, iLopDur$A, iXfade$A, ifno$A

#
