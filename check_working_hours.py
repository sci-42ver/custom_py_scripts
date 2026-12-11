"""
Checking clock-in&out hours when working. This finds the disgusting pattern of ignoring working salary when clocking is less then 30 mins. This is from Haidilao clock-in&out system data when I was doing the part-time job there.
"""
import datetime as dt
import math
VERBOSE=True
DEBUG=False # just use pdb

HOUR_THRESHOLD=0.5

CALC_ALL_MISSING_MONEY=True
# https://peps.python.org/pep-0008/#global-variable-names
_missing_hours=0
_missing_money=0
SYS_HRS_DICT={"11.3":3.238,"11.4":3.641,"11.5":6.703,"11.6":5.898,"11.11":7.719,"11.13":8.136,"11.15":10.529}
ACTUAL_WORKING_HRS_DICT={"11.5":6.781,"11.13":8.482999999999999,"11.15":10.933}
DATE_STR_DEFAUL="Another day working at 25CNY/h which is so low."

USE_ROUNDING_FOR_EACH=False
USE_ROUNDING_AT_LAST=not USE_ROUNDING_FOR_EACH
ROUND_DOWN=False
ROUNDING_HALF_UP=True
assert sum([ROUND_DOWN,ROUNDING_HALF_UP])==1
ROUND_PRECESION=3
MIN_UNIT=1*10**(-ROUND_PRECESION)

# https://stackoverflow.com/a/41206290/21294350 https://stackoverflow.com/a/45084101/21294350
# https://en.wikipedia.org/wiki/Rounding#Rounding_half_up
# This is same behavior as JS https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Math/round
# > If the fractional portion is exactly 0.5, the argument is rounded to the next integer in the direction of +∞.
if ROUNDING_HALF_UP:
  from decimal import Decimal, ROUND_HALF_UP
  # this uses precision different from round.
  def round_half_up_func(num, precision):
    quant_level = Decimal('1e{}'.format(-precision))
    DEBUG and print(f"round_half_up_func generates {num} & {quant_level:=}")
    # keep use string to avoid floating approximation deviation.
    return float(Decimal(str(num)).quantize(quant_level, ROUND_HALF_UP))

def to_hrs(time):
  assert isinstance(time,dt.timedelta)
  return time.total_seconds()/3600
def round_custom(num,prec):
  if ROUNDING_HALF_UP:
    return round_half_up_func(num,prec)
  elif ROUND_DOWN:
    multiplier=10**prec
    return math.floor(num*multiplier)/multiplier
  else:
    return round(num,prec)
def time_sum(start_lst,end_lst,minimal_hrs_each):
  assert len(start_lst)==len(end_lst)
  time, delta=(dt.timedelta(),)*2
  total_time_hrs,delta_hrs=(0,)*2
  for start, end in zip(start_lst,end_lst):
    delta=dt.datetime.strptime(end, "%H:%M:%S")-dt.datetime.strptime(start, "%H:%M:%S")
    VERBOSE and print("time sum is",time,"and delta is",delta)
    delta_hrs=to_hrs(delta)
    assert delta_hrs>=minimal_hrs_each
    if USE_ROUNDING_FOR_EACH:
      delta_hrs=round_custom(delta_hrs,ROUND_PRECESION)
      total_time_hrs=total_time_hrs+delta_hrs
      VERBOSE and print("time sum hr is",total_time_hrs,"and delta hr is",delta_hrs)
    time=time+delta # this is kept for intuitive human-readable time info.
  hrs=to_hrs(time)
  print(f"final time sum is {time} equal to {hrs} hours")
  USE_ROUNDING_FOR_EACH and print(f"final time sum hr is {total_time_hrs} hours")
  if USE_ROUNDING_FOR_EACH:
    return total_time_hrs
  elif USE_ROUNDING_AT_LAST:
    return round_custom(hrs,ROUND_PRECESION)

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
  if date_str in SYS_HRS_DICT:
    assert sys_hrs==SYS_HRS_DICT[date_str]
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

# 11.3
check_time_with_possible_lacking_hr_lst(["8:30:0","10:33:31"],["10:07:21","12:10:28"],["0:0:0"],["0:0:0"],"11.3") # 3.238 hrs equal to system

# 11.4
# 3.641 hrs equal to system
day_str="11.4"
check_time_with_possible_lacking_hr_lst(["8:30:0","10:28:0"],["10:06:28","12:30:0"],["0:0:0"],["0:0:0"],day_str) # before considering clock-in&out remedy. Here 12:30:37 has second dropped to 0 due to exceeding the scheduled time.
last_ttl_hrs=check_time_with_possible_lacking_hr_lst(["8:30:0","10:28:0","16:56:08"],["10:06:28","12:30:0","19:46:38"],["0:0:0"],["0:0:0"],day_str+" considering night working")
assert 6.483==last_ttl_hrs
if CALC_ALL_MISSING_MONEY:
  diff_hrs=last_ttl_hrs-(SYS_HRS_DICT[day_str]+2.5)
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
# https://docs.python.org/3/tutorial/datastructures.html
# > Note that multiple assignment is really just a combination of tuple packing and sequence unpacking.
check_time_with_possible_lacking_hr_lst(["8:30:0","10:25:33","16:56:59"],["10:03:33","12:45:13","21:11:55"],["21:28:01"],["21:48:49"],"11.13",True)
# 8.136 is same as the system
# slicing https://python.pages.doc.ic.ac.uk/lessons/core06/02-list/04-slicing.html very visually. This just describes range https://docs.python.org/3/builtins/stdtypes.html#range as https://docs.python.org/3/builtins/functions.html#slices says.
# > r[i] = start + step*i where i >= 0 and r[i] < stop.

# 11.15
day_str="11.15"
check_time_with_possible_lacking_hr_lst(["8:30:0","10:35:51","17:50:07"],["10:22:28","14:35:13","22:30:0"],["15:58:10"],["16:22:26"],day_str,True)
# 11.21
assert 10.364==check_time_with_possible_lacking_hr_lst(["8:30:0","10:25:46","16:58:35"],["10:08:18","13:37:02","22:22:52"],["15:55:07"],["16:03:06"])

# 11.22
assert 8.121==check_time_with_possible_lacking_hr_lst(["8:30:0","10:56:15","16:56:12"],["10:02:43","13:36:13","20:36:57"],["10:24:17"],["10:38:04"])

# 11.28 Notice the last timestamp has second 0 due to working clocking change has only minute precision...
assert 10.407==check_time_with_possible_lacking_hr_lst(["8:30:0","10:21:58","16:28:47"],["10:02:11","13:35:59","22:07:0"],["0:0:0"],["0:0:0"])

# 11.29
assert 7.375==check_time_with_possible_lacking_hr_lst(["8:56:25","10:26:13","16:28:43"],["10:04:17","13:02:33","20:07:0"],["0:0:0"],["0:0:0"])
