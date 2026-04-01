var items = [];

function add(n, p, q) {
  for (var i = 0; i < items.length; i++) {
    if (items[i].name == n) {
      items[i].qty += q;
      return;
    }
  }
  items.push({name: n, price: p, qty: q});
}

function total() {
  var t = 0;
  for (var i = 0; i < items.length; i++) {
    t += items[i].price * items[i].qty;
    if (items[i].qty > 10) {
      t -= items[i].price * items[i].qty * 0.1;
    }
  }
  if (t > 100) {
    t = t * 0.95;
  }
  return t;
}

function remove(n) {
  for (var i = 0; i < items.length; i++) {
    if (items[i].name == n) {
      items.splice(i, 1);
      return true;
    }
  }
  return false;
}

function print_cart() {
  for (var i = 0; i < items.length; i++) {
    console.log(items[i].name + " x" + items[i].qty + " @ $" + items[i].price);
  }
  console.log("Total: $" + total());
}
