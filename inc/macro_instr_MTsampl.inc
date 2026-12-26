
#define instr_MTsampl(A) #

ifno	table	inum, giMT_$A_Split
iorig	table	inum, giMT_$A_Orig

	a1	loscil	1, kcps*0.5, ifno, iorig

a1		= a1 * amp
a2		= a1

#
