#!/usr/bin/python
# -*- coding: latin-1 -*-

'''
convert from input format to output format

input format
(skip lines starting with #)
2016-07-01T02:30:00+01            69.0
2016-07-01T08:29:00+01           266.4

output format
dd.mm.���� tt:mi FL                                                            
---------------- --                                                                                 
01.05.2006 01:33 HV                                                                                 
01.05.2006 07:45 LV                                                                                 
'''

import re 
skipline = re.compile('#')
infile = open('vannstandsdata__63.8_11.2.txt', 'r')
outfile = open('tidevannstabell.txt', 'w')
hi_lo = ['HV', 'LV']
hv_indx = 0
for line in infile:
    if len(skipline.findall(line)) > 0:
        pass
    elif len(line) > 0:
        d,t = line.split('T')
        t = t.split('+')[0]
        dd = d[8:10]
        mm = d[5:7]
        aa = d[:4]
        tim = re.sub(':','.',t)[:5]
        outfile.write(dd+'.'+mm+'.'+aa+' '+tim+' '+hi_lo[hv_indx]+'\n')
        hv_indx = (hv_indx+1)%2
outfile.close()
print('done')
