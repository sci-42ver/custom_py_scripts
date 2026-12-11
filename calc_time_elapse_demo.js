// https://stackoverflow.com/a/17157448/21294350
a = "10:22:57";
b = "10:30:00";
DEFAULT_YEAR = "1/1/1970 ";

function elpase_time_str_between(start,end) {
  return new Date(new Date(DEFAULT_YEAR+end) - new Date(DEFAULT_YEAR+start)).toUTCString().split(" ")[4];
}

// https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/map
// https://www.reddit.com/r/learnjavascript/s/oTivCsahYr
function zip(array1,array2) {
  return array1.map((value, index) => [value,array2[index]])
}

function elpase_time_sum_between(start_lst,end_lst) {
  elpase_time_str_arr=zip(start_lst,end_lst).map((start_end_pair, index) => elpase_time_str_between(start_end_pair[0],start_end_pair[1]))
  return addTimes(elpase_time_str_arr);
}

// https://stackoverflow.com/a/54323966/21294350
/* Add array of time strings in H:mm format
** @param {Array<string>} timeArray - Array of H:mm
** @returns {string} - sum of times in H:mm format
*/
function addTimes(timeArray) {
  let seconds = timeArray.reduce((acc, time) => {
    let [h, m, s] = time.split(':').map((str) => parseInt(str,10));
    // console.log('11');
    // console.log(h,m,s);
    // let [h, m, s] = time.split(':');
    acc += h*3600 + m*60 + s;
    console.log('acc:'+acc.toString());
    // console.log(acc);
    return acc;
  }, 0);
  console.log(seconds+' seconds = '+seconds/3600+' hours');
  // >>>0 to avoid exceeding https://stackoverflow.com/a/31337860/21294350 https://stackoverflow.com/a/11385688/21294350.
  // |0 is to floor num https://stackoverflow.com/a/7488075/21294350 although it fail for big abs value https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/Bitwise_OR.
  // | is order 5 and % is 12 which has high precedence, so % is done first if no parentheses.
  return (Math.trunc(seconds/3600)>>>0) + ':' + ('0'+(Math.trunc(seconds/60)%60)).slice(-2) + ':' + seconds%60;
}

// Example
console.log(addTimes(["7:20:24", "5:03:24", "6:42:24"]));

console.log(elpase_time_sum_between(["8:30:0","10:38:17","17:58:44","21:10:16"],["10:09:05","12:30:29","20:51:25","22:36:0"]))
