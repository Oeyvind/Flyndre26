import datetime
import ephem

start_date = ephem.Date('2026/12/20')
end_date = ephem.Date('2027/12/31')

with open('moon_phases.txt', 'w') as f:
  d = start_date
  while d < end_date:
    nm_date = ephem.next_new_moon(d)
    fm_date = ephem.next_full_moon(nm_date)
    
    if nm_date >= end_date:
      break
    
    nm_dt = ephem.Date(nm_date).datetime()
    fm_dt = ephem.Date(fm_date).datetime()
    
    nm_str = f'nm {nm_dt.year} {nm_dt.month:2d} {nm_dt.day:2d} {nm_dt.hour:2d} {nm_dt.minute:2d}'
    fm_str = f'fm {fm_dt.year} {fm_dt.month:2d} {fm_dt.day:2d} {fm_dt.hour:2d} {fm_dt.minute:2d}'
    
    f.write(f'{nm_str}    {fm_str}\n')
    d = nm_date + 0.1
