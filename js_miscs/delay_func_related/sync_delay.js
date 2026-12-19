// Although promise is declared as one const, its state can be changed later.
const syncWait = ms => {
  const end = Date.now() + ms
  while (Date.now() < end) continue
}

var C=1000;
var C_epsilon=100;
var C_epsilon_long=C;
