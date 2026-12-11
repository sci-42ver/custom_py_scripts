"""
Checking clock-in&out hours when working. This finds the disgusting pattern of ignoring working salary when clocking is less then 30 mins. This is from Haidilao clock-in&out system data when I was doing the part-time job there.
"""
import datetime as dt
import math
from decimal import Decimal, ROUND_HALF_UP, ROUND_UP, ROUND_HALF_EVEN, ROUND_DOWN, ROUND_HALF_DOWN
VERBOSE=True
DEBUG=False # just use pdb

WORKING_DAYS_IN_NOVEMBER=30-11

HOUR_THRESHOLD=0.5

CALC_ALL_MISSING_MONEY=True
# https://peps.python.org/pep-0008/#global-variable-names
_missing_hours=0
_missing_money=0
MONEY_CNY_PER_HOUR=25
SYS_HRS_DICT={"11.3":3.238,"11.4":3.641,"11.5":6.703,"11.6":5.898,"11.11":7.719,"11.13":8.136,"11.15":10.529,"11.20":7.829,"11.20":7.829,"11.21":10.217,"11.22":7.875,"11.28":10.407,"11.29":7.375}
WEIRD_COMPARISON=["11.20"]
ACTUAL_WORKING_HRS_DICT={"11.5":6.781,"11.13":8.482999999999999,"11.15":10.933}
DATE_STR_DEFAUL="Another day working at 25CNY/h which is so low."

USE_ROUNDING_FOR_EACH=False
USE_ROUNDING_AT_LAST=not USE_ROUNDING_FOR_EACH
ROUNDING_CHOICE=ROUND_HALF_UP
# ROUND_PRECESION=4 # to keep more precision before final rounding so that no aggregated errors.
# FINAL_ROUND_PRECESION=ROUND_PRECESION-1
ROUND_PRECESION=5 # to keep more precision before final rounding so that no aggregated errors.
FINAL_ROUND_PRECESION=3
MIN_UNIT=1*10**(-FINAL_ROUND_PRECESION)

# https://stackoverflow.com/a/41206290/21294350 https://stackoverflow.com/a/45084101/21294350
# https://en.wikipedia.org/wiki/Rounding#Rounding_half_up
# This is same behavior as JS https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Math/round
# > If the fractional portion is exactly 0.5, the argument is rounded to the next integer in the direction of +∞.
# this uses precision different from round.
def round_func(num, precision, choice):
  quant_level = Decimal('1e{}'.format(-precision))
  DEBUG and print(f"round_half_up_func generates {num} & {quant_level:=}")
  # keep use string to avoid floating approximation deviation.
  return float(Decimal(str(num)).quantize(quant_level, choice))

def to_hrs(time):
  assert isinstance(time,dt.timedelta)
  return time.total_seconds()/3600
def round_custom(num,prec):
  return round_func(num,prec,ROUNDING_CHOICE)
def time_sum(start_lst,end_lst,minimal_hrs_each):
  assert len(start_lst)==len(end_lst)
  time, delta=(dt.timedelta(),)*2
  total_time_hrs,delta_hrs=(0,)*2
  for start, end in zip(start_lst,end_lst):
    delta=dt.datetime.strptime(end, "%H:%M:%S")-dt.datetime.strptime(start, "%H:%M:%S")
    VERBOSE and print("time sum is",time,"and delta is",delta,"with seconds",delta.total_seconds())
    delta_hrs=to_hrs(delta)
    assert delta_hrs>=minimal_hrs_each
    if USE_ROUNDING_FOR_EACH:
      delta_hrs_without_rounding, delta_hrs=delta_hrs, round_custom(delta_hrs,ROUND_PRECESION)
      total_time_hrs=total_time_hrs+delta_hrs
      VERBOSE and print(f"time sum hr is {total_time_hrs} and delta hr is {delta_hrs} rounded from {delta_hrs_without_rounding}")
    time=time+delta # this is kept for intuitive human-readable time info.
  hrs=to_hrs(time)
  if USE_ROUNDING_FOR_EACH:
    print(f"final time sum hr is {total_time_hrs} hours")
    # return round_custom(total_time_hrs,FINAL_ROUND_PRECESION)
    # Here we prefer conservative rounding.
    return round_func(total_time_hrs,FINAL_ROUND_PRECESION,ROUND_UP) # 11.6 we must have 5.8975 -> 5.898
  elif USE_ROUNDING_AT_LAST:
    print(f"final time sum is {time} equal to {hrs} hours, i.e. {hrs*3600} seconds")
    return round_custom(hrs,FINAL_ROUND_PRECESION)
    
# start time
start_time = "2:13:57"
end_time = "11:46:38"
# convert time string to datetime
t1 = dt.datetime.strptime(start_time, "%H:%M:%S")
print('Start time:', t1.time())
t2 = dt.datetime.strptime(end_time, "%H:%M:%S")
print('End time:', t2.time())
# get difference
delta = t2 - t1
# time difference in seconds
print(f"Time difference is {delta.total_seconds()/3600} hours")

def check_time_with_possible_lacking_hr_lst(start_lst_without_last_item,end_lst_without_last_item,lacked_start_hrs_lst,lacked_end_hrs_lst,date_str=DATE_STR_DEFAUL,use_tuple=False):
  print(f"------ {date_str} ------")
  print("NORMAL HOURS:")
  sys_hrs=time_sum(start_lst_without_last_item,end_lst_without_last_item,HOUR_THRESHOLD)
  print("LACKING HOURS:")
  lacking_hrs=time_sum(lacked_start_hrs_lst,lacked_end_hrs_lst,0)
  ttl_hrs=sys_hrs+lacking_hrs
  if date_str in SYS_HRS_DICT and date_str not in WEIRD_COMPARISON:
    assert sys_hrs==SYS_HRS_DICT[date_str], f"{sys_hrs}!={SYS_HRS_DICT[date_str]}"
  if date_str in ACTUAL_WORKING_HRS_DICT:
    assert ttl_hrs-ACTUAL_WORKING_HRS_DICT[date_str]<MIN_UNIT, f"{ttl_hrs}!={ACTUAL_WORKING_HRS_DICT[date_str]}"
  print(f"ACTUAL HOURS ARE {ttl_hrs} with type {type(ttl_hrs)}")
  # https://stackoverflow.com/a/74412646/21294350
  if CALC_ALL_MISSING_MONEY:
    global _missing_hours
    assert lacking_hrs>=0
    if lacking_hrs>0:
      _missing_hours+=lacking_hrs
      # https://stackoverflow.com/a/57628817/21294350
      VERBOSE and print(f"missing hrs obj adds {lacking_hrs} hrs " + (f"on day {date_str} " if date_str!=DATE_STR_DEFAUL else "") + f"and now is {_missing_hours}")
  print("------------------")
  # we need parentheses here since “ttl_hrs if use_tuple else ttl_hrs” is one expression https://stackoverflow.com/a/16018059/21294350
  return (lacking_hrs,sys_hrs,ttl_hrs) if use_tuple else ttl_hrs

# 11.3 sys 3.238
# https://www.calculator.net/time-duration-calculator.html?starthour=8&startmin=30&startsec=0&startunit=a&endhour=10&endmin=07&endsec=21&endunit=a&ctype=1&x=Calculate 1 hour, 37 minutes, and 21 seconds 
# https://www.calculator.net/time-duration-calculator.html?starthour=10&startmin=33&startsec=31&startunit=a&endhour=12&endmin=10&endsec=28&endunit=p&ctype=1&x=Calculate 1 hour, 36 minutes, and 57 seconds
# https://www.wolframalpha.com/input?i=1+hour%2C+37+minutes%2C+and+21+seconds+%2B+1+hour%2C+36+minutes%2C+and+57+seconds 3 hours 14 minutes 18 seconds = 11658 seconds = 11658/3600.0 hours = 3.2383333333333333333333333333333333333333333333333333333333333333 hrs
check_time_with_possible_lacking_hr_lst(["8:30:0","10:33:31"],["10:07:21","12:10:28"],["0:0:0"],["0:0:0"],"11.3") # 3.238 hrs equal to system

# 11.4
# 3.641 hrs equal to system
day_str="11.4"
check_time_with_possible_lacking_hr_lst(["8:30:0","10:28:0"],["10:06:28","12:30:0"],["0:0:0"],["0:0:0"],day_str) # before considering clock-in&out remedy. Here 12:30:37 has second dropped to 0 due to exceeding the scheduled time.
last_ttl_hrs=check_time_with_possible_lacking_hr_lst(["8:30:0","10:28:0","16:56:08"],["10:06:28","12:30:0","19:46:38"],["0:0:0"],["0:0:0"],day_str+" considering night working")
assert 6.483==last_ttl_hrs , f"6.483!={last_ttl_hrs}"
if CALC_ALL_MISSING_MONEY:
  diff_hrs=round_custom(last_ttl_hrs-(SYS_HRS_DICT[day_str]+2.5),FINAL_ROUND_PRECESION)
  _missing_hours+=diff_hrs
  VERBOSE and print(f"missing hrs obj adds {diff_hrs} hrs on day {day_str} and now is {_missing_hours}")

# 11.5 I didn't remedy for the time between the scheduled off-duty time and clock-out time.
check_time_with_possible_lacking_hr_lst(["8:30:0","10:25:44","16:56:0"],["10:05:23","12:28:33","20:0:0"],["20:0:0"],["20:04:39"],"11.5",True) # 6.703 hrs same as the clock-in/out system

# 11.6
# Here if using the normal round, the result is 5.897 instead of 5.898.
# https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Math/round JS just round up if x.5.
check_time_with_possible_lacking_hr_lst(["16:0:0"],["21:53:51"],["0:0:0"],["0:0:0"],"11.6")

# 11.11 7.719
check_time_with_possible_lacking_hr_lst(["8:30:0","10:29:43","16:56:24"],["10:12:32","12:59:44","20:27:0"],["0:0:0"],["0:0:0"],"11.11")

# 11.13
# https://pages.di.unipi.it/marino/python/Lists/TupleAssignment.html https://runestone.academy/ns/books/published/fopp/Tuples/TupleAssignmentwithunpacking.html
# > The left side is a tuple of variables; the right side is a tuple of values.
# https://docs.python.org/3/tutorial/datastructures.html
# > Note that multiple assignment is really just a combination of tuple packing and sequence unpacking.
check_time_with_possible_lacking_hr_lst(["8:30:0","10:25:33","16:56:59"],["10:03:33","12:45:13","21:11:55"],["21:28:01"],["21:48:49"],"11.13",True)
# 8.136 is same as the system
# slicing https://python.pages.doc.ic.ac.uk/lessons/core06/02-list/04-slicing.html very visually. This just describes range https://docs.python.org/3/builtins/stdtypes.html#range as https://docs.python.org/3/builtins/functions.html#slices says.
# > r[i] = start + step*i where i >= 0 and r[i] < stop.

# 11.15
day_str="11.15"
check_time_with_possible_lacking_hr_lst(["8:30:0","10:35:51","17:50:07"],["10:22:28","14:35:13","22:30:0"],["15:58:10"],["16:22:26"],day_str,True)

# 11.20
def generate_mathematica_alpha_command(start_tm_lst,end_tm_lst):
  # the end str is to avoid ambiguity.
  return '+'.join(map(lambda start,end: f"{end}-{start}", start_tm_lst,end_tm_lst))+' in hours, minutes, seconds'
# not work for mathematica alpha which doesn't work for long string or many args in natural language instead of maths.
# print(generate_mathematica_alpha_command(["8:30:0","10:38:17","17:58:44","21:10:16"],["10:09:05","12:30:29","20:51:25","22:36:0"]))

# 7.8283333 != 7.829 in sys. Anyway seconds is 28182 s.
# That is also shown by JS script run in firefox console. https://www.wolframalpha.com/input?i=28182%2F3600+step+by+step just shows 7.8283333...
# Even if using 7.829, salary is 25*7.829=195.725 which is greater than 195.72.

# https://www.calculator.net/time-duration-calculator.html?starthour=8&startmin=30&startsec=0&startunit=a&endhour=10&endmin=09&endsec=05&endunit=a&ctype=1&x=Calculate 1 hour, 39 minutes, and 5 seconds
# https://www.calculator.net/time-duration-calculator.html?starthour=10&startmin=38&startsec=17&startunit=a&endhour=12&endmin=30&endsec=29&endunit=p&ctype=1&x=Calculate 1 hour, 52 minutes, and 12 seconds
# https://www.calculator.net/time-duration-calculator.html?starthour=17&startmin=58&startsec=44&startunit=p&endhour=20&endmin=51&endsec=25&endunit=p&ctype=1&x=Calculate 2 hours, 52 minutes, and 41 seconds
# https://www.calculator.net/time-duration-calculator.html?starthour=21&startmin=10&startsec=16&startunit=p&endhour=22&endmin=36&endsec=0&endunit=p&ctype=1&x=Calculate 1 hour, 25 minutes, and 44 seconds 
# https://www.wolframalpha.com/input?i=1+hour%2C+39+minutes%2C+and+5+seconds%2B1+hour%2C+52+minutes%2C+and+12+seconds%2B2+hours%2C+52+minutes%2C+and+41+seconds%2B1+hour%2C+25+minutes%2C+and+44+seconds+ 28182 seconds

# I have to say I don't know how 7.829 is generated from wechat mini-program using JS probably. Anyway JS calculates differently from python, especially for floating & rounding... https://stackoverflow.com/a/6974740/21294350
# Reasons possible:
# 1. "insignificant differences between values become amplified" when "subtracting two similar numbers". That means similar numbers '1.2345 and 1.2346 in python, but 1.2344 and 1.2347 in javascript' may have big differences for results '1e-4 and 3 e-4'.
# 2. '(perhaps the difference in pi that the other answer identified is being amplified in this way).' That means System Constants may differ.
# 3. 'if you are not careful you can do things like divide two integers to get another integer (eg 3/2 = 1 in python). while in javascript, all numbers are "really" floats, so this does not occur.' This applies for python 2 instead of 3.
# 4. 'it's possible there are small differences in how the calculations are performed. but these are "normal"' Too many unknown differences...
check_time_with_possible_lacking_hr_lst(["8:30:0","10:38:17","17:58:44","21:10:16"],["10:09:05","12:30:29","20:51:25","22:36:0"],["0:0:0"],["0:0:0"],"11.20")
ttl_rounding_err_hours_in_extreme_case=WORKING_DAYS_IN_NOVEMBER*MIN_UNIT
print(f"max hr loss is {ttl_rounding_err_hours_in_extreme_case} hr = {ttl_rounding_err_hours_in_extreme_case*MONEY_CNY_PER_HOUR} CNY if considering the whole November working days")

# 11.21
assert 10.364==check_time_with_possible_lacking_hr_lst(["8:30:0","10:25:46","16:58:35"],["10:08:18","13:37:02","22:22:52"],["15:55:07"],["16:03:06"])

# 11.22
assert 8.121==check_time_with_possible_lacking_hr_lst(["8:30:0","10:56:15","16:56:12"],["10:02:43","13:36:13","20:36:57"],["10:24:17"],["10:38:04"])

# 11.28 Notice the last timestamp has second 0 due to working clocking change has only minute precision...
assert 10.407==check_time_with_possible_lacking_hr_lst(["8:30:0","10:21:58","16:28:47"],["10:02:11","13:35:59","22:07:0"],["0:0:0"],["0:0:0"])

# 11.29
assert 7.375==check_time_with_possible_lacking_hr_lst(["8:56:25","10:26:13","16:28:43"],["10:04:17","13:02:33","20:07:0"],["0:0:0"],["0:0:0"])

# miscs since clock-in can't choose second, so each day we at most lose 1 min's working money.
second_hr=1/60
ttl_hours_losed_due_to_clock_sys_err_in_extreme_case=WORKING_DAYS_IN_NOVEMBER*second_hr
print(f"max hr loss is {ttl_hours_losed_due_to_clock_sys_err_in_extreme_case} hr = {ttl_hours_losed_due_to_clock_sys_err_in_extreme_case*MONEY_CNY_PER_HOUR} CNY")