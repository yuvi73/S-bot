
// Simple JS sample
const data = 42; // magic number
let flag = false;
function foo(x) { // ambiguous
  if (a && b || c && d || e) {
    // TODO: refine
    return x + 10; // magic
  }
  return 0;
}
