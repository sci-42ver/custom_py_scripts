"""
Checking clock-in&out hours when working. This finds the disgusting pattern of ignoring working salary when clocking is less then 30 mins. This is from Haidilao clock-in&out system data when I was doing the part-time job there.
"""
import datetime as dt
# import time
VERBOSE=True
HOUR_THRESHOLD=0.5

USE_ROUNDING_FOR_EACH=False
USE_ROUNDING_AT_LAST=not USE_ROUNDING_FOR_EACH
ROUND_PRECESION=3
ROUND_DOWN=True
if USE_ROUNDING_FOR_EACH and ROUND_DOWN:
  import math
  multiplier=10**ROUND_PRECESION

def to_hrs(time):
  assert isinstance(time,dt.timedelta)
  return time.total_seconds()/3600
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
      if ROUND_DOWN:
        delta_hrs=math.floor(delta_hrs*multiplier)/multiplier
      else:
        delta_hrs=round(delta_hrs,ROUND_PRECESION)
      total_time_hrs=total_time_hrs+delta_hrs
      VERBOSE and print("time sum hr is",total_time_hrs,"and delta hr is",delta_hrs)
    time=time+delta # this is kept for intuitive human-readable time info.
  hrs=to_hrs(time)
  print(f"final time sum is {time} equal to {hrs} hours")
  USE_ROUNDING_FOR_EACH and print(f"final time sum hr is {total_time_hrs} hours")
  if USE_ROUNDING_FOR_EACH:
    return total_time_hrs
  elif USE_ROUNDING_AT_LAST:
    return round(hrs,ROUND_PRECESION)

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

# 11.13
def check_time_with_possible_lacking_hr_lst(start_lst_without_last_item,end_lst_without_last_item,lacked_start_hrs_lst,lacked_end_hrs_lst):
  print("------")
  print("NORMAL HOURS:")
  hrs1=time_sum(start_lst_without_last_item,end_lst_without_last_item,HOUR_THRESHOLD)
  print("LACKING HOURS:")
  hrs2=time_sum(lacked_start_hrs_lst,lacked_end_hrs_lst,0)
  print(f"ACTUAL HOURS ARE {hrs1+hrs2}")
  print("------")
check_time_with_possible_lacking_hr_lst(["8:30:0","10:25:33","16:56:59"],["10:03:33","12:45:13","21:11:55"],["21:28:01"],["21:48:49"])

# 11.21
check_time_with_possible_lacking_hr_lst(["8:30:0","10:25:46","16:58:35"],["10:08:18","13:37:02","22:22:52"],["15:55:07"],["16:03:06"])

# 11.22
check_time_with_possible_lacking_hr_lst(["8:30:0","10:56:15","16:56:12"],["10:02:43","13:36:13","20:36:57"],["10:24:17"],["10:38:04"])

# 11.28 Notice the last timestamp has second 0 due to working clocking change has only minute precision...
check_time_with_possible_lacking_hr_lst(["8:30:0","10:21:58","16:28:47"],["10:02:11","13:35:59","22:07:0"],["0:0:0"],["0:0:0"])

# # ignore seconds
# check_time_with_possible_lacking_hr_lst(["8:30:0","10:21:0","16:28:0"],["10:02:0","13:35:0","22:07:0"],["0:0:0"],["0:0:0"])
# # ignore time past 13:30
# check_time_with_possible_lacking_hr_lst(["8:30:0","10:21:58","16:28:47"],["10:02:11","13:30:0","22:07:0"],["0:0:0"],["0:0:0"])

# 11.29
check_time_with_possible_lacking_hr_lst(["8:56:25","10:26:13","16:28:43"],["10:04:17","13:02:33","20:07:0"],["0:0:0"],["0:0:0"])

# 11.15
check_time_with_possible_lacking_hr_lst(["8:30:0","10:35:51","17:50:07"],["10:22:28","14:35:13","22:30:0"],["15:58:10"],["16:22:26"])