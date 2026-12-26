#!/usr/bin/python
# -*- coding: latin-1 -*-

'''
convert from input format to output format

input format
 Year      New Moon       First Quarter       Full Moon       Last Quarter 

 2006                     Jan  6  18:57     Jan 14  09:48     Jan 22  15:14    
        Jan 29  14:15     Feb  5  06:29     Feb 13  04:44     Feb 21  07:17    

output format
nm 2006 06  25 16 05    fm 2006 07  11  3 02   
nm 2006 07  25  4 31    fm 2006 08   9 10 54   
'''

import re 
skipline = re.compile('#')
infile = file('moonphase_2016-2026.txt', 'r')
outfile = file('maanefaser.txt', 'w')
months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'] 
year = 2000

def format_date(year, instring):
    print 'format', year, instring
    mm = str(months.index(instring[:3])+1)
    dd = instring[4:6]
    hh = instring[8:10]
    mi = instring[11:13]
    return year+' '+mm+' '+dd+' '+hh+' '+mi
    
incomplete = ''
for line in infile:
    if len(skipline.findall(line)) > 0:
        continue
    if len(re.findall('^\s*$', line))> 0:
        continue
    if line.startswith(' Year') or line.startswith('Phases') or line.startswith('Universal'):
        continue
    elif len(line) > 0:
        y = re.findall(r'\d+',line[:6])
        if len(y) > 0:
            year = y[0]
        fm = line[44:57]
        nm = line[8:21]
        outline = ''
        if (len(re.findall('^\s*$', fm))> 0) and (len(re.findall('^\s*$', nm))> 0):
            continue
        elif len(re.findall('^\s*$', fm))> 0:
            incomplete = 'nm '+format_date(year,nm)
        elif len(re.findall('^\s*$', nm))> 0:
            outline =incomplete+'    fm '+format_date(year,fm)
        else:
            outline += 'nm '+format_date(year,nm)+'    fm '+format_date(year,fm)
        if len(outline)>0:
            outfile.write(outline+'\n')
outfile.close()
print 'done'
