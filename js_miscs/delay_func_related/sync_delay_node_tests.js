// https://stackoverflow.com/a/47591344/21294350
// https://qr.ae/pF02fS "The moment the single main thread finishes its current execution and sits idle, the Event Loop takes the next waiting callback from the queue and pushes it onto the main thread to be processed."
// Here syncWait() may occupy the call stack top (see https://en.wikipedia.org/wiki/Call_stack#Structure for top meaning "The stack frame at the top of the stack is for the currently executing routine."), so '()=>{r(2)}' is delayed.
// As MDN doc says
// > One important case to note is that the function or code snippet cannot be executed until the thread that called setTimeout() has terminated.
// So we should just use async manner to manipulate it.

// nodejs seems to have optimization so that the 2nd log just outputs the .
// Run in nodejs
// .load ../promise_related/promiseState.js
// .load ./sync_delay.js 
// .load ./sync_delay_node_tests.js
// End Run.
// Same behavior as Firefox when in nodejs v26.13.1.
var p_change_later=new Promise((r,j)=>setTimeout(()=>{r(2)},C));promiseState(p_change_later).then(state => console.log(state));syncWait(C+C_epsilon);promiseState(p_change_later).then(state => console.log(state));
var t_s=0,t_e=0;
p_change_later=new Promise((r,j)=>setTimeout(()=>{t_s=Date.now();r(2)},C));promiseState(p_change_later).then(state => console.log(state));syncWait(C+C_epsilon_long);promiseState(p_change_later).then(state => console.log(state));
t_e=Date.now();console.log(`after ${t_e-t_s}ms when t_e=${t_e}ms`);console.log(p_change_later);
p_change_later.then(r=>{t_e=Date.now();console.log(`after ${t_e-t_s}ms`);console.log("in then:",p_change_later);});
