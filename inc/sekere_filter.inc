irndFq 		= 200 
irndFqDev	= 0.25

irnd1	rnd31	irndFq, 1
ifq1	= ifreq1 + irnd1
krnd1	rnd31	ifq1*irndFqDev, -0.5
kfq1	= ifq1 + krnd1	

irnd2	rnd31	irndFq, 1
ifq2	= ifreq2 + irnd2
krnd2	rnd31	ifq2*irndFqDev, -0.5
kfq2	= ifq2 + krnd2

irnd3	rnd31	irndFq, 1
ifq3	= ifreq3 + irnd3
krnd3	rnd31	ifq3*irndFqDev, -0.5
kfq3	= ifq3 + krnd3

af1	butterbp	a1, kfq1, kfq1 * 0.05
af2	butterbp	a1, kfq2, kfq2 * 0.05
af3	butterbp	a1, kfq3, kfq3 * 0.05
alp	butterlp	a1, 500
ahp	butterhp	alp, 450

a1	= ((ahp * 18) + (af1 * 10) + (af2 * 8) + (af3 * 8))
