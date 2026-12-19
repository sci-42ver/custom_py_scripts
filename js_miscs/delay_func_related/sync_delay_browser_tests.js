// in browser promise state can be viewed directly.
// All these 3 lines output 'Promise { <state>: "pending" }' in Firefox 161 console.
var p_change_later=new Promise((r,j)=>setTimeout(()=>{r(2)},C));console.log(p_change_later);syncWait(C+C_epsilon);console.log(p_change_later)
var t_s=0,t_e=0;
p_change_later=new Promise((r,j)=>setTimeout(()=>{t_s=Date.now();r(2)},C));console.log(p_change_later);syncWait(C+C_epsilon_long);console.log(p_change_later)
t_e=Date.now();console.log(`after ${t_e-t_s}ms when t_e=${t_e}ms`);console.log(p_change_later);
// ENTER 'console.log(p_change_later)' manually in a new '>>' thread will output 'Promise { <state>: "fulfilled", <value>: 2 }'

// This is actual time between the time when setTimeout async func handler param is run and what is done after that.
p_change_later.then(r=>{t_e=Date.now();console.log(`after ${t_e-t_s}ms`);console.log("in then:",p_change_later);})

